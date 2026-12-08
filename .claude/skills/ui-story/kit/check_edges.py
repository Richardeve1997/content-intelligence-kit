#!/usr/bin/env python3
"""check_edges.py: prove that no keep segment in the EDL starts or ends in the middle of a word, BEFORE the base is cut.

A speech model's word times run early on soft endings: the hiss at the end of "parts", the "t" of "first", the last
syllable of "together". A keep segment that ends on the model's time can cut those off, and no later gate hears it,
because a clipped word still reads as the same word. So this measures the raw take itself, in two bands: the voice
(80 to 1500 Hz) and the hiss (3 to 8 kHz). A word is over at the first 50 ms in which both are back near the room.

  clips a word      the sound at the edge runs on for more than 60 ms before it dies away: move the edge
  worth a listen    it never dies away within 0.6 s, so the creator talks straight across the cut. That is right when
                    the cut falls between two words on purpose

A lip click or a breath within 50 ms of a word also counts as sound, so listen before you move a surprising one.

    python check_edges.py <raw take> <edl.json>            exit 1 when a segment clips a word
    python check_edges.py <raw take> <edl.json> --fix      move those edges to where the word is over, and save

A keep entry may name its own take ({"raw": ..., "s": ..., "e": ...}), as in cut_base.py. --fix never moves an edge
past the segment next to it on the same take.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 16000
STEP = 0.01    # s between measurements
WINDOW = 320   # samples in one, 20 ms
QUIET = 5      # measurements in a row, 50 ms, that end a word
REACH = 0.6    # s to look past an edge
ALLOWED = 0.06  # s of sound past an edge that is nobody's word
ROOM_MARGIN = 12.0   # dB over the room that counts as sound
SPEECH_RANGE = 50.0  # dB under the loud speech that never counts as sound, however quiet the room is
NOTHING = -110.0     # dB in both bands that is digital silence and not a room


class Take:
    def __init__(self, path):
        pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR),
                              "-f", "s16le", "-"], capture_output=True).stdout
        audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        self.duration = len(audio) / SR
        hop = int(STEP * SR)
        count = max(0, (len(audio) - WINDOW) // hop + 1)
        freqs = np.fft.rfftfreq(WINDOW, 1 / SR)
        voice, hiss = (freqs >= 80) & (freqs < 1500), (freqs >= 3000) & (freqs < 8000)
        shape = np.hanning(WINDOW).astype(np.float32)
        levels = []
        for first in range(0, count, 4096):  # a few seconds at a time, so a long take stays small in memory
            rows = np.arange(first, min(count, first + 4096))[:, None] * hop + np.arange(WINDOW)
            power = np.abs(np.fft.rfft(audio[rows] * shape, axis=1)) ** 2
            levels.append(np.stack([power[:, voice].sum(1), power[:, hiss].sum(1)], axis=1))
        db = 10 * np.log10(np.concatenate(levels) + 1e-12) if levels else np.zeros((0, 2))
        heard = db[db.max(axis=1) > NOTHING] if len(db) else db  # a muted stretch says nothing about the room
        if len(heard):
            room, loud = np.percentile(heard, 10, axis=0), np.percentile(heard, 90, axis=0)
            self.sound = (db > np.maximum(room + ROOM_MARGIN, loud - SPEECH_RANGE)).any(axis=1)
        else:
            self.sound = np.zeros(0, bool)

    def overrun(self, t, way):
        """Seconds of sound running on past an edge at `t`, forwards (way 1) or backwards (way -1), and whether it
        dies away inside REACH."""
        first = int(round(t / STEP)) - (2 if way > 0 else 0)
        heard = [self.sound[k] if 0 <= k < len(self.sound) else False
                 for k in (first + way * n for n in range(int(REACH / STEP) + 2 + QUIET))]
        for n in range(len(heard) - QUIET + 1):
            if not any(heard[n:n + QUIET]):
                return max(0.0, abs((first + way * n) * STEP - t) if n else 0.0), True
        return REACH, False


def keeps_of(edl, raw):
    out = []
    for entry in edl["keep"]:
        if isinstance(entry, dict):
            out.append([str(entry.get("raw", raw)), float(entry["s"]), float(entry["e"])])
        else:
            out.append([str(raw), float(entry[0]), float(entry[1])])
    return out


def find(edl, raw):
    """One entry for each edge that sits on sound: {segment, side, at, to, over, dies}. `to` is where the edge belongs."""
    keeps = keeps_of(edl, raw)
    takes = {path: Take(path) for path in {k[0] for k in keeps}}
    found = []
    for i, (path, start, end) in enumerate(keeps):
        take = takes[path]
        others = [k for j, k in enumerate(keeps) if j != i and k[0] == path]
        for side, at, way in (("start", start, -1), ("end", end, 1)):
            if any(abs(at - (k[2] if side == "start" else k[1])) < 0.005 for k in others):
                continue  # this segment runs straight on from its neighbour, so nothing is cut here
            over, dies = take.overrun(at, way)
            if over <= ALLOWED + 0.005:  # half a measurement, so 60 ms itself is allowed
                continue
            to = at + way * (over + 0.02)
            if side == "end":
                to = min([to, take.duration] + [k[1] for k in others if k[1] >= at])
            else:
                to = max([to, 0.0] + [k[2] for k in others if k[2] <= at])
            found.append({"segment": i, "side": side, "at": at, "to": round(to, 3), "over": over, "dies": dies})
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description="No keep segment starts or ends in the middle of a word.")
    ap.add_argument("raw")
    ap.add_argument("edl")
    ap.add_argument("--fix", action="store_true", help="move the edges that clip a word, and save the EDL")
    a = ap.parse_args(argv)

    edl = json.loads(Path(a.edl).read_text())
    found = find(edl, a.raw)
    clipped = [f for f in found if f["dies"]]
    for f in found:
        where = f"segment {f['segment']:2d} {f['side']:5s} {f['at']:8.3f}s"
        if not f["dies"]:
            print(f"  {where}  the creator talks straight across this cut. Listen: it should fall between two words")
        elif a.fix:
            print(f"  {where}  clipped a word, moved to {f['to']:.3f}s")
        else:
            print(f"  {where}  CLIPS A WORD: the sound runs on for {f['over']:.2f}s. Move it to {f['to']:.3f}")
    if a.fix and clipped:
        for f in clipped:
            entry = edl["keep"][f["segment"]]
            if isinstance(entry, dict):
                entry["s" if f["side"] == "start" else "e"] = f["to"]
            else:
                entry[0 if f["side"] == "start" else 1] = f["to"]
        Path(a.edl).write_text(json.dumps(edl, indent=1) + "\n")
    edges = 2 * len(edl["keep"])
    print(f"{edges} segment edges, {len(clipped)} {'moved' if a.fix else 'clipping a word'}, "
          f"{len(found) - len(clipped)} worth a listen")
    return 1 if clipped and not a.fix else 0


if __name__ == "__main__":
    sys.exit(main())
