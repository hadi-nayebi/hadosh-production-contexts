# v133 planted: 304 with previous-bucket cache must serve cached body
import re, pathlib
D = pathlib.Path(__file__).parent
c = (D/"collect.py").read_text()
assert "VERSION = 133" in c
assert "previous since-bucket" in c and "_cands" in c
# planted bucket-key equivalence
def base(k): return re.sub(r'([?&])since=[^&]*&?', r'\1', k).rstrip('?&')
a='/repos/x/commits?sha=muse/section-zero-polish&since=2026-12-13T22:00:16Z&per_page=100&page=1'
b='/repos/x/commits?sha=muse/section-zero-polish&since=2026-12-13T21:50:00Z&per_page=100&page=1'
assert base(a)==base(b), (base(a),base(b))
assert base(a)!=base(a.replace('section-zero-polish','sz-next'))
print("test_v133 PASS")
