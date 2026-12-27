#!/usr/bin/env python3
"""Section Zero CI: one command runs every plain-Python self-test in parallel (SYS-CI-RUNNER, Dec 25 2026).

Practice: continuous integration - every change is verified by one automated, self-testing build that runs fast
and gates what comes next; a red build stops the line (Fowler, "Continuous Integration", martinfowler.com;
Humble & Farley, "Continuous Delivery": commit stage < ~10 min, fail fast, keep the build green).

Usage
  python3 kit/ci.py                 run suites kit + ops, write kit/ci-last.json, exit 1 on any FAIL.
                                    While a Blender render runs: SERIAL automatically, each check under
                                    render-slot/cpu.lock (one CPU-heavy worker process beside the render;
                                    nice does not protect the render on 1.5 cores - Dec 25 02:37, render
                                    8.5 -> 13 s/frame). --serial forces it, --parallel overrides (never
                                    while a render runs).
  python3 kit/ci.py --suite kit     only the kit suite (the one that gates Blender sessions)
  python3 kit/ci.py --list          list checks
  python3 kit/ci.py --require       exit 0 only if ci-last.json kit suite is PASS and nothing it vouches for
                                    changed since (SHA-256 of every kit/*.py, every script a check runs,
                                    and every local module those scripts statically import (parent
                                    __init__.py included), name literally to import_module/__import__,
                                    name as a .py path, or pass as a .py argv entry, transitively, must
                                    equal those recorded by that run; the
                                    project is not a git repo. Blender launchers call this; build_unit.py
                                    calls require_fresh())
Blender-only self-tests (import bpy: selftest.py, selftest_arrows/asset_place/eval_state/labels/origin_grid,
test_unit1_regression) are NOT here: they run inside the admitted Blender session, not in CI. They are named
in EXCLUDED below. Discovery recurses the declared roots (kit/, unit1-build/, unit2-build/,
origin-grid/stability/tests/, ops/ incl. ops/roles/; pruning backup_src/, scratch/, __pycache__/) and
fails CI loudly if any file matching test_*.py, *_test.py, selftest*.py or check_*.py there is neither in
CHECKS nor in EXCLUDED, so a test file under those roots and naming conventions cannot silently skip CI
(CI-CHECKS-COMPLETE-2, Dec 25 2026). Discovery follows symlinked directories with a cycle guard (each
real directory visited once per root; a file reached again through a link is not double-counted). Files
outside those roots, or named otherwise, are not discovered.
Freshness scope, exactly (CI-FRESHNESS-EDGES, -2, -3, Dec 25 2026): every kit/*.py; every .py
file named in a check's argv beyond argv[1], where an option-like entry (leading '-') splits at
the FIRST '=' (argparse semantics, so --opt=a=b.py names a=b.py) and a bare entry is a path as
written, never split (existing or MISSING under its own key); and the static local import closure
of every check script and argv .py file: AST import/from-import (parent-package __init__.py files
Python executes included), .py path literals naming an existing local file, and dynamic-import
calls in these spellings only -- bare import_module/__import__, any receiver's .import_module /
.__import__ attribute call, and aliases bound by `from importlib import import_module as X` or
`from builtins import __import__ as X` (collected file-wide; shadowing/reassignment is not
tracked, which can only hash extra) -- when the module name is a string literal (positional or
name=), the import_module package anchor is a string literal (positional or package=; no anchor
given resolves against the script's own package), and __import__'s level (5th positional or
level=) and fromlist entries (4th positional or fromlist=, tuple/list of string literals) are
literal; literal fromlist names hash as submodules, empty name with literal level > 0 hashes the
anchor package. NOT hashed, by stated boundary: computed names/anchors/levels/fromlist entries
(including concatenation, f-strings, starred args, and parameters supplied only via **kwargs),
assignment aliases (x = import_module), getattr/importlib.__dict__ lookups, code loaded by a
computed path, and non-Python inputs. A spelling inside the list above that is missed is a
defect; a spelling outside it is out of scope until this paragraph is widened with its proof.
"""
import ast, fnmatch, hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
AUDIO_PY = os.path.expanduser('~/workspace/tools/audioenv/bin/python3')
SCRATCH = os.path.join(ROOT, 'work', 'ci-scratch')          # never /tmp (shared 512 MB tmpfs)
LAST = os.path.join(KIT, 'ci-last.json')
PY = sys.executable if not sys.executable.endswith('blender') else 'python3'
CPU_LOCK = os.path.join(ROOT, 'render-slot', 'cpu.lock')


