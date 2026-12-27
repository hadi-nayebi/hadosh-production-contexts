"""Mutation catalogue for KIT-BUILD-ARROWS-GRID-2: each mutant is a temp COPY of the work-copy arrow_layer.py (never a
live file); the suite must FAIL on every one (assert_all_fail). Run: python3 run_mutants.py"""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), 'kit')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
M = [
 ('more_items dropped', "LEADER_LISTS = ('items', 'more_items')", "LEADER_LISTS = ('items',)"),
 ('no material appended', "        for m in mats:\n            me.materials.append(m)", "        for m in mats:\n            pass"),
 ('flat shading', "            poly.use_smooth = sm", "            poly.use_smooth = False"),
 ('16 segments', "SEGMENTS = 24 ", "SEGMENTS = 16 "),
 ('grid uniform check removed', "            if any(abs(x - want) > 1e-6 * max(1.0, want) for x in s):", "            if False:"),
 ('hub fill optional again', "        raise LayerError('%s missing next to the spec dir", "        return\n        raise LayerError('%s missing next to the spec dir"),
 ('owner rule off', "    bad = material_owner_problems(out)\n", "    bad = []\n"),
 ('episodes ignored', "    episode_problems(arrows.get('overlap_episodes', None), out)\n", "\n"),
 ('extra placement ignored', "    if extra_pl:\n", "    if False:\n"),
 ('unknown keys ignored', "    unk = sorted(str(k) for k in d if k not in allowed)\n    if unk:", "    unk = []\n    if unk:"),
 ('preflight off', "    bad = []\n    for p in plan['arrows']:\n        for nm in p['material']['shaft'] + [p['material']['head']]:\n            try:", "    return []\n    bad = []\n    for p in plan['arrows']:\n        for nm in p['material']['shaft'] + [p['material']['head']]:\n            try:"),
 ('leader material not assigned', "        line.data.materials.append(mats[it['id']])", "        pass"),
 ('leader look verify off', "    bad = []\n    got = {}", "    return []\n    got = {}"),
 ('look verify off', "    want = mesh_look(p, which)\n    bad = []", "    want = mesh_look(p, which)\n    return []"),
 ('grey default', "    if m is None:\n        raise LayerError('%s: material missing", "    if m is None:\n        m = {'shaft': 'grey', 'head': 'grey'}\n    if m is None:\n        raise LayerError('%s: material missing"),
 ('cap shares ring', "    v = ring + [(p['head_len'], 0.0, 0.0)] + ring + [(0.0, 0.0, 0.0)]\n    apex, c0, cc = n, n + 1, 2 * n + 1\n    f = [(k, (k + 1) % n, apex) for k in range(n)] + [(c0 + (k + 1) % n, c0 + k, cc) for k in range(n)]",
  "    v = ring + [(p['head_len'], 0.0, 0.0)] + [(0.0, 0.0, 0.0)]\n    apex, cc = n, n + 1\n    f = [(k, (k + 1) % n, apex) for k in range(n)] + [((k + 1) % n, k, cc) for k in range(n)]"),
 ('band order reversed', "[b for b in range(B) for _ in range(n)] + [0, B - 1]", "[B - 1 - b for b in range(B) for _ in range(n)] + [B - 1, 0]"),
 ('leader colour accepted', "LEADER_ITEM_KEYS = {'id', 'from', 'to', 'radius', 'shadow', 'enter', 'material'}", "LEADER_ITEM_KEYS = {'id', 'from', 'to', 'radius', 'shadow', 'enter', 'material', 'colour'}"),
 ('ambiguous material accepted', "    if len(hit) > 1:\n        raise", "    if False:\n        raise"),
 ('grid level unchecked', "    if level > 1.0:", "    if False:"),
 ('pulse window unchecked', "        grid_occurrence({'grid': g})", "        pass"),
 ('defaults surface_z unchecked', "        if dsz is not None and abs(", "        if False and abs("),
]
def run(src_text):
    d = tempfile.mkdtemp(prefix='al2-mut-')
    for f in ('test_arrow_layer.py', 'arrow_seat.py'):
        shutil.copy(os.path.join(SRC, f), d)
    open(os.path.join(d, 'arrow_layer.py'), 'w').write(src_text)
    r = subprocess.run([sys.executable, os.path.join(d, 'test_arrow_layer.py')], env=dict(os.environ, SZ_ROOT=ROOT),
                       capture_output=True, text=True, timeout=120)
    shutil.rmtree(d, ignore_errors=True)
    return r.returncode, (r.stdout.strip().splitlines() or [''])[-1]
base = open(os.path.join(SRC, 'arrow_layer.py')).read()
rc, last = run(base)
print('BASELINE', rc, last); assert rc == 0
surv = []
for name, a, b in M:
    assert base.count(a) == 1, ('mutation anchor not unique/absent', name, base.count(a))
    rc, last = run(base.replace(a, b))
    print('%-32s rc=%d %s' % (name, rc, last))
    if rc == 0:
        surv.append(name)
print('MUTANTS %d, survivors %s' % (len(M), surv))
sys.exit(1 if surv else 0)
