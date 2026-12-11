import json,html
R=json.load(open('order.json'))
SEC=[(0,'Workshop opening'),(36.433,'One number on the tray'),(121.433,'Two numbers and a flat map'),(217.6,'Speed, purpose and the computer entry'),(307.933,'Inside the computer: boatness and house'),(500.7,'The concept map and language space'),(563.833,'The dictionary and text calculator'),(670.1,'The concept map, workshop and river')]
def mmss(t): return '%d:%02d'%(int(t)//60,int(round(t))%60) if t is not None else ''
e=html.escape
F="font-family:Arial,sans-serif;"
TAG={'changed':('CHANGED','#1f4e9a'),'new':('NEW','#1d7a3a'),'removed':('REMOVED','#a3262a'),'recorded':('NEW RECORDING, SAME WORDS','#6a3d9a'),'trimmed':('SHORTENED','#a35a00')}
out=[f'<html><head><meta charset="utf-8"></head><body style="{F}font-size:13pt;line-height:1.5;color:#1a1a1a">']
out.append(f'<h1 style="{F}font-size:22pt">Section Zero: the whole narration, as it stands now</h1>')
out.append(f'<p style="{F}font-size:13pt">Every line from 0:00 to the end, in story order. Lines that are the same as the cut you know are plain. Changes are marked with a coloured label.</p>')
out.append(f'<h2 style="{F}font-size:16pt">How to read it</h2>')
for k,(lab,col) in TAG.items():
    desc={'changed':'The words are different. You see the new line, then what it was.','new':'A new line. Nothing was here before.','removed':'This line is gone. You see what it said and why.','recorded':'Same words as before. Only the recording is new and clean.','trimmed':'One sentence taken out. The rest stays.'}[k]
    out.append(f'<p style="{F}"><span style="background-color:{col};color:#ffffff;font-weight:bold"> {lab} </span>  {e(desc)}</p>')
out.append(f'<p style="{F}">Times: <b>cut</b> = where it is in the 12:16 cut you know. <b>new</b> = about where it lands in the new video (final takes may move it a little).</p>')
n={k:sum(1 for r in R if r['kind']==k) for k in TAG}
out.append(f'<p style="{F}"><b>Count:</b> {n["changed"]} changed, {n["new"]} new, {n["removed"]} removed, {n["trimmed"]} shortened, {n["recorded"]} re-recorded. New length about 13:20 (cut was 12:16).</p>')
# glance
out.append(f'<h2 style="{F}font-size:16pt">Changes at a glance</h2>')
for r in R:
    if r['kind'] in TAG:
        lab,col=TAG[r['kind']]; where=f"cut {mmss(r['old_s'])}" if r['old_s'] is not None else f"new ≈ {mmss(r['new_s'])}"
        out.append(f'<p style="{F}margin:0"><span style="color:{col};font-weight:bold">{lab}</span>  {r["id"]}  ({where})</p>')
si=-1;last_old=0
for r in R:
    o=r['old_s'] if r['old_s'] is not None else last_old
    if r['old_s'] is not None: last_old=r['old_s']
    while si+1<len(SEC) and o>=SEC[si+1][0]-0.01 and r['kind']!='archived':
        si+=1; out.append(f'<h2 style="{F}font-size:17pt;margin-top:24pt">{e(SEC[si][1])}</h2><p style="{F}color:#555555">cut {mmss(SEC[si][0])}  ·  new ≈ {mmss(r["new_s"])}</p>')
    k=r['kind']
    if k=='archived': continue
    head=f'{r["id"]}'
    t=f'cut {mmss(r["old_s"])} · new ≈ {mmss(r["new_s"])}' if r['old_s'] is not None and k!='removed' else (f'cut {mmss(r["old_s"])}' if k=='removed' else f'new ≈ {mmss(r["new_s"])}')
    if k in('same','tight'):
        note=' · same words, pauses shortened' if k=='tight' else ''
        out.append(f'<p style="{F}margin-bottom:0;color:#666666;font-size:10pt">{head} · {t}{note}</p><p style="{F}margin-top:0">{e(r["old"])}</p>')
        continue
    lab,col=TAG[k]
    out.append(f'<p style="{F}margin-bottom:0;margin-top:14pt"><span style="background-color:{col};color:#ffffff;font-weight:bold"> {lab} </span>  <b>{head}</b> <span style="color:#666666;font-size:10pt">{t}</span></p>')
    if k=='removed':
        out.append(f'<p style="{F}margin:0;color:#777777">Was: {e(r["old"])}</p><p style="{F}margin-top:0;font-size:11pt">Why: {e(r["why"])}</p>')
    elif k=='recorded':
        out.append(f'<p style="{F}margin:0">{e(r["old"])}</p><p style="{F}margin-top:0;font-size:11pt;color:#444444">{e(r["status"])}</p>')
    else:
        out.append(f'<p style="{F}margin:0;font-weight:bold;background-color:#fff6d6">{"Now: " if k!="new" else ""}{e(r["new"])}</p>')
        if k!='new': out.append(f'<p style="{F}margin:0;color:#777777">Was: {e(r["old"])}</p>')
        extra=(' '+r['why']) if r['why'] else ''
        out.append(f'<p style="{F}margin-top:0;font-size:11pt;color:#444444">{e(r["status"]+extra)}</p>')
out.append('</body></html>')
open('SZ_narration_now.html','w').write('\n'.join(out))
print('ok',len(out))
