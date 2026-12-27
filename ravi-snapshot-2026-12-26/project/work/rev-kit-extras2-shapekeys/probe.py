"""Reviewer probe for KIT-EXTRAS2-SHAPEKEYS: plants beyond the builder's."""
import copy
import os
import sys

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'unit3-build'))
import compare_extras2 as C  # noqa: E402
import test_dump_extras2 as T  # noqa: E402  (main guarded; mini() fixture)

leaf = dict(key='Key.004', reference='At rest',
            blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=1.0)], animated=[])
results = []


def run(name, sk_sd, sk_ge, diff=True):
    x = T.mini()
    x['sdna']['meshes']['Rod']['shape_keys'] = copy.deepcopy(sk_sd)
    x['geom']['meshes']['Rod']['shape_keys'] = copy.deepcopy(sk_ge)
    if diff:
        x['geom']['meshes']['Rod']['evaluated']['bbox_max'][2] = 0.6
    try:
        r = C.compare(x['sdna'], x['geom'], x['dump_build'])
        results.append((name, 'PASS', [d for d in r['evaluated_differs'] if d['name'] == 'Rod']))
    except C.Fail as e:
        results.append((name, 'FAIL', str(e)))


def variant(**kw):
    v = copy.deepcopy(leaf)
    v.update(kw)
    return v


# animated path naming a keyblock that does not exist, curvals all zero
ghost = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=0.0)],
                animated=['key_blocks["Nope"].value'])
run('ghost animated path, curvals 0, diff', ghost, ghost)
# malformed animated path (prefix only)
junk = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=0.0)],
               animated=['key_blocks[garbage'])
run('junk animated path, curvals 0, diff', junk, junk)
# tiny curval, huge diff
tiny = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=1e-12)])
run('tiny curval 1e-12, diff', tiny, tiny)
# negative curval (real deformation when slider_min < 0)
neg = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=-1.0)])
run('negative curval, diff', neg, neg)
# inf curval both sides
inf = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=float('inf'))])
run('inf curval, diff', inf, inf)
# block order swapped between readers
swap = variant(blocks=[dict(name='Curl 09', curval=1.0), dict(name='At rest', curval=0.0)])
run('block order swapped sdna vs geom', leaf, swap)
# key name disagreement
run('key name disagreement', leaf, variant(key='Key.999'))
# animated unsorted
uns = variant(animated=['key_blocks["Curl 09"].value', 'key_blocks["Curl 08"].value'])
run('animated unsorted', uns, uns)
# reference not first, non-reference curval set
ref2 = dict(key='Key', reference='Basis',
            blocks=[dict(name='Curl', curval=0.5), dict(name='Basis', curval=0.0)], animated=[])
run('reference second, curl curval 0.5, diff', ref2, ref2)
# mutant: cause function emptied -> honest leaf must FAIL (tests bite)
orig = C._shape_key_causes
C._shape_key_causes = lambda sk: []
run('MUTANT no shape-key causes, honest leaf, diff', leaf, leaf)
C._shape_key_causes = orig
# mutant: any record counts as cause -> all-zero must wrongly PASS under mutant only
zero = variant(blocks=[dict(name='At rest', curval=0.0), dict(name='Curl 09', curval=0.0)])
run('all-zero curvals, diff (honest code)', zero, zero)

for name, verdict, detail in results:
    print('%-48s %s  %s' % (name, verdict, detail))
