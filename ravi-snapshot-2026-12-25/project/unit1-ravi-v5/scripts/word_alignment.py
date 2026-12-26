"""For every narrated word: where the voice now is vs where the picture timeline maps it. Writes logs/word-alignment.csv"""
import csv, os
adds = {492: 13, 531: 13, 776: 27, 1212: 13}
C3, S4A, S4B, C6, C8 = 492, 518, 597, 776, 1212
def W(x):
    y = x
    if x > C3: y += 13
    if x > S4A: y += 13 * min(1.0, (x - S4A) / (S4B - S4A))
    if x > C6: y += 27
    if x > C8: y += 13
    return y
rows = list(csv.DictReader(open(os.path.expanduser('~/workspace/projects/section-zero-blender/work/cut13/opening/workshop/word-cues.csv'))))
out = []; worst = 0
for r in rows:
    f = int(r['Frame (estimate)']); clip = int(r['Clip first frame'])
    voice = f + sum(v for k, v in adds.items() if clip > k)
    pic = W(f)
    off = voice - pic; worst = max(worst, abs(off))
    out.append(dict(beat=r['Beat'], word=r['Word'], old_frame=f, new_voice_frame=voice, picture_timeline_frame=round(pic, 1), offset_frames=round(off, 1)))
with open('logs/word-alignment.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
bad = [o for o in out if abs(o['offset_frames']) > 1]
print(len(out), 'words; worst offset %.1f frames;' % worst, len(bad), 'words off by >1 frame:', [(o['word'], o['offset_frames']) for o in bad])
