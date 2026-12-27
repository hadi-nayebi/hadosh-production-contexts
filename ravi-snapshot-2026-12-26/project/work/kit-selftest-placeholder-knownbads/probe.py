import glob, os, sys
sys.path.insert(0, 'kit')
import selftest_checks as ST
import spec_eval as E

MUTS = [
 ('fades-placeholder file', lambda f: f.__setitem__('fades-placeholder', dict(status='PLACEHOLDER'))),
 ('INDEX lists fades-placeholder', lambda f: f.__setitem__('INDEX', dict(f.get('INDEX', {}), order=list(f.get('INDEX', {}).get('order', [])) + ['fades-placeholder']))),
 ('fades status PLACEHOLDER', lambda f: f.__setitem__('fades', dict(f.get('fades', {}), status='PLACEHOLDER - events not authored'))),
 ('intended PLACEHOLDER entry', lambda f: f.__setitem__('intended-differences', dict(differences=list(f.get('intended-differences', {}).get('differences', [])) + [dict(id='FADES-PLACEHOLDER')]))),
 ('second hide layer', lambda f: f.__setitem__('zz-hide-render', {})),
]
dirs = sorted(glob.glob('unit3-build/spec')) + sorted(glob.glob('unit3-build/spec-chunk-*'))
for d in dirs:
    if not os.path.isdir(d): continue
    S = dict(dir=os.path.abspath(d), hide_name=E.hide_layer_name(d))
    out = []
    for name, m in MUTS:
        accepted, ev = ST._actual_spec_copy(S, m)
        out.append('%s=%s' % (name, 'MISS(accepted)' if accepted else 'caught'))
    print(d, 'hide=', S['hide_name'], ' | '.join(out))