def blender_render_running():
    for pid in os.listdir('/proc'):
        if not pid.isdigit():
            continue
        try:
            cmd = open('/proc/%s/cmdline' % pid, 'rb').read().decode('utf-8', 'replace')
        except OSError:
            continue
        if 'blender' in cmd and (' -a' in cmd or 'render_full' in cmd or 'render' in cmd.split('--python')[-1]):
            return True
    return False

# (suite, name, cwd, argv, timeout_s)
CHECKS = [
    ('kit', 'build-checks',      ROOT, [PY, 'kit/selftest_checks.py'], 120),
    ('kit', 'encode-splice',     ROOT, [PY, 'kit/selftest_encode_splice.py'], 240),
    ('kit', 'eval-state-plain',  ROOT, [PY, 'kit/selftest_eval_state_plain.py'], 60),
    ('kit', 'grid-asset-pure',   ROOT, [PY, 'kit/selftest_grid_asset.py'], 60),
    ('kit', 'overlap-stable',    ROOT, [PY, 'kit/selftest_overlap_stable.py'], 180),
    ('kit', 'sparse-keys',       ROOT, [PY, 'kit/selftest_sparse_keys.py'], 60),
    ('kit', 'loudness',          ROOT, [AUDIO_PY, 'kit/selftest_loudness.py'], 120),
    ('kit', 'audio',             ROOT, [AUDIO_PY, 'kit/audio.py'], 120),
    ('kit', 'fades',             ROOT, [PY, 'kit/selftest_fades.py'], 180),
    ('kit', 'leader-fade',       ROOT, [PY, 'kit/selftest_leader_fade.py'], 60),
    ('kit', 'u2-check-fades',    ROOT, [PY, 'unit2-build/check_fades.py', '--selftest'], 180),
    ('kit', 'presence',          ROOT, [PY, 'kit/selftest_presence.py', '--old-dir', 'kit/selftest_fixtures/pre-presence'], 120),
    ('kit', 'compare-gen',       ROOT, [PY, 'unit1-build/selftest_compare_gen.py', os.path.join(SCRATCH, 'compare-%d' % os.getpid())], 600),
    ('kit', 'set-expose-compare', ROOT, [PY, 'unit1-build/test_set_expose_compare.py'], 60),
    ('kit', 'gate-motion-audit', os.path.join(ROOT, 'origin-grid', 'stability'), [PY, 'tests/test_motion_audit.py'], 300),
    ('kit', 'u2-export-fades',   ROOT, [PY, 'unit2-build/export_fades_input.py', '--selftest'], 120),
    ('kit', 'u2-check-dump',     ROOT, [PY, 'unit2-build/check_dump.py', '--selftest'], 60),
    ('kit', 'u2-look-auto',      ROOT, [PY, 'unit2-build/test_look_auto.py'], 60),
    ('kit', 'u2-set-link',       ROOT, [PY, 'unit2-build/check_set_link.py', '--selftest'], 60),
    ('kit', 'u2-preview',        ROOT, [PY, 'unit2-build/preview/selftest_preview.py'], 120),
    ('ops', 'drift',             OPS, [PY, 'test_drift.py'], 120),
    ('ops', 'redo-chain',        OPS, [PY, 'test_redo_chain.py'], 60),
    ('ops', 'constraint',        OPS, [PY, 'test_constraint.py'], 60),
    ('ops', 'rules-0155',        OPS, [PY, 'test_rules_0155.py'], 60),
    ('ops', 'method-panel',      OPS, [PY, 'test_method_panel.py'], 60),
    ('ops', 'focus',             OPS, [PY, 'test_focus.py'], 60),
    ('ops', 'strip-counter',     OPS, [PY, 'test_strip_counter.py'], 60),
    ('ops', 'headline-watchable', OPS, [PY, 'test_headline_watchable.py'], 60),
    ('ops', 'verdict-per-job',   OPS, [PY, 'test_verdict_per_job.py'], 60),
    ('ops', 'roles',             OPS, [PY, 'roles/test_roles.py'], 120),
    ('ops', 'roles-fix',         OPS, [PY, 'roles/test_roles_fix.py'], 120),
    ('ops', 'verdict-rereview',  OPS, [PY, 'test_verdict_rereview.py'], 60),
    ('ops', 'dash-problem-stale', OPS, [PY, 'test_dash_problem_stale.py'], 60),
    ('ops', 'rework-gate',       OPS, [PY, 'test_rework_gate.py'], 60),
]

