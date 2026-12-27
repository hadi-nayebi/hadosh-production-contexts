#!/usr/bin/env python3
"""Render a scene or the complete film with optional stereo audio.

python3 render.py 5 preview.mp4 --start 2401 --end 2430 --sound
python3 render.py all film.mp4 --sound

Use local frame numbers for a single scene or master frame numbers for all.
Both ends are inclusive. This renders the listed source files directly, so
changes to the assembly alone will not affect the output. The stereo track
uses the original audio slices, independent of any timeline edits.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from production import load

HERE = Path(__file__).resolve().parent
SPEC = load()
UNITS = SPEC["units"]
FPS = SPEC["fps"]
SAMPLES = SPEC['sample_rate'] // FPS
LENGTHS = tuple(u["frames"] for u in UNITS)
FRAMES = SPEC["frames"]
SCENES = tuple(u["scene"] for u in UNITS)
AUDIO = tuple(SPEC["mix_frames"])

def scene(n):
    return HERE / SCENES[n-1]

def destination(path):
    name = Path(path).expanduser().resolve()
    if name.exists() or name.suffix.lower() != ".mp4":
        raise SystemExit(f"Choose a new .mp4 output path: {name}")
    name.parent.mkdir(parents=True, exist_ok=True)
    return name

def blender(file, script, **env):
    if not file.is_file():
        raise FileNotFoundError(file)
    if script is not None and not script.is_file():
        raise FileNotFoundError(script)
    worker = ["--python-expr", NATIVE] if script is None else ["-P", str(script)]
    sp.run(["blender", "--factory-startup", "-b", "-Y", "-t", "1", str(file),
            "--python-exit-code", "1", *worker], check=True,
           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS":"1",
                **{k:str(v) for k,v in env.items()}})

def check(file, count):
    raw = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height,nb_frames,avg_frame_rate",
                            "-of", "json", str(file)])
    s = json.loads(raw)["streams"][0]
    if (s["width"],s["height"],s.get("nb_frames"),s["avg_frame_rate"]) != (1280,720,str(count),f"{FPS}/1"):
        raise ValueError(f"Expected {count} frames at 1280x720, {FPS} fps in {file}, found {s}")

def backdrops(cache, u, a, b, orig=lambda f: f):
    """Match the held poses and moving shots used by opening/film.py (original frames for re-timed scenes)."""
    poses = {}
    for f in map(orig, range(a, b+1)):
        if u == 2 or (u == 3 and f < 84):
            k, n = 2, min(f,59) if u == 2 else 59
        elif u == 3:
            k, n = 3, min(f,169) if f <= 1314 else min(f,1385)
        else:
            k, n = 4, min(f,97) if f < 1788 else f
        poses.setdefault((k,n >= 1788), set()).add(n)
    for (k,_), frames in poses.items():
        blender(HERE/"unit-01"/"Atelier.blend", HERE/"backdrop.py", CACHE=cache,
                UNIT=k, VIEWS=",".join(map(str, sorted(frames))))

# The text below is constant. Only environment variables carry the output
# path and inclusive frame range into the Blender worker.
NATIVE = """
import os
from pathlib import Path
import bpy
s = bpy.context.scene
a, b = int(os.environ['FIRST']), int(os.environ['LAST'])
if not s.camera or a < s.frame_start or b > s.frame_end:
    raise ValueError("The active scene needs a camera and the requested local frames.")
if s.render.fps / s.render.fps_base != int(os.environ['FILM_FPS']):
    raise ValueError("The Blender scene frame rate differs from production.json.")
s.render.use_sequencer = False
s.render.use_file_extension = True
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.resolution_percentage = 100
if s.render.engine == 'CYCLES' and s.cycles.use_denoising:
    import _cycles
    if not getattr(_cycles, "with_openimagedenoise", True) and s.cycles.denoiser != "OPTIX":
        print("This Blender build lacks OpenImageDenoise. Rendering without denoising.")
        s.cycles.use_denoising = False
