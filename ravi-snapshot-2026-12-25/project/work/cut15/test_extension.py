#!/usr/bin/env python3
"""Test the next scene slot in a throwaway copy, without touching the actual cut."""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

sys.dont_write_bytecode = True
from production import load, validate, check_rows

ROOT = Path(__file__).resolve().parent
BLENDER = ["blender", "--factory-startup", "-b", "-Y", "-t", "2", "--python-exit-code", "1"]
CUBE = """
import bpy
from pathlib import Path
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 3
s.render.fps, s.render.fps_base = 30, 1
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = 1
s.cycles.use_denoising = False
s.timeline_markers.new("TEST", frame=1)
cube = s.objects["Cube"]
for frame, x in enumerate((-1, 0, 1), 1):
    cube.location.x = x
    cube.keyframe_insert("location", frame=frame)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd() / "fixture.blend"), compress=True)
"""

def run(root, *args):
    result = sp.run(args, cwd=root, env={**os.environ,"PWD":str(root)}, stdout=sp.PIPE, stderr=sp.STDOUT)
    if result.returncode:
        raise RuntimeError(result.stdout[-3500:].decode(errors="replace"))
    return result.stdout

def reject(function, *args):
    try:
        function(*args)
    except ValueError:
        return
    raise RuntimeError("Invalid extension passed validation")

def test(root):
    original = load()
    # Copy the inputs needed for linked Blender libraries, source rendering
    # and the stereo track. Never inherit a timeline, local build or checksum.
    skip = {original["timeline"], "production.json", "SHA256SUMS", "Guide/Cues.csv"}
    for src in ROOT.rglob("*"):
        rel = src.relative_to(ROOT)
        if rel.as_posix() in skip or src.suffix not in {".py",".blend",".flac",".cpp",".png",".ttf",".json"}:
            continue
        if not src.is_file() or src.is_symlink():
            continue
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    n, old = len(original["units"])+1, original["frames"]
    raw = json.loads((ROOT/"production.json").read_text(encoding="utf-8"))
    raw["edition"] = "Temporary extension test"
    raw["movie"] = f"Direction-Units-01-{n:02}-Cut-{raw['cut']}.mp4"
    raw["units"].append(dict(number=n, scene="fixture.blend", stem="TestSlot",
                             frames=3, cues=1, title="Fixture", chapter="Fixture",
                             owner_title="Fixture", renderer="native", script=""))
    reject(validate, raw)  # Stereo coverage still ends at the old boundary.
    raw["mix"].append("fixture.flac")
    raw["mix_frames"].append(3)
    spec = validate(raw)
    if spec["frames"] != old+3 or spec["cues"] != original["cues"]+1:
        raise RuntimeError("The inventory did not extend the clock and cue count")
    (root/"production.json").write_text(json.dumps(raw), encoding="utf-8")
    with (ROOT/"Guide/Cues.csv").open(encoding="utf-8-sig", newline="") as src:
        rows = list(csv.DictReader(src))
    marker = dict(Unit=n, Cue="TEST", Marker=f"{n:02}  TEST", Picture="fixture.blend")
    marker.update({"Master first":old+1, "Master last":old+3, "Local first":1, "Local last":3})
    reject(check_rows, spec, rows+[dict(marker, **{"Master first":old+2})])
    rows.append(marker)
    check_rows(spec, rows)
    (root/"Guide").mkdir(exist_ok=True)
    with (root/"Guide/Cues.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    run(root, *BLENDER, "--python-expr", CUBE)
    run(root, "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-af", "atrim=end_sample=4800", "fixture.flac")
    run(root, *BLENDER, "--app-template", "Video_Editing", "-P", root/"assemble_picture.py")
    run(root, *BLENDER, root/spec["timeline"], "-P", root/"assemble_picture.py", "--", "check")
    run(root, sys.executable, "-B", "render.py", "all", "sample.mp4", "--sound",
        "--start", str(old-1), "--end", str(old+3))
    streams = json.loads(run(root, "ffprobe", "-v", "error", "-show_streams", "-of", "json",
                             "sample.mp4"))["streams"]
    video, audio = (next(s for s in streams if s["codec_type"]==kind) for kind in ("video","audio"))
    if (video["nb_frames"],video["avg_frame_rate"],audio["duration_ts"],audio["time_base"],
            audio["channels"]) != ("5","30/1",8000,"1/48000",2):
        raise RuntimeError("Incorrect five-frame picture or stereo duration")
    frames = run(root, "ffmpeg", "-v", "error", "-i", "sample.mp4", "-map", "0:v:0",
                 "-f", "framemd5", "-").splitlines()
    hashes = [line.split(b",")[-1] for line in frames if not line.startswith(b"#")]
    if len(hashes)!=5 or len(set(hashes[-3:]))!=3:
        raise RuntimeError("The moving cube did not render on all three extension frames")
    print(f"Passed temporary slot {n}. Reopened {old+3} frames, rendered five across the join, "
          "verified 8,000 stereo sample frames and rejected both missing audio and a cue gap.")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="direction-test-") as directory:
        test(Path(directory))