# Test files deliberately NOT in CI, each with its reason. Discovery fails if a test file on disk is
# in neither CHECKS nor here, if an excluded file vanishes, or if a file is in both.
EXCLUDED = {
    'kit/selftest.py': 'imports bpy; runs in the admitted Blender session',
    'kit/selftest_arrows.py': 'imports bpy; runs in the admitted Blender session',
    'kit/selftest_asset_place.py': 'imports bpy; runs in the admitted Blender session',
    'kit/selftest_eval_state.py': 'imports bpy; runs in the admitted Blender session',
    'kit/selftest_labels.py': 'imports bpy; runs in the admitted Blender session',
    'kit/selftest_origin_grid.py': 'imports bpy; runs in the admitted Blender session',
    'kit/test_unit1_regression.py': 'imports bpy; runs in the admitted Blender session',
    'kit/check_set.py': 'imports bpy; admitted-session set proof, not a plain-Python test',
    'kit/check_expect.py': 'helper module, not a test; proven by kit/selftest_checks.py (build-checks check)',
    'origin-grid/stability/tests/test_eval_blender.py': 'imports bpy; runs in the admitted Blender session',
    'unit1-build/check_desk_words.py': 'imports bpy; admitted-session link proof, not a plain-Python test',
    'unit1-build/check_dictionary.py': 'imports bpy; admitted-session link proof, not a plain-Python test',
    'unit1-build/check_set_expose_render.py': 'imports bpy; admitted-session proof, not a plain-Python test',
}

# Naming conventions that mark a file as a test/check in this project: pytest's two (test_*.py,
# *_test.py; docs.pytest.org test discovery, which also recurses) plus this project's selftest*.py
# and check_*.py. Discovery always covers at least these, in every root; a root entry may add
# patterns, never narrow below them (REV-CI-CHECKS-COMPLETE: a top-level prefix scan of hand-listed
# dirs missed nested tests, *_test.py, and kit/check_*.py).
TEST_PATTERNS = ('test_*.py', '*_test.py', 'selftest*.py', 'check_*.py')
PRUNE_DIRS = {'backup_src', 'scratch', '__pycache__'}

# Declared discovery roots -> patterns (canonical for every root). ops/ recurses into roles/;
# origin-grid's declared root is stability/tests (the rest of origin-grid/ is held-unit work).
SCAN = {
    KIT: TEST_PATTERNS,
    os.path.join(ROOT, 'unit1-build'): TEST_PATTERNS,
    os.path.join(ROOT, 'unit2-build'): TEST_PATTERNS,
    os.path.join(ROOT, 'origin-grid', 'stability', 'tests'): TEST_PATTERNS,
    OPS: TEST_PATTERNS,
}


def script_key(path):
    """Stable record key for a file CI vouches for: project-relative, or ops/-prefixed for ops files."""
    path = os.path.abspath(path)
    if path.startswith(OPS + os.sep):
        return 'ops/' + os.path.relpath(path, OPS)
    return os.path.relpath(path, ROOT)


def check_scripts(checks=None):
    """{key: abspath} of every script a check runs (argv[1] resolved against its cwd)."""
    out = {}
    for suite, name, cwd, argv, to in (checks or CHECKS):
        p = os.path.abspath(os.path.join(cwd, argv[1]))
        out[script_key(p)] = p
    return out


def _scan_entries(scan):
    """Normalise scan to [(root, patterns)]: dict, or iterable of roots / (root, patterns) pairs.
    Patterns are unioned with TEST_PATTERNS (legacy bare prefixes like 'test_' become 'test_*.py'),
    so a root can add conventions but never narrow below the canonical four."""
    items = scan.items() if isinstance(scan, dict) else scan
    out = []
    for it in items:
        root, pats = (it, ()) if isinstance(it, str) else (it[0], it[1] if len(it) > 1 else ())
        eff = set(TEST_PATTERNS)
        for p in pats or ():
            eff.add(p if '*' in p else p + '*.py')
        out.append((root, tuple(sorted(eff))))
    return out


