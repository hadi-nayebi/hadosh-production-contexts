"""Known-bad probe: refusal must name the declared live owner, never a dead job.

Cases through arrow_layer.episode_problems / plan_layer (the live consumers):
 1 live spec marker (owner in TODO-FILL.tsv manifest) -> names LOCK-U3
 2 marker declaring 'owner LOCK-U3' in its text       -> names LOCK-U3
 3 marker with no owner anywhere                      -> names the gap, no job invented
 4 manifest owner malformed (lowercase)               -> refused by name
 5 manifest duplicate path, conflicting owners        -> refused by name
No case may name U3-SPEC-FILL (superseded).
"""
import json, os, sys, tempfile

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import arrow_layer as AL  # noqa: E402

FAIL = []

def check(name, fn, want, forbid=('U3-SPEC-FILL',)):
    try:
        fn()
        msg = 'NOT REFUSED'
    except Exception as e:  # noqa: BLE001 - probe prints the refusal
        msg = '%s: %s' % (type(e).__name__, e)
    ok = all(w in msg for w in want) and not any(f in msg for f in forbid)
    print('%s %s :: %s' % ('PASS' if ok else 'FAIL', name, msg[:220]))
    if not ok:
        FAIL.append(name)

# 1: live spec through plan_layer (manifest owner)
check('live spec refusal names LOCK-U3',
      lambda: AL.plan_layer(os.path.join(PROJ, 'unit3-build', 'spec')),
      ('overlap_episodes', 'LOCK-U3'))
# 2: marker text declares owner
check('marker-declared owner named',
      lambda: AL.episode_problems('TODO_DUMP:decide; owner LOCK-U3', []),
      ('overlap_episodes', 'LOCK-U3'))
# 3: no owner anywhere
check('no owner named as gap',
      lambda: AL.episode_problems('TODO_DUMP:decide', []),
      ('overlap_episodes', 'no owner'))
# 4/5: manifest shapes, via a temp spec dir copying the live arrows/sets/boats_map
def temp_spec(manifest_text):
    root = tempfile.mkdtemp(prefix='overlap-owner-')
    spec = os.path.join(root, 'spec'); os.makedirs(spec)
    for n in ('arrows', 'sets', 'boats_map'):
        d = json.load(open(os.path.join(PROJ, 'unit3-build', 'spec', n + '.json')))
        json.dump(d, open(os.path.join(spec, n + '.json'), 'w'))
    hub = json.load(open(os.path.join(PROJ, 'unit3-build', 'spec-hub-fill.json')))
    json.dump(hub, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    open(os.path.join(spec, 'TODO-FILL.tsv'), 'w').write(manifest_text)
    return spec

src = json.load(open(os.path.join(PROJ, 'unit3-build', 'spec', 'arrows.json')))['overlap_episodes'][10:]
check('malformed manifest owner refused by name',
      lambda: AL.plan_layer(temp_spec('arrows.json.overlap_episodes\t%s\tlock-u3\n' % src)),
      ('TODO-FILL', 'owner'))
check('conflicting manifest owners refused by name',
      lambda: AL.plan_layer(temp_spec(
          'arrows.json.overlap_episodes\t%s\tLOCK-U3\narrows.json.overlap_episodes\t%s\tU4-GEN-INPUTS\n' % (src, src))),
      ('TODO-FILL', 'conflicting'))

print('FAILURES %s' % (FAIL or 'none'))
sys.exit(1 if FAIL else 0)
