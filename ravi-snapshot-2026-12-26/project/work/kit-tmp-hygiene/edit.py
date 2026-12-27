#!/usr/bin/env python3
"""KIT-TMP-HYGIENE edits: every listed scratch dir/file self-deleting.
Indent-wrap transforms assert the exact anchor lines before touching a file."""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def lines(p):
    return open(os.path.join(ROOT, p)).read().split('\n')

def save(p, ls):
    open(os.path.join(ROOT, p), 'w').write('\n'.join(ls))

def wrap(p, first, last, header, expect_first, expect_last):
    """Replace line `first` (1-based) with header, indent first+1..last by 4."""
    ls = lines(p)
    assert expect_first in ls[first-1], (p, first, ls[first-1])
    assert expect_last in ls[last-1], (p, last, ls[last-1])
    out = ls[:first-1] + header + [('    ' + l) if l.strip() else l for l in ls[first:last]] + ls[last:]
    save(p, out); print('wrapped', p, first, last)

def sub(p, old, new, count=1):
    s = open(os.path.join(ROOT, p)).read()
    assert s.count(old) == count, (p, s.count(old), old[:80])
    open(os.path.join(ROOT, p), 'w').write(s.replace(old, new)); print('sub', p)

# 1 kit/audio.py selftest 276..328
wrap('kit/audio.py', 276, 328,
     ["    with tempfile.TemporaryDirectory(prefix='audio-selftest-') as d:",
      "        rng = np.random.default_rng(3); ok = True"],
     'mkdtemp', 'AUDIO SELFTEST')
# 2 kit/film_frame.py __main__ 319..349
wrap('kit/film_frame.py', 319, 349,
     ["    with tempfile.TemporaryDirectory(prefix='film-frame-') as d:"],
     'mkdtemp', 'film_frame selftest PASS')
# 3 kit/selftest_loudness.py 23..43 (module level; sys.exit inside with still cleans)
wrap('kit/selftest_loudness.py', 23, 43,
     ["with tempfile.TemporaryDirectory(prefix='loudtest-') as d:"],
     'mkdtemp', 'sys.exit')
# 4 unit3-build/check_photo_reexpose.py selftest 313..388
wrap('unit3-build/check_photo_reexpose.py', 313, 388,
     ["    with tempfile.TemporaryDirectory(prefix='photo-reexpose-selftest-') as tmp:"],
     'mkdtemp', 'return 0 if ok_all')
# 5 draft/pin_compare.py main 63..123 (die() sys.exit inside with still cleans)
wrap('draft/pin_compare.py', 63, 123,
     ["    with tempfile.TemporaryDirectory(prefix='pin-compare-') as tmp:"],
     'mkdtemp', 'return 0')

# 6 kit/test_arrow_layer.py: write() takes the caller's TemporaryDirectory root
sub('kit/test_arrow_layer.py',
    """def write(fx, hub_fill=True):
    \"\"\"<tmp>/spec/*.json plus, like a real unit, <tmp>/spec-hub-fill.json beside the spec dir (finding 4: required).\"\"\"
    root = tempfile.mkdtemp(prefix='arrowlayer-')
    d = os.path.join(root, 'spec'); os.makedirs(d)""",
    """def write(fx, root, hub_fill=True):
    \"\"\"<root>/spec/*.json plus, like a real unit, <root>/spec-hub-fill.json beside the spec dir (finding 4: required).
    root is the caller's TemporaryDirectory: the scratch deletes itself, success or refusal.\"\"\"
    d = os.path.join(root, 'spec'); os.makedirs(d)""")
sub('kit/test_arrow_layer.py',
    "    return AL.plan_layer(write(fx))",
    "    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:\n        return AL.plan_layer(write(fx, root))")
sub('kit/test_arrow_layer.py',
    """    fx = fixture(); mut(fx); d = write(fx, hub_fill=False)
    json.dump({'hub': {'point': [HUB[0], HUB[1], z]}}, open(os.path.join(os.path.dirname(d), 'spec-hub-fill.json'), 'w'))
    return AL.plan_layer(d)""",
    """    fx = fixture(); mut(fx)
    with tempfile.TemporaryDirectory(prefix='arrowlayer-') as root:
        d = write(fx, root, hub_fill=False)
        json.dump({'hub': {'point': [HUB[0], HUB[1], z]}}, open(os.path.join(os.path.dirname(d), 'spec-hub-fill.json'), 'w'))
        return AL.plan_layer(d)""")
sub('kit/test_arrow_layer.py',
    """    root = tempfile.mkdtemp(prefix='al-unit-'); sd = os.path.join(root, 'spec'); os.makedirs(sd)
    for k, v in fx.items():
        json.dump(v, open(os.path.join(sd, k + '.json'), 'w'))
    json.dump({'hub': {'point': HUB}}, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
    return AL.plan_layer(sd)""",
    """    with tempfile.TemporaryDirectory(prefix='al-unit-') as root:
        sd = os.path.join(root, 'spec'); os.makedirs(sd)
        for k, v in fx.items():
            json.dump(v, open(os.path.join(sd, k + '.json'), 'w'))
        json.dump({'hub': {'point': HUB}}, open(os.path.join(root, 'spec-hub-fill.json'), 'w'))
        return AL.plan_layer(sd)""")

# 7 kit/selftest_builder_verify.py: spec_copy dirs registered for atexit removal
#    (callers hold the path across checks; atexit runs on success, FAIL exit and exception)
sub('kit/selftest_builder_verify.py',
    "import copy, json, os, sys, tempfile, types",
    "import atexit, copy, json, os, shutil, sys, tempfile, types")
sub('kit/selftest_builder_verify.py',
    """def spec_copy(mutate):
    \"\"\"Temp spec dir holding only the layers verify derivation reads, mutated.\"\"\"
    d = tempfile.mkdtemp(prefix='builder-verify-', dir=P('work'))""",
    """_SCRATCH = []
atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _SCRATCH])


def spec_copy(mutate):
    \"\"\"Temp spec dir holding only the layers verify derivation reads, mutated.
    Removed at exit (success, FAIL or exception) via _SCRATCH/atexit.\"\"\"
    d = tempfile.mkdtemp(prefix='builder-verify-', dir=P('work')); _SCRATCH.append(d)""")

# 8 check_skeleton.py x8 identical copies: error-path cleanup + PINS_FILE restore
for p in sorted(glob.glob(os.path.join(ROOT, 'unit3-build/spec*/check_skeleton.py'))):
    rel = os.path.relpath(p, ROOT)
    sub(rel,
        """        PINS_FILE = tf.name
        r = consumer_problems(spec); PINS_FILE = keep; os.unlink(tf.name)""",
        """        PINS_FILE = tf.name
        try:
            r = consumer_problems(spec)
        finally:
            PINS_FILE = keep; os.unlink(tf.name)""")
    sub(rel,
        """        PINS_FILE = tf.name
        r = provenance_problems(spec); PINS_FILE = keep; os.unlink(tf.name)""",
        """        PINS_FILE = tf.name
        try:
            r = provenance_problems(spec)
        finally:
            PINS_FILE = keep; os.unlink(tf.name)""")
    sub(rel,
        """    PINS_FILE = tf.name; r = check(_m, u2, man); PINS_FILE = keep; os.unlink(tf.name)""",
        """    PINS_FILE = tf.name
    try:
        r = check(_m, u2, man)
    finally:
        PINS_FILE = keep; os.unlink(tf.name)""")
print('ALL EDITS DONE')