def discovery_problems(scan=None, checks=None, excluded=None):
    """Every test file under the declared roots (recursive, PRUNE_DIRS pruned, TEST_PATTERNS
    conventions) must be listed in CHECKS or named in EXCLUDED, and vice versa: an excluded file
    that vanishes (stale exclusion) or a file in both also fails."""
    listed = set(check_scripts(checks))
    excluded = EXCLUDED if excluded is None else excluded
    problems = []
    for key in sorted(set(listed) & set(excluded)):
        problems.append('%s is in both CHECKS and EXCLUDED' % key)
    for key, p in sorted(check_scripts(checks).items()):
        if not os.path.exists(p):
            problems.append('CHECKS script missing on disk: %s' % key)
    seen, seen_real = set(), set()
    for d, patterns in _scan_entries(SCAN if scan is None else scan):
        if not os.path.isdir(d):
            problems.append('discovery scan dir missing: %s' % d)
            continue
        # follow symlinked dirs (a test under one must not skip CI), cycle-guarded: each real
        # directory is entered once per root, so a link back to an ancestor terminates
        visited = {os.path.realpath(d)}
        for dirpath, dirnames, filenames in os.walk(d, followlinks=True):
            keep = []
            # real dirs before links, so a link to a dir inside the root is the duplicate pruned,
            # never the real path a CHECKS/EXCLUDED key names
            for x in sorted(dirnames, key=lambda x: (os.path.islink(os.path.join(dirpath, x)), x)):
                if x in PRUNE_DIRS:
                    continue
                real = os.path.realpath(os.path.join(dirpath, x))
                if real in visited:
                    continue
                visited.add(real); keep.append(x)
            dirnames[:] = keep
            for f in sorted(filenames):
                if any(fnmatch.fnmatch(f, p) for p in patterns):
                    path = os.path.join(dirpath, f)
                    key = script_key(path)
                    if key in seen or os.path.realpath(path) in seen_real:
                        continue
                    seen.add(key); seen_real.add(os.path.realpath(path))
                    if key not in listed and key not in excluded:
                        problems.append('test file not in CHECKS or EXCLUDED: %s' % key)
    for key in sorted(set(excluded) - seen):
        problems.append('EXCLUDED file no longer on disk (stale exclusion): %s' % key)
    return problems


def _local(path):
    """True if path is an existing file. Callers only probe candidate paths under the script's own
    search dirs (or a .py literal the script names), so stdlib/third-party modules never match."""
    return os.path.isfile(path)


def _search_dirs(script, cwd):
    """Dirs a script's imports can resolve from, script dir first (as CPython puts it on sys.path),
    then ancestors up to the project/ops root (tests/ importing ../motion_audit), cwd, kit, root, ops."""
    dirs, d = [], os.path.dirname(os.path.abspath(script))
    while True:
        dirs.append(d)
        if d in (ROOT, OPS) or os.path.dirname(d) == d:
            break
        d = os.path.dirname(d)
    for extra in (cwd, KIT, ROOT, OPS, os.path.join(OPS, 'roles')):
        if extra and extra not in dirs:
            dirs.append(extra)
    return dirs


def _resolve_module(dotted, dirs):
    """First local file for a dotted module name under dirs, or None (stdlib/third-party)."""
    files = _resolve_module_files(dotted, dirs)
    return max(files, key=len) if files else None


def _resolve_module_files(dotted, dirs):
    """Every local file Python executes for a dotted module name under dirs (first dir that
    resolves, script-dir-first): the module/package file plus each parent package's
    __init__.py, which the import system runs before the submodule (docs.python.org
    reference/import: parent packages are initialised first). `import pkg.sub` hashing only
    pkg/sub.py vouched for a pkg/__init__.py that could change (REV-CI-CHECKS-COMPLETE-2)."""
    parts = dotted.split('.')
    for d in dirs:
        # package (__init__.py) before same-name module: CPython's FileFinder executes
        # pkg/sub/__init__.py over pkg/sub.py when both exist (measured, EDGES-3 probe)
        for cand in (os.path.join(d, *parts, '__init__.py'),
                     os.path.join(d, *parts) + '.py'):
            if _local(cand):
                out = {os.path.abspath(cand)}
                for i in range(1, len(parts)):
                    init = os.path.join(d, *parts[:i], '__init__.py')
                    if _local(init):
                        out.add(os.path.abspath(init))
                return out
    return set()


