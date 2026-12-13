#!/usr/bin/env python3
"""Unit 2 desc v1: panels with exact transcript text (TRANSCRIPT_v1.md), screen times from the voice clip
placement in the scene JSON (audio[].time = screen seconds), split inside a clip word-proportionally (APPROX
until ASR word timings land), frame_t = panel moment rendered by capture2 (groundtruth/v1/raw)."""
import json, re
clips = {  # voice clip screen windows, work/alt-wt scene audio[] (voice-09..voice-021)
 'B009':(38.2117,45.605),'B010':(46.0567,50.8117),'B011':(50.986667,53.266667),'B012':(54.178333,59.218333),
 'B013':(60.078333,66.308333),'B014':(66.945,74.075),'B015':(75.0371,80.9858),'B016':(83.611667,91.011667),
 'B017':(91.811667,97.931667),'B018':(99.078333,106.313333),'B019':(106.811667,114.311667),'B020':(114.745,121.825),
 'B021':(123.775,131.365)}
full = {  # full clip text (to split proportionally)
 'B009':"Let's try the simplest thing. One number for every word. Say canoe is two, yacht is four, and galleon is eight.",
 'B021':"You guessed it right. You can add one more number to every word. With two numbers, we can now place every word at a point on a plane.",
 'B015':"We could give anything twice yacht's number by putting its name over eight. That \"twice\" belongs to the numbers, not to the words."}
T = {}
for l in open('TRANSCRIPT_v1.md'):
    m = re.match(r'(B\d{3})(s1)?\s+(.*)', l.strip())
    if m: T[m.group(1)] = re.sub(r'\s*\[restored.*', '', m.group(3)).strip()
for b in clips: full.setdefault(b, T[b])
def span(b, piece):
    w = full[b].split(); a, z = clips[b]; s = full[b].find(piece)
    i0 = len(full[b][:s].split()); i1 = i0 + len(piece.split())
    return round(a + (z - a) * i0 / len(w), 2), round(a + (z - a) * i1 / len(w), 2)
# panels: (beat, balloon text pieces, frame_t, keepout hint) ; frames rendered at these screen times
P = [
 ('B009', ["Let's try the simplest thing."], 40.0, 'hinge-in (Unit 1 last line)'),
 ('B009', ["One number for every word."], 42.5, ''),
 ('B009', ["Say canoe is two, yacht is four, and galleon is eight."], 45.3, ''),
 ('B010', ["Give the computer a four and this list, and it can look up the word yacht."], 49.5, ''),
 ('B011', ["So one number can serve as a name tag."], 52.8, ''),
 ('B012', ["But suppose you only had the numbers."], 56.0, ''),
 ('B012', ["What could they tell you about the meanings of the words?"], 58.9, ''),
 ('B013', ["Look at four and eight. Eight is twice four."], 62.8, ''),
 ('B013', ["Was there anything in the word galleon that meant twice a yacht?"], 66.0, ''),
 ('B014', ["Watch what happens if we trade two labels."], 69.0, ''),
 ('B014', ["Now a canoe is twice a yacht.", "Did we just discover something about canoes?"], 73.5, ''),
 ('B015', ["We could give anything twice yacht's number by putting its name over eight."], 77.5, ''),
 ('B015', ["That \"twice\" belongs to the numbers, not to the words."], 80.7, ''),
 ('B015', ["The arithmetic relationship was there before we put a single word on the line."], 82.6, 'RESTORED'),
 ('B016', ["Maybe we could choose the numbers more carefully.", "Suppose we put these three vessels in order by size."], 86.0, ''),
 ('B016', ["Now farther right means larger."], 90.5, ''),
 ('B017', ["But a galleon also brings to mind an earlier era."], 94.0, ''),
 ('B017', ["Where on this size line could you move it to show that?"], 97.5, ''),
 ('B018', ["Move it left and the size number gets smaller.", "Move it right and it gets larger."], 102.0, ''),
 ('B018', ["Both moves change what we're saying about size."], 105.8, ''),
 ('B019', ["So one number can identify a word."], 110.0, ''),
 ('B019', ["And if we assign the numbers by size, their order can express one aspect of meaning."], 114.0, ''),
 ('B020', ["We want to build a map of meaning for all words."], 117.0, ''),
 ('B020', ["What could we add to represent the galleon's size and era independently?"], 121.5, ''),
 ('B021', ["You guessed it right."], 125.0, 'hinge-out (last line of Unit 2)'),
]
out = []
for i, (b, pieces, ft, note) in enumerate(P, 1):
    text = ' '.join(pieces)
    if note == 'RESTORED': t0, t1 = 81.0, 83.4   # not in the current audio: proposed slot in the 81.0-83.6 pause
    else: t0, t1 = span(b, pieces[0])[0], span(b, pieces[-1])[1]
    out.append(dict(panel=i, beat=b, text=text, balloons=pieces, words=len(text.split()), t0=t0, t1=t1,
                    frame_t=ft, frame=round(ft * 30), note=note, keepout=[], moves=''))
beats = {}
for b in clips:
    beats[b] = dict(t0=clips[b][0], t1=clips[b][1], text=(T[b]), win=list(clips[b]))
beats['B009']['text'] = "(Let's try the simplest thing.) " + T['B009']
json.dump(dict(version='v1', panels=out, beats=beats), open('desc_v1.json', 'w'), indent=1)
assert all(len(x.split()) <= 20 for p in out for x in p['balloons']) and all(len(p['balloons']) <= 2 for p in out)
print(len(out), 'panels', sum(p['words'] for p in out), 'words')
