#!/usr/bin/env python3
"""REV-KIT-FILMGATE-CHUNK-PIN plants. Real film_gate code, DRAFT pointed at a scratch
copy of the live pins (copies, never hardlinks; live files untouched)."""
import json, os, shutil, sys, tempfile

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'draft'))
import film_gate as G

LIVE_DRAFT = G.DRAFT
unit_pin = json.load(open(os.path.join(LIVE_DRAFT, 'u3', 'compare.json')))
chunk_pin = json.load(open(os.path.join(LIVE_DRAFT, 'u3', 'c02', 'compare.json')))
assert unit_pin['dump_dir'] != chunk_pin['dump_dir'], (unit_pin['dump_dir'], chunk_pin['dump_dir'])

results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' | ' + str(detail)[:220] if detail else ''))

def setup(unit=None, chunks=None):
    """Fresh scratch DRAFT: unit pin dict or None; chunks {name: dict|'symlink'|'broken'|'dir'|'fifo'|raw str}."""
    root = tempfile.mkdtemp(prefix='rev-chunk-pin-')
    os.makedirs(os.path.join(root, 'u3'))
    if unit is not None:
        json.dump(unit, open(os.path.join(root, 'u3', 'compare.json'), 'w'))
    for name, val in (chunks or {}).items():
        d = os.path.join(root, 'u3', name)
        os.makedirs(d)
        p = os.path.join(d, 'compare.json')
        if val == 'symlink':
            os.symlink(os.path.join(root, 'u3', 'compare.json'), p)
        elif val == 'broken':
            os.symlink(os.path.join(root, 'u3', 'nope.json'), p)
        elif val == 'dir':
            os.makedirs(p)
        elif val == 'fifo':
            os.mkfifo(p)
        elif isinstance(val, str):
            open(p, 'w').write(val)
        else:
            json.dump(val, open(p, 'w'))
    G.DRAFT = root
    return root

