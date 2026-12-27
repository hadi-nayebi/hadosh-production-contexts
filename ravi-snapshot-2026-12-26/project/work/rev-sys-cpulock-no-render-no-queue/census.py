"""Unseen-spelling census for REV-SYS-CPULOCK-NO-RENDER-NO-QUEUE.
Claimed enumeration: render flags -a/--render-anim/-f/--render-frame/
--render-frame= before --, exe basename exactly blender.
Counts live launch/skill/ops lines using combined/attached flag forms
(-ba, -f<digits>, --render-anim=) outside that set. Run from PROJ:
python3 work/rev-sys-cpulock-no-render-no-queue/census.py"""
import os, re
ROOTS = ['kit', 'draft',
         os.path.expanduser('~/workspace/custom-skills'),
         os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')]
PAT = re.compile(r'blender[^ ]* +-[a-z]*a\b|blender.*-f[0-9+]|--render-anim=')
hits = []
for root in ROOTS:
    for dp, dns, fns in os.walk(root):
        dns[:] = [x for x in dns if x not in ('__pycache__', '.git')]
        for fn in fns:
            if not fn.endswith(('.py', '.sh', '.md')) or 'test' in fn:
                continue
            p = os.path.join(dp, fn)
            try:
                for i, line in enumerate(open(p, errors='replace'), 1):
                    if PAT.search(line):
                        hits.append('%s:%d %s' % (p, i, line.strip()[:100]))
            except OSError:
                pass
for h in hits:
    print(h)
print('count_outside %d' % len(hits))
