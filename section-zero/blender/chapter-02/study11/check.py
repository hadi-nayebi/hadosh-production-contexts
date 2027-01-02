"""Run python study11/check.py from chapter-02. No media writes."""
from pathlib import Path
from csv import DictReader
import re
import sys
import json

here = Path(__file__).resolve().parent
root = here.parent
read = lambda path: path.read_text(encoding="utf-8").strip()
with (root / "sound/cues.csv").open(encoding="utf-8-sig", newline="") as stream:
    cues = [r for r in DictReader(stream) if r["kind"] == "speech"]

def edge(pattern):
    return " ".join(x["text"] for x in cues if re.fullmatch(pattern, x["beat"]))

before = edge(r"B(?:059(?:\.1)?|06[0-5])")
after = edge(r"B079\.[1-4]")
unit = read(here / "words.txt")
full = read(here / "read.txt")
prior = read(root / "study10/words.txt")
anchor = "The houseboat led us toward house."
house, cue, close = unit.partition(anchor)
assert cue and prior.endswith(cue + close)
assert len((cue + close).split()) == 128
assert [len(s.split()) for s in (before, house, unit, after)] == [172, 175, 303, 89]
assert before.endswith("The direction we followed was its average.")
assert after.endswith("where it reaches the surface.")
assert not re.search(r"\d|\b(?:camera|seconds?|home|homes|score|scale|ratings?)\b", unit, re.I)
assert unit.count("?") == 3
assert full.replace("\n", " ") == " ".join([before, unit.replace("\n", " "), after])
assert unit.count("\nBrick.\n") == 1
assert unit.index("walls are made of?") < unit.index("\nBrick.\n") < unit.index(anchor)
timing = json.loads(read(here / "timing.json"))
intervals = timing["intervals"]
assert [p["line"] for p in intervals] == unit.splitlines()
assert intervals[0]["start"] == 0
assert all(p["start"] < p["end"] and p["end"] == q["start"]
           for p, q in zip(intervals, intervals[1:]))
assert intervals[-1]["start"] < intervals[-1]["end"] == 134
assert [p["line"] for p in intervals if p["start"] == 66] == ["Brick."]
picture = read(here / "picture.md")
for p in intervals:
    s = p["start"]
    assert f"{int(s//60)}:{int(s%60):02d}" + (".5" if s%1 else "") in picture
print("Original B059–B065 and B079.1–4 verified. 303 Unit 7 words. 22 picture cues.")
# The R6 map's projection helper is a preflight, not a rendered-frame check.
sys.path[:0] = [str(root / n) for n in ("material-r6", "house-r4", "", "r2")]
import map6 as m
import numpy as np

words = m.D.HOMES
chosen = [words.index(s) for s in ("villa", "high-rise", "townhouse")]
other = words.index("mansion")
assert len(words) == 12 and np.allclose(m.local.mean(axis=0), 0)
first = m.local[chosen].mean(axis=0)
final = m.local[chosen + [other]].mean(axis=0)

def degrees(u, v):
    return np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))

assert 3 < degrees(first, final) < 4
assert np.allclose(m.motion.H + final @ m.B.T, m.dest["brick"])
for theta in np.linspace(32, 44, 49):
    image = m.xy(np.vstack((m.local, first, np.zeros(3))), theta, .207)
    assert np.all(image > [70, 65]) and np.all(image < [1210, 655])
    target, hub = image[-2:]
    direction, example = target - hub, image[other] - hub
    assert direction @ example > 1.4 * (direction @ direction)
    assert degrees(direction, example) < 6
    assert min(np.linalg.norm(p - target) for p in image[:12]) > 21
    assert min(np.linalg.norm(p - q) for i, p in enumerate(image[:12]) for q in image[:i]) > 48
print("49 projections. The mansion extends the direction. Four-example turn %.3f degrees."
      % degrees(first, final))
