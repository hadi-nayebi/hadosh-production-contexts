"""Create the editable SRT and a review export with a separate caption gutter."""
from pathlib import Path
import json
import subprocess
import sys
import re
import textwrap

def cues(words):
    if not words:
        return []
    ends=[]
    for n in range(1,len(words)+1):
        title=' '.join(w['word'] for w in words[:n])
        if len(textwrap.wrap(title,42))>2 or len(title)>78:
            break
        ends.append(n)
        if re.search(r'[.!?]$',title):
            break
    n=ends[-1]
    if n<len(words) and not re.search(r'[.!?]$',words[n-1]['word']):
        breaks=[i for i in ends if i>=4 and words[i-1]['word'].endswith(',')]
        if breaks:n=breaks[-1]
        elif len(words)-n<4:n=max(1,n-3)
    return [words[:n]]+cues(words[n:])

def stamp(seconds,ass=False):
    scale=100 if ass else 1000
    val=round(max(0,seconds)*scale)
    secs,frac=divmod(val,scale)
    h,rem=divmod(secs,3600);m,s=divmod(rem,60)
    return f'{h}:{m:02}:{s:02}.{frac:02}' if ass else f'{h:02}:{m:02}:{s:02},{frac:03}'

rows=json.loads(Path('review-word-timing.json').read_text())
groups=[g for row in rows for g in cues(row['words'])]
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1280','PlayResY: 810','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding','Style: Review,DejaVu Sans,29,&H00F7F7F7,&H00FFFFFF,&H00100B08,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,22,22,10,1','[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
srt=[]
for i,g in enumerate(groups):
    start=g[0]['start']; end=min(g[-1]['end']+.14,groups[i+1][0]['start'] if i+1<len(groups) else 999)
    lines=textwrap.wrap(' '.join(w['word'] for w in g),42)
    assert len(lines)<=2 and end>max(0,start)
    srt.append(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n'+'\n'.join(lines))
    ass.append(f'Dialogue: 0,{stamp(start,True)},{stamp(end,True)},Review,,0,0,0,,'+r'\N'.join(lines))
Path('Direction-review.srt').write_text('\n\n'.join(srt)+'\n')
Path('Direction-review.ass').write_text('\n'.join(ass)+'\n')
assert ' '.join(w['word'] for g in groups for w in g)==' '.join(row['line'] for row in rows)
if '--export' in sys.argv:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','Direction-from-boat-to-house.mp4','-vf','pad=1280:810:0:0:color=0x071016,ass=Direction-review.ass','-c:v','libx264','-threads','4','-crf','17','-preset','fast','-c:a','copy','-movflags','+faststart','Direction-concept-map-review.mp4'],check=True)
