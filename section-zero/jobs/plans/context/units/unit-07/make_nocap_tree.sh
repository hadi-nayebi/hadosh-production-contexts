#!/bin/bash
# Unit 7 v1: rebuild the nocap scratch tree in /tmp (wiped by VM restarts).
# A symlink copy of the staging measurement copy work/u04-staging/system. Only the skel-cap-* placeholder caption nodes are removed,
# from the 4 Unit 7 fragments (real-file copies). Scratch only, never staged.
# capture2.py is a local copy: normpath instead of resolve (so symlinked files are served), plus long timeouts for a loaded machine.
set -e
S=~/workspace/section-zero/polish/work/u04-staging/system
T=/tmp/u07/nocap/system
rm -rf /tmp/u07/nocap; mkdir -p /tmp/u07/nocap
cp -rs "$S" "$T"
for f in b066-071 b072-075a b076-080 b081-082d; do
  rm "$T/scenes/section-zero/$f.json"
  python3 - "$S/scenes/section-zero/$f.json" "$T/scenes/section-zero/$f.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1])); n = [0]
def strip(x):
    if isinstance(x, list):
        out = []
        for v in x:
            if isinstance(v, dict) and str(v.get('id', '')).startswith('skel-cap-'): n[0] += 1; continue
            out.append(strip(v))
        return out
    if isinstance(x, dict): return {k: strip(v) for k, v in x.items()}
    return x
json.dump(strip(d), open(sys.argv[2], 'w'), ensure_ascii=False)
print(sys.argv[1].split('/')[-1], 'removed', n[0])
EOF
done
rm "$T/capture/capture2.py"
python3 - "$S/capture/capture2.py" "$T/capture/capture2.py" <<'EOF'
import sys
s = open(sys.argv[1]).read()
s = s.replace("root = pathlib.Path(__file__).resolve().parent.parent", "root = pathlib.Path(os.path.normpath(os.path.abspath(__file__))).parent.parent")
s = s.replace("scene = pathlib.Path(a.scene).resolve()", "scene = pathlib.Path(os.path.normpath(os.path.abspath(a.scene)))")
s = s.replace("f = (root / path.lstrip('/')).resolve()", "f = pathlib.Path(os.path.normpath(root / path.lstrip('/')))")
s = s.replace("'--disable-gpu', '--autoplay-policy=no-user-gesture-required'])", "'--disable-gpu', '--autoplay-policy=no-user-gesture-required'], timeout=1800000)")
import re
s = re.sub(r"(page\.goto\([^\n]*timeout=)\d+", r"\g<1>1200000", s)
s = re.sub(r"(wait_for_function\([^\n]*timeout=)\d+", r"\g<1>3000000", s)
if 'import os' not in s and 'import os,' not in s: s = 'import os\n' + s
open(sys.argv[2], 'w').write(s)
EOF
grep -n "normpath\|timeout=" "$T/capture/capture2.py" | head
