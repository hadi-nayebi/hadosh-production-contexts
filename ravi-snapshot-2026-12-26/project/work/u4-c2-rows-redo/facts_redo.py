"""README numbers for U4-C2-ROWS-REDO, read from the stored fill and the pinned baseline.
cwd PROJ: python3 work/u4-c2-rows-redo/facts_redo.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ne4_carry as C
fill = json.load(open(os.path.join(C.PROJ, 'unit4-build/spec-c2-fill.json')))
base = C.base_look()['params']
sp = [e for e in fill['entries'] if e['op'] == 'splice_keys']
print('splice entries', len(sp), '| with carried event', sum(any('event' in n for n in e.get('carried', [])) for e in sp),
      '| with boundary hold', sum(any('hold' in n for n in e.get('carried', [])) for e in sp),
      '| window [681,1299]', sum(e['window'] == [681, 1299] for e in sp))
for e in sp:
    s = e['select']
    if 'glow C6' in s['owner'] and 'Bounce' in s['path']:
        b = C.find(base, s['owner'], s['path'], s['index'])['keys']
        bv = {int(k['co'][0]): k['co'][1] for k in b if 1059 <= k['co'][0] <= 1073}
        fv = {int(k['co'][0]): k['co'][1] for k in e['value'] if 1059 <= k['co'][0] <= 1073}
        print('%-34s Bounce[%d] pulse keys %d; f1061 v3 %.4f fill %.4f; f1064 v3 %.4f fill %.4f; max |fill-v3| over pulse keys %.4g' % (
            s['owner'], s['index'], len(fv), bv[1061], fv[1061], bv[1064], fv[1064], max(abs(fv[f] - bv[f]) for f in bv)))
    if s['owner'].startswith('Map | cutter') and s['index'] == 0 and 'Body' in s['path']:
        h = [n for n in e['carried'] if 'hold' in n][0]
        print('%-34s Body[0] hold f%d = %.4f (plan), f%d = %.4f (v3)' % (s['owner'], h['hold'][0], h['planned_at_hi'], h['hold'][1], h['baseline_after']))
print('non-splice entries', len(fill['entries']) - len(sp), 'total', len(fill['entries']))
