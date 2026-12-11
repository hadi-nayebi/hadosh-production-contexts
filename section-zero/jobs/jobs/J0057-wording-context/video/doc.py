#!/usr/bin/env python3
# J0057 doc: dyslexia-friendly card per block, in video order
import os, sys, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import *
OUT = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(f'{OUT}/timeline.json'))
FPS = 30
def vt(f): s = f / FPS; return f"{int(s // 60)}:{int(s % 60):02d}"

def wrap(t, n=45):
    out, cur = [], ''
    for w in t.split():
        if len((cur + ' ' + w).strip()) <= n: cur = (cur + ' ' + w).strip()
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return '<br>'.join(html.escape(x) for x in out)

COL = {'cut': '#555555', 'before': '#B06000', 'new': '#1E6E3C', 'removed': '#B22222', 'same': '#555555'}
def row(label, kind, text, at):
    return (f'<p style="font-family:Arial;font-size:18pt;line-height:1.5;margin:0 0 4pt 0">'
            f'<b><span style="color:{COL[kind]}">{label}</span></b>'
            f'<span style="color:#888888;font-size:13pt">  at {at}</span></p>'
            f'<p style="font-family:Arial;font-size:18pt;line-height:1.5;margin:0 0 14pt 0">{wrap(text)}</p>')

parts = ['<html><head><meta charset="utf-8"></head><body>',
         '<h1 style="font-family:Arial;font-size:26pt">Wording review, in context</h1>',
         f'<p style="font-family:Arial;font-size:18pt;line-height:1.5">{wrap("One card for each change, in story order. Times say where it is in the review video. Each card: the cut before, the new words, the cut after.")}</p>',
         f'<p style="font-family:Arial;font-size:18pt;line-height:1.5">{wrap("CLONE means your cloned voice. PLACEHOLDER means my voice, for the words only.")}</p>']
for b in TL[1:]:
    B = BLOCKS[b['block']]
    parts.append(f'<h2 style="font-family:Arial;font-size:22pt;margin-top:24pt">{b["block"]}. {html.escape(B["name"].replace("-", "–"))}</h2>')
    parts.append(f'<p style="font-family:Arial;font-size:16pt;color:#555555">Video {vt(b["start_f"])} to {vt(b["end_f"])}. In the cut: about {B["cut"]}.</p>')
    for s, si in zip(B['segs'], b['segs']):
        at = vt(si['start'])
        if s['t'] == 'master':
            for bid in sorted(k for k in BEATS if s['a'] <= k <= s['z'] and BEATS[k]['s'] is not None):
                lab = s['labels'].get(bid, 'CTX')
                L = {'CTX': ('The cut (stays)', 'cut'), 'SAME': ('The cut (same words)', 'same'),
                     'BEFORE': ('BEFORE (the cut now)', 'before'), 'REMOVED': ('REMOVED', 'removed')}[lab]
                parts.append(row(L[0], L[1], BEATS[bid]['narr'], at))
        elif s['t'] == 'new':
            v = {'clone': 'CLONE', 'place': 'PLACEHOLDER', 'short': 'same recording, shortened'}[s['src']]
            parts.append(row(f'NEW ({v})', 'new', (s['pre'] + ' ' if s.get('pre') else '') + s['text'], at))
        elif s['t'] == 'reason':
            parts.append(row('Why removed', 'removed', s['text'], at))
        elif s['t'] == 'nothing':
            parts.append(row('NEW line', 'new', 'Nothing was said here before.', at))
parts.append('</body></html>')
open(f'{OUT}/J0057_wording_review_in_context.html', 'w').write('\n'.join(parts))
print('ok')