for frame in range(a, b + 1):
    s.frame_set(frame)
    s.render.filepath = str(Path(os.environ['UNIT_FRAMES']) / f"{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
"""

def picture(unit, a, b, file, work, clip):
    """Dispatch the renderer declared for the unit, independent of its position."""
    route = unit["renderer"]
    script = HERE / unit["script"] if unit.get("script") else None
    if route in ("native", "workshop"):
        blender(file, None if route == "native" else script,
                UNIT_FRAMES=work, FIRST=a, LAST=b, FILM_FPS=FPS)
        sp.run(["ffmpeg","-nostdin","-v","error","-framerate",str(FPS),"-start_number",str(a),
                "-i",str(work/"%04d.png"),"-frames:v",str(b-a+1),"-an","-c:v","libx264",
                "-threads","4","-crf","14","-preset","veryfast","-pix_fmt","yuv420p",
                "-movflags","+faststart",str(clip)],check=True)
    elif route == "export":
        # A custom Blender worker writes its silent H.264 file to CLIP.
        # SLOTS holds the two inclusive local frame numbers, separated by a space.
        blender(file,script,CLIP=clip,SLOTS=f"{a} {b}",FILM_FPS=FPS)
    elif route == "tabletop":
        import sys; sys.path.insert(0, str(HERE / "opening")); import retime
        backdrops(work,unit["tabletop"],a,b,retime.mapper(unit.get("retime")))
        blender(file,script,LO=a,HI=b,CACHE=work,OUT=clip)
    else:
        raise ValueError(f"Unknown renderer {route!r} in production.json")

def render(u, a, b, file, out):
    if not 1 <= a <= b <= LENGTHS[u-1]:
        raise SystemExit(f"Unit {u} needs local frames between 1 and {LENGTHS[u-1]}.")
    with tempfile.TemporaryDirectory(prefix="direction_",dir=out.parent) as directory:
        work = Path(directory)
        clip = work/"picture.mp4"
        picture(UNITS[u-1],a,b,file,work,clip)
        check(clip,b-a+1)
        shutil.move(str(clip),str(out))

def mix(clip, out, first, last):
    """Trim at exact 48 kHz sample boundaries, including across FLAC joins."""
    sources, parts = [], []
    offset = 0
    for i,count in enumerate(AUDIO,1):
        start = max(0,first-offset-1)
        stop = min(last-offset,count)
        if start < stop:
            name = HERE / SPEC["mix"][i-1]
            if not name.is_file():
                raise FileNotFoundError(name)
            sources.extend(["-i",str(name)])
            n = len(parts)+1
            parts.append(f"[{n}:a]atrim=start_sample={start*SAMPLES}:end_sample={stop*SAMPLES},asetpts=PTS-STARTPTS[a{n}]")
        offset += count
    chain = "".join(f"[a{n+1}]" for n in range(len(parts)))
    parts.append(f"{chain}concat=n={len(parts)}:v=0:a=1[mix]")
    sp.run(["ffmpeg","-nostdin","-v","error","-i",str(clip),*sources,
            "-filter_complex",";".join(parts),"-map","0:v","-map","[mix]",
            "-c:v","copy","-c:a","aac","-b:a","256k","-movie_timescale","48000",
            "-movflags","+faststart",str(out)],check=True)
    s=json.loads(sp.check_output(["ffprobe","-v","error","-select_streams","a:0",
        "-show_entries","stream=sample_rate,channels,duration_ts,time_base","-of","json",str(out)]))["streams"][0]
    if (s["sample_rate"],s["channels"],s["time_base"],s["duration_ts"]) != ("48000",2,"1/48000",(last-first+1)*SAMPLES):
        raise ValueError(f"Unexpected stereo duration or format: {s}")

def join(clips, counts, picture):
    """Preserve packets on regular joins and rebuild the clock on short GOPs."""
    if len(counts)!=len(clips) or not counts or min(counts)<1:
        raise ValueError("Each segment needs a positive frame count.")
    if min(counts)>3:
        listing=picture.parent/"clips.txt"
        listing.write_text("ffconcat version 1.0\n"+"".join(
            f"file '{part.name}'\nduration {n/FPS:.10f}\n" for part,n in zip(clips,counts)))
        sp.run(["ffmpeg","-nostdin","-v","error","-f","concat","-i",str(listing),
                "-c:v","copy","-an","-movie_timescale","48000","-movflags","+faststart",str(picture)],check=True)
        try:
            check(picture,sum(counts))
            return
        except ValueError:
            # Each source may have a different number of delayed B frames.
            # The target is temporary and belongs only to this render.
            picture.unlink()
    inputs=[]
    for part in clips:
        inputs.extend(["-threads","2","-i",str(part)])
    graph="".join(f"[{i}:v]setsar=1,setpts=PTS-STARTPTS[v{i}];" for i in range(len(clips)))
    graph+="".join(f"[v{i}]" for i in range(len(clips)))
    graph+=f"concat=n={len(clips)}:v=1:a=0,settb=1/{FPS},setpts=N[out]"
    sp.run(["ffmpeg","-nostdin","-v","error",*inputs,"-filter_complex",graph,
            "-map","[out]","-an","-r",str(FPS),"-c:v","libx264","-threads","3","-qp","0",
            "-pix_fmt","yuv420p","-movie_timescale","48000","-movflags","+faststart",str(picture)],check=True)
    check(picture,sum(counts))

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("unit",choices=[str(unit["number"]) for unit in UNITS]+["all"])
    p.add_argument("output",help="A new .mp4 file")
    p.add_argument("--sound",action="store_true",help="Include the corresponding section of the stereo mix")
    p.add_argument("--start",type=int,default=1,help="First frame, starting at 1")
    p.add_argument("--end",type=int,help="Last frame, inclusive")
    p.add_argument("--scene",type=Path,help="Render an edited copy of the selected unit")
    args=p.parse_args()
    unit=0 if args.unit=="all" else int(args.unit)
    if not unit and args.scene:
        p.error("--scene requires a unit number")
    total=LENGTHS[unit-1] if unit else FRAMES
    end=args.end if args.end is not None else total
    if not 1 <= args.start <= end <= total:
        p.error(f"Choose frames from 1 through {total}")
    skip=sum(LENGTHS[:unit-1]) if unit else 0
    first,last=skip+args.start,skip+end
    out=destination(args.output)
    with tempfile.TemporaryDirectory(prefix="direction_",dir=out.parent) as path:
        work=Path(path)
        offset=0
        clips=[]
        counts=[]
        for n,length in enumerate(LENGTHS,1):
            a,b=max(1,first-offset),min(length,last-offset)
            if a<=b:
                print(f"Rendering Unit {n}, local frames {a} through {b}",flush=True)
                part=work/f"unit-{n}.mp4"
                render(n,a,b,(args.scene or scene(n)).resolve(),part)
                clips.append(part)
                counts.append(b-a+1)
            offset+=length
        picture=clips[0]
        if len(clips)>1:
            picture=work/"picture.mp4"
            join(clips,counts,picture)
        final=picture
        if args.sound:
            final=work/"with-sound.mp4"
            mix(picture,final,first,last)
        check(final,last-first+1)
        shutil.move(str(final),str(out))
    print(f"Saved master frames {first} through {last} to {out}")

if __name__ == "__main__":
    main()
