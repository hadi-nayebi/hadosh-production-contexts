"""Separate the Unit 9 master and trailing Unit 7 pickup without another TTS call.

Call with approved.json, the combined recording, its measured word marks and
a fresh destination. Input marks use ingest09's flat list format for all words
in order including the pickup. Retain and insert ticks are measured from the
start of the old B074 take. The latter is the desired start of the new clip
including its short lead. The Unit 7 mixer independently checks available time.
"""
import argparse
from pathlib import Path
import shutil
import tempfile

import numpy as np
from ingest09 import SR, align, decode, digest, read, require, script, take, write

PICKUP = ("Patrol. Other boats point toward sport and transport. "
          "Size, age, and speed join them, each with a direction of its own.")
TICK = SR // 100

def template(lock, master, marks):
    """Write blank spans for the complete performance, including the pickup."""
    lines = [*script(read(lock)).values(), PICKUP]
    words = [dict(word=w, start=None, end=None) for line in lines for w in line.split()]
    write(marks, dict(master_sha256=digest(master), words=words))

def boundary(x, lo, hi, step):
    """Find silence between measured words, preserving the whole recording."""
    margin = TICK
    first = (lo + margin + step - 1)//step * step
    choices = range(first, hi-margin+1, step)
    for pos in sorted(choices, key=lambda p: abs(2*p-lo-hi)):
        if np.max(abs(x[pos-margin:pos+margin])) <= 8388608 * 10**(-48/20):
            return pos
    raise ValueError("No safe cut in the marked gap. Inspect the source waveform.")

def edit_points(x, spans):
    """Use the production silence and tick checks for a read-only rehearsal too."""
    a, b = spans[-2][1][-1][2], spans[-1][1][0][1]
    cut = boundary(x, a, b, max(1, SR//1000))
    pickup = spans[-1][1]
    # Keep at least 25 ms around the pickup if the quiet margins allow it.
    left = max(cut, b - 3*TICK)
    right = min(len(x), pickup[-1][2]+3*TICK)
    require(left >= cut and right > left, "Pickup bounds")
    y = x[left:right]
    require(max(np.max(abs(y[:TICK])),np.max(abs(y[-TICK:]))) < 8388608*10**(-48/20),
            "Review pickup head and tail before trimming")
    split_tick = boundary(y,pickup[7][2]-left,pickup[8][1]-left,TICK)//TICK
    ticks = [[round((i-left)/TICK),round((j-left)/TICK)] for w,i,j in pickup]
    require(all(0 <= i < j <= len(y)//TICK for i,j in ticks), "Invalid pickup ticks")
    require(ticks[7][1] < split_tick < ticks[8][0], "Check the transport to size pause")
    return cut, left, right, ticks, split_tick

def split(lock, master, marks, out, retain_ticks, insert_tick):
    require(not out.exists() and not out.is_symlink(), "Use a new stage")
    require(0 < retain_ticks <= insert_tick, "Inspect the retained Unit 7 prefix")
    lines = script(read(lock))
    count = sum(len(s.split()) for s in lines.values())
    lines["pickup07"] = PICKUP
    m = read(marks)
    require("words" in m and digest(master)==m["master_sha256"], "Wrong recording")
    x = decode(master, 0)
    spans = list(align(lines, m, len(x)))
    cut, left, right, ticks, split_tick = edit_points(x, spans)
    y = x[left:right]
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)/"session"
        root.mkdir()
        original = root/("Original"+master.suffix)
        shutil.copyfile(master,original)
        require(digest(original)==m["master_sha256"], "Source changed during edit")
        nine,seven = root/"Unit09.wav",root/"Pickup07.wav"
        take(nine,x[:cut])
        take(seven,y)
        write(root/"Unit09.json",dict(master_sha256=digest(nine),words=m["words"][:count]))
        write(root/"Pickup07.json",dict(sha256=digest(seven),text=PICKUP,words_10ms=ticks,
              split_tick=split_tick,retain_ticks=retain_ticks,insert_tick=insert_tick,trim_db=0))
        write(root/"session.json",dict(original=m,rate=SR,unit09=[0,cut],pickup07=[left,right],
              normalized_length=len(x),playback_rate=1))
        require(np.array_equal(decode(nine,0),x[:cut]) and np.array_equal(decode(seven,0),y),
                "PCM verification failed")
        root.rename(out)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("lock","master","marks"):
        parser.add_argument(name,type=Path)
    parser.add_argument("out",nargs="?",type=Path)
    parser.add_argument("--template",action="store_true")
    parser.add_argument("--retain-ticks",type=int)
    parser.add_argument("--insert-tick",type=int)
    args=vars(parser.parse_args())
    edit=(args["out"],args["retain_ticks"],args["insert_tick"])
    if args.pop("template"):
        if any(v is not None for v in edit):
            parser.error("Omit the destination and edit ticks when making a template")
        template(args["lock"],args["master"],args["marks"])
    else:
        if None in edit:
            parser.error("A split requires a fresh destination and both edit ticks")
        split(**args)
