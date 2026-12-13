import sys,json
sys.path.insert(0,'/home/hatch/workspace/section-zero/polish/work/live-promo/cand/system/capture')
import scene_include
L=scene_include.load('../live-promo/live/system/scenes/section-zero-b001-035.final.json')
C=scene_include.load('cand2/system/scenes/section-zero-b001-035.final.json')
lb={b['id']:b for b in L['beats']}
for b in C['beats']:
    l=lb.get(b['id']); s=f"{b['start']-l['start']:+.4f}" if l else 'new'
    print(f"| {b['id']} | {l['start'] if l else '—'}–{l['end'] if l else '—'} | {b['start']}–{b['end']} | {s} |")
print(L['duration'],C['duration'])
