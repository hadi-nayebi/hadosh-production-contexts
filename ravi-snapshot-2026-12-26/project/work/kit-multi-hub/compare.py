"""Compare two equiv.py output dirs after removing source line numbers from traceback 'where' entries
(code moving down the file is not a behaviour change). Prints IDENTICAL or each differing spec + first lines.
Usage (from PROJ): python3 work/kit-multi-hub/compare.py BEFORE AFTER"""
import json, os, re, sys, difflib
a, b = sys.argv[1], sys.argv[2]
def norm(p):
    s = open(p).read()
    return re.sub(r'(\.py):\d+ ', r'\1:N ', s).splitlines()
names = sorted(set(os.listdir(a)) | set(os.listdir(b)))
bad = 0
for n in names:
    pa, pb = os.path.join(a, n), os.path.join(b, n)
    if not (os.path.exists(pa) and os.path.exists(pb)):
        print('MISSING', n); bad += 1; continue
    la, lb = norm(pa), norm(pb)
    if la != lb:
        bad += 1
        print('DIFFERS', n); print('\n'.join(list(difflib.unified_diff(la, lb, lineterm='', n=1))[:40]))
    else:
        print('same', n, len(la), 'lines')
print('IDENTICAL' if not bad else 'DIFFERENT %d' % bad)
sys.exit(1 if bad else 0)
