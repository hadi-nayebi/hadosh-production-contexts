"""Adjust one cue against the delivered stems. No regeneration or rerendering.

The input is always the unchanged delivered master. The output is a new
full-length lossless file. Only samples in the declared range can differ.
Examples:
  python audio11/level.py --cue U7.09 --db -1
  python audio11/level.py --cue U7.09 --db -1 --out edits/Chapter.flac
  python audio11/level.py --cue U7.09 --db -2 --track music --out edits/MusicLower.flac
"""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
sys.dont_write_bytecode = True

import numpy as np
from rebuild import (HERE, RATE, SPF, digest, hash_pcm, sound_folder, decode, put_json,
                     gain_window, gain_curve, require, write_lossless, sec)

def extract(path, start, stop, channels):
    # Seek to a whole second boundary. The remaining discard is an integer
    # number of samples. Validate alignment against the chapter before editing.
    offset = start // RATE
    a = start - RATE * offset
    b = stop - RATE * offset
    args = ["ffmpeg","-v","error","-xerror","-nostdin","-threads","1","-ss",str(offset),
            "-i",str(path),"-af",f"atrim=start_sample={a}:end_sample={b}","-f","s16le","-"]
    return np.frombuffer(sp.check_output(args), "<i2").reshape(stop-start,channels)

def edit(key, delta, track, out):
    sound = sound_folder()
    mix = json.loads((HERE/"qa/mix.json").read_text())
    frames = mix["frames"]
    n = frames*SPF
    cues = json.loads((HERE/"cues.json").read_text())
    require(digest(HERE/"cues.json") == mix["cues_sha256"], "Stale cue sheet")
    ids = [r["name"] for r in cues]
    require(key in ids, f"Unknown cue {key}. See audio11/cues.json")
    require(track in {"voice","music","mix"}, "Use voice, music or mix")
    index = ids.index(key)
    a, start, end, b = bounds = gain_window(cues,index,n)
    factors = gain_curve(bounds,delta)[:,None]
    report = dict(cue=key, text=cues[index]["text"], track=track, db=delta, rate=RATE,
                  interval_start_inclusive=a, interval_stop_exclusive=b,
                  seconds=[sec(a),sec(b)], full_gain=[start,end],
                  range_frames_inclusive=[a//SPF+1, (b-1)//SPF+1],
                  unchanged_samples_per_channel=n-(b-a))
    if out is None:
        return report
    require(out.suffix.lower() == ".flac", "Provide an output ending in .flac")
    manifest = out.with_suffix(".json")
    require(not out.exists() and not manifest.exists(), "Output exists. Choose a new work path.")
    master, music, voice = [sound/(k+".flac") for k in ("Chapter","Bed","Voice")]
    for path,k in [(master,"master"),(music,"bed"),(voice,"voice")]:
        require(digest(path) == mix[k]["sha256"], f"{path} differs from delivery")
    src = decode(master,0,n,2)
    v = extract(voice,a,b,1).astype("i4")
    m = extract(music,a,b,2).astype("i4")
    require(np.array_equal(m+v,src[a:b]),"Lossless seek alignment failed")
    if track=="voice":
        patch = m + np.rint(v*factors)
    elif track=="music":
        patch = np.rint(m*factors) + v
    else:
        patch = np.rint((m+v)*factors)
    require(np.max(np.abs(patch)) < 32767,"Sample saturation. Lower the gain.")
    result = src.copy()
    result[a:b] = patch.astype("<i2")
    if delta==0:
        require(np.array_equal(src,result),"Unity control changed samples")
    else:
        require(not np.array_equal(src[a:b], result[a:b]),"No audible material in selected interval")
    require(np.array_equal(src[:a],result[:a]) and np.array_equal(src[b:],result[b:]),"Changed audio outside edit")
    # This checks all output samples after decompressing the new FLAC.
    report.update(source_sha256=mix["master"]["sha256"],output=write_lossless(out,result),
                  outside_identical=True, changed_sample_frames=int(np.sum(np.any(src[a:b]!=result[a:b],axis=1))))
    put_json(manifest,report)
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cue",required=True)
    p.add_argument("--db",required=True,type=float)
    p.add_argument("--track",choices=["voice","music","mix"],default="voice")
    p.add_argument("--out",type=Path,help="New FLAC path. Without this option, only print the interval.")
    args=p.parse_args()
    print(json.dumps(edit(args.cue,args.db,args.track,args.out),indent=2,ensure_ascii=False))
