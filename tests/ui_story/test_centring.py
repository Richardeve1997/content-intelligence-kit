"""A creator who films off centre sits in the middle: in the PIP, and full screen.

measure_crowns.py finds the head's column, layout.py holds a zoom on it across every face window, cut_base.py makes
that zoom, and composite_v2.py cuts the PIP around it. The head matte is cut from the plain base, so every frame
outside a face window has to stay exactly the frame the plain base has.
"""

import json
import subprocess

import numpy as np
import pytest
from uistory_helpers import ffmpeg, load, run_kit

W, H = 1080, 1920


def head_matte(path, x, seconds=2, width=200):
    ffmpeg("-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r=60:d={seconds}",
           "-vf", f"drawbox=x={x - width // 2}:y=450:w={width}:h=1400:c=white:t=fill", "-c:v", "libx264", "-pix_fmt",
           "yuv420p", path)
    return path


def measured(tmp_path, x, *flags):
    out = tmp_path / "geometry.json"
    done = run_kit("measure_crowns.py", "--matte", head_matte(tmp_path / "matte.mp4", x), "--out", out, *flags)
    assert done.returncode == 0, done.stderr
    return json.loads(out.read_text()), done.stdout


# --- the head's column --------------------------------------------------------------------------------------------


def test_a_head_off_centre_gets_its_column_and_the_zoom_that_centres_it(tmp_path):
    geometry, said = measured(tmp_path, 480, "--take-width", "2160")
    assert geometry["cx"] == pytest.approx(480, abs=2)
    assert geometry["zoom"] == geometry["face_zoom"] == pytest.approx(540 / 480, abs=0.01)
    crop_w = W / geometry["zoom"]
    assert geometry["cx"] - crop_w / 2 >= -2, "the crop around the head fits inside the frame"
    assert "60px off the middle" in said and "centres it" in said


def test_a_head_in_the_middle_is_left_alone(tmp_path):
    geometry, said = measured(tmp_path, 546)
    assert geometry["zoom"] == 1.0 and "cx" not in geometry and "face_zoom" not in geometry
    assert "off the middle" not in said


def test_a_head_far_off_centre_stops_at_the_limit_and_says_what_is_left(tmp_path):
    geometry, said = measured(tmp_path, 400, "--take-width", "2160")
    assert geometry["zoom"] == geometry["face_zoom"] == 1.20
    assert "leaves it 50px off" in said


def test_a_1080_take_zooms_less_full_screen_and_the_width_is_remembered(tmp_path):
    geometry, _ = measured(tmp_path, 450, "--take-width", "1080")
    assert (geometry["zoom"], geometry["face_zoom"]) == (1.20, 1.10)
    again, _ = measured(tmp_path, 450)  # the second run of the recipe does not name the width
    assert again["face_zoom"] == 1.10 and again["take_width"] == 1080


def test_no_centre_and_a_zoom_by_hand(tmp_path):
    geometry, _ = measured(tmp_path, 450, "--no-centre")
    assert geometry["zoom"] == 1.0 and "cx" not in geometry
    geometry, _ = measured(tmp_path, 450, "--zoom", "1.05")
    assert geometry["zoom"] == 1.05 and geometry["cx"] == pytest.approx(450, abs=2)


# --- the zooms ----------------------------------------------------------------------------------------------------

WORDS = [("one", 0.2), ("two", 1.0), ("three", 1.5), ("four", 2.6), ("five", 3.1)]
LAYOUT = {"lead": 0.1, "windows": [
    {"mode": "split", "t": 0},
    {"mode": "face", "at": "two", "zooms": [{"kind": "punch", "at": "three", "z": 1.14, "until": "four"}]},
    {"mode": "split", "t": 2.8},
    {"mode": "face", "at": "five"}]}


def resolved(tmp_path, duration, geometry, *flags):
    (tmp_path / "words.json").write_text(json.dumps({"words": [{"w": w, "s": s, "e": s + 0.2} for w, s in WORDS]}))
    (tmp_path / "layout.json").write_text(json.dumps(LAYOUT))
    (tmp_path / "geometry.json").write_text(json.dumps(geometry))
    done = run_kit("layout.py", "--layout", tmp_path / "layout.json", "--words", tmp_path / "words.json", "--duration", duration,
                   "--out", tmp_path / "resolved.json", "--edl-in", tmp_path / "edl.json", "--edl-out", tmp_path / "zoom.json",
                   "--geometry", tmp_path / "geometry.json", *flags)
    assert done.returncode == 0, done.stderr
    return json.loads((tmp_path / "resolved.json").read_text()), json.loads((tmp_path / "zoom.json").read_text()), done