def _literal_str(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _dotted_ok(name):
    return bool(name) and all(part.isidentifier() for part in name.split('.'))


def _dynamic_import(node, aliases=None):
    """(kind, name, package, level, fromlist) of a literal dynamic-import call, or None.

    kind is 'import_module' or '__import__'. Spellings hashed are exactly the module
    docstring's freshness boundary: bare import_module/__import__, any receiver's
    .import_module/.__import__, and file-wide aliases from
    `from importlib import import_module as X` / `from builtins import __import__ as X`
    (aliases={'import_module': {names}, '__import__': {names}}). name must be a string
    literal (positional or name=); a computed name returns None. package (import_module
    anchor) is '' when not given, the literal anchor, or None when present-but-computed
    (incl. explicit None/'', or supplied only via **kwargs/starred args). level
    (__import__ 5th positional or level=) is 0 when not given, the literal int, or None
    when computed. fromlist is the tuple of literal dotted-identifier entries of a
    tuple/list literal (4th positional or fromlist=; '*' and computed entries skipped).
    REV-CI-FRESHNESS-EDGES-2: level/fromlist/empty-name and the aliased spelling were
    inside the claimed scope and missed; close the class, state the boundary."""
    if not isinstance(node, ast.Call):
        return None
    aliases = aliases or {}
    f = node.func
    kind = None
    if isinstance(f, ast.Name):
        if f.id == '__import__' or f.id in aliases.get('__import__', ()):
            kind = '__import__'
        elif f.id == 'import_module' or f.id in aliases.get('import_module', ()):
            kind = 'import_module'
    elif isinstance(f, ast.Attribute) and f.attr in ('import_module', '__import__'):
        kind = f.attr
    if kind is None:
        return None
    kw = {k.arg: k.value for k in node.keywords if k.arg}
    hidden = any(k.arg is None for k in node.keywords) or \
        any(isinstance(a, ast.Starred) for a in node.args)
    name_node = node.args[0] if node.args and not isinstance(node.args[0], ast.Starred) \
        else kw.get('name')
    name = _literal_str(name_node)
    if name is None:
        return None
    if kind == 'import_module':
        rest = name.lstrip('.')
        if not name or (rest and not _dotted_ok(rest)):
            return None
        if len(node.args) > 1 and not isinstance(node.args[1], ast.Starred):
            package = _literal_str(node.args[1]) or None
        elif 'package' in kw:
            package = _literal_str(kw['package']) or None
        elif hidden:
            package = None      # anchor may hide in **kwargs/starred: computed, not guessed
        else:
            package = ''        # not given: script's own package (see _script_inputs)
        return kind, name, package, 0, ()
    # __import__: leading dots / empty-at-level-0 raise ValueError, nothing executes
    if name and not _dotted_ok(name):
        return None
    if len(node.args) > 4 and not isinstance(node.args[4], ast.Starred):
        level_node = node.args[4]
    elif 'level' in kw:
        level_node = kw['level']
    elif hidden:
        level_node = 'computed'
    else:
        level_node = None
    if level_node is None:
        level = 0
    elif isinstance(level_node, ast.Constant) and isinstance(level_node.value, int):
        level = int(level_node.value)
        if level < 0:
            return None
    else:
        level = None            # computed level: resolution unknown, not guessed
    if not name and not level:
        return None
    if len(node.args) > 3 and not isinstance(node.args[3], ast.Starred):
        fl_node = node.args[3]
    else:
        fl_node = kw.get('fromlist')
    fromlist = ()
    if isinstance(fl_node, (ast.Tuple, ast.List)):
        fromlist = tuple(e.value for e in fl_node.elts
                         if isinstance(e, ast.Constant) and isinstance(e.value, str)
                         and _dotted_ok(e.value))
    return kind, name, '', level, fromlist


def _dynamic_import_name(node, aliases=None):
    """(name, package) of a literal dynamic-import call, or None (compat wrapper)."""
    got = _dynamic_import(node, aliases)
    return (got[1], got[2]) if got else None


def _anchor_inits(anchor_dir):
    """__init__.py files of anchor_dir and its ancestors (the package chain Python
    executes; a namespace-package dir has none, its regular-package parents still run).
    Extra ancestors can only hash extra, never miss an executed __init__."""
    out, d = set(), os.path.abspath(anchor_dir)
    while True:
        init = os.path.join(d, '__init__.py')
        if _local(init):
            out.add(init)
        if d in (ROOT, OPS) or os.path.dirname(d) == d:
            return out
        d = os.path.dirname(d)


def _script_inputs(script, cwd):
    """Local files one script statically pulls in: AST import/from-import targets (parent-package
    __init__.py files included) resolved against _search_dirs, literal import_module/__import__
    module names resolved the same way, plus string literals ending .py that name an existing
    local file (dynamic loads like spec_from_file_location / SourceFileLoader)."""
    try:
        tree = ast.parse(open(script, encoding='utf-8', errors='replace').read())
    except (OSError, SyntaxError):
        return set()          # the script itself is hashed; a syntax error fails its check anyway
    dirs = _search_dirs(script, cwd)
    out = set()
    # file-wide dynamic-import aliases (boundary in module docstring; shadowing not
    # tracked, which can only hash extra): from importlib import import_module as X,
    # from builtins import __import__ as X
    aliases = {'import_module': set(), '__import__': set()}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and not node.level and \
                node.module in ('importlib', 'builtins'):
            for a in node.names:
                if a.name in aliases:
                    aliases[a.name].add(a.asname or a.name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ''
            if node.level:    # relative: resolve from the script's package dir upward
                pkg = os.path.dirname(os.path.abspath(script))
                for _ in range(node.level - 1):
                    pkg = os.path.dirname(pkg)
                # the anchor package's own __init__.py (and its package parents) execute too
                d = pkg
                while _local(os.path.join(d, '__init__.py')):
                    out.add(os.path.abspath(os.path.join(d, '__init__.py')))
                    if os.path.dirname(d) == d:
                        break
                    d = os.path.dirname(d)
                for a in node.names:
                    for dotted in ([base + '.' + a.name] if base else []) + ([base] if base else [a.name]):
                        out |= _resolve_module_files(dotted, [pkg])
                continue
            names = ([base] if base else []) + [base + '.' + a.name for a in node.names if base]
        elif _dynamic_import(node, aliases):
            kind, name, package, level, fromlist = _dynamic_import(node, aliases)
            script_dir = os.path.dirname(os.path.abspath(script))
            if kind == '__import__' and level is None:
                pass            # computed level: outside the stated boundary, not guessed
            elif kind == '__import__' and level:
                # literal level: 1 = script's package dir, each extra level climbs one
                # (docs.python.org __import__: positive level is the relative spelling)
                pkg = script_dir
                for _ in range(min(level - 1, pkg.count(os.sep))):
                    pkg = os.path.dirname(pkg)
                out |= _anchor_inits(pkg)
                if name:
                    out |= _resolve_module_files(name, [pkg])
                    for entry in fromlist:      # literal fromlist = submodule inputs
                        out |= _resolve_module_files(name + '.' + entry, [pkg])
                else:                           # empty name + level: the anchor package
                    for entry in fromlist:
                        out |= _resolve_module_files(entry, [pkg])
            elif name.startswith('.') and package:
                # import_module('.sub', 'pkg') / package='pkg': anchor is the package the
                # relative name resolves against; extra leading dots climb its parents
                dots = len(name) - len(name.lstrip('.'))
                base = package.split('.')
                if dots > 1:
                    base = base[:-(dots - 1)] if dots - 1 < len(base) else []
                dotted = '.'.join(base + ([name.lstrip('.')] if name.lstrip('.') else []))
                out |= _resolve_module_files(dotted, dirs) if dotted else set()
            elif name.startswith('.') and package == '':
                # no anchor given: relative to the script's own package
                pkg = script_dir
                for _ in range(len(name) - len(name.lstrip('.')) - 1):
                    pkg = os.path.dirname(pkg)
                out |= _resolve_module_files(name.lstrip('.'), [pkg]) if name.lstrip('.') else set()
                out |= _anchor_inits(pkg)
            elif not name.startswith('.'):
                out |= _resolve_module_files(name, dirs)
                for entry in fromlist:          # __import__('pkg', ..., ('sub',), 0)
                    out |= _resolve_module_files(name + '.' + entry, dirs)
            # relative name with a computed anchor: outside the literal scope, not guessed
            continue
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith('.py'):
            lit = os.path.expanduser(node.value)
            for cand in ([lit] if os.path.isabs(lit) else
                         [os.path.join(d, lit) for d in dirs]):
                if _local(cand):
                    out.add(os.path.abspath(cand))
                    break
            continue
        else:
            continue
        for dotted in names:
            out |= _resolve_module_files(dotted, dirs)
    return out


def _argv_py_paths(argv, cwd):
    """Abspaths of .py files named in argv beyond argv[1], bare ('helper.py') or as an
    option value ('--opt=helper.py'): both spellings name the same input, so both hash the
    real file (REV-CI-FRESHNESS-EDGES: the --opt= form was recorded MISSING under a bogus
    '--opt=helper.py' key, stable forever, so editing the real file never tripped --require).
    An option-like entry (leading '-') splits at the FIRST '=' (argparse semantics: the
    rest is the value, '=' included, so --opt=a=b.py names a=b.py); a bare entry is a path
    as written, never split, existing or MISSING under its own key (REV-CI-FRESHNESS-
    EDGES-2: rsplit hashed b.py / 1/helper.py, a wrong existing file that looks handled)."""
    out = []
    for a in argv[2:]:
        if not isinstance(a, str) or not a.endswith('.py'):
            continue
        cand = a.split('=', 1)[1] if a.startswith('-') and '=' in a else a
        if cand:
            out.append(os.path.abspath(os.path.join(cwd, os.path.expanduser(cand))))
    return out


def check_argv_py(checks=None):
    """{key: abspath} of .py files a check names in argv beyond argv[1] (resolved against its
    cwd): a script handed to the check as an argument is an input it can execute/load, so it is
    hashed like the check script (REV-CI-CHECKS-COMPLETE-2 flag 3)."""
    out = {}
    for suite, name, cwd, argv, to in (checks or CHECKS):
        for p in _argv_py_paths(argv, cwd):
            out[script_key(p)] = p
    return out


def check_inputs(checks=None):
    """{key: abspath} of every local file a check executes: its script, any .py argv entry, plus
    the transitive static import closure of both (Bazel input-hash principle: hash what can change
    the output). Editing a helper a check imports after a green run trips --require
    (REV-CI-CHECKS-COMPLETE defect 2)."""
    out, queue = {}, []
    for suite, name, cwd, argv, to in (checks or CHECKS):
        p = os.path.abspath(os.path.join(cwd, argv[1]))
        queue.append((p, cwd))
        for p in _argv_py_paths(argv, cwd):
            queue.append((p, cwd))
    done = set()
    while queue:
        p, cwd = queue.pop()
        if p in done or not os.path.isfile(p):
            continue
        done.add(p)
        out[script_key(p)] = p
        for dep in _script_inputs(p, cwd):
            if dep not in done:
                queue.append((dep, cwd))
    return out


def kit_newest():
    """Newest mtime over kit/*.py (the code CI vouches for)."""
    fs = [os.path.join(KIT, f) for f in os.listdir(KIT) if f.endswith('.py')]
    newest = max(fs, key=os.path.getmtime)
    return os.path.getmtime(newest), os.path.basename(newest)


def _sha256(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def kit_hashes(kit_dir=KIT):
    """SHA-256 of every kit/*.py. The project is not a git repo, so freshness is content, not mtime or git."""
    return {script_key(os.path.join(kit_dir, f)): _sha256(os.path.join(kit_dir, f))
            for f in sorted(os.listdir(kit_dir)) if f.endswith('.py')}


def freshness_hashes(checks=None, kit_dir=KIT):
    """SHA-256 of everything a CI PASS vouches for: every kit/*.py plus every local file a check
    executes (check script + transitive static import closure, wherever it lives). Editing any of
    them after a green run must trip the gate (CI-CHECKS-COMPLETE, -2)."""
    out = kit_hashes(kit_dir)
    for key, p in sorted(check_inputs(checks).items()):
        out[key] = _sha256(p) if os.path.exists(p) else 'MISSING'
    # a check script (or .py argv entry) missing on disk must still appear (as MISSING),
    # not vanish from the record
    for key, p in sorted({**check_scripts(checks), **check_argv_py(checks)}.items()):
        if key not in out:
            out[key] = 'MISSING'
    return out


def run_one(c, jobs_env, serial=False):
    suite, name, cwd, argv, to = c
    t0 = time.time()
    try:
        wrap = ['flock', CPU_LOCK, 'nice', '-n', '15'] if serial else ['nice', '-n', '15']
        p = subprocess.run(wrap + argv, cwd=cwd, capture_output=True, text=True, timeout=to,
                           env=jobs_env)
        rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as e:
        rc, out = 124, 'TIMEOUT after %ds\n%s' % (to, (e.stdout or b'')[-2000:] if isinstance(e.stdout, bytes) else (e.stdout or ''))
    except FileNotFoundError as e:
        rc, out = 127, str(e)
    tail = [l for l in out.strip().splitlines() if l.strip()][-6:]
    return dict(suite=suite, name=name, verdict='PASS' if rc == 0 else 'FAIL', rc=rc,
                seconds=round(time.time() - t0, 1), tail=tail, cmd=' '.join(argv), cwd=cwd)


def run(suites=('kit', 'ops'), workers=3, checks=None, serial=None):
    os.makedirs(SCRATCH, exist_ok=True)
    sel = [c for c in (checks or CHECKS) if c[0] in suites]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', TMPDIR=SCRATCH)
    start_mtime, start_newest = kit_newest()
    start_hashes = freshness_hashes()
    problems = discovery_problems()
    t0 = time.time()
    # longest first so the wall time is ~ the slowest check, not their sum
    sel.sort(key=lambda c: -c[4])
    if serial is None:
        serial = blender_render_running()
    if serial:
        print('CI SERIAL: blender render running (or forced) - one check at a time under render-slot/cpu.lock')
        res = [run_one(c, env, serial=True) for c in sel]
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            res = list(ex.map(lambda c: run_one(c, env), sel))
    res.sort(key=lambda r: (r['suite'], r['name']))
    end_hashes = freshness_hashes()
    per = {s: ('PASS' if all(r['verdict'] == 'PASS' for r in res if r['suite'] == s) else 'FAIL')
           for s in suites}
    rep = dict(serial=serial, verdict='PASS' if all(v == 'PASS' for v in per.values()) else 'FAIL', suites=per,
               started=t0, finished=time.time(), wall_s=round(time.time() - t0, 1),
               started_local=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0)),
               kit_newest_mtime_at_start=start_mtime, kit_newest_file=start_newest,
               kit_sha256=start_hashes,
               kit_changed_during_run=sorted(f for f in set(start_hashes) | set(end_hashes)
                                             if start_hashes.get(f) != end_hashes.get(f)),
               passed=sum(r['verdict'] == 'PASS' for r in res), total=len(res), results=res,
               discovery_problems=problems)
    if rep['kit_changed_during_run']:      # an edit mid-run means CI did not test the code now on disk
        rep['verdict'] = 'FAIL'
        per['kit'] = 'FAIL'
    if problems:                           # a test file CI does not run: the PASS would vouch for less than claimed
        rep['verdict'] = 'FAIL'
        for s in per:
            per[s] = 'FAIL'
    return rep


def write_last(rep, path=LAST):
    prev = {}
    if os.path.exists(path):
        try:
            prev = json.load(open(path))
        except Exception:
            prev = {}
    # keep the last known kit-suite result if this run did not include the kit suite
    if 'kit' not in rep['suites'] and prev.get('kit'):
        rep['kit'] = prev['kit']
    elif 'kit' in rep['suites']:
        rep['kit'] = dict(verdict=rep['suites']['kit'], finished=rep['finished'],
                          kit_newest_mtime_at_start=rep['kit_newest_mtime_at_start'], kit_sha256=rep['kit_sha256'])
    tmp = path + '.tmp'
    json.dump(rep, open(tmp, 'w'), indent=1)
    os.replace(tmp, path)


def check_fresh(path=LAST, kit_dir=KIT, hashes=None, problems=None):
    """(ok, reason). OK only if the kit suite passed, nothing freshness_hashes() covers (kit/*.py,
    check scripts, their transitive local imports) changed since that run started, and every test
    file under the discovery roots is still listed or excluded."""
    if not os.path.exists(path):
        return False, 'no ci-last.json - run: python3 kit/ci.py'
    try:
        rep = json.load(open(path))
    except Exception as e:
        return False, 'ci-last.json unreadable (%s)' % e
    k = rep.get('kit') or {}
    if k.get('verdict') != 'PASS':
        return False, 'last kit CI verdict is %s - fix the failing check first' % k.get('verdict')
    if not k.get('kit_sha256'):
        return False, 'ci-last.json has no kit SHA-256 list - rerun python3 kit/ci.py'
    now = freshness_hashes(kit_dir=kit_dir) if hashes is None else hashes
    changed = sorted(f for f in set(now) | set(k['kit_sha256']) if now.get(f) != k['kit_sha256'].get(f))
    if changed:
        return False, 'code CI vouches for changed since last CI PASS (SHA-256): %s - rerun python3 kit/ci.py' % ', '.join(changed[:8])
    problems = discovery_problems() if problems is None else problems
    if problems:
        return False, 'test discovery: %s - rerun python3 kit/ci.py' % '; '.join(problems[:4])
    return True, 'kit CI PASS, fresh'


def require_fresh(path=LAST):
    ok, why = check_fresh(path)
    if not ok:
        raise SystemExit('CI GATE REFUSED: ' + why)
    print('CI GATE OK:', why)


def main(a):
    if '--list' in a:
        for c in CHECKS:
            print(c[0], c[1], ' '.join(c[3]))
        return 0
    if '--require' in a:
        ok, why = check_fresh()
        print(('CI GATE OK: ' if ok else 'CI GATE REFUSED: ') + why)
        return 0 if ok else 1
    suites = tuple(a[a.index('--suite') + 1].split(',')) if '--suite' in a else ('kit', 'ops')
    rep = run(suites, serial=True if '--serial' in a else (False if '--parallel' in a else None))
    for r in rep['results']:
        print('%-4s %-4s %-20s %6.1fs  %s' % (r['verdict'], r['suite'], r['name'], r['seconds'],
                                             '' if r['verdict'] == 'PASS' else (r['tail'][-1] if r['tail'] else '')))
    for s, v in rep['suites'].items():
        print('SUITE %s %s' % (s, v))
    if rep['kit_changed_during_run']:
        print('FAIL: code CI vouches for changed during the run (%s) - rerun' % ', '.join(rep['kit_changed_during_run']))
    for p in rep.get('discovery_problems') or []:
        print('FAIL discovery:', p)
    print('CI %s %d/%d wall %.1fs' % (rep['verdict'], rep['passed'], rep['total'], rep['wall_s']))
    write_last(rep)
    return 0 if rep['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
