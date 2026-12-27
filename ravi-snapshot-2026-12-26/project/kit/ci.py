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
  python3 kit/ci.py --tier film     only the film-tier checks (see kit/CI-TIERS.md)
  python3 kit/ci.py --list          list checks
  python3 kit/ci.py --help          usage; unknown options are refused by name, exit 2, no run starts
                                    (SYS-CI-ARGS-STRICT, Dec 26 2026)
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
assignment aliases (x = import_module), getattr/importlib.__dict__ lookups, and code loaded by a
computed path. Non-Python film inputs ARE hashed (SYS-CI-FILM-INPUTS, REV-SYS-GATE-FILM-ONLY-2
flag 1): draft/render_chunk.sh, draft/CHUNKS.json, draft/u<unit>/chunks.json and
unit<unit>-build/spec/*.json, enumerated from the tree by nonpy_film_inputs(); editing, deleting
or adding one after a green run that recorded them refuses the gate by name. A record written
before this hashing (neither the NONPY_MARKER nor any non-Python key in kit_sha256) does not
refuse on them -- the gate reason
names them unvouched until the next CI run records them (report-only migration; nothing new in
front of Blender or delivery, Hadi's 21:19 rule). A spelling inside the list above that is missed
is a defect; a spelling outside it is out of scope until this paragraph is widened with its proof.
A closure file that does not parse under the RUNNING Python refuses CI and the gate by name
(ClosureError), never silently drops its imports (CI-CLOSURE-PY311, Dec 25 2026: ops/dashboard.py
used a PEP 701 f-string, unparseable under Blender's Python 3.11, so the in-Blender gate computed a
smaller closure than the Python 3.12 CI run recorded and refused the GEN build as "changed").
Closure files must therefore parse under both Pythons; the named refusal is what surfaces a breach.
"""
import ast, fnmatch, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
AUDIO_PY = os.path.expanduser('~/workspace/tools/audioenv/bin/python3')
SCRATCH = os.path.join(ROOT, 'work', 'ci-scratch')          # never /tmp (shared 512 MB tmpfs)
LAST = os.path.join(KIT, 'ci-last.json')
PY = sys.executable if not sys.executable.endswith('blender') else 'python3'
CPU_LOCK = os.path.join(ROOT, 'render-slot', 'cpu.lock')
BLENDER_LOCK = os.path.join(ROOT, 'render-slot', 'blender.lock')


class ClosureError(RuntimeError):
    """A file in the freshness closure cannot be read or parsed by the running Python, so its
    imports are unknown. CI and the gate refuse by name instead of hashing a smaller closure
    than the one recorded (CI-CLOSURE-PY311)."""


def blender_processes(proc='/proc', exclude_pid=None, pids=None):
    """[(pid, exe)] of live processes whose EXECUTABLE is the Blender binary.

    Structural, never a command-line substring (SYS-CI-RENDER-DETECT, Dec 25 2026): the old test
    matched any cmdline containing "blender" and "render", so every worker shell
    (cd .../section-zero-blender && flock render-slot/cpu.lock ...) forced CI serial with no
    Blender running and 26 of 28 film checks never ran. /proc/<pid>/exe is the real binary;
    argv[0] is the fallback where exe is unreadable, and it must BE "blender", not contain it.

    pids: optional iterable of pids to judge instead of every entry under proc. Tests pass the
    pids they spawned so they never assert a fact about the whole machine (a real Blender running
    while CI is serial must not fail the film check: SYS-CI-RENDER-DETECT-REDESIGN)."""
    out = []
    if pids is not None:
        names = [str(int(p)) for p in pids]
    else:
        try:
            names = os.listdir(proc)
        except OSError:
            return out
    for pid in names:
        if not pid.isdigit() or int(pid) == (exclude_pid or os.getpid()):
            continue
        try:
            exe = os.readlink(os.path.join(proc, pid, 'exe'))
            if exe.endswith(' (deleted)'):   # binary unlinked/replaced mid-run (proc_pid_exe(5))
                exe = exe[:-len(' (deleted)')]
        except OSError:
            try:
                argv = open(os.path.join(proc, pid, 'cmdline'), 'rb').read().split(b'\0')
                exe = argv[0].decode('utf-8', 'replace') if argv else ''
            except OSError:
                continue
        if os.path.basename(exe) == 'blender':
            out.append((int(pid), exe))
    return sorted(out)


def _lock_held(path):
    """True when someone holds flock(2) on path. Probing takes the lock for an instant only when
    it is free, then releases it."""
    import fcntl
    try:
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o664)
    except OSError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return True
    finally:
        os.close(fd)
    return False


def blender_render_running(proc='/proc', blender_lock=None):
    """Serial mode is for not competing with a render for the CPU. A live Blender binary (render,
    dump or build: all CPU-heavy) or a held blender.lock counts; nothing else does.
    SZ_CI_SERIAL=1/0 forces the decision (tests, and a render outside this slot); any other value
    is refused by name, never silently ignored."""
    forced = os.environ.get('SZ_CI_SERIAL')
    if forced in ('0', '1'):
        return forced == '1'
    if forced is not None:
        raise ValueError('SZ_CI_SERIAL=%r: only 1 (force serial), 0 (force parallel) or unset' % forced)
    if blender_processes(proc):
        return True
    return _lock_held(BLENDER_LOCK if blender_lock is None else blender_lock)

# (suite, name, cwd, argv, timeout_s)
CHECKS = [
    ('kit', 'build-checks',      ROOT, [PY, 'kit/selftest_checks.py'], 120),
    ('kit', 'builder-verify',    ROOT, [PY, 'kit/selftest_builder_verify.py'], 60),
    ('kit', 'builder-dryrun',    ROOT, [PY, 'kit/dryrun_build.py', '--ci'], 180),
    ('kit', 'builder-preflight', ROOT, [PY, 'kit/preflight_build.py', '--ci'], 600),
    ('kit', 'encode-splice',     ROOT, [PY, 'kit/selftest_encode_splice.py'], 240),
    ('kit', 'eval-state-plain',  ROOT, [PY, 'kit/selftest_eval_state_plain.py'], 60),
    ('kit', 'grid-asset-pure',   ROOT, [PY, 'kit/selftest_grid_asset.py'], 60),
    ('kit', 'overlap-stable',    ROOT, [PY, 'kit/selftest_overlap_stable.py'], 180),
    ('kit', 'sparse-keys',       ROOT, [PY, 'kit/selftest_sparse_keys.py'], 60),
    ('kit', 'loudness',          ROOT, [AUDIO_PY, 'kit/selftest_loudness.py'], 120),
    ('kit', 'qa-join-music',     ROOT, [PY, 'kit/selftest_qa_join_music.py'], 60),
    ('kit', 'audio',             ROOT, [AUDIO_PY, 'kit/audio.py'], 120),
    ('kit', 'fades',             ROOT, [PY, 'kit/selftest_fades.py'], 180),
    ('kit', 'leader-fade',       ROOT, [PY, 'kit/selftest_leader_fade.py'], 60),
    ('kit', 'drawn-opacity',     ROOT, [PY, 'kit/test_drawn_opacity.py'], 180),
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
    ('kit', 'u2-cam-rig',       ROOT, [PY, 'unit2-build/check_cam_rig.py', '--selftest'], 120),
    ('kit', 'arrow-logic',      ROOT, [PY, 'kit/test_arrow_logic.py'], 600),   # measured 304 s under Blender contention; ~2x (REV-SYS-GATE-FILM-ONLY-2 flag 2)
    ('kit', 'arrow-layer',      ROOT, [PY, 'kit/test_arrow_layer.py'], 120),
    ('kit', 'photo-apply',      ROOT, [PY, 'kit/test_photo_apply.py'], 60),
    ('kit', 'staging-imports',  ROOT, [PY, 'kit/test_staging_imports.py'], 300),
    ('kit', 'draft-selftest',   ROOT, [PY, 'draft/selftest_draft.py'], 300),
    ('kit', 'chunk-stills',     ROOT, [PY, 'draft/test_chunk_stills.py'], 180),
    ('kit', 'look-census',      ROOT, [PY, 'kit/test_look_census.py'], 120),
    ('ops', 'drift',             OPS, [PY, 'test_drift.py'], 120),
    ('ops', 'redo-chain',        OPS, [PY, 'test_redo_chain.py'], 60),
    ('ops', 'constraint',        OPS, [PY, 'test_constraint.py'], 60),
    ('ops', 'under-review-cap',  OPS, [PY, 'test_under_review_cap.py'], 60),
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
    ('ops', 'throughput-first-round', OPS, [PY, 'test_throughput_first_round.py'], 60),
    ('ops', 'ready-count',       OPS, [PY, 'test_ready_count.py'], 60),
    ('ops', 'dailies-trigger',   OPS, [PY, 'test_dailies_trigger.py'], 60),
    ('ops', 'dashboard-atomic-png', OPS, [PY, 'test_dashboard_atomic_png.py'], 120),
    ('ops', 'known-bad-shapes',  OPS, [PY, 'test_known_bad_shapes.py'], 300),
    ('ops', 'render-policy',     OPS, [PY, 'test_render_policy.py'], 300),
    ('ops', 'throughput',        OPS, [PY, 'test_throughput.py'], 300),
    ('ops', 'lanes',             OPS, [PY, 'roles/test_lanes.py'], 120),
    ('ops', 'skill-render-policy', OPS, [PY, 'test_skill_render_policy.py'], 30),
    ('ops', 'debt-duplicate', OPS, [PY, 'test_debt_duplicate.py'], 300),
    ('ops', 'claim-dims',     OPS, [PY, 'test_claim_dims.py'], 360),
    ('ops', 'dash-panels-agree', OPS, [PY, 'test_dash_panels_agree.py'], 120),
    ('ops', 'future-timestamp-gate', OPS, [PY, 'test_future_timestamp_gate.py'], 120),
    ('ops', 'timestamp-order-gate', OPS, [PY, 'test_timestamp_order_gate.py'], 120),
    ('ops', 'auditor-dailies-rule', OPS, [PY, 'test_auditor_dailies_rule.py'], 120),
    ('ops', 'blender-detect', OPS, [PY, 'test_blender_detect.py'], 120),
    ('ops', 'chat-scan',      OPS, [PY, 'test_chat_scan.py'], 120),
    ('ops', 'code-done-evidence', OPS, [PY, 'test_code_done_evidence.py'], 120),
    ('ops', 'daily-feeds-constraint', OPS, [PY, 'test_daily_feeds_constraint.py'], 120),
    ('ops', 'skills-panel-match', OPS, [PY, 'test_skills_panel_match.py'], 120),
    ('ops', 'started-kind-gate', OPS, [PY, 'test_started_kind_gate.py'], 120),
    ('ops', 'long-job-split', OPS, [PY, 'test_long_job_split.py'], 120),
    ('ops', 'estimate-rebase', OPS, [PY, 'test_estimate_rebase.py'], 120),
    ('ops', 'code-done-review-entry', OPS, [PY, 'test_code_done_review_entry.py'], 120),
    ('ops', 'dead-worker-held-state', OPS, [PY, 'test_dead_worker_held_state.py'], 120),
    ('ops', 'finished-at-on-done', OPS, [PY, 'test_finished_at_on_done.py'], 120),
    ('ops', 'overrun-cause-on-done', OPS, [PY, 'test_overrun_cause_on_done.py'], 120),
    ('ops', 'archive-report', OPS, [PY, 'test_archive_report.py'], 120),
    ('ops', 'review-spelling-evidence', OPS, [PY, 'test_review_spelling_evidence.py'], 120),
    ('ops', 'prose-count-evidence', OPS, [PY, 'test_prose_count_evidence.py'], 120),
    ('ops', 'census-evidence', OPS, [PY, 'test_census_evidence.py'], 120),
    ('ops', 'corrective-wait-unblock', OPS, [PY, 'test_corrective_wait_unblock.py'], 120),
    ('ops', 'hadi-wait-blocker', OPS, [PY, 'test_hadi_wait_blocker.py'], 120),
    ('ops', 'audit-admission-film-use', OPS, [PY, 'test_audit_admission_film_use.py'], 120),
    ('ops', 'judged-dimensions', OPS, [PY, 'test_judged_dimensions.py'], 120),
    ('ops', 'wrangler-draft', OPS, [PY, 'roles/test_wrangler_draft.py'], 120),
    ('ops', 'skills-table-r2', os.path.join(OPS, 'skills-audit'), [PY, 'round2/test_table_r2.py'], 120),
    ('kit', 'ci-tiers',       ROOT, [PY, 'kit/test_ci_tiers.py'], 300),
    ('kit', 'ci-snapshot',    ROOT, [PY, 'kit/test_ci_snapshot.py'], 180),
    ('kit', 'cpu-lock',       ROOT, [PY, 'kit/test_cpulock.py'], 240),
    ('kit', 'ci-render-detect', ROOT, [PY, 'kit/test_ci_render_detect.py'], 120),
    ('kit', 'chunk-scope',    ROOT, [PY, 'kit/test_chunk_scope.py'], 120),
    ('kit', 'selftest-info',  ROOT, [PY, 'kit/test_selftest_info.py'], 600),
    ('kit', 'spec-eval-delta', ROOT, [PY, 'kit/test_spec_eval_delta.py'], 120),
    ('kit', 'text-facing',       ROOT, [PY, 'kit/test_text_facing.py'], 60),
]

# Gate tier per check (SYS-GATE-FILM-ONLY, Hadi's yes Dec 25 2026 18:32, structural change 1):
# 'film'   = tests what a viewer would see (builder/gate/compare/frame/label/arrow/audio/fade/asset
#            logic on real or spec scene data). A film FAIL refuses Blender/render/draft admission.
# 'report' = code tidiness, staging/import scanners, catalogues, ops/dashboard/register suites.
#            A report FAIL prints and files a job; it never refuses admission.
# A check with no entry here, or any value other than these two exact words, is 'film' (fail
# closed). One reason per check: kit/CI-TIERS.md.
FILM, REPORT = 'film', 'report'
TIERS = {
    'build-checks': FILM, 'builder-verify': FILM, 'builder-dryrun': FILM, 'builder-preflight': FILM,
    'encode-splice': FILM, 'eval-state-plain': FILM, 'grid-asset-pure': FILM, 'overlap-stable': FILM,
    'sparse-keys': FILM, 'loudness': FILM, 'qa-join-music': FILM, 'audio': FILM, 'fades': FILM, 'leader-fade': FILM,
    'u2-check-fades': FILM, 'presence': FILM, 'compare-gen': FILM, 'set-expose-compare': FILM,
    'gate-motion-audit': FILM, 'u2-export-fades': FILM, 'u2-check-dump': FILM, 'u2-look-auto': FILM,
    'u2-set-link': FILM, 'u2-preview': FILM, 'u2-cam-rig': FILM, 'ci-tiers': FILM,
    'ci-snapshot': FILM, 'cpu-lock': FILM, 'ci-render-detect': FILM, 'arrow-logic': FILM, 'arrow-layer': FILM, 'draft-selftest': FILM, 'chunk-scope': FILM, 'selftest-info': FILM, 'spec-eval-delta': FILM, 'text-facing': FILM,
    'staging-imports': REPORT, 'chunk-stills': REPORT, 'drawn-opacity': REPORT, 'look-census': REPORT,
    'drift': REPORT, 'redo-chain': REPORT, 'constraint': REPORT, 'under-review-cap': REPORT, 'rules-0155': REPORT,
    'method-panel': REPORT, 'focus': REPORT, 'strip-counter': REPORT, 'headline-watchable': REPORT,
    'verdict-per-job': REPORT, 'roles': REPORT, 'roles-fix': REPORT, 'verdict-rereview': REPORT,
    'dash-problem-stale': REPORT, 'rework-gate': REPORT, 'throughput-first-round': REPORT,
    'ready-count': REPORT, 'dailies-trigger': REPORT, 'dashboard-atomic-png': REPORT,
    'known-bad-shapes': REPORT, 'render-policy': REPORT, 'throughput': REPORT, 'lanes': REPORT,
    'skill-render-policy': REPORT, 'debt-duplicate': REPORT, 'claim-dims': REPORT,
    'photo-apply': FILM,
    'dash-panels-agree': REPORT, 'future-timestamp-gate': REPORT, 'timestamp-order-gate': REPORT,
    'auditor-dailies-rule': REPORT, 'blender-detect': REPORT, 'chat-scan': REPORT,
    'code-done-evidence': REPORT, 'daily-feeds-constraint': REPORT, 'skills-panel-match': REPORT,
    'started-kind-gate': REPORT, 'wrangler-draft': REPORT, 'skills-table-r2': REPORT,
    'long-job-split': REPORT, 'estimate-rebase': REPORT, 'code-done-review-entry': REPORT, 'dead-worker-held-state': REPORT,
    'finished-at-on-done': REPORT, 'overrun-cause-on-done': REPORT, 'archive-report': REPORT, 'review-spelling-evidence': REPORT, 'prose-count-evidence': REPORT, 'census-evidence': REPORT, 'corrective-wait-unblock': REPORT, 'hadi-wait-blocker': REPORT, 'audit-admission-film-use': REPORT, 'judged-dimensions': REPORT,
}


def tier_of(name, tiers=None):
    """'report' only for an exact 'report' entry; everything else (missing, typo, None) is 'film'."""
    return REPORT if (TIERS if tiers is None else tiers).get(name) == REPORT else FILM


def film_checks(checks=None, tiers=None):
    return [c for c in (checks or CHECKS) if tier_of(c[1], tiers) == FILM]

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
    'kit/check_fake_bpy.py': 'fake-bpy fidelity check; proven by --selftest, live run needs kit/node_sockets.json dumped in one admitted Blender session after RENDER-U2 preview (SYS-FAKE-BPY-FIDELITY) -- move to CHECKS as fake-bpy-fidelity when the table lands',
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
    os.path.join(ROOT, 'draft'): TEST_PATTERNS,   # draft code makes what Hadi watches (SYS-GATE-FILM-ONLY-2)
}


def script_key(path):
    """Stable record key for a file CI vouches for: project-relative, or ops/-prefixed for ops files."""
    path = os.path.abspath(path)
    if path.startswith(OPS + os.sep):
        return 'ops/' + os.path.relpath(path, OPS)
    return os.path.relpath(path, ROOT)


# Non-Python inputs that decide what a viewer sees (SYS-CI-FILM-INPUTS): the draft launcher,
# the chunk tables draft_core/film_gate read, and every unit spec JSON build_unit consumes.
# Enumerated from the tree, never hand-listed per unit: a new unit's spec/ or draft/u<n>/ is
# hashed the moment it exists, and adding one after a green run refuses like editing one.
NONPY_FILM_FIXED = ('draft/render_chunk.sh', 'draft/CHUNKS.json')
# Marker recorded in kit_sha256 beside the non-Python hashes: its presence proves the record
# was written by a hashing CI run, so deleting every non-Python key from a record cannot
# masquerade as a pre-hashing record and revert to unvouched (known-bad catalogue probe,
# SYS-CI-FILM-INPUTS). Its value binds the enumerated key set.
NONPY_MARKER = '__nonpy_film_inputs__'


def is_nonpy_film_key(key):
    """True for a record key naming a non-Python film input. Segment-wise, so '*' never
    crosses a directory: draft/u3/chunks.json and unit3-build/spec/look.json match;
    draft/u3/c01/chunks.json and unit3-build/spec/sub/x.json do not."""
    if not isinstance(key, str):
        return False
    if key in NONPY_FILM_FIXED:
        return True
    parts = key.split('/')
    if len(parts) != 3:
        return False
    if parts[0] == 'draft' and parts[2] == 'chunks.json' \
            and len(parts[1]) > 1 and parts[1][0] == 'u' and parts[1][1:].isdigit():
        return True
    return parts[0].startswith('unit') and parts[0].endswith('-build') \
        and parts[0][4:-6].isdigit() and parts[1] == 'spec' \
        and parts[2].endswith('.json') and len(parts[2]) > len('.json')


def nonpy_film_inputs(root=ROOT):
    """{key: abspath} of every non-Python film input on disk under root. The two fixed
    files are always present as keys (MISSING when absent, so deleting one refuses);
    chunk tables and spec JSON are enumerated per unit directory that exists."""
    out = {rel: os.path.join(root, rel) for rel in NONPY_FILM_FIXED}
    draft = os.path.join(root, 'draft')
    if os.path.isdir(draft):
        for unit in sorted(os.listdir(draft)):
            p = os.path.join(draft, unit, 'chunks.json')
            if is_nonpy_film_key('draft/%s/chunks.json' % unit) and os.path.isfile(p):
                out['draft/%s/chunks.json' % unit] = p
    if os.path.isdir(root):
        for unit in sorted(os.listdir(root)):
            spec = os.path.join(root, unit, 'spec')
            if not os.path.isdir(spec):
                continue
            for f in sorted(os.listdir(spec)):
                key = '%s/spec/%s' % (unit, f)
                if is_nonpy_film_key(key) and os.path.isfile(os.path.join(spec, f)):
                    out[key] = os.path.join(spec, f)
    return out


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
        with open(script, encoding='utf-8', errors='replace') as fh:
            tree = ast.parse(fh.read(), filename=script)
    except (OSError, SyntaxError, ValueError) as e:
        # Fail closed, named: returning no imports here hashes a smaller closure than CI
        # recorded whenever the gate's Python (Blender 3.11) cannot parse a file CI's
        # Python (3.12) could -- the refusal then reads as "changed", hiding the cause.
        raise ClosureError('freshness closure: %s does not parse under Python %d.%d (%s); '
                           'its imports cannot be hashed -- make it parse under both Pythons'
                           % (script, sys.version_info[0], sys.version_info[1], e)) from e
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


def freshness_hashes(checks=None, kit_dir=KIT, root=ROOT):
    """SHA-256 of everything a CI PASS vouches for: every kit/*.py, every local file a check
    executes (check script + transitive static import closure, wherever it lives), and every
    non-Python film input (nonpy_film_inputs). Editing any of them after a green run must trip
    the gate (CI-CHECKS-COMPLETE, -2; SYS-CI-FILM-INPUTS)."""
    out = kit_hashes(kit_dir)
    for key, p in sorted(check_inputs(checks).items()):
        out[key] = _sha256(p) if os.path.exists(p) else 'MISSING'
    nonpy = nonpy_film_inputs(root)
    for key, p in sorted(nonpy.items()):
        out[key] = _sha256(p) if os.path.isfile(p) else 'MISSING'
    out[NONPY_MARKER] = hashlib.sha256('\n'.join(sorted(nonpy)).encode()).hexdigest()
    # a check script (or .py argv entry) missing on disk must still appear (as MISSING),
    # not vanish from the record
    for key, p in sorted({**check_scripts(checks), **check_argv_py(checks)}.items()):
        if key not in out:
            out[key] = 'MISSING'
    return out


# Run machinery (SYS-CI-SNAPSHOT, Hadi's yes Dec 25 2026 18:32, structural change 2; see
# kit/ci_snapshot.py): every check runs inside a frozen snapshot of the tested tree taken at CI
# start, so live edits during a run cannot change its result; the record's kit_sha256 is the
# snapshot's content (what was actually tested), and kit_changed_during_run lists files whose live
# copy no longer matches it (informational: the gate then refuses until a rerun, because live code
# != tested code; the run itself is not failed for it). In serial mode a check's timeout starts
# only after cpu.lock is held; the wait is reported as queue_s and bounded by LOCK_WAIT_MAX.
SNAP_BASE = os.path.join(ROOT, 'work', 'ci-snapshot')        # never /tmp (512 MB tmpfs)
SNAP_ROOTS = {'proj': ROOT, 'ops': OPS}
SNAP_SKIP = {'proj': [os.path.join(ROOT, 'work')]}            # holds snapshots + CI scratch
LOCK_WAIT_MAX = 1800


def snapshot_hashes(live_hashes, snap, roots=None, skip=None):
    """freshness_hashes() keys, hashed from the snapshot copy of each file. A key outside the
    snapshotted roots keeps its live hash (it was never frozen)."""
    import ci_snapshot as cs
    roots = SNAP_ROOTS if roots is None else roots
    skip = SNAP_SKIP if skip is None else skip
    out = {}
    for key, h in live_hashes.items():
        if key == NONPY_MARKER:      # a set-identity marker, not a file: never remapped
            out[key] = h
            continue
        live = os.path.normpath(os.path.join(OPS, key[4:]) if key.startswith('ops/')
                                else os.path.join(ROOT, key))
        sp = cs.remap(live, snap, roots, skip)
        if sp == live:
            out[key] = h
        else:
            out[key] = _sha256(sp) if os.path.exists(sp) else 'MISSING'
    return out


LIVE_PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')   # live dirs by name: inside a
LIVE_OPS = OPS                                                               # snapshot ROOT is the copy


def snapshot_bypass(checks=None):
    """Closure files that name the live project/ops dirs (absolute or '~/' form). Informational since
    SYS-CI-SNAPSHOT-2: the '~/' form now resolves into the snapshot through the HOME overlay; only an
    absolute literal still escapes (see live_literal_files)."""
    needles = []
    for live in (LIVE_PROJ, LIVE_OPS):
        needles += [live, '~' + live[len(os.path.expanduser('~')):]]
    out = []
    for key, p in sorted(check_inputs(checks).items()):
        try:
            s = open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if any(n in s for n in needles):
            out.append(key)
    return out


def _docstring_ids(tree):
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(getattr(b, 'value', None), ast.Constant) \
                    and isinstance(b.value.value, str):
                ids.add(id(b.value))
    return ids


def live_literal_files(keys, resolve=None, needles=None):
    """{key: [line, ...]} for files among keys whose code (a string constant that is not a docstring)
    contains an ABSOLUTE live project/ops path. Such a read bypasses both the snapshot and the HOME
    overlay. Unparseable file = listed with line 0 (fail closed)."""
    needles = needles or [LIVE_PROJ, LIVE_OPS]
    resolve = resolve or (lambda k: os.path.join(OPS, k[4:]) if k.startswith('ops/') else os.path.join(ROOT, k))
    out = {}
    for key in sorted(keys):
        p = resolve(key)
        if not p.endswith('.py') or not os.path.isfile(p):
            continue
        try:
            tree = ast.parse(open(p, encoding='utf-8').read())
        except (SyntaxError, ValueError, OSError):
            out[key] = [0]
            continue
        docs = _docstring_ids(tree)
        lines = sorted({n.lineno for n in ast.walk(tree)
                        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
                        and any(x in n.value for x in needles)})
        if lines:
            out[key] = lines
    return out


def film_live_literal_problems(checks=None, tiers=None):
    """Named refusals: a film-tier closure file that names the live tree by absolute path cannot be
    frozen, so a film PASS would not vouch for the tested snapshot (SYS-CI-SNAPSHOT-2, hole 1).
    Report-tier files with the same literal are informational (run record snapshot.report_live)."""
    hits = live_literal_files(_film_closure(film_checks(checks or CHECKS, tiers)))
    return ['film-tier file names the live tree by absolute path (not frozen; use __file__ or ~/): %s line %s'
            % (k, ','.join(map(str, v))) for k, v in sorted(hits.items())]


def consumer_dirs(checks=None):
    """{'proj': [abs dirs], 'ops': [OPS]} - the top-level dirs the checks consume (each check's cwd and
    every closure file's top dir; the project root itself excluded). Inside them every text file is
    copied whatever its size."""
    checks = checks or CHECKS
    tops = set()
    for c in checks:
        r = os.path.relpath(os.path.abspath(c[2]), ROOT)
        if r != '.' and not r.startswith('..'):
            tops.add(r.split(os.sep)[0])
    for key in check_inputs(checks):
        if not key.startswith('ops/') and os.sep in key and not key.startswith('..'):
            tops.add(key.split(os.sep)[0])
    return {'proj': sorted(os.path.join(ROOT, t) for t in tops if t not in ('work',)), 'ops': [OPS]}


def run_one(c, jobs_env, serial=False, lock_path=None, lock_wait_max=None, budget=None, lock_held=False,
            queue_s=0.0):
    """budget: shared {'left': s} lock-wait budget for the whole run (SYS-CI-SNAPSHOT-2, hole 2): each
    check waits at most what is left; after the first LOCK WAIT the budget is 0 and every later check
    tries the lock once and fails fast instead of waiting its own full bound.
    lock_held=True: run() already holds cpu.lock for the whole serial run (SYS-CI-LOCK-STARVATION:
    one wait, then all checks back to back; never queue per check behind worker probes) and queue_s
    is that one wait, attributed to the first check."""
    suite, name, cwd, argv, to = c
    import ci_snapshot as cs
    t0 = time.time()
    t1 = t0
    fd = None
    try:
        if serial and not lock_held:
            # timeout starts after the lock is held; the wait is queue time, bounded separately
            cap = LOCK_WAIT_MAX if lock_wait_max is None else lock_wait_max
            if budget is not None:
                cap = max(0.0, min(cap, budget['left']))
            import cpulock   # SYS-CPULOCK-PRIORITY: blocking, critical (LOCK_NB polling starved)
            fd, waited = cpulock.acquire(lock_path or CPU_LOCK, cap, critical=True)
            queue_s = max(queue_s, waited)   # keep run()'s whole-run wait on check 1
            if budget is not None:
                budget['left'] = 0.0 if fd is None else max(0.0, budget['left'] - waited)
        t1 = time.time()
        if serial and not lock_held and fd is None:
            rc, out = 125, 'LOCK WAIT exceeded %.0fs on %s (check not run)' % (queue_s, lock_path or CPU_LOCK)
        else:
            p = subprocess.run(['nice', '-n', '15'] + argv, cwd=cwd, capture_output=True, text=True,
                               timeout=to, env=jobs_env)
            rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as e:
        rc, out = 124, 'TIMEOUT after %ds\n%s' % (to, (e.stdout or b'')[-2000:] if isinstance(e.stdout, bytes) else (e.stdout or ''))
    except FileNotFoundError as e:
        rc, out = 127, str(e)
    finally:
        cs.release_lock(fd)
    tail = [l for l in out.strip().splitlines() if l.strip()][-6:]
    return dict(suite=suite, name=name, verdict='PASS' if rc == 0 else 'FAIL', rc=rc,
                seconds=round(time.time() - t1, 1), queue_s=round(queue_s, 1), tail=tail,
                cmd=' '.join(argv), cwd=cwd)


def _under_home(path, home):
    path, home = os.path.abspath(path), os.path.abspath(home)
    return path.startswith(home.rstrip(os.sep) + os.sep)


def run(suites=('kit', 'ops'), workers=3, checks=None, serial=None, snapshot=True, roots=None,
        skip=None, snap_base=None, keep_snapshot=False, lock_path=None, lock_wait_max=None,
        hashes_fn=None, discovery_fn=None, bypass_fn=None, full=None, live_literal_fn=None, home=None,
        live_home=None):
    import ci_snapshot as cs
    os.makedirs(SCRATCH, exist_ok=True)
    roots = SNAP_ROOTS if roots is None else roots
    skip = SNAP_SKIP if skip is None else skip
    snap_base = SNAP_BASE if snap_base is None else snap_base
    hashes_fn = freshness_hashes if hashes_fn is None else hashes_fn
    discovery_fn = discovery_problems if discovery_fn is None else discovery_fn
    bypass_fn = snapshot_bypass if bypass_fn is None else bypass_fn
    sel = [c for c in (checks or CHECKS) if c[0] in suites]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', TMPDIR=SCRATCH)
    start_mtime, start_newest = kit_newest()
    snap, snap_info = None, None
    live_literal_fn = (lambda: film_live_literal_problems(checks)) if live_literal_fn is None else live_literal_fn
    if snapshot:
        cs.prune(snap_base)
        snap = os.path.join(snap_base, time.strftime('%Y%m%d-%H%M%S') + '-%06d-%d' % (int(time.time() * 1e6) % 1000000, os.getpid()))
        if full is None:
            full = consumer_dirs(checks) if roots is SNAP_ROOTS or roots == SNAP_ROOTS else {}
        # copy at nice 15 in a child process (REV-SYS-CI-SNAPSHOT flag: ~300 MB IO next to a render)
        arg = json.dumps(dict(dest=snap, roots=roots, skip=skip, full=full))
        p = subprocess.run(['nice', '-n', '15', sys.executable if not sys.executable.endswith('blender') else 'python3',
                            os.path.join(KIT, 'ci_snapshot.py'), 'take', arg], capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError('CI snapshot copy failed: %s' % (p.stderr or p.stdout)[-800:])
        snap_info = json.loads(p.stdout.strip().splitlines()[-1])
        snap_info['path'] = snap
        snap_info['full_dirs'] = full
        snap_info['bypass'] = bypass_fn()     # informational: '~/' readers are frozen by the HOME overlay
        # HOME overlay: expanduser('~/...') inside any check resolves into the snapshot (hole 1)
        live_home = os.path.expanduser('~') if live_home is None else live_home
        mounts = {os.path.abspath(v): os.path.join(snap, k) for k, v in roots.items()
                  if _under_home(v, live_home)}
        home = cs.make_home(os.path.join(snap, '_home'), live_home, mounts) if home is None else home
        guard = cs.write_guard(os.path.join(snap, '_guard'))
        allow = [os.path.abspath(d) for ds in skip.values() for d in ds] + [os.path.join(ROOT, 'render-slot')]
        env = cs.guard_env(env, guard, [os.path.abspath(v) for v in roots.values()], allow, home)
        snap_info['home'] = home
        sel = [(s, n, cs.remap(cwd, snap, roots, skip), cs.remap_argv(argv, snap, roots, skip), to)
               for s, n, cwd, argv, to in sel]
    live_start = hashes_fn()
    start_hashes = snapshot_hashes(live_start, snap, roots, skip) if snapshot else live_start
    problems = list(discovery_fn()) + list(live_literal_fn())
    t0 = time.time()
    budget = {'left': float(LOCK_WAIT_MAX if lock_wait_max is None else lock_wait_max)}
    # longest first so the wall time is ~ the slowest check, not their sum
    sel.sort(key=lambda c: -c[4])
    if serial is None:
        serial = blender_render_running()
    lock_info = None
    if serial:
        # ONE wait for the whole serial run (SYS-CI-LOCK-STARVATION): per-check acquisition queued
        # behind worker probes again and again; the Dec 25 run waited 1410 s on check 1 and the
        # shared budget then failed the other 26 unrun. Acquire once as a critical caller, name who
        # it waited behind, run every check back to back, release.
        import cpulock
        lp = lock_path or CPU_LOCK
        behind = cpulock.holders(lp)
        cap = LOCK_WAIT_MAX if lock_wait_max is None else lock_wait_max
        if budget is not None:
            cap = max(0.0, min(cap, budget['left']))
        fd, queue_s = cpulock.acquire(lp, cap, critical=True)
        behind = sorted(set(behind) | set(cpulock.holders(lp)), key=lambda s: int(s.split()[0]))
        if budget is not None:
            budget['left'] = 0.0 if fd is None else max(0.0, budget['left'] - queue_s)
        print('CI SERIAL: blender render running (or forced) - cpu.lock held once for the run '
              '(waited %.1fs behind %s)' % (queue_s, ', '.join(behind) or 'nobody'))
        lock_info = dict(waited_s=round(queue_s, 1), behind=behind, held=fd is not None)
        try:
            if fd is None:      # budget gone: every check fails fast by name, none runs
                res = [run_one(c, env, serial=True, lock_path=lock_path, lock_wait_max=0,
                               budget={'left': 0.0}, queue_s=queue_s if i == 0 else 0.0)
                       for i, c in enumerate(sel)]
            else:
                res = [run_one(c, env, serial=True, lock_held=True,
                               queue_s=queue_s if i == 0 else 0.0) for i, c in enumerate(sel)]
        finally:
            cpulock.release(fd)
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            res = list(ex.map(lambda c: run_one(c, env), sel))
    res.sort(key=lambda r: (r['suite'], r['name']))
    end_hashes = hashes_fn()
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
               queue_s=round(sum(r.get('queue_s', 0) for r in res), 1),
               lock_waited_behind=(lock_info or {}).get('behind'), lock_info=lock_info,
               discovery_problems=problems, snapshot=snap_info,
               lock_budget_left_s=round(budget['left'], 1))
    if not snapshot and rep['kit_changed_during_run']:   # no snapshot: CI did not test the code now on disk
        rep['verdict'] = 'FAIL'
        per['kit'] = 'FAIL'
    if problems:                           # a test file CI does not run: the PASS would vouch for less than claimed
        rep['verdict'] = 'FAIL'
        for s in per:
            per[s] = 'FAIL'
    if snap:                               # keep a failed run's snapshot for diagnosis (pruned after 1 day)
        if rep['verdict'] == 'PASS' and not keep_snapshot:
            shutil.rmtree(snap, ignore_errors=True)
            snap_info['kept'] = False
        else:
            snap_info['kept'] = True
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
    elif 'kit' in rep['suites'] and not any(tier_of(r['name']) == FILM for r in rep['results']):
        rep['kit'] = prev.get('kit') or {}     # a report-only run never replaces the film record
    elif 'kit' in rep['suites']:
        rep['kit'] = dict(verdict=rep['suites']['kit'], finished=rep['finished'], results=rep['results'],
                          kit_newest_mtime_at_start=rep['kit_newest_mtime_at_start'], kit_sha256=rep['kit_sha256'])
    tmp = path + '.tmp'
    json.dump(rep, open(tmp, 'w'), indent=1)
    os.replace(tmp, path)


def report_only_scripts(checks=None, tiers=None):
    """Entry scripts (and .py argv) of report-tier checks that no film check runs or imports. These,
    and only these plus ops/ files in report-only closures, may leave the film gate's freshness set."""
    checks = checks or CHECKS
    film = film_checks(checks, tiers)
    report = [c for c in checks if tier_of(c[1], tiers) == REPORT]
    rep = set(check_scripts(report)) | set(check_argv_py(report)) if report else set()
    return rep - _film_closure(film)


def _film_closure(film):
    """Keys of every local file a film check executes: script, .py argv, transitive static imports.
    kit/ci.py names every check script as a .py literal (CHECKS), so it is a leaf here (it is itself
    hashed as a kit module, so editing CHECKS/TIERS still trips the gate)."""
    film_in = set(check_scripts(film)) | set(check_argv_py(film)) if film else set()
    queue = [(os.path.abspath(os.path.join(c[2], c[3][1])), c[2]) for c in film]
    queue += [(p, c[2]) for c in film for p in _argv_py_paths(c[3], c[2])]
    seen, leaf = set(), os.path.join(KIT, 'ci.py')
    while queue:
        p, cwd = queue.pop()
        if p in seen or not os.path.isfile(p):
            continue
        seen.add(p)
        film_in.add(script_key(p))
        if os.path.abspath(p) != leaf:
            queue += [(dep, cwd) for dep in _script_inputs(p, cwd) if dep not in seen]
    return film_in


def film_keys(checks=None, tiers=None, kit_dir=KIT, root=ROOT):
    """Files the film gate vouches for (SYS-GATE-FILM-ONLY-2): EVERY kit/*.py module, plus the closure
    of every film-tier check wherever it lives, plus every non-Python film input
    (nonpy_film_inputs: draft launcher, chunk tables, unit spec JSON; SYS-CI-FILM-INPUTS).
    The only kit/*.py files left out are report-tier check
    entry scripts that no film check runs or imports (e.g. kit/test_staging_imports). A kit module is
    never dropped because only a report check happens to import it today (REV-SYS-GATE-FILM-ONLY P4:
    kit/arrow_seat edited after a green run must refuse). Report-only closure files outside kit/ (ops/
    suites, their helpers) are simply never added."""
    checks = checks or CHECKS
    film_in = _film_closure(film_checks(checks, tiers))
    return (set(kit_hashes(kit_dir)) - report_only_scripts(checks, tiers)) | film_in \
        | set(nonpy_film_inputs(root))


def gate_decision(rep, now, keys, problems, checks=None, tiers=None):
    """(ok, reason, report_failures). Pure: refuses only on film-tier evidence.
    rep = parsed ci-last.json; now = current hashes; keys = film_keys(); problems = discovery list."""
    checks = checks or CHECKS
    k = rep.get('kit') or {}
    results = k.get('results')
    if results is None and 'kit' in (rep.get('suites') or {}):
        results = rep.get('results')        # pre-tier record: top-level results of the kit run
    if not isinstance(results, list):
        return False, 'ci-last.json has no per-check results - rerun python3 kit/ci.py --tier film', []
    if not k.get('kit_sha256'):
        return False, 'ci-last.json has no kit SHA-256 list - rerun python3 kit/ci.py --tier film', []
    by, dup, unknown = {}, set(), []
    known = {c[1] for c in checks}
    for r in results:
        # REV-SYS-GATE-FILM-ONLY-2 flag 4: a row naming no check in CHECKS ('arrow-logic '
        # with a trailing space), or a malformed row, is a corrupt record refused BY NAME,
        # never silently ignored while the real row decides.
        if not isinstance(r, dict) or not isinstance(r.get('name'), str) or not r['name']:
            unknown.append(repr(r)[:60])
            continue
        if r['name'] not in known:
            unknown.append(repr(r['name']))
            continue
        if r['name'] in by:
            dup.add(r['name'])
        by[r['name']] = r.get('verdict')
    if unknown:
        return False, 'ci-last.json has result rows for unknown checks: %s - rerun python3 kit/ci.py --tier film' % ', '.join(sorted(unknown)[:8]), []
    if dup:     # REV-SYS-GATE-FILM-ONLY P1: two rows for one check (FAIL then PASS) is a corrupt record
        return False, 'ci-last.json has duplicate result rows for: %s - rerun python3 kit/ci.py --tier film' % ', '.join(sorted(dup)[:8]), []
    report_fail = sorted(c[1] for c in checks if tier_of(c[1], tiers) == REPORT and by.get(c[1]) != 'PASS')
    film_bad = ['%s %s' % (c[1], by.get(c[1]) or 'NOT RUN') for c in checks
                if tier_of(c[1], tiers) == FILM and by.get(c[1]) != 'PASS']
    if film_bad:
        return False, 'film check not PASS: %s' % ', '.join(film_bad[:8]), report_fail
    rec = k['kit_sha256']
    if not isinstance(rec, dict):
        return False, 'ci-last.json kit SHA-256 list is not a mapping - rerun python3 kit/ci.py --tier film', []
    # Non-Python film inputs (SYS-CI-FILM-INPUTS): a record that recorded them vouches for
    # them -- edited, deleted (key in the record, gone from now/keys) or added after that
    # green run refuses by name. A record from before this hashing recorded none: it does
    # not refuse on them (nothing new in front of the film mid-unit), and the OK reason
    # names them unvouched until the next CI run records them.
    rec_nonpy = {f for f in rec if is_nonpy_film_key(f)}
    keys_nonpy = {f for f in keys if is_nonpy_film_key(f)}
    # A hashing record carries NONPY_MARKER; only a record with neither marker nor any
    # non-Python key is pre-hashing. Deleting keys (or the marker alone) from a hashing
    # record still refuses: the marker/set mismatch is itself a changed judged entry.
    hashing_record = bool(rec_nonpy) or NONPY_MARKER in rec
    judged = (set(keys) | rec_nonpy | {NONPY_MARKER}) if hashing_record \
        else (set(keys) - keys_nonpy)
    changed = sorted(f for f in judged if now.get(f) != rec.get(f))
    during = sorted(set(rep.get('kit_changed_during_run') or []) & judged)
    if during:
        return False, 'film code changed during the CI run: %s - rerun' % ', '.join(during[:8]), report_fail
    if changed:
        return False, 'film code changed since last CI PASS (SHA-256): %s - rerun python3 kit/ci.py --tier film' % ', '.join(changed[:8]), report_fail
    if problems:
        return False, 'test discovery (untiered = film): %s' % '; '.join(problems[:4]), report_fail
    if keys_nonpy and not hashing_record:
        return True, ('film checks PASS, fresh; %d non-Python film input(s) unvouched '
                      '(record predates SYS-CI-FILM-INPUTS hashing) - rerun python3 kit/ci.py --tier film to vouch'
                      % len(keys_nonpy)), report_fail
    return True, 'film checks PASS, fresh', report_fail


def check_fresh(path=LAST, kit_dir=KIT, hashes=None, problems=None):
    """(ok, reason). Film-tier gate (SYS-GATE-FILM-ONLY): OK only if every film-tier check passed
    in the last recorded kit run, nothing the film tier vouches for changed since, and discovery
    is clean. Report-tier failures are printed, never refuse."""
    if not os.path.exists(path):
        return False, 'no ci-last.json - run: python3 kit/ci.py --tier film'
    try:
        rep = json.load(open(path))
    except Exception as e:
        return False, 'ci-last.json unreadable (%s)' % e
    try:
        now = freshness_hashes(kit_dir=kit_dir) if hashes is None else hashes
        keys = film_keys(kit_dir=kit_dir)
    except ClosureError as e:
        return False, str(e)
    if problems is None:
        try:
            problems = discovery_problems() + film_live_literal_problems()
        except ClosureError as e:
            return False, str(e)
    ok, why, report_fail = gate_decision(rep, now, keys, problems)
    if report_fail:
        print('CI REPORT (does not block): %d report-tier check(s) not PASS: %s - file a job'
              % (len(report_fail), ', '.join(report_fail)))
    return ok, why


def require_fresh(path=LAST):
    ok, why = check_fresh(path)
    if not ok:
        raise SystemExit('CI GATE REFUSED: ' + why)
    print('CI GATE OK:', why)


USAGE = '''Usage
  python3 kit/ci.py [--suite kit,ops] [--tier film|report] [--serial|--parallel]
  python3 kit/ci.py --list          list checks
  python3 kit/ci.py --require       exit 0 only if ci-last.json kit suite is PASS and fresh
  python3 kit/ci.py --help          this text
Unknown options are refused by name (exit 2); no run starts.'''


def _parse_args(a):
    """Strict argv (SYS-CI-ARGS-STRICT, Dec 26 2026: '--help' started a full CI run
    because main() ignored unknown args). Returns (opts, None) or (None, (rc, text)):
    --help/-h prints usage, rc 0, in argv order (argparse semantics); every unknown
    option, positional, missing/empty/option-like value, unknown suite/tier, duplicate
    or contradictory option is refused by name, rc 2, before anything runs."""
    opts = {'list': False, 'require': False, 'suite': None, 'tier': None, 'serial': None}
    i = 0
    while i < len(a):
        arg = a[i]
        name, eq, val = arg.partition('=')
        if name in ('--help', '-h') and not eq:
            return None, (0, USAGE)
        if name in ('--list', '--require', '--serial', '--parallel') and not eq:
            key = name[2:]
            if key in ('serial', 'parallel'):
                if opts['serial'] is not None:
                    return None, (2, 'CI REFUSED: %s contradicts/duplicates the earlier %s'
                                  % (name, '--serial' if opts['serial'] else '--parallel'))
                opts['serial'] = key == 'serial'
            elif opts[key]:
                return None, (2, 'CI REFUSED: duplicate option %s' % name)
            else:
                opts[key] = True
        elif name in ('--suite', '--tier'):
            if opts[name[2:]] is not None:
                return None, (2, 'CI REFUSED: duplicate option %s' % name)
            if not eq:
                i += 1
                val = a[i] if i < len(a) else ''
            if not val or val.startswith('-'):
                return None, (2, 'CI REFUSED: %s needs a value (got %r)' % (name, val))
            opts[name[2:]] = val
        else:
            return None, (2, 'CI REFUSED: unknown argument %r\n%s' % (arg, USAGE))
        i += 1
    mode = '--list' if opts['list'] else '--require' if opts['require'] else None
    if mode:
        extra = [n for n, v in (('--require', opts['require']), ('--suite', opts['suite']),
                                ('--tier', opts['tier']),
                                ('--serial' if opts['serial'] else '--parallel',
                                 opts['serial'] is not None)) if v and n != mode]
        if extra:
            return None, (2, 'CI REFUSED: %s takes no other option (got %s)' % (mode, extra[0]))
    if opts['suite'] is not None:
        known = sorted({c[0] for c in CHECKS})
        bad = [s for s in opts['suite'].split(',') if s not in known]
        if bad:
            return None, (2, 'CI REFUSED: unknown suite %r (known: %s)' % (bad[0], ', '.join(known)))
    return opts, None


def main(a):
    opts, refusal = _parse_args(a)
    if refusal:
        rc, text = refusal
        print(text, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    if opts['list']:
        for c in CHECKS:
            print(c[0], c[1], ' '.join(c[3]))
        return 0
    if opts['require']:
        ok, why = check_fresh()
        print(('CI GATE OK: ' if ok else 'CI GATE REFUSED: ') + why)
        return 0 if ok else 1
    suites = tuple(opts['suite'].split(',')) if opts['suite'] else ('kit', 'ops')
    sel_checks = None
    if opts['tier']:                        # --tier film: run only the checks that can refuse admission
        want = opts['tier']
        sel_checks = [c for c in CHECKS if tier_of(c[1]) == want]
        if not sel_checks:
            print('CI REFUSED: no checks in tier %r' % want, file=sys.stderr)
            return 2
        suites = tuple(sorted({c[0] for c in sel_checks}))
    try:
        rep = run(suites, checks=sel_checks, serial=opts['serial'])
    except ClosureError as e:
        print('CI REFUSED:', e)
        return 1
    sn = rep.get('snapshot')
    if sn:
        print('CI SNAPSHOT %s: %d copied (%.0f MB), %d linked, %.1fs; %d closure file(s) name live dirs by '
              'absolute path (not frozen): %s' % (sn['path'], sn['copied'], sn['bytes'] / 1e6, sn['linked'],
                                                  sn['seconds'], len(sn['bypass']), ', '.join(sn['bypass'])))
    for r in rep['results']:
        print('%-4s %-4s %-20s %6.1fs  %s%s' % (r['verdict'], r['suite'], r['name'], r['seconds'],
                                               'queue %.0fs  ' % r['queue_s'] if r.get('queue_s') else '',
                                               '' if r['verdict'] == 'PASS' else (r['tail'][-1] if r['tail'] else '')))
    for s, v in rep['suites'].items():
        print('SUITE %s %s' % (s, v))
    if rep['kit_changed_during_run']:
        print('%s: live code changed during the run (%s) - this run tested the snapshot taken at start; '
              'the gate refuses until a rerun' % ('INFO' if rep.get('snapshot') else 'FAIL',
                                                  ', '.join(rep['kit_changed_during_run'])))
    for p in rep.get('discovery_problems') or []:
        print('FAIL discovery:', p)
    print('CI %s %d/%d wall %.1fs' % (rep['verdict'], rep['passed'], rep['total'], rep['wall_s']))
    write_last(rep)
    ok, why = check_fresh()
    print(('GATE OK (film tier): ' if ok else 'GATE REFUSED (film tier): ') + why)
    return 0 if rep['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