def test_every_face_window_holds_the_zoom_and_the_counts_stay_about_the_punch_ins(tmp_path):
    (tmp_path / "edl.json").write_text(json.dumps({"keep": [[0, 4.0]]}))
    layout, edl, done = resolved(tmp_path, 4.0, {"cx": 450, "face_zoom": 1.2})
    faces = [w for w in layout["windows"] if w["mode"] == "face"]
    holds = [z for z in edl["emphasis"] if z[4] == 0]
    assert [(z[0], z[1], z[2]) for z in holds] == [(w["t0"], w["t1"], 1.2) for w in faces]
    assert edl["cx"] == 450 and layout["counts"] == {"punch": 1, "slow": 0}
    assert "2 face windows hold x1.2" in done.stdout and "overlap" not in done.stderr


def test_a_centred_take_gets_no_hold(tmp_path):
    (tmp_path / "edl.json").write_text(json.dumps({"keep": [[0, 4.0]]}))
    _, edl, done = resolved(tmp_path, 4.0, {"zoom": 1.0})
    assert "cx" not in edl and [z[2] for z in edl["emphasis"]] == [1.14] and "centring" not in done.stdout


def test_a_hold_runs_on_over_a_take_join(tmp_path):
    (tmp_path / "edl.json").write_text(json.dumps({"keep": [[0, 2.0], [5.0, 7.0]]}))
    seg = tmp_path / "seg.json"
    seg.write_text(json.dumps({"edl_starts": [0, 2.0], "actual_starts": [0, 2.0167], "durations": [2.0, 2.0]}))
    _, edl, _ = resolved(tmp_path, 4.0333, {"cx": 450, "face_zoom": 1.2}, "--seg-starts", seg)
    holds = [z[:2] for z in edl["emphasis"] if z[4] == 0]
    assert holds[0][1] == holds[1][0] == 2.0, "one hold on each side of the join, with nothing between them"
    assert len(holds) == 3


def frames(path, size=(135, 240)):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vf", f"scale={size[0]}:{size[1]}", "-f",
                          "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0]).astype(np.int16)


def test_the_zoomed_base_centres_the_face_windows_and_changes_no_other_frame(tmp_path):
    """Two takes joined inside a face window, the opening push-in, a hold and a punch-in, checked frame by frame.
    A zoom that ran one frame into a split window would pull the head out from under its matte for that frame."""
    take = tmp_path / "take.mp4"  # a white post at column 450 of 1080 on a pattern that never repeats
    ffmpeg("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=60:d=7", "-f", "lavfi", "-i", "sine=440:d=7", "-vf",
           "lutyuv=y=val*0.5:u=128:v=128,drawbox=x=430:y=0:w=40:h=1920:c=white:t=fill,format=yuv420p", "-c:v", "libx264", "-preset",
           "ultrafast", "-crf", "10", "-c:a", "aac", take)
    edl = tmp_path / "edl.json"
    edl.write_text(json.dumps({"keep": [[0.2, 2.213], [4.0, 6.0]]}))
    base, zoomed, seg = tmp_path / "base.mp4", tmp_path / "zbase.mp4", tmp_path / "seg.json"
    cut_base = load("cut_base")
    assert cut_base.main([str(take), str(edl), str(base), "--no-hwaccel"]) == 0
    assert run_kit("seg_starts.py", "--base", base, "--edl", edl, "--out", seg).returncode == 0
    plain = frames(base)
    layout, _, _ = resolved(tmp_path, len(plain) / 60, {"cx": 450, "face_zoom": 1.2}, "--seg-starts", seg)
    assert cut_base.main([str(take), str(tmp_path / "zoom.json"), str(zoomed), "--no-hwaccel"]) == 0
    closer = frames(zoomed)
    assert len(closer) == len(plain)

    half = 0.5 / 60
    for k, (before, after) in enumerate(zip(plain, closer)):
        mode = next(w["mode"] for w in layout["windows"] if w["t0"] - half <= k / 60 < w["t1"] - half)
        changed = np.abs(before - after).mean()
        if mode == "face":
            post = np.where((after > 200).mean(axis=0) > 0.9)[0].mean() * 8 + 4
            assert changed > 3 and abs(post - W / 2) < 12, f"frame {k} ({k / 60:.3f}s): the post is at {post:.0f}"
        else:
            assert changed < 2, f"frame {k} ({k / 60:.3f}s) is outside the face windows and changed by {changed:.1f}"


def test_a_head_column_outside_the_frame_is_refused(tmp_path, capsys):
    edl = tmp_path / "edl.json"
    edl.write_text(json.dumps({"keep": [[0, 1]], "cx": 2000}))
    assert load("cut_base").main(["take.mov", str(edl), str(tmp_path / "out.mp4")]) == 1
    assert "cx is 2000" in capsys.readouterr().out
