"""U6-GEN-INPUTS-2 floor probe (MF-REV1): every sentence/question silence is measured against
its researched floor, under-floor gaps carry a voice-only insert to the floor, zero-pause
sentence boundaries list, and GEN length = v5g - ceiling cuts + floor inserts.
Fails on the pre-redo findings.json (no floor measured). Run (cwd PROJ):
  python3 work/u6-gen-inputs/probe_floor.py [findings.json] [retime.json]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FIND = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'findings.json')
RET = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'retime.json')
fd = json.load(open(FIND)); vg = fd['voice_gaps']; gaps = vg['gaps']
fails = []
def check(name, ok, detail=''):
    print('%s %-58s %s' % ('PASS' if ok else 'FAIL', name, detail))
    if not ok: fails.append(name)
check('floor measured on every gap', all('floor_s' in g and 'under' in g for g in gaps),
      '%d gaps' % len(gaps))
under = vg.get('under')
check('under-floor list present', isinstance(under, list), repr(under)[:80] if under is None else '%d under' % len(under))
if isinstance(under, list):
    for g in under:
        n = g['silent_frames'][1] - g['silent_frames'][0] + 1
        check('insert reaches floor after %r' % g['after'],
              g['kind'] in ('sentence', 'question') and n + g['insert_to_floor_frames'] >= round(g['floor_s'] * 30)
              and g['insert_to_floor_frames'] > 0,
              '%d f + %d f, floor %.2f s' % (n, g['insert_to_floor_frames'], g['floor_s']))
    zero = [g for g in under if g['seconds'] == 0]
    check('zero-pause boundaries list (apart./cluster.)',
          sorted(g['after'] for g in zero) == ['apart.', 'cluster.'], str([g['after'] for g in zero]))
    check('no sentence/question gap left under floor without insert',
          all(g in under for g in gaps if g['kind'] in ('sentence', 'question') and g.get('under')))
if os.path.exists(RET) and isinstance(under, list):
    rt = json.load(open(RET)); mb = rt['map_B']
    ins = mb.get('inserts', [])
    check('retime inserts = findings under list', len(ins) == len(under)
          and sum(i['frames'] for i in ins) == sum(g['insert_to_floor_frames'] for g in under),
          '%d inserts, %d f' % (len(ins), sum(i['frames'] for i in ins)))
    check('GEN = 2346 - cuts + inserts', mb['gen'] == 2346 - sum(c['frames'] for c in mb['cuts'])
          + sum(i['frames'] for i in ins), 'GEN %d' % mb['gen'])
print('FLOOR PROBE %s' % ('FAIL %d' % len(fails) if fails else 'OK'))
sys.exit(1 if fails else 0)
