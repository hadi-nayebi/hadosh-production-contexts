"""KIT-BUILD-NO-CI-GATE-3 mutants: each mutant weakens ONE round-3 check in a temp copy of draft/film_gate.py; the
selftest's test_film_gate (incl. test_delivery_binding + test_required_built) must newly FAIL for every mutant.
Baseline = the unmutated copy in the same temp layout (its failure set is subtracted; expected: only the live-pin
check, since PROJECT differs in the temp layout). Usage: python3 work/no-ci-gate-3/mutants_3.py (under cpulock)."""
import importlib.util, io, os, shutil, sys, tempfile, contextlib

DRAFT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'draft')
DRAFT = os.path.realpath(DRAFT)
SRC = open(os.path.join(DRAFT, 'film_gate.py')).read()
MUTANTS = [
    ('required check accepts a caller command', "if name in REQUIRED and cmd:", "if False and cmd:"),
    ('draft-frames argv drops --blend', "'--blend', m['blend']], None", "], None"),
    ('deliver skips draft-frames argv rebuild', "got[1:] == want)", "True)"),
    ('pin allows any option (--selftest/--help)', "if x.startswith('-') and x not in PIN_FLAGS:", "if False:"),
    ('pin allows unknown placeholder', "if '{' in x and x not in PIN_PLACEHOLDERS:", "if False:"),
    ('pin allows gen label == ref label', "if pin['gen_label'] == pin['ref_label']:", "if False:"),
    ('GEN dump blend not tied to chunk manifest', "if gs[0] != m['blend_sha256']:", "if False:"),
    ('reference not checked against pin', "if rs[0] != pin['ref_source_sha256'] or rs[1] != pin['ref_source_sha256']:", "if False:"),
    ('dump frame coverage not checked', "if not _covers(h.get('frames'), m['start'], m['end']):", "if False:"),
    ('script sha not checked before run', "if sha256(script) != pin['script_sha256']:", "if False:"),
    ('proof verdict ignored', "if pr.get('verdict') != 'PASS' or", "if False and"),
    ('proof frame coverage ignored', "if not _covers(pr.get('frames'), m['start'], m['end']):", "if False:"),
    ('deliver skips compare argv check', "got[1:] == compare_argv(pin, pp))", "True)"),
    ('deliver skips proof re-hash', "sha256(pp) != c.get('proof_sha256'):", "False:"),
    ('any compare_*.py accepted (compare_extras2)', "COMPARE_PREFIX, COMPARE_SUFFIX = 'compare_gen_', '.py'", "COMPARE_PREFIX, COMPARE_SUFFIX = 'compare_', '.py'"),
    ('dump change during run ignored', "elif dump_files(dd, pin['gen_label']) != facts['gen_files_sha256'] or dump_files(dd, pin['ref_label']) != facts['ref_files_sha256']:", "elif False:"),
    ('reference dump file hashes ignored', "if rf != pin['ref_files_sha256']:", "if False:"),
    ('manifest naming another chunk accepted', "if m['unit'] != unit or m['chunk'] != chunk:", "if False:"),
    ('chunk drawn from reference accepted', "if m['blend_sha256'] == pin['ref_source_sha256']:", "if False:"),
    ('deliver skips script-edited check', "    if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:\n        return 'compare script %s edited", "    if False:\n        return 'compare script %s edited"),
    ('deliver skips judged-blend check', "if c.get('gen_source_sha256') != m['blend_sha256']:", "if False:"),
    ('deliver skips pin-changed check', "if c.get('pin_sha256') != pin_sha:", "if False:"),
    ('rc 0 without proof counts as PASS', "reason = proof_problem(os.path.join(folder, PROOF), pin, m) if rc == 0 else None", "reason = None"),
    ('pin symlinked/other-unit script accepted', "if not (m.isdigit() and real and os.path.dirname(real) == want_dir and", "if not (m.isdigit() and"),
]


def run(src):
    tmp = tempfile.mkdtemp(prefix='mut3-')
    here = os.path.join(tmp, 'draft')
    os.makedirs(here)
    for f in os.listdir(DRAFT):
        if f not in ('film_gate.py', '__pycache__', 'u2'):
            os.symlink(os.path.join(DRAFT, f), os.path.join(here, f))
    os.makedirs(os.path.join(here, 'u2'))
    shutil.copy(os.path.join(DRAFT, 'u2', 'compare.json'), os.path.join(here, 'u2', 'compare.json'))
    open(os.path.join(here, 'film_gate.py'), 'w').write(src)
    sys.path.insert(0, DRAFT)
    spec = importlib.util.spec_from_file_location('st_mut', os.path.join(DRAFT, 'selftest_draft.py'))
    ST = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(ST)
        ST.HERE = here
        ST.D.DEFAULT_STEP = 3
        try:
            ST.test_film_gate(tmp)
        except Exception as e:  # a crash counts as killed
            ST.RES.append(('crash: %r' % e, False, ''))
    shutil.rmtree(tmp, ignore_errors=True)
    return {r[0] for r in ST.RES if not r[1]}, len(ST.RES)


base, n = run(SRC)
print('baseline: %d checks, %d fail in temp layout: %s' % (n, len(base), sorted(base)))
killed = 0
ONLY = set(sys.argv[1:])
for name, old, new in [m for m in MUTANTS if not ONLY or m[0] in ONLY]:
    assert SRC.count(old) == 1, ('mutant anchor not unique/found', name, SRC.count(old))
    fails, _ = run(SRC.replace(old, new))
    extra = sorted(fails - base)
    killed += bool(extra)
    print('MUTANT %-45s %s  %s' % (name, 'KILLED' if extra else 'SURVIVED', (extra[0][:110] if extra else '')))
RUN = [m for m in MUTANTS if not ONLY or m[0] in ONLY]
print("MUTANTS KILLED %d/%d" % (killed, len(RUN)))
sys.exit(0 if killed == len(RUN) else 1)