roots = []
try:
    # 1 honest: unit pin only -> chunk without pin uses unit pin
    roots.append(setup(unit=unit_pin))
    pin, sha, why = G.read_pin('u3', 'c01')
    check('unit-pin-only chunk admitted on unit pin', pin and pin['dump_dir'] == unit_pin['dump_dir'] and why is None, why)
    pin0, _, why0 = G.read_pin('u3')
    check('no-chunk call unchanged (unit pin)', pin0 and pin0['dump_dir'] == unit_pin['dump_dir'], why0)

    # 2 honest: valid chunk pin wins over unit pin
    roots.append(setup(unit=unit_pin, chunks={'c02': chunk_pin, 'c01': None} if False else {'c02': chunk_pin}))
    pin, sha, why = G.read_pin('u3', 'c02')
    check('valid chunk pin wins', pin and pin['dump_dir'] == chunk_pin['dump_dir'], why)
    pin1, _, _ = G.read_pin('u3', 'c01')
    check('sibling chunk still on unit pin', pin1 and pin1['dump_dir'] == unit_pin['dump_dir'])

    # 3 invalid chunk pin beside valid unit pin: refuse by name, NO fallback
    bad = dict(chunk_pin); del bad['inputs_sha256']
    roots.append(setup(unit=unit_pin, chunks={'c02': bad}))
    pin, sha, why = G.read_pin('u3', 'c02')
    check('invalid chunk pin refuses, no fallback', pin is None and 'c02' in why and 'inputs_sha256' in why, why)

    # 4 malformed shapes: refuse by name, no crash, no fallback
    shapes = {
        'list pin': [1, 2], 'string pin': 'x', 'number pin': 7, 'null pin': None,
        'bool pin': True, 'empty dict': {},
        'unhashable-ish values': dict(chunk_pin, args=[['--gen']], inputs_sha256=[['a']],
                                      ref_files_sha256=[['gen.json']], gen_label=['gen']),
        'inputs list': dict(chunk_pin, inputs_sha256=['unit3-build/spec/sets.json']),
        'wrong unit': dict(chunk_pin, unit='u2'),
        'gen==ref': dict(chunk_pin, ref_label=chunk_pin['gen_label']),
        'garbage json': '{not json', 'empty file': '',
    }
    for label, val in shapes.items():
        roots.append(setup(unit=unit_pin, chunks={'c02': val}))
        try:
            pin, sha, why = G.read_pin('u3', 'c02')
            check('malformed chunk pin refused: ' + label, pin is None and bool(why), why)
        except Exception as e:
            check('malformed chunk pin refused: ' + label, False, 'CRASH %r' % (e,))

    # 5 filesystem shapes
    for label in ('symlink', 'broken', 'dir', 'fifo'):
        roots.append(setup(unit=unit_pin, chunks={'c02': label}))
        pin, sha, why = G.read_pin('u3', 'c02')
        check('chunk pin %s refuses, no fallback' % label, pin is None and 'c02' in why, why)

    # 6 missing pins
    roots.append(setup(unit=None, chunks={'c02': chunk_pin}))
    pin, _, why = G.read_pin('u3', 'c02')
    check('chunk pin alone (no unit pin) admitted', pin and pin['dump_dir'] == chunk_pin['dump_dir'], why)
    pin, _, why = G.read_pin('u3', 'c01')
    check('no pin anywhere refuses by name', pin is None and 'no compare pin' in why, why)
    roots.append(setup(unit=None))
    pin, _, why = G.read_pin('u3', 'c02')
    check('chunk folder absent, no unit pin refuses', pin is None and bool(why), why)

    # 7 stale chunk pin: valid pin, but recorded check was made under the unit pin
    #    required_problem must refuse on pin_sha256 mismatch (delivery re-check).
    roots.append(setup(unit=unit_pin, chunks={'c02': chunk_pin}))
    _, unit_sha, _ = G.read_pin('u3', 'c01')
    _, chunk_sha, _ = G.read_pin('u3', 'c02')
    check('unit and chunk pin SHAs differ', unit_sha != chunk_sha)
    shutil.copyfile(os.path.join(LIVE_DRAFT, 'u3', 'c02', 'manifest.json'),
                    os.path.join(G.DRAFT, 'u3', 'c02', 'manifest.json'))
    rec = {'pin_sha256': unit_sha}
    why = G.required_problem('every-frame-compare', rec, 'u3', 'c02')
    check('record under unit pin refused once chunk pin exists',
          why is not None and 'another compare pin' in why, why)

    # 8 wrong-blend chunk pin: c01's pin (dump-gen) judging c02's manifest
    G.DRAFT = LIVE_DRAFT
    m2, why = G.chunk_manifest('u3', 'c02')
    check('live c02 manifest readable', m2 is not None, why)
    facts, why = G.compare_inputs('u3', 'c02', unit_pin, m2)
    check('wrong-blend pin refused at compare_inputs', facts is None and 'another blend' in why, why)
    facts, why = G.compare_inputs('u3', 'c02', chunk_pin, m2)
    check('right chunk pin passes compare_inputs', facts is not None, why)
    m1, _ = G.chunk_manifest('u3', 'c01')
    facts, why = G.compare_inputs('u3', 'c01', chunk_pin, m1)
    check('c02 pin on c01 chunk refused (wrong blend)', facts is None and bool(why), why)

    # 9 live delivery judgement, read-only. intended-differences.json was edited 02:24 EST,
    #    after both pins and after the 02:22 delivery, so re-delivery must now refuse by name
    #    on the edited input for BOTH pin kinds (unit pin c01, chunk pin c02): gate working.
    for ch, m in (('c01', m1), ('c02', m2)):
        bad = G.chunk_problems('u3', ch, m['blend_sha256'])
        check('live %s re-delivery refuses on post-pin input edit' % ch,
              len(bad) == 1 and 'intended-differences.json edited after it was pinned' in bad[0], bad)
    # traversal chunk name refused before any pin read
    bad = G.chunk_problems('u3', '../c02', m2['blend_sha256'])
    check('traversal chunk name refused', bool(bad) and 'names must' in bad[0], bad)
finally:
    G.DRAFT = LIVE_DRAFT
    for r in roots:
        shutil.rmtree(r, ignore_errors=True)

fails = [r for r in results if not r[1]]
print('TOTAL %d/%d PASS' % (len(results) - len(fails), len(results)))
sys.exit(1 if fails else 0)
