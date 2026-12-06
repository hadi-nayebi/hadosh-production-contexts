"""Create the editable SRT and a review export with a separate caption gutter."""
from pathlib import Path
import json
import subprocess
import sys

# Phrase endings are preferred over stranding a short function word.
WEAK={'a','an','the','and','or','to','of','from','with','our','their','its','for','by','in','we','they','can'}
# A hand-timed caption can have a natural breath inside a sentence.
# Keep the subject, the object and the familiar workshop terms easy to hear.
PHRASE_BREAKS = [
    ("As we draw closer,", "the house arrow resolves into a cluster."),
    ("Imagine their shared starting point", "much farther back."),
    ("The houseboat and the cutter", "came close on size, age, and speed."),
    ("Follow the boats", "into their local map again."),
    ("That little step from the tip of boatness", "sets it apart."),
    ("The height tells us which material,", "not how much."),
    ("Where could we put that difference", "on our three axes?"),
    ("A cruise ship and a houseboat", "both make room for people to stay aboard."),
    ("In our map, boatness borrows", "a little of it to give us houseboat."),
    ("We’re choosing three properties at a time", "so we can see them."),
]
CAPTION_LAYOUT = {" ".join(pair): list(pair) for pair in PHRASE_BREAKS}

def balanced(words):
    raw=[w['word'] for w in words]
    joined=' '.join(raw)
    if len(joined)<=43:return [joined]
    if joined in CAPTION_LAYOUT:return CAPTION_LAYOUT[joined]
    candidates=[]
    for i in range(1,len(raw)):
        left=' '.join(raw[:i]);right=' '.join(raw[i:])
        if max(len(left),len(right))>43:continue
        last=raw[i-1].lower().strip('.,?!')
        penalty=abs(len(left)-len(right))+.35*max(0,len(right)-len(left))
        if last in WEAK:penalty+=12
        if left.endswith(','):penalty-=10
        candidates.append((penalty,[left,right]))
    if candidates:return min(candidates,key=lambda v:v[0])[1]
    return []

def cues(words):
    if not words:return []
    groups=[];remaining=words
    while remaining:
        stop=next((i+1 for i,w in enumerate(remaining) if w['word'].endswith(('.','?','!'))),len(remaining))
        sentence=remaining[:stop];remaining=remaining[stop:]
        # Dynamic programming makes both halves of a long sentence readable.
        scores={len(sentence):(0,[])}
        for i in range(len(sentence)-1,-1,-1):
            choices=[]
            for j in range(i+1,len(sentence)+1):
                group=sentence[i:j];lines=balanced(group)
                if not lines or j not in scores:continue
                length=sum(map(len,lines));duration=group[-1]['end']-group[0]['start']
                if duration>5.5:continue
                cost=18+max(0,22-length)*1.45+max(0,length-72)*.3
                if j<len(sentence):
                    if group[-1]['word'].endswith(','):cost-=7
                    if group[-1]['word'].lower() in WEAK:cost+=12
                choices.append((cost+scores[j][0],[group]+scores[j][1]))
            if choices:scores[i]=min(choices,key=lambda v:v[0])
        groups.extend(scores[0][1])
    return groups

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
    lines=balanced(g)
    assert len(lines)<=2 and end>max(0,start)
    srt.append(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n'+'\n'.join(lines))
    ass.append(f'Dialogue: 0,{stamp(start,True)},{stamp(end,True)},Review,,0,0,0,,'+r'\N'.join(lines))
Path('Direction-review.srt').write_text('\n\n'.join(srt)+'\n')
Path('Direction-review.ass').write_text('\n'.join(ass)+'\n')
assert ' '.join(w['word'] for g in groups for w in g)==' '.join(row['line'] for row in rows)
if '--export' in sys.argv:
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','Direction-from-boat-to-house.mp4','-vf','pad=1280:810:0:0:color=0x071016,ass=Direction-review.ass','-c:v','libx264','-threads','4','-crf','17','-preset','fast','-c:a','copy','-movflags','+faststart','Direction-local-to-concept-review.mp4'],check=True)

if '--selectable' in sys.argv:
    subprocess.run(['ffmpeg','-v','error','-y','-i','Direction-from-boat-to-house.mp4','-i','Direction-review.srt','-map','0','-map','1','-c','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','default','-movflags','+faststart','Direction-language-review.mp4'],check=True)
