"""check_edges.py: no keep segment starts or ends in the middle of a word.

The takes are made of tones and noise: a "word" is a 200 Hz tone, and a word that ends in an s is that tone with hiss
after it. Quiet room noise runs under everything.
"""

import json
import wave

import numpy as np
import pytest
from uistory_helpers import load, run_kit

SR = 16000
check = load("check_edges")


def take(path, *sounds, seconds=6.0, room=0.0004, silence=()):
    """A take with each (start, end, kind) sound in it: a "voice" tone or "hiss"."""
    rng = np.random.default_rng(7)
    audio = rng.normal(0, room, int(seconds * SR))
    t = np.arange(len(audio)) / SR
    for start, end, kind in sounds:
        span = (t >= start) & (t < end)
        if kind == "voice":
            audio[span] += 0.2 * np.sin(2 * np.pi * 200 * t[span])
        else:
            noise = rng.normal(0, 0.05, span.sum())
            audio[span] += np.diff(noise, prepend=0.0)  # a difference keeps the high part, as in an s
    for start, end in silence:
        audio[(t >= start) & (t < end)] = 0
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SR)
        out.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
    return path


def edl(tmp_path, *keep):
    path = tmp_path / "edl.json"
    path.write_text(json.dumps({"keep": list(keep)}))
    return path


SPEECH = ((1.0, 2.0, "voice"), (3.0, 4.0, "voice"), (4.0, 4.2, "hiss"))


def test_edges_in_the_pauses_pass(tmp_path):
    raw = take(tmp_path / "raw.wav", *SPEECH)
    done = run_kit("check_edges.py", raw, edl(tmp_path, [0.9, 2.1], [2.9, 4.3]))
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.strip() == "4 segment edges, 0 clipping a word, 0 worth a listen"


def test_the_hiss_at_the_end_of_a_word_counts_as_the_word(tmp_path):
    """The voiced part is over at 4.0 and the s runs to 4.2: the model's word end, and the old check, stop at 4.0."""
    raw = take(tmp_path / "raw.wav", *SPEECH)
    path = edl(tmp_path, [0.9, 2.1], [2.9, 4.02])
    done = run_kit("check_edges.py", raw, path)
    assert done.returncode == 1 and "segment  1 end" in done.stdout and "CLIPS A WORD" in done.stdout
    moved = float(done.stdout.split("Move it to ")[1].split()[0])
    assert 4.2 <= moved <= 4.26


def test_a_clipped_start_is_found_too(tmp_path):
    raw = take(tmp_path / "raw.wav", *SPEECH)
    found = check.find({"keep": [[1.15, 2.1]]}, raw)
    assert [(f["side"], f["dies"]) for f in found] == [("start", True)]
    assert 0.94 <= found[0]["to"] <= 1.0


def test_fix_moves_only_the_clipped_edges_and_keeps_the_rest_of_the_file(tmp_path):
    raw = take(tmp_path / "raw.wav", *SPEECH)
    path = tmp_path / "edl.json"
    path.write_text(json.dumps({"pushin": False, "keep": [[0.9, 1.8], {"raw": str(raw), "s": 2.9, "e": 4.05}]}))
    done = run_kit("check_edges.py", raw, path, "--fix")
    assert done.returncode == 0 and "2 moved" in done.stdout
    saved = json.loads(path.read_text())
    assert saved["pushin"] is False and saved["keep"][0][0] == 0.9 and saved["keep"][1]["s"] == 2.9
    assert 2.0 <= saved["keep"][0][1] <= 2.06 and 4.2 <= saved["keep"][1]["e"] <= 4.26
    assert run_kit("check_edges.py", raw, path).returncode == 0, "what it fixed passes"


def test_a_cut_between_two_words_with_no_pause_is_worth_a_listen_and_no_failure(tmp_path):
    raw = take(tmp_path / "raw.wav", (1.0, 5.0, "voice"))
    path = edl(tmp_path, [0.9, 2.5])
    before = path.read_text()
    done = run_kit("check_edges.py", raw, path, "--fix")
    assert done.returncode == 0 and "Listen" in done.stdout and "1 worth a listen" in done.stdout
    assert path.read_text() == before


def test_two_segments_that_run_straight_on_are_not_a_cut(tmp_path):
    raw = take(tmp_path / "raw.wav", (1.0, 2.0, "voice"))
    assert check.find({"keep": [[0.9, 1.5], [1.5, 2.1]]}, raw) == []


def test_fix_never_runs_into_the_segment_next_to_it(tmp_path):
    raw = take(tmp_path / "raw.wav", (1.0, 2.0, "voice"))
    found = check.find({"keep": [[0.9, 1.7], [1.9, 2.1]]}, raw)
    assert {f["side"]: f["to"] for f in found if f["segment"] == 0} == {"end": 1.9}


@pytest.mark.parametrize("silence", [(), ((0.0, 0.8), (5.0, 6.0))])
def test_room_noise_is_not_speech_even_beside_digital_silence(tmp_path, silence):
    """A phone that mutes itself between words leaves stretches of nothing, which would make the room sound loud."""
    raw = take(tmp_path / "raw.wav", *SPEECH, silence=silence)
    assert check.find({"keep": [[0.9, 2.1], [2.9, 4.3]]}, raw) == []


def test_a_take_with_no_sound_has_nothing_to_clip(tmp_path):
    raw = take(tmp_path / "raw.wav", seconds=0.01)
    assert check.find({"keep": [[0.0, 0.01]]}, raw) == []


# --- prep.py stops before the cut ---------------------------------------------------------------------------------


@pytest.fixture
def prep(tmp_path, monkeypatch):
    """prep.main for a video whose take clips a word, with every later step recorded and not run."""
    module = load("prep")
    folder = tmp_path / "work" / "example-reel"
    (folder / "take").mkdir(parents=True)
    (folder / "build").mkdir()
    sound = take(tmp_path / "raw.wav", *SPEECH)
    (folder / "take" / "take.mov").symlink_to(sound)
    (folder / "build" / "edl.json").write_text(json.dumps({"keep": [[0.9, 1.8]]}))
    monkeypatch.setattr(module.config, "work_dir", lambda slug: folder)
    ran = []

    def run(*cmd):
        ran.append([str(part) for part in cmd])
        raise SystemExit("stop here")

    monkeypatch.setattr(module, "run", run)
    return module, ran


def test_prep_stops_before_the_cut_when_a_segment_clips_a_word(prep, capfd):
    module, ran = prep
    assert module.main(["example-reel"]) == 1
    said = capfd.readouterr().out
    assert ran == [] and "CLIPS A WORD" in said and "--fix" in said and "--accept-edges" in said


def test_prep_cuts_after_a_listen(prep):
    module, ran = prep
    with pytest.raises(SystemExit):
        module.main(["example-reel", "--accept-edges"])
    assert "cut_base.py" in ran[0][1]
