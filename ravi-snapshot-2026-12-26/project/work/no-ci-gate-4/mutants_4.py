"""KIT-BUILD-NO-CI-GATE-4 mutants: each mutant weakens ONE round-4 check (input binding, GEN seal, trace, n_fails) in a temp copy of draft/film_gate.py; the
selftest's test_film_gate (incl. test_delivery_binding + test_required_built) must newly FAIL for every mutant.
Baseline = the unmutated copy in the same temp layout (its failure set is subtracted; expected: only the live-pin
check, since PROJECT differs in the temp layout). Usage: python3 work/no-ci-gate-4/mutants_4.py (under cpulock)."""
import importlib.util, io, os, shutil, sys, tempfile, contextlib

DRAFT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'draft')
DRAFT = os.path.realpath(DRAFT)
SRC = open(os.path.join(DRAFT, 'film_gate.py')).read()
MUTANTS = [
    ('pin without inputs_sha256 accepted', "    if isinstance(pin, dict) and 'inputs_sha256' not in pin:", "    if False:"),
    ('pin input shape not checked', "    why = inputs_shape_problem(pin)\n    if why:\n        return None, None, 'compare pin %s: %s' % (p, why)", "    why = None"),
    ('pinned input hashes not checked before run', "        why = inputs_problem(pin, 'after')\n        if why:\n            return _refuse(unit, chunk, name, why)", "        pass"),
    ('pinned input hashes not checked after run', "reason = (inputs_problem(pin, 'during the run, after') or trace_problem(tp, pin, pp)", "reason = (trace_problem(tp, pin, pp)"),
    ('trace not judged after run', "reason = (inputs_problem(pin, 'during the run, after') or trace_problem(tp, pin, pp)", "reason = (inputs_problem(pin, 'during the run, after')"),
    ('unpinned project read accepted', "            return 'compare read %s, which is not in the pin inputs_sha256", "            continue\n            return 'compare read %s, which is not in the pin inputs_sha256"),
    ('outside-project read accepted', "        return 'compare read %s, outside the project (cannot be pinned)' % rp", "        continue"),
    ('/dev/shm treated as system', "'/dev/zero', '/dev/tty', '/dev/pts', '/dev/fd'}))", "'/dev/zero', '/dev/tty', '/dev/pts', '/dev/fd', '/dev/shm'}))"),
    ('any gen.* in dump folder accepted', "        if rp == script or rp in pinned:", "        if rp == script or rp in pinned or os.path.basename(rp).startswith(pin['gen_label'] + '.'):"),
    ('process start accepted', "    if procs:\n        return 'compare started a process", "    if False:\n        return 'compare started a process"),
    ('missing trace accepted', "        return 'compare left no readable open-trace %s (%s): killed, os._exit or tracer bypassed'", "        return None\n        return 'compare left no readable open-trace %s (%s): killed, os._exit or tracer bypassed'"),
    ('n_fails type not checked', "    if type(pr.get('n_fails')) is not int or pr['n_fails'] != 0:", "    if pr.get('n_fails') not in (0, None):"),
    ('GEN seal not checked before run', "    why = gen_seal_problem(dd, pin['gen_label'], g)\n    if why:\n        return None, why", "    why = None"),
    ('GEN header without seal accepted', "    if not isinstance(fs, dict) or not fs or not _is_sha(h.get('head_sha256')):\n        return 'GEN dump header", "    if not isinstance(fs, dict) or not fs or not _is_sha(h.get('head_sha256')):\n        return None\n        return 'GEN dump header"),
    ('GEN seal names not matched', "    if set(fs) != want:", "    if False:"),
    ('GEN header content edit accepted', "    if h['head_sha256'] != head_digest(h):", "    if False:"),
    ('GEN data size vs shape not checked', "        if os.path.getsize(p) != n:", "        if False:"),
    ('trace may omit the compare script', "    if not any(isinstance(r, str) and os.path.realpath(r) == script for r in reads):", "    if False:"),
    ('read of a vanished file accepted', "            return 'compare read %s, which no longer exists", "            continue\n            return 'compare read %s, which no longer exists"),
    ('trace shape not checked', "    if set(t) != TRACE_KEYS or not all(", "    if False and not all("),
    ('deliver skips pinned input re-hash', "    why = inputs_problem(pin, 'after')\n    if why:\n        return why\n    dd = os.path.join(PROJECT, pin['dump_dir'])", "    dd = os.path.join(PROJECT, pin['dump_dir'])"),
    ('deliver skips GEN seal', "    why = gen_seal_problem(dd, pin['gen_label'], gh)\n    if why:\n        return why", "    why = None"),
    ('deliver skips recorded-inputs match', "    if c.get('inputs_sha256') != pin['inputs_sha256']:", "    if False:"),
    ('deliver skips tracer hash', "    if not os.path.isfile(TRACER) or c.get('tracer_sha256') != sha256(TRACER):", "    if False:"),
    ('deliver skips trace re-hash', "    if not os.path.isfile(tp) or sha256(tp) != c.get('trace_sha256'):", "    if False:"),
    ('deliver compare argv without tracer', "got[1:] == [TRACER, tp] + compare_argv(pin, pp))", "got[-len(compare_argv(pin, pp)):] == compare_argv(pin, pp))"),
    ('rc 0 without proof counts as PASS', "or (proof_problem(pp, pin, m) if rc == 0 else None))", "or None)"),
    ('proof verdict ignored', "    if pr.get('verdict') != 'PASS' or pr.get('fails'):", "    if False:"),
    ('deliver skips script-edited check', "    if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:\n        return 'compare script %s edited", "    if False:\n        return 'compare script %s edited"),
]


def run(src):
    tmp = tempfile.mkdtemp(prefix='mut4-')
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
