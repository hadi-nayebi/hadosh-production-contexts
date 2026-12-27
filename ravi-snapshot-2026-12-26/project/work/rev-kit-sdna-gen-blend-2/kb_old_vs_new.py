"""Known-bad vs fix: call pre-fix and live bboxes_from_blends under private TMPDIR.
Run from PROJ: python3 work/rev-kit-sdna-gen-blend-2/kb_old_vs_new.py"""
import importlib.util, os, sys, tempfile, shutil
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U3 = os.path.join(PROJ, 'unit3-build')
sys.path.insert(0, U3)
names = ['Rim | galleon']
GEN = os.path.join(U3, 'Picture-03-GEN-c01.blend')
PROPS = os.path.join(U3, 'assets', 'u3_props.blend')
HALF = os.path.join(PROJ, 'work/rev-kit-sdna-gen-blend-2/u3_props.half.blend')

def load(path, modname):
    from importlib.machinery import SourceFileLoader; spec = importlib.util.spec_from_file_location(modname, path, loader=SourceFileLoader(modname, path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def trial(mod, blends, tag):
    P = tempfile.mkdtemp(prefix='rev-sdna2-kb-', dir='/tmp')
    old = tempfile.tempdir; tempfile.tempdir = P
    seen = []
    import sdna_u3 as S
    orig = S.open_blend
    def spy(path, scratch):
        seen.append(scratch); return orig(path, scratch)
    S.open_blend = spy
    try:
        r = mod.bboxes_from_blends(blends, names); res = 'ok %s' % (list(r),)
    except Exception as e:
        res = 'raised %s: %s' % (type(e).__name__, str(e)[:90])
    finally:
        S.open_blend = orig; tempfile.tempdir = old
    left = sum(len(fs) + len(ds) for _, ds, fs in os.walk(P))
    under = all(s.startswith(P) for s in seen) and bool(seen)
    print('%-22s %-60s scratch_in_private=%s entries_left=%d' % (tag, res[:60], under, left))
    shutil.rmtree(P)
    return left

old = load(os.path.join(PROJ, 'work/gate_u3_gen.py.pre-sdna2'), 'gate_old')
new = load(os.path.join(U3, 'gate_u3_gen.py'), 'gate_new')
a = trial(old, [GEN, PROPS], 'OLD success')
b = trial(new, [GEN, PROPS], 'NEW success')
c = trial(old, [GEN, HALF], 'OLD truncated')
d = trial(new, [GEN, HALF], 'NEW truncated')
print('KNOWN-BAD', 'REPRODUCED' if a > 0 else 'NOT reproduced', '| FIX', 'HOLDS' if b == 0 and d == 0 else 'FAILS')
