"""Create the review-only vector track at the ten-picture draft cadence."""
import csv
from pathlib import Path
here = Path(__file__).resolve().parent
header = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 512
PlayResY: 288
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Circle,DejaVu Sans,12,&H00FF00FF,&H00FF00FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def stamp(d):
    return f"0:{d//600:02}:{d//10%60:02}.{d%10}0"
def path(r,reverse):
    k = round(r*0.55228475*8)
    r = int(r*8)
    s = -1 if reverse else 1
    return f"m {r} 0 b {r} {s*k} {k} {s*r} 0 {s*r} {-k} {s*r} {-r} {s*k} {-r} 0 {-r} {-s*k} {-k} {-s*r} 0 {-s*r} {k} {-s*r} {r} {-s*k} {r} 0"
with (here/'review.ass').open('w') as f:
    f.write(header)
    for event in csv.DictReader((here/'moments.csv').open()):
        t1,t2,x,y,r = (int(event[k]) for k in ('from_tenths','until_tenths','x','y','radius'))
        assert 0 <= t1 < t2 <= 1368 and r <= x <= 512-r and r <= y <= 288-r
        ring = path(r+1.5, False)+' '+path(r-1.5, True)
        tags = fr'{{\an7\pos({x},{y})\p4\bord0\shad0\fad(100,100)}}'
        f.write(f"Dialogue: 0,{stamp(t1)},{stamp(t2)},Circle,,0,0,0,,{tags}{ring}\n")
