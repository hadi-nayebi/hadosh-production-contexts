"""Check the assembled opening, audio stream, and the review-only circle timing."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

base = Path(__file__).resolve().parent
marked = sys.argv[1] == "review"
file = base / ("Direction-01-02-Magenta.mp4" if marked else "Direction-01-02-Clean.mp4")
probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-of", "json", file]))
video, audio = probe["streams"]
assert (video["width"], video["height"], video["avg_frame_rate"], int(video["nb_frames"])) == (512, 288, "30/1", 4104)
assert (audio["codec_name"], audio["channels"], int(audio["sample_rate"])) == ("aac", 2, 48000)
for stream in [video, audio]:
    assert float(stream["start_time"]) == 0 and abs(float(stream["duration"]) - 136.8) <= .022
hashed = subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", file, "-map", "0:a", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"])
assert hashed.strip() == b"SHA256=179430f547ca741bca1a76e74f9c3e2e778dffb898b8d3a1414bb2a87ad7eb3f"
expected = np.zeros(1368, dtype=bool)
if marked:
    for row in csv.DictReader((base / "moments.csv").open()):
        expected[int(row["from_tenths"]) + 1:int(row["until_tenths"])] = True
with subprocess.Popen([
    "ffmpeg", "-v", "error", "-xerror", "-threads", "3", "-i", file, "-map", "0:v",
    "-vf", "select=not(mod(n\\,3))", "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
], stdout=subprocess.PIPE) as p:
    actual = []
    while True:
        buf = p.stdout.read(512*288*3)
        if not buf:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(288,512,3)
        assert rgb.std() > 8
        pink = (rgb[:,:,0] > 180) & (rgb[:,:,2] > 180) & (rgb[:,:,1] < 85)
        actual.append(pink.sum() > 150)
    assert p.wait() == 0 and len(actual) == 1368
assert np.array_equal(expected, actual), np.flatnonzero(expected != actual)
print(file.name, "4104 frames, 136.8 s, approved AAC. Marked samples", sum(actual))
