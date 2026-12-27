import glob, os, sys
sys.path.insert(0, 'unit3-build/spec')
import check_skeleton as C
spec = C.load(); u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, '*.json')))
live = C.check(spec, u2, C.manifest_paths())
print('LIVE problems:', live)
try:
    names = [n for n, s in C.mutants(spec)]
    print('mutants enumerated:', len(names))
except Exception as e:
    print('MUTANTS CRASH:', type(e).__name__, e)
