"""U2-DISSOLVE: apply the authored fades layer to the current spec files.
Mirrors extract_spec.py's fades block exactly (same construction from fades18.json +
anim colour[3] keys), but touches only: spec/fades.json (new), anim.json
(replaced_by/fix rename), intended-differences.json (placeholder entry -> U2-DISSOLVE),
INDEX.json (order/inputs/fixes), render.json (intended text), and removes
spec/fades-placeholder.json. Every file: flock <file>.lock, re-read inside the lock,
write atomically (temp + os.replace), diff-check only the intended keys changed.
"""
import fcntl, hashlib, json, os, sys

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S, fades as FD  # noqa: E402
SPEC = os.path.join(ROOT, 'unit2-build', 'spec')


def locked(path, fn):
    """fn(current_dict_or_None) -> new_dict_or_None(delete). Returns fn's second value."""
    lock = open(path + '.lock', 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        cur = json.load(open(path)) if os.path.exists(path) else None
        new, info = fn(cur)
        if new is None:
            if os.path.exists(path):
                os.remove(path)
        else:
            tmp = path + '.tmp-dissolve'
            json.dump(new, open(tmp, 'w'), indent=1)
            os.replace(tmp, path)
        return info
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
        try:
            os.remove(path + '.lock')
        except OSError:
            pass


# ---- build the fades layer from current anim + fades18 (reads; re-checked under lock below)
anim = json.load(open(os.path.join(SPEC, 'anim.json')))
layout = json.load(open(os.path.join(SPEC, 'layout.json')))
f18 = json.load(open(os.path.join(SPEC, 'fades18.json')))
real = [iv for iv in f18['intervals'] if iv['status'] == 'real_fade']
assert len(real) == 1 and len(f18['intervals']) == 18
iv = real[0]
assert (iv['first'], iv['last'], iv['kind']) == (1453, 1468, 'enter')
ch = [c for c in anim['channels'] if c.get('replaced_by') in ('U2-FADES-PLACEHOLDER', 'U2-DISSOLVE')]
walnut = sorted({c['owner'] for c in ch})
assert len(walnut) == iv['originals_with_alpha_fade'] == 29, len(walnut)
control = 'B016 | Walnut cover'
assert list(iv['member_parents']) == [control]
assert sorted(n for n, o in layout['objects'].items() if o['parent'] == control) == walnut
ramps = {c['owner']: [S.eval_fcurve(c['keys'], f, 'CONSTANT')
                      for f in range(iv['first'], iv['last'] + 1)] for c in ch}
ramp = ramps[walnut[0]]
spread = max(abs(a - b) for r in ramps.values() for a, b in zip(r, ramp))
assert spread <= 1e-6, spread
handle, residual = FD.fit_handle(FD.normalise_measured(ramp, iv['kind']))
fades = dict(
    schema=FD.SCHEMA, property=FD.PROP, layer='fades', status='authored (U2-DISSOLVE)',
    what='One view layer, no Clear plates, no compositor mix. Exactly one fade event: '
         'the walnut cover roll enters f1453-1468 (under "we could choose the..."), '
         'sz_fade keyed on its control by kit/fades.py key_fade (2 sparse keys, flat '
         'handles at the fitted ratio), members driven 1:1, presence via '
         'asset_place.add_presence (hidden until f1452, shown from f1453 at alpha 0; '
         'FIX1 presence starts f1454 -- that one frame is alpha 0 in both). '
         'The other 17 Fac intervals get no GEN fade: 16 stale dissolve leftovers '
         '(v1 replaced them with grow/shrink in the live layer; the shipped FINAL '
         'never showed a dissolve there) and f1679-1696 (no visible change). '
         'Classification: spec/fades18.json (U2-INV-FADES-18, reviewed right way).',
    kit='kit/fades.py apply_spec / key_fade; materials via ensure_fade_material '
        '(Attribute INSTANCER sz_fade -> ADD 0 -> Mix with white Transparent)',
    groups=[dict(
        id='F-1453-walnut_cover', control=control, members=walnut, kind='enter',
        first=iv['first'], last=iv['last'], curve='bezier_flat', handle=round(handle, 6),
        handle_source='fit to measured FIX1 colour[3] alpha of 29 members '
                      '(identical ramps, spread %.3g), max residual %.3g; stored keys '
                      'are 2 Bezier keys with flat handles at span/3' % (spread, residual),
        hide_after=True, path='driver', asset_type='walnut cover roll (29-part group)',
        reason='whole 29-part cover group enters at once under "we could choose the..."; '
               'a group clearing/arriving together reads as a fade, and FIX1/shipped '
               'FINAL faded it (the only interval whose originals still carry the '
               'alpha ramp); neighbouring card/arrow exits shrink, this is a set piece')],
    measured_alpha=dict(frames=[iv['first'], iv['last']], alpha=[round(a, 6) for a in ramp],
                        source='stored colour[3] keys of the 29 members (anim.json, '
                               'replaced_by=U2-DISSOLVE; builder must not key colour '
                               'alpha, kit/fades.py owns it), evaluated per frame; '
                               'roundtrip.py checks GEN opacity against the evaluated '
                               'dump alpha on every frame 1-2748'),
    no_gen_fade=[dict(first=x['first'], last=x['last'], kind=x['kind'], status=x['status'])
                 for x in f18['intervals'] if x['status'] != 'real_fade'])
assert not FD.check_spec(fades), FD.check_spec(fades)
print('fades layer built: handle %.6f residual %.3g spread %.3g ramp %s'
      % (handle, residual, spread, [round(a, 4) for a in ramp]))

locked(os.path.join(SPEC, 'fades.json'), lambda cur: (fades, 'written'))


def fix_anim(cur):
    n = 0
    for c in cur['channels']:
        if c.get('replaced_by') == 'U2-FADES-PLACEHOLDER':
            c['replaced_by'] = 'U2-DISSOLVE'; c['fix'] = 'U2-DISSOLVE'; n += 1
    assert sorted({c['owner'] for c in cur['channels']
                   if c.get('replaced_by') == 'U2-DISSOLVE'}) == walnut
    return cur, n
print('anim channels renamed:', locked(os.path.join(SPEC, 'anim.json'), fix_anim))


def fix_intended(cur):
    out, replaced = [], 0
    for d in cur['differences']:
        if d['id'] in ('U2-FADES-PLACEHOLDER', 'U2-DISSOLVE'):
            out.append(dict(
                id='U2-DISSOLVE', status='applied', jobs=['U2-INV-FADES-18', 'U2-DISSOLVE'],
                events=1, members=len(walnut), frames=[iv['first'], iv['last']],
                intervals_classified=18, no_gen_fade_intervals=17,
                what='exactly one real fade of FIX1\'s 18 compositor Mix Fac intervals: walnut '
                     'cover roll (29 parts) enters f1453-1468 as one kit/fades.py event, '
                     'opacity = measured original colour[3] alpha every frame (roundtrip F); '
                     'the other 17 intervals get no GEN fade (16 stale leftovers v1 replaced '
                     'with grow/shrink, 1 no visible change; spec/fades18.json). Presence: '
                     'shown from f1453 at alpha 0, FIX1 from f1454 -- alpha 0 in both'))
            replaced += 1
        else:
            out.append(d)
    assert replaced == 1, replaced
    cur['differences'] = out
    return cur, replaced
print('intended entry replaced:', locked(os.path.join(SPEC, 'intended-differences.json'), fix_intended))


def fix_index(cur):
    cur['order'] = ['fades' if x == 'fades-placeholder' else x for x in cur['order']]
    if 'fades' not in cur['order']:
        cur['order'].insert(cur['order'].index('intended-differences'), 'fades')
    p = 'unit2-build/spec/fades18.json'
    cur['inputs'][p] = hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()[:16]
    fx = cur['counts'].get('fixes', [])
    cur['counts']['fixes'] = sorted({'U2-DISSOLVE' if x == 'U2-FADES-PLACEHOLDER' else x for x in fx})
    return cur, cur['order']
print('INDEX order:', locked(os.path.join(SPEC, 'INDEX.json'), fix_index))


def fix_render(cur):
    cur['intended'] = ('U2-DELETE-CLEAR: second view layer + compositor Mix deleted; '
                       'its 18 Fac intervals are classified in spec/fades18.json; '
                       'the one real fade is spec/fades.json (U2-DISSOLVE)')
    return cur, 'ok'
print('render intended:', locked(os.path.join(SPEC, 'render.json'), fix_render))

print('placeholder removed:', locked(os.path.join(SPEC, 'fades-placeholder.json'),
                                     lambda cur: (None, cur is not None)))
print('APPLY FADES OK')
