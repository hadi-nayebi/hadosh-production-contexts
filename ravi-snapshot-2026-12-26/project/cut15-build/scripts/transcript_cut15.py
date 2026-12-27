"""Refresh Guide/Transcript.md times (stale since Cut 13) from the Cut 15 Cues.csv. Words untouched."""
import csv, re, os
D = os.path.expanduser('~/workspace/projects/section-zero-blender/work/cut15')
rows = list(csv.DictReader(open(D + '/Guide/Cues.csv', encoding='utf-8-sig')))
def ts(fr): s = (fr - 1) / 30; return f'{int(s // 60):02d}:{s % 60:06.3f}'
lines = open(D + '/Guide/Transcript.md', encoding='utf-8').read().split('\n')
start = {}; end = {}
for r in rows:
    u = int(r['Unit']); start.setdefault(u, int(r['Master first'])); end[u] = int(r['Master last'])
unit = 0; out = []; used = 0
for l in lines:
    m = re.match(r'## (\d) · ', l)
    if m: unit = int(m.group(1))
    m = re.match(r'\*\*(\d\d:\d\d\.\d\d\d) · (B[0-9.]+)\*\*(.*)$', l)
    if m:
        r = next(r for r in rows if int(r['Unit']) == unit and r['Cue'] == m.group(2))
        l = f"**{r['Start']} · {m.group(2)}**{m.group(3)}"; used += 1
    m = re.match(r'(\d\d:\d\d\.\d\d\d)–(\d\d:\d\d\.\d\d\d) · (.*)$', l)
    if m and unit:
        l = f'{ts(start[unit])}–{ts(end[unit] + 1)} · {m.group(3)}'
    out.append(l)
t = '\n'.join(out)
total = max(end.values())
t = t.replace('Cut 13**', 'Cut 15**').replace('08:38.000 · 30 fps', f'{ts(total + 1)} · 30 fps')
t = t.replace('Picture-02.blend](../opening/Picture-02.blend)', 'Picture-02-FINAL.blend](../opening/Picture-02-FINAL.blend)')
t = t.replace('Direction-Cut-13.srt', 'Direction-Cut-15.srt')
open(D + '/Guide/Transcript.md', 'w', encoding='utf-8').write(t)
print('cue times updated', used, 'total', ts(total + 1))
