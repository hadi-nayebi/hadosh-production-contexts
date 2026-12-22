#!/usr/bin/env python3
"""Render a scene or the complete Cut 09 film with optional stereo audio.

python3 render.py 5 preview.mp4 --start 2401 --end 2430 --sound
python3 render.py all film.mp4 --sound

Use local frame numbers for a single scene or master frame numbers for all.
Both ends are inclusive. This renders the five source files directly, so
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

HERE = Path(__file__).resolve().parent
SCENES = ("opening/workshop/Atelier.blend", "opening/Picture-02.blend",
          "opening/Picture-03.blend", "opening/Picture-04.blend", "unit-05/Direction-05.blend")
LENGTHS = (1290, 2782, 4145, 1908, 3203)
FRAMES = sum(LENGTHS)
AUDIO = (1290, 1391, 1391, 1382, 1382, 1381, 954, 954, 1068, 1068, 1067)
assert sum(AUDIO) == FRAMES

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
    sp.run(["blender", "--factory-startup", "-b", "-Y", "-t", "4", str(file),
            "--python-exit-code", "1", "-P", str(script)], check=True,
           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS":"1",
                **{k:str(v) for k,v in env.items()}})

def check(file, count):
    raw = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height,nb_frames,avg_frame_rate",
                            "-of", "json", str(file)])
    s = json.loads(raw)["streams"][0]
    if (s["width"],s["height"],s.get("nb_frames"),s["avg_frame_rate"]) != (1280,720,str(count),"30/1"):
        raise ValueError(f"Expected {count} frames at 1280x720, 30 fps in {file}, found {s}")

def backdrops(cache, u, a, b):
    """Match the held poses and moving shots used by opening/film.py."""
    poses = {}
    for f in range(a, b+1):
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

def render(u, a, b, file, out):
    if not 1 <= a <= b <= LENGTHS[u-1]:
        raise SystemExit(f"Unit {u} needs local frames between 1 and {LENGTHS[u-1]}.")
    with tempfile.TemporaryDirectory(prefix="direction_",dir=out.parent) as directory:
        work = Path(directory)
        clip = work/"picture.mp4"
        if u == 1:
            blender(file, HERE/"opening/workshop/render.py", UNIT_FRAMES=work, FIRST=a, LAST=b)
            sp.run(["ffmpeg","-nostdin","-v","error","-framerate","30","-start_number",str(a),
                    "-i",str(work/"%04d.png"),"-frames:v",str(b-a+1),"-an","-c:v","libx264",
                    "-threads","4","-crf","14","-preset","veryfast","-pix_fmt","yuv420p",
                    "-movflags","+faststart",str(clip)],check=True)
        elif u == 5:
            blender(file,HERE/"unit-05/export.py",CLIP=clip,SLOTS=f"{a} {b}")
        else:
            backdrops(work,u,a,b)
            blender(file,HERE/"opening/film.py",LO=a,HI=b,CACHE=work,OUT=clip)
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
            name = HERE / "Audio" / f"Mix-{i:02}.flac"
            if not name.is_file():
                raise FileNotFoundError(name)
            sources.extend(["-i",str(name)])
            n = len(parts)+1
            parts.append(f"[{n}:a]atrim=start_sample={start*1600}:end_sample={stop*1600},asetpts=PTS-STARTPTS[a{n}]")
        offset += count
    chain = "".join(f"[a{n+1}]" for n in range(len(parts)))
    parts.append(f"{chain}concat=n={len(parts)}:v=0:a=1[mix]")
    sp.run(["ffmpeg","-nostdin","-v","error","-i",str(clip),*sources,
            "-filter_complex",";".join(parts),"-map","0:v","-map","[mix]",
            "-c:v","copy","-c:a","aac","-b:a","256k","-movie_timescale","48000",
            "-movflags","+faststart",str(out)],check=True)
    s=json.loads(sp.check_output(["ffprobe","-v","error","-select_streams","a:0",
        "-show_entries","stream=sample_rate,channels,duration_ts,time_base","-of","json",str(out)]))["streams"][0]
    if (s["sample_rate"],s["channels"],s["time_base"],s["duration_ts"]) != ("48000",2,"1/48000",(last-first+1)*1600):
        raise ValueError(f"Unexpected stereo duration or format: {s}")

def join(clips, counts, picture):
    """Preserve packets on regular joins and rebuild the clock on short GOPs."""
    if len(counts)!=len(clips) or not counts or min(counts)<1:
        raise ValueError("Each segment needs a positive frame count.")
    if min(counts)>3:
        listing=picture.parent/"clips.txt"
        listing.write_text("ffconcat version 1.0\n"+"".join(
            f"file '{part.name}'\nduration {n/30:.10f}\n" for part,n in zip(clips,counts)))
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
    graph+=f"concat=n={len(clips)}:v=1:a=0,settb=1/30,setpts=N[out]"
    sp.run(["ffmpeg","-nostdin","-v","error",*inputs,"-filter_complex",graph,
            "-map","[out]","-an","-r","30","-c:v","libx264","-threads","3","-qp","0",
            "-pix_fmt","yuv420p","-movie_timescale","48000","-movflags","+faststart",str(picture)],check=True)
    check(picture,sum(counts))

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("unit",choices=["1","2","3","4","5","all"])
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
