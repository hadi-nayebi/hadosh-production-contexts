#!/usr/bin/env python3
"""Film gate, moved from BEFORE Blender to DELIVERY (KIT-BUILD-NO-CI-GATE, Hadi's yes 21:19 Dec 25).

Hadi: "Blender never waits on code tests." Before this change the draft launchers ran kit/ci.py --require
before any Blender call, so any kit edit kept Blender idle until a ~35 min CI rerun, while CI found 0 film
defects in Unit 3 (U1-VS-U3-TIMELINE). Now:

  draft  UNIT CHUNK        called by draft/render_chunk.sh after the slot lock, before prep, and first in the
  still  UNIT CHUNK        command draft/chunk_stills.py prints. ALWAYS admits (exit 0). It only LOGS the
                           code-test state (ci-last.json verdict and time, read in milliseconds; nothing
                           re-hashed or re-run) as information.

  record UNIT CHUNK draft-frames | record UNIT CHUNK every-frame-compare
                           the two REQUIRED film checks take NO command (KIT-BUILD-NO-CI-GATE-3): film_gate builds
                           draft-frames from the chunk manifest and runs every-frame-compare from the per-unit pin
                           draft/<unit>/compare.json after judging the dumps itself (GEN dump of THIS chunk's blend,
                           pinned reference, both covering the chunk's frames); PASS needs rc 0 AND the compare's own
                           fresh proof saying PASS. A command given for a required check is refused.
  record UNIT CHUNK NAME -- CMD...
                           any EXTRA film check (unit-gate, screen-floors, ...) keeps a caller command; its FAIL
                           refuses delivery. Every record is written beside the draft in
                           draft/<unit>/<chunk>/film-checks.json, bound to the chunk's current manifest (blend SHA-256
                           and the manifest file's own SHA-256). Exit = the check's exit code (0 PASS).

  deliver REPORT.json DEST the ONE refusal: copies an assembled draft (assemble_draft.py output, found through its
                           <out>.report.json) to DEST only if every chunk in it has every REQUIRED film check
                           recorded PASS against its CURRENT manifest and no recorded film check FAILED. Otherwise
                           exit 4, refused by name, nothing copied. One exception (U3-GATE-CLASSB-DELIVERY): a
                           unit-gate FAIL whose every G11 pair a reviewed classification records as class B/C
                           (zero A) delivers FOR HADI'S JUDGMENT, the FAIL + classification + pending judgment
                           carried in the delivery report/log; film_gate re-runs the gate and re-judges pair
                           coverage itself. Every report is bound to its MP4 by out_sha256
                           (deliver judges the exact bytes it copies). A joined film stores absolute part paths with
                           their SHA-256 and recurses into each part's report; a part with no draft report is admitted
                           only when its SHA-256 is a recorded locked deliverable (draft/locked-parts.json).
                           REQUIRED checks count only when they are film_gate's own run on the chunk as it stands at
                           delivery (required_problem: rebuilt argv, pin + script SHA-256, blend binding, proof).

KIT-BUILD-NO-CI-GATE-4 (redesign after REV-KIT-BUILD-NO-CI-GATE-3 judged round 3 a shortcut: the judge's INPUTS were
not bound). (1) The compare's verdict also comes from the data files it reads (Unit 2: intended-differences.json,
layout, fades, look, render). The pin now carries inputs_sha256 {project path: SHA-256} for EVERY file the compare
reads, derived by draft/pin_compare.py from a traced run (draft/trace_open.py, PEP 578 audit hook), never a hand list.
film_gate checks every pinned input before the run, after it and at delivery, runs the compare under the tracer, and
FAILS a run that read any project file not in the pin, a non-system file outside the project, or started a process
(its reads would be untraced). The record stores the input hashes, the trace and the tracer's SHA-256. (2) The GEN
dump's data files are tied to its header: the dumper (unit1-build/gen_proof_dump.py) removes the old header first and
writes files_sha256 last, atomically; film_gate refuses a header without it ("re-dump") and any data file that does
not match it (an interrupted re-dump). The compare's proof must carry n_fails as an integer 0.

Every decision is appended to draft/film-gate-log.jsonl. No bypass flag or environment override.
Exit codes: 0 admit/pass, 4 refused/usage (render_chunk.sh exits 4 = "film gate refused"), else the check's rc.
Root = this file's own project (parent of draft/), never a live path from the environment.
"""
import hashlib
import json
import os
import shutil
import site
import subprocess
import sys
import sysconfig
import tempfile
import time

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFT = os.path.join(PROJECT, 'draft')
CI_LAST = os.path.join(PROJECT, 'kit', 'ci-last.json')
LOG = os.path.join(DRAFT, 'film-gate-log.jsonl')
CHECKS_FILE = 'film-checks.json'
MANIFEST = 'manifest.json'
REFUSED = 4
ENTRIES = ('draft', 'still')
# Film checks every delivered chunk must carry, recorded PASS on its current manifest. Any OTHER recorded film
# check that FAILED also refuses. render_chunk.sh records draft-frames; the GEN/daily job records the compare.
REQUIRED = ('draft-frames', 'every-frame-compare')
NAME_OK = set('abcdefghijklmnopqrstuvwxyz0123456789-')
# Earlier parts Hadi already locked, admitted inside a joined draft WITHOUT a draft report only when their bytes match
# (KIT-BUILD-NO-CI-GATE-2): {"parts": [{"name":..., "sha256":..., "locked":..., "path":...}]}. Never admitted by path.
LOCKED_PARTS = os.path.join(DRAFT, 'locked-parts.json')
PYTHONS = ('python3', 'python')
# ---- REQUIRED checks take NO caller-supplied command (KIT-BUILD-NO-CI-GATE-3, redesign after two rejected rounds).
# Root cause of rounds 1-2: delivery trusted a command line as evidence (`-- true`, then `--help`, `--root elsewhere`,
# `--selftest`, `--ref fix1 --gen fix1`, `compare_extras2.py` all recorded PASS without judging the chunk). Now
# film_gate itself builds each required check from data it owns:
#   draft-frames         `draft_core.py check` built from the chunk manifest (unit, chunk, step, percent, samples,
#                        blend) + the unit's chunk table length; delivery rebuilds it and requires the exact argv.
#   every-frame-compare  the per-unit pin draft/<unit>/compare.json (script + its SHA-256, dump folder, GEN/reference
#                        labels, reference header + file SHA-256s, args template). film_gate checks the dumps ITSELF
#                        (GEN header source SHA-256 == chunk manifest blend_sha256, reference == pin, both cover the
#                        chunk's frames, no dump file changes during the run), runs the pinned script with its own
#                        fresh --out path, and counts PASS only when rc 0 AND that proof says PASS for the chunk range.
PIN = 'compare.json'
PIN_KEYS = {'unit', 'script', 'script_sha256', 'dump_dir', 'ref_dump_dir', 'gen_label', 'ref_label',
            'ref_source_sha256', 'ref_files_sha256', 'inputs_sha256', 'args', 'proof_job', 'note', 'pinned_by',
            'pinned_at'}
# ref_dump_dir (U6-FILMGATE-COMPARE-INTERFACE): optional; absent = the reference dump lives in dump_dir
# beside the GEN dump (every pre-U6 pin, unchanged). Present = the pin declares the split reference folder
# (Unit 6: GEN unit6-build/dump-gen, reference unit6-build/dump) and args must pass it as --ref {ref_prefix}.
PIN_OPTIONAL = {'note', 'pinned_by', 'pinned_at', 'ref_dump_dir'}
TRACER = os.path.join(DRAFT, 'trace_open.py')
TRACE = 'compare-trace.json'
TRACE_KEYS = {'script', 'cwd', 'pycache_prefix', 'reads', 'writes', 'listings', 'processes', 'exit'}
# Files a compare may open without a pin entry: the interpreter, its standard library and installed packages, and the
# operating system's own files. Everything else it reads must be the pinned script, a pinned input, a pinned reference
# dump file, a header-sealed GEN dump file, or its own proof. A root containing the project is never ignored.
_roots = {sys.prefix, sys.base_prefix, sys.exec_prefix} | set(sysconfig.get_paths().values())
try:
    _roots |= set(site.getsitepackages()) | {site.getusersitepackages()}
except AttributeError:
    pass
IGNORED_ROOTS = tuple(sorted({os.path.realpath(r) for r in _roots if r} | {
    '/proc', '/sys', '/etc', '/usr', '/lib', '/lib64', '/bin', '/sbin', '/dev/null', '/dev/urandom', '/dev/random',
    '/dev/zero', '/dev/tty', '/dev/pts', '/dev/fd'}))   # never /dev/shm, /tmp or /run: writable, could hold data
IGNORED_ROOTS = tuple(r for r in IGNORED_ROOTS if not (PROJECT + os.sep).startswith(r.rstrip(os.sep) + os.sep))
DATA_EXT = ('mw.f32', 'col.f32', 'pres.u8', 'ch.f32')
PIN_FLAGS = ('--gen', '--ref', '--out')                 # the only literal options a pinned args template may hold
PIN_PLACEHOLDERS = ('{dump_dir}', '{gen}', '{ref}', '{ref_prefix}', '{out}')
LABEL_OK = NAME_OK | set('_')
COMPARE_PREFIX, COMPARE_SUFFIX = 'compare_gen_', '.py'  # a unit's GEN compare: unit<N>-build/compare_gen_*.py
# ...or the unit's own compare_u<N>.py (Unit 6's compare_u6.py, never renamed): the pin declares the script
# and its SHA-256 either way; any other name (compare_extras2.py, another unit's compare_u<M>.py) refuses.


def compare_script_ok(unit, real):
    """True when real is unit<N>-build/compare_gen_*.py or unit<N>-build/compare_u<N>.py for this unit."""
    m = unit[1:] if isinstance(unit, str) and unit.startswith('u') else ''
    if not (m.isdigit() and real):
        return False
    base = os.path.basename(real)
    return os.path.dirname(real) == os.path.join(PROJECT, 'unit%s-build' % m) and (
        (base.startswith(COMPARE_PREFIX) and base.endswith(COMPARE_SUFFIX)) or base == 'compare_u%s.py' % m)


def ref_dump_dir(pin):
    """The pin's reference dump folder (project-relative): declared ref_dump_dir, else dump_dir."""
    return pin.get('ref_dump_dir', pin.get('dump_dir'))


PROOF = 'compare-proof.json'
MANIFEST_KEYS = {'unit', 'chunk', 'start', 'end', 'percent', 'step', 'samples', 'blend', 'blend_sha256', 'inputs'}


def safe_name(x):
    """Unit/chunk names are path parts: lowercase letters, digits, dashes only, never empty or starting with '-'."""
    return isinstance(x, str) and x != '' and not (set(x) - NAME_OK) and not x.startswith('-')


def _is_sha(x):
    return isinstance(x, str) and len(x) == 64 and not (set(x) - set('0123456789abcdef'))


def _project_file(arg):
    """Real path of a script argument inside this project, or None (outside, missing, symlink, not a file)."""
    if not isinstance(arg, str) or not arg:
        return None
    p = arg if os.path.isabs(arg) else os.path.join(PROJECT, arg)
    if os.path.islink(p) or not os.path.isfile(p):
        return None
    r = os.path.realpath(p)
    return r if r.startswith(PROJECT + os.sep) else None


def _int(v):
    return type(v) is int


def chunk_manifest(unit, chunk):
    """(manifest, None) for draft/<unit>/<chunk>/manifest.json in draft_core's full shape naming this unit/chunk,
    else (None, reason)."""
    mp = os.path.join(chunk_folder(unit, chunk), MANIFEST)
    if not os.path.isfile(mp):
        return None, 'no %s in %s (chunk never drawn by render_chunk.sh)' % (MANIFEST, chunk_folder(unit, chunk))
    try:
        m = json.load(open(mp))
    except (OSError, ValueError) as e:
        return None, 'manifest unreadable (%s)' % e.__class__.__name__
    if not isinstance(m, dict) or set(m) != MANIFEST_KEYS:
        return None, 'manifest keys %r are not the draft_core manifest' % (sorted(m) if isinstance(m, dict) else m,)
    if m['unit'] != unit or m['chunk'] != chunk:
        return None, 'manifest names %r %r, not %s %s' % (m['unit'], m['chunk'], unit, chunk)
    if not all(_int(m[k]) for k in ('start', 'end', 'percent', 'step', 'samples')) or not 1 <= m['start'] <= m['end']:
        return None, 'manifest start/end/percent/step/samples are not integers with start <= end'
    if not (_is_sha(m['blend_sha256']) and isinstance(m['blend'], str) and os.path.isabs(m['blend'])):
        return None, 'manifest blend/blend_sha256 malformed (absolute path + 64-hex)'
    return m, None


def unit_frames(unit):
    """(frames, None) from draft/<unit>/chunks.json (the table draft_core validates), else (None, reason)."""
    p = os.path.join(DRAFT, unit, 'chunks.json')
    try:
        n = json.load(open(p))['frames']
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, 'chunk table %s unreadable (%s)' % (p, e.__class__.__name__)
    return (n, None) if _int(n) and n >= 2 else (None, 'chunk table %s frames %r not an int >= 2' % (p, n))


def draft_frames_argv(unit, chunk):
    """(argv without the interpreter, None) for draft-frames, built ONLY from the chunk manifest + table."""
    m, why = chunk_manifest(unit, chunk)
    if m is None:
        return None, why
    n, why = unit_frames(unit)
    if n is None:
        return None, why
    return [os.path.join(DRAFT, 'draft_core.py'), 'check', unit, chunk, '--frames', str(n), '--step', str(m['step']),
            '--percent', str(m['percent']), '--samples', str(m['samples']), '--blend', m['blend']], None


def read_pin(unit, chunk=None):
    """(pin, pin_sha256, None) for the compare pin, validated; else (None, None, reason).

    A chunk drawn from its own GEN blend (chunk-scoped build, Unit 3) carries its own pin at
    draft/<unit>/<chunk>/compare.json, which wins over the unit pin draft/<unit>/compare.json:
    one unit pin names one dump/blend, so it cannot judge two chunks built as two blends
    (DAILY-U3-C2, Dec 26 2026: c01 pin dump-gen/08698d12 vs c02 dump-gen-c02/6d5caa57, joined
    delivery refused on pin mismatch whichever pin was live). A chunk pin that exists but is
    invalid refuses; it never falls back silently to the unit pin."""
    p = os.path.join(DRAFT, unit, PIN)
    if chunk:
        cp = os.path.join(DRAFT, unit, chunk, PIN)
        if os.path.lexists(cp):
            p = cp
    if not os.path.isfile(p) or os.path.islink(p):
        return None, None, 'no compare pin %s (whoever writes the unit GEN compare writes its pin)' % p
    try:
        pin = json.load(open(p))
    except (OSError, ValueError) as e:
        return None, None, 'compare pin %s unreadable (%s)' % (p, e.__class__.__name__)
    if isinstance(pin, dict) and 'inputs_sha256' not in pin:
        return None, None, 'compare pin %s has no inputs_sha256 (round-3 format): re-pin with draft/pin_compare.py, which traces every file the compare reads' % p
    if not isinstance(pin, dict) or not (PIN_KEYS - PIN_OPTIONAL) <= set(pin) <= PIN_KEYS:
        return None, None, 'compare pin %s keys %r != %r' % (p, sorted(pin) if isinstance(pin, dict) else pin,
                                                            sorted(PIN_KEYS))
    if pin['unit'] != unit:
        return None, None, 'compare pin %s names unit %r' % (p, pin['unit'])
    m = unit[1:] if unit.startswith('u') else ''
    s = pin['script']
    real = _project_file(s) if isinstance(s, str) and not os.path.isabs(s) else None
    if not compare_script_ok(unit, real):
        return None, None, 'compare pin script %r is not a regular unit%s-build/%s*%s or compare_u%s.py file (the GEN compare)' % (
            s, m or '<N>', COMPARE_PREFIX, COMPARE_SUFFIX, m or '<N>')
    if not (_is_sha(pin['script_sha256']) and _is_sha(pin['ref_source_sha256'])):
        return None, None, 'compare pin script_sha256/ref_source_sha256 not 64-hex'
    for k in ('gen_label', 'ref_label'):
        if not (isinstance(pin[k], str) and pin[k] and not set(pin[k]) - LABEL_OK):
            return None, None, 'compare pin %s %r unsafe' % (k, pin[k])
    if pin['gen_label'] == pin['ref_label']:
        return None, None, 'compare pin gen_label == ref_label %r: that judges the reference against itself' % pin['ref_label']
    for k in ('dump_dir', 'ref_dump_dir'):
        if k not in pin:
            continue
        dd = pin[k]
        if not (isinstance(dd, str) and dd and not os.path.isabs(dd)
                and os.path.realpath(os.path.join(PROJECT, dd)).startswith(PROJECT + os.sep)
                and os.path.isdir(os.path.join(PROJECT, dd))):
            return None, None, 'compare pin %s %r is not a folder inside the project' % (k, dd)
    rf = pin['ref_files_sha256']
    if not (isinstance(rf, dict) and rf and all(isinstance(k, str) and k.startswith(pin['ref_label'] + '.') and _is_sha(v)
                                              for k, v in rf.items()) and (pin['ref_label'] + '.json') in rf):
        return None, None, 'compare pin ref_files_sha256 must map every %s.* reference dump file to its SHA-256' % pin['ref_label']
    why = inputs_shape_problem(pin)
    if why:
        return None, None, 'compare pin %s: %s' % (p, why)
    a = pin['args']
    if not (isinstance(a, list) and a and all(isinstance(x, str) for x in a)):
        return None, None, 'compare pin args is not a list of text'
    for x in a:
        if x.startswith('-') and x not in PIN_FLAGS:
            return None, None, 'compare pin args option %r not allowed (only %s): no --selftest/--help' % (x, ', '.join(PIN_FLAGS))
        if '{' in x and x not in PIN_PLACEHOLDERS:
            return None, None, 'compare pin args placeholder %r unknown (only %s)' % (x, ', '.join(PIN_PLACEHOLDERS))
    # The args template is EXACT, one shape per pin kind (declared ref_dump_dir = split, absent =
    # one-folder; pin_compare writes only these). Validating only that the right placeholder is
    # present left a false-PASS hole (REV-U6-FILMGATE-COMPARE-INTERFACE): a second --ref with a
    # literal GEN prefix passed, and the compare's argparse (last flag wins) judged GEN against
    # GEN and recorded PASS. Any duplicate, literal, reordered or extra arg refuses by name.
    split = 'ref_dump_dir' in pin
    want = ['{dump_dir}', '--gen', '{gen}', '--ref', '{ref_prefix}' if split else '{ref}',
            '--out', '{out}']
    if a != want:
        return None, None, 'compare pin args %r is not the exact %s template %s: duplicate or literal flags override the pinned placeholders (argparse last-wins would judge GEN against GEN)' % (
            a, 'split' if split else 'one-folder', ' '.join(want))
    if not (isinstance(pin['proof_job'], str) and pin['proof_job']):
        return None, None, 'compare pin proof_job missing'
    return pin, sha256(p), None


def _under(path, root):
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def inputs_shape_problem(pin):
    """None when pin['inputs_sha256'] maps project-relative regular files (not the script, not dump files) to 64-hex."""
    inp = pin.get('inputs_sha256')
    if not isinstance(inp, dict):
        return 'inputs_sha256 missing: the pin must list every file the compare reads (draft/pin_compare.py traces it)'
    script_real = _project_file(pin.get('script'))
    dd = os.path.realpath(os.path.join(PROJECT, pin['dump_dir'])) if isinstance(pin.get('dump_dir'), str) else None
    rdd = os.path.realpath(os.path.join(PROJECT, ref_dump_dir(pin))) \
        if isinstance(ref_dump_dir(pin), str) else None
    for rel, h in inp.items():
        if not (isinstance(rel, str) and rel and not os.path.isabs(rel) and '..' not in rel.split('/') and _is_sha(h)):
            return 'inputs_sha256 entry %r -> %r is not a project-relative path with a 64-hex SHA-256' % (rel, h)
        p = os.path.join(PROJECT, rel)
        real = os.path.realpath(p)
        if os.path.islink(p) or real != os.path.normpath(p) or not real.startswith(PROJECT + os.sep):
            return 'inputs_sha256 entry %r is a symlink or resolves outside the project' % rel
        if real == script_real:
            return 'inputs_sha256 entry %r is the compare script itself (pinned by script_sha256)' % rel
        if (dd and os.path.dirname(real) == dd and os.path.basename(real).startswith(pin['gen_label'] + '.')) \
                or (rdd and os.path.dirname(real) == rdd
                    and os.path.basename(real).startswith(pin['ref_label'] + '.')):
            return 'inputs_sha256 entry %r is a dump file (reference: ref_files_sha256; GEN: its header seal)' % rel
    return None


def inputs_problem(pin, when):
    """None when every pinned input file is on disk with its pinned SHA-256, else the first reason."""
    for rel, h in sorted(pin['inputs_sha256'].items()):
        p = os.path.join(PROJECT, rel)
        if os.path.islink(p) or not os.path.isfile(p):
            return 'compare input %s missing %s (pinned input)' % (rel, when)
        got = sha256(p)
        if got != h:
            return 'compare input %s edited %s it was pinned (sha256 %s.. != pin %s..): never clear a compare by editing its declarations; re-pin only by a reviewed job' % (
                rel, when, got[:12], h[:12])
    return None


DATA_ITEMSIZE = {'mw.f32': 4, 'col.f32': 4, 'pres.u8': 1, 'ch.f32': 4}


def head_digest(h):
    """SHA-256 of a dump header's own content (canonical JSON without its seal fields) - gen_proof_dump writes the same."""
    body = {k: v for k, v in h.items() if k not in ('files_sha256', 'head_sha256')}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def gen_seal_problem(dd, label, h):
    """None when the GEN dump header is sealed by gen_proof_dump (head_sha256 over its own content, files_sha256 for
    exactly its four data files, each data file's size = its shape) and every data file matches on disk."""
    fs, shapes = h.get('files_sha256'), h.get('shapes')
    if not isinstance(fs, dict) or not fs or not _is_sha(h.get('head_sha256')):
        return 'GEN dump header %s.json carries no files_sha256/head_sha256 seal (written before KIT-BUILD-NO-CI-GATE-4): re-dump with unit1-build/gen_proof_dump.py' % label
    if h['head_sha256'] != head_digest(h):
        return 'GEN dump header %s.json content edited after the dumper sealed it (keys/shapes/frames would re-map the data): re-dump' % label
    if not (isinstance(shapes, dict) and set(shapes) == set(DATA_ITEMSIZE)):
        return 'GEN dump header %s.json shapes name %r, not the four data files %r: re-dump' % (
            label, sorted(shapes) if isinstance(shapes, dict) else shapes, sorted(DATA_ITEMSIZE))
    want = {'%s.%s' % (label, x) for x in DATA_ITEMSIZE}
    if set(fs) != want:
        return 'GEN dump header %s.json files_sha256 names %r, its shapes name %r: re-dump' % (label, sorted(fs), sorted(want))
    for x, item in sorted(DATA_ITEMSIZE.items()):
        f, sh = '%s.%s' % (label, x), shapes[x]
        if not (isinstance(sh, list) and sh and all(_int(v) and v > 0 for v in sh)):
            return 'GEN dump header %s.json shape of %s %r is not a list of positive integers: re-dump' % (label, x, sh)
        p = os.path.join(dd, f)
        if os.path.islink(p) or not os.path.isfile(p):
            return 'GEN dump data file %s missing: re-dump' % f
        n = item
        for v in sh:
            n *= v
        if os.path.getsize(p) != n:
            return 'GEN dump data file %s is %d bytes, its shape %r needs %d: re-dump' % (f, os.path.getsize(p), sh, n)
        if not _is_sha(fs[f]) or sha256(p) != fs[f]:
            return 'GEN dump data file %s does not match its header seal (an interrupted or partial re-dump): re-dump' % f
    return None


def trace_problem(trace_path, pin, proof_path):
    """None when the traced compare read only pinned/sealed/own files and started no process, else the reason."""
    try:
        t = json.load(open(trace_path))
        reads, procs = t['reads'], t['processes']
    except (OSError, ValueError, KeyError, TypeError) as e:
        return 'compare left no readable open-trace %s (%s): killed, os._exit or tracer bypassed' % (trace_path, e.__class__.__name__)
    if set(t) != TRACE_KEYS or not all(isinstance(t[k], list) and all(isinstance(x, str) for x in t[k])
                                       for k in ('reads', 'writes', 'listings', 'processes')) or not _int(t['exit']):
        return 'open-trace %s is not draft/trace_open.py output (keys %r)' % (trace_path, sorted(t))
    if t['script'] != os.path.join(PROJECT, pin['script']):
        return 'open-trace %s traced %r, not the pinned compare' % (trace_path, t['script'])
    if procs:
        return 'compare started a process (%s): its reads are untraced' % procs[0]
    script = os.path.realpath(os.path.join(PROJECT, pin['script']))
    dd = os.path.realpath(os.path.join(PROJECT, pin['dump_dir']))
    rdd = os.path.realpath(os.path.join(PROJECT, ref_dump_dir(pin)))
    pinned = {os.path.realpath(os.path.join(PROJECT, r)) for r in pin['inputs_sha256']}
    # dump files: exactly the GEN header + the files its seal names (in dump_dir), and exactly the pinned
    # reference files (in ref_dump_dir when the pin declares a split) - never any other <label>.* file in
    # either dump folder (an unsealed gen.extra could carry a verdict)
    gh, _ = _header(dd, pin['gen_label'])
    seal = gh.get('files_sha256') if isinstance(gh, dict) and isinstance(gh.get('files_sha256'), dict) else {}
    pinned |= {os.path.join(dd, f) for f in list(seal) + [pin['gen_label'] + '.json']}
    pinned |= {os.path.join(rdd, f) for f in pin['ref_files_sha256']}
    own = {os.path.realpath(proof_path), os.path.realpath(trace_path)}
    if not any(isinstance(r, str) and os.path.realpath(r) == script for r in reads):
        return 'open-trace never saw the compare script %s opened: the tracer did not watch this run' % pin['script']
    for r in reads:
        if not (isinstance(r, str) and os.path.isabs(r)):
            return 'open-trace read entry %r is not an absolute path' % (r,)
        rp = os.path.realpath(r)
        if any(_under(rp, root) for root in IGNORED_ROOTS) or rp in own or os.path.isdir(rp):
            continue
        if rp == script or rp in pinned:
            continue
        if not os.path.exists(rp):
            return 'compare read %s, which no longer exists (a file read during the run must still be there to be judged)' % rp
        if _under(rp, PROJECT):
            return 'compare read %s, which is not in the pin inputs_sha256 (an unpinned input can change the verdict)' % os.path.relpath(rp, PROJECT)
        return 'compare read %s, outside the project (cannot be pinned)' % rp
    return None


def run_traced(argv, trace_path):
    """Run the pinned compare under draft/trace_open.py with a fresh bytecode cache outside the project."""
    # -I: isolated (no PYTHON* variables, no user site-packages, no cwd on sys.path); -X pycache_prefix: bytecode is
    # read and written only in a fresh folder (the tracer drops reads under it), never a project __pycache__
    pc = tempfile.mkdtemp(prefix='fg-pyc-')
    if os.path.lexists(trace_path):
        os.unlink(trace_path)
    try:
        r = subprocess.run([sys.executable, '-I', '-X', 'pycache_prefix=' + pc, TRACER, trace_path] + argv, cwd=PROJECT,
                           capture_output=True, text=True)
        return r.returncode, (r.stdout or '') + (r.stderr or '')
    except OSError as e:
        return 127, 'could not start: %s' % e
    finally:
        shutil.rmtree(pc, ignore_errors=True)


def dump_files(dd, label):
    """{basename: sha256} of every <label>.* file in the dump folder."""
    return {f: sha256(os.path.join(dd, f)) for f in sorted(os.listdir(dd)) if f.startswith(label + '.')
            and os.path.isfile(os.path.join(dd, f))}


def _header(dd, label):
    try:
        h = json.load(open(os.path.join(dd, label + '.json')))
        return (h, None) if isinstance(h, dict) else (None, 'dump header %s.json is not an object' % label)
    except (OSError, ValueError) as e:
        return None, 'dump header %s.json unreadable (%s)' % (label, e.__class__.__name__)


def _covers(fr, start, end):
    return (isinstance(fr, list) and len(fr) == 2 and all(_int(x) for x in fr) and fr[0] <= start and end <= fr[1])


# U4-FILMGATE-RETIME (Dec 26 2026): a chunk drawn from a RETIMED copy of the GEN blend (kit/retime_scene.py, e.g.
# Unit 4 1962-frame GEN basis -> 1950-frame draft basis) is judged through a retime provenance record
# draft/<unit>/<chunk>/retime.json written by draft/retime_record.py: the GEN dump must be of record.source_sha256,
# the chunk manifest's blend must be record.output_sha256 AND re-hash to it on disk, and chunk frames are mapped
# back to source frames through the record's edit list (kit/retime_scene.py order_from_pauses, read from that file,
# never copied) before coverage. No record file = the pre-retime behaviour, unchanged.
RETIME = 'retime.json'
RETIME_KEYS = {'unit', 'chunk', 'source_blend', 'source_sha256', 'output_blend', 'output_sha256', 'pauses',
               'orig_frames', 'new_frames', 'retime_report', 'retime_report_sha256', 'produced_by', 'time'}
RETIME_SCRIPT = os.path.join(PROJECT, 'kit', 'retime_scene.py')


def retime_order(orig_frames, pauses):
    """The new->old frame order kit/retime_scene.py itself uses (its order_from_pauses, extracted by ast and run
    without bpy), so the gate and the retime can never hold two versions of the map."""
    import ast
    tree = ast.parse(open(RETIME_SCRIPT).read())
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'order_from_pauses']
    if len(fn) != 1:
        raise ValueError('kit/retime_scene.py has no single order_from_pauses')
    ns = {}
    exec(compile(ast.Module(body=fn, type_ignores=[]), RETIME_SCRIPT, 'exec'), ns)
    return ns['order_from_pauses'](orig_frames, pauses)[0]


def retime_record(unit, chunk):
    """(record, order, sha256 of the record file, None) when draft/<unit>/<chunk>/retime.json is valid;
    (None, None, None, None) when there is no record (unretimed chunk); else (None, None, None, reason)."""
    rp = os.path.join(chunk_folder(unit, chunk), RETIME)
    if not os.path.lexists(rp):
        return None, None, None, None
    try:
        r = json.load(open(rp))
    except (OSError, ValueError) as e:
        return None, None, None, 'retime record %s unreadable (%s)' % (rp, e.__class__.__name__)
    if not isinstance(r, dict) or set(r) != RETIME_KEYS:
        return None, None, None, 'retime record keys %r are not the retime_record.py record' % (
            sorted(r) if isinstance(r, dict) else r,)
    if r['unit'] != unit or r['chunk'] != chunk:
        return None, None, None, 'retime record names %r %r, not %s %s' % (r['unit'], r['chunk'], unit, chunk)
    if not (_is_sha(r['source_sha256']) and _is_sha(r['output_sha256'])) or r['source_sha256'] == r['output_sha256']:
        return None, None, None, 'retime record source/output SHA-256 malformed or equal'
    if not (_int(r['orig_frames']) and _int(r['new_frames']) and r['orig_frames'] >= 1 and r['new_frames'] >= 1):
        return None, None, None, 'retime record orig_frames/new_frames are not positive integers'
    p = r['pauses']
    if not (isinstance(p, list) and p and all(isinstance(e, list) and len(e) == 2 and all(_int(x) for x in e)
                                              and 1 <= e[0] <= r['orig_frames'] and e[1] != 0 for e in p)):
        return None, None, None, 'retime record pauses %r are not a non-empty [[frame, nonzero int], ...] list' % (p,)
    try:
        order = retime_order(r['orig_frames'], p)
    except Exception as e:
        return None, None, None, 'retime map not computable from kit/retime_scene.py (%s)' % e.__class__.__name__
    if len(order) != r['new_frames']:
        return None, None, None, 'retime record edit list gives %d frames, record says new_frames %d' % (len(order), r['new_frames'])
    return r, order, sha256(rp), None


def retime_problem(m, gen_sha):
    """None when the chunk manifest m and a GEN source SHA (dump header, or a recorded compare) are consistent:
    without a retime record they must be equal (pre-retime rule); with one, gen_sha == record.source_sha256 and the
    manifest blend == record.output_sha256, re-hashed on disk."""
    r, _, _, why = retime_record(m['unit'], m['chunk'])
    if why:
        return why
    if r is None:
        return None if gen_sha == m['blend_sha256'] else 'gen-vs-manifest'
    if gen_sha != r['source_sha256']:
        return 'GEN dump is of blend %s, but the retime record says chunk %s %s was retimed from %s (proof from another blend)' % (
            str(gen_sha)[:12], m['unit'], m['chunk'], r['source_sha256'][:12])
    if m['blend_sha256'] != r['output_sha256']:
        return 'chunk %s %s was drawn from %s, but the retime record output is %s' % (
            m['unit'], m['chunk'], m['blend_sha256'][:12], r['output_sha256'][:12])
    if os.path.realpath(m['blend']) != os.path.realpath(r['output_blend']):
        return 'manifest blend %s is not the retime record output %s' % (m['blend'], r['output_blend'])
    if not os.path.isfile(m['blend']) or sha256(m['blend']) != r['output_sha256']:
        return 'retimed blend %s missing or edited since the retime record (re-hash != %s..)' % (m['blend'], r['output_sha256'][:12])
    return None


def source_span(m):
    """((start, end) on the GEN/compare basis, None) for the chunk's frames; identity without a retime record."""
    r, order, _, why = retime_record(m['unit'], m['chunk'])
    if why:
        return None, why
    if r is None:
        return (m['start'], m['end']), None
    if m['end'] > len(order):
        return None, 'chunk frames %d-%d run past the retimed length %d' % (m['start'], m['end'], len(order))
    return (order[m['start'] - 1], order[m['end'] - 1]), None


def compare_inputs(unit, chunk, pin, m):
    """(facts, None): the dumps film_gate judged before running the pinned compare; else (None, reason)."""
    dd = os.path.join(PROJECT, pin['dump_dir'])
    rdd = os.path.join(PROJECT, ref_dump_dir(pin))
    g, why = _header(dd, pin['gen_label'])
    if g is None:
        return None, why
    r, why = _header(rdd, pin['ref_label'])
    if r is None:
        return None, why
    if m['blend_sha256'] == pin['ref_source_sha256']:
        return None, 'chunk %s %s was drawn from the pinned reference blend itself: the compare would judge the reference against itself' % (unit, chunk)
    gs = (g.get('sha256_before'), g.get('sha256_after'))
    if not (_is_sha(gs[0]) and gs[0] == gs[1]):
        return None, 'GEN dump header sha256_before/after %r missing or differ' % (gs,)
    if gs[0] == pin['ref_source_sha256']:
        return None, 'GEN dump is of the reference blend itself (%s): the compare would judge the reference against itself' % gs[0][:12]
    why = retime_problem(m, gs[0])
    if why == 'gen-vs-manifest':
        return None, 'GEN dump is of blend %s, but chunk %s %s was drawn from %s (proof from another blend)' % (
            gs[0][:12], unit, chunk, m['blend_sha256'][:12])
    if why:
        return None, why
    span, why = source_span(m)
    if why:
        return None, why
    rs = (r.get('sha256_before'), r.get('sha256_after'))
    if rs[0] != pin['ref_source_sha256'] or rs[1] != pin['ref_source_sha256']:
        return None, 'reference dump is of blend %s, not the pinned reference %s' % (str(rs[0])[:12], pin['ref_source_sha256'][:12])
    for side, h in (('GEN', g), ('reference', r)):
        if not _covers(h.get('frames'), span[0], span[1]):
            return None, '%s dump frames %r do not cover chunk frames %d-%d%s' % (side, h.get('frames'), span[0], span[1],
                '' if span == (m['start'], m['end']) else ' (draft frames %d-%d through the retime record)' % (m['start'], m['end']))
    why = gen_seal_problem(dd, pin['gen_label'], g)
    if why:
        return None, why
    rf = dump_files(rdd, pin['ref_label'])
    if rf != pin['ref_files_sha256']:
        return None, 'reference dump files differ from the pin (%s)' % ', '.join(sorted(
            set(rf) ^ set(pin['ref_files_sha256']) | {k for k in rf if rf[k] != pin['ref_files_sha256'].get(k)}))
    facts = {'gen_source_sha256': gs[0], 'gen_files_sha256': dump_files(dd, pin['gen_label']),
             'gen_seal_sha256': g['files_sha256'], 'ref_files_sha256': rf}
    rsha = retime_record(unit, chunk)[2]
    if rsha:
        facts['retime_sha256'] = rsha
    return facts, None


def compare_argv(pin, out):
    sub = {'{dump_dir}': os.path.join(PROJECT, pin['dump_dir']), '{gen}': pin['gen_label'], '{ref}': pin['ref_label'],
           '{ref_prefix}': os.path.join(PROJECT, ref_dump_dir(pin), pin['ref_label']), '{out}': out}
    return [os.path.join(PROJECT, pin['script'])] + [sub.get(x, x) for x in pin['args']]


def proof_problem(proof_path, pin, m):
    """None when the compare's own proof says PASS for this chunk's frames, else the reason."""
    try:
        pr = json.load(open(proof_path))
    except (OSError, ValueError) as e:
        return 'compare wrote no readable proof at %s (%s)' % (proof_path, e.__class__.__name__)
    if not isinstance(pr, dict) or pr.get('job') != pin['proof_job']:
        return 'proof job %r != pinned %r' % (pr.get('job') if isinstance(pr, dict) else None, pin['proof_job'])
    if pr.get('verdict') != 'PASS' or pr.get('fails') or pr.get('failures'):
        return 'proof verdict %r (n_fails %r)' % (pr.get('verdict'), pr.get('n_fails'))
    if type(pr.get('n_fails')) is not int or pr['n_fails'] != 0:   # bool, float, text and missing all refuse
        return 'proof n_fails %r is not the integer 0 (a PASS proof must count its fails)' % (pr.get('n_fails', '<missing>'),)
    span, why = source_span(m)
    if why:
        return why
    if not _covers(pr.get('frames'), span[0], span[1]):
        return 'proof frames %r do not cover chunk frames %d-%d' % (pr.get('frames'), span[0], span[1])
    return None


def required_problem(name, c, unit, chunk):
    """At delivery: None when a recorded REQUIRED check is film_gate's own run on THIS chunk as it stands now."""
    m, why = chunk_manifest(unit, chunk)
    if m is None:
        return why
    if name == 'draft-frames':
        want, why = draft_frames_argv(unit, chunk)
        if want is None:
            return why
        got = c.get('cmd')
        if not (isinstance(got, list) and got[1:] == want):
            return 'recorded command is not the one film_gate builds from the manifest (got %r)' % (
                ' '.join(got[1:4]) if isinstance(got, list) else got,)
        return None
    pin, pin_sha, why = read_pin(unit, chunk)
    if pin is None:
        return why
    if c.get('pin_sha256') != pin_sha:
        return 'recorded under another compare pin (pin changed since): rerun'
    if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:
        return 'compare script %s edited after it was pinned' % pin['script']
    if c.get('script_sha256') != pin['script_sha256']:
        return 'recorded run used script %s.., pin says %s..' % (str(c.get('script_sha256'))[:12], pin['script_sha256'][:12])
    why = retime_problem(m, c.get('gen_source_sha256'))
    if why == 'gen-vs-manifest':
        return 'compare judged blend %s.., chunk drawn from %s..' % (str(c.get('gen_source_sha256'))[:12], m['blend_sha256'][:12])
    if why:
        return why
    if c.get('retime_sha256') != retime_record(unit, chunk)[2]:
        return 'retime record changed (or appeared/vanished) since the compare was recorded: rerun'
    why = inputs_problem(pin, 'after')
    if why:
        return why
    dd = os.path.join(PROJECT, pin['dump_dir'])
    gh, why = _header(dd, pin['gen_label'])
    if gh is None:
        return why
    why = gen_seal_problem(dd, pin['gen_label'], gh)
    if why:
        return why
    if dump_files(dd, pin['gen_label']) != c.get('gen_files_sha256') or gh.get('files_sha256') != c.get('gen_seal_sha256'):
        return 'GEN dump files changed since the compare was recorded (re-dumped or edited): rerun'
    if dump_files(os.path.join(PROJECT, ref_dump_dir(pin)), pin['ref_label']) != pin['ref_files_sha256']:
        return 'reference dump files differ from the pin'
    if c.get('inputs_sha256') != pin['inputs_sha256']:
        return 'recorded run judged other input files than the pin lists: rerun'
    if not os.path.isfile(TRACER) or c.get('tracer_sha256') != sha256(TRACER):
        return 'open-tracer %s changed since the compare was recorded: rerun' % TRACER
    pp = os.path.join(chunk_folder(unit, chunk), PROOF)
    tp = os.path.join(chunk_folder(unit, chunk), TRACE)
    if not os.path.isfile(tp) or sha256(tp) != c.get('trace_sha256'):
        return 'compare open-trace %s missing or changed since it was recorded' % tp
    why = trace_problem(tp, pin, pp)
    if why:
        return why
    got = c.get('cmd')
    if not (isinstance(got, list) and got[1:] == [TRACER, tp] + compare_argv(pin, pp)):
        return 'recorded command is not the pinned compare film_gate runs (got %r)' % (
            ' '.join(map(str, got[1:3])) if isinstance(got, list) else got,)
    if not os.path.isfile(pp) or sha256(pp) != c.get('proof_sha256'):
        return 'compare proof %s missing or changed since it was recorded' % pp
    return proof_problem(pp, pin, m)


def locked_parts(path=None):
    """{sha256: name} of locked deliverables, or (None, reason) when the file is unreadable."""
    try:
        d = json.load(open(path or LOCKED_PARTS))
        out = {}
        for p in d['parts']:
            if not _is_sha(p.get('sha256')):
                return None, 'locked-parts.json entry %r has no valid sha256' % p.get('name')
            out[p['sha256']] = p.get('name') or p['sha256'][:12]
        return out, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return None, 'locked-parts.json unreadable (%s)' % e.__class__.__name__


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def ci_info(path=CI_LAST):
    """Information only, never a verdict: what the last recorded code-test run said, and when."""
    try:
        rep = json.load(open(path))
    except (OSError, ValueError) as e:
        return 'code tests: no readable ci-last.json (%s) - information only' % e.__class__.__name__
    k = rep.get('kit') if isinstance(rep, dict) and isinstance(rep.get('kit'), dict) else rep
    if not isinstance(k, dict):
        return 'code tests: ci-last.json has an unknown shape - information only'
    t = k.get('finished') or k.get('time') or k.get('started') or '?'
    return 'code tests: last recorded run %s at %s - information only, does not block' % (k.get('verdict') or '?', t)


def log(rec):
    rec = dict({'time': time.strftime('%Y-%m-%dT%H:%M:%S%z')}, **rec)
    try:
        with open(LOG, 'a') as f:
            f.write(json.dumps(rec) + '\n')
    except OSError as e:   # an unwritable log never admits a refused delivery, and never refuses a pass
        print('film gate: log not written (%s)' % e, file=sys.stderr)


def chunk_folder(unit, chunk):
    return os.path.join(DRAFT, str(unit), str(chunk))


def manifest_binding(folder):
    """((blend_sha256, manifest_sha256), None) for the chunk's current manifest, or (None, reason)."""
    mp = os.path.join(folder, MANIFEST)
    if not os.path.isfile(mp):
        return None, 'no %s in %s (chunk never drawn by render_chunk.sh)' % (MANIFEST, folder)
    try:
        b = json.load(open(mp))['blend_sha256']
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, 'manifest unreadable in %s (%s)' % (folder, e.__class__.__name__)
    if not (isinstance(b, str) and len(b) == 64):
        return None, 'manifest blend_sha256 malformed in %s' % folder
    return (b, sha256(mp)), None


def read_checks(folder):
    p = os.path.join(folder, CHECKS_FILE)
    if not os.path.isfile(p):
        return {}, None
    try:
        d = json.load(open(p))
    except (OSError, ValueError) as e:
        return None, '%s unreadable (%s)' % (p, e.__class__.__name__)
    if not isinstance(d, dict) or not isinstance(d.get('checks'), dict):
        return None, '%s malformed (no checks map)' % p
    return d['checks'], None


def _refuse(unit, chunk, name, why):
    print('FILM CHECK RECORD REFUSED (%s %s %s): %s' % (unit, chunk, name, why), file=sys.stderr)
    log({'entry': 'record', 'unit': unit, 'chunk': chunk, 'check': name, 'verdict': 'REFUSED', 'reason': why})
    return REFUSED


def record(unit, chunk, name, cmd):
    """Required checks (draft-frames, every-frame-compare) take NO command: film_gate builds them. Extra film checks
    (unit-gate, screen-floors, ...) keep `-- CMD...` and count only as a recorded FAIL that refuses delivery."""
    if not name or set(name) - NAME_OK:
        print('film gate record: check name %r must be lowercase letters, digits, dashes' % name, file=sys.stderr)
        return REFUSED
    if not (safe_name(unit) and safe_name(chunk)):
        print('film gate record: unit/chunk %r %r must be lowercase letters, digits, dashes' % (unit, chunk), file=sys.stderr)
        return REFUSED
    if name in REQUIRED and cmd:
        return _refuse(unit, chunk, name, 'required check %s takes no command: film_gate builds it (draft-frames from '
                       'the chunk manifest, every-frame-compare from draft/%s/%s); got %r' % (name, unit, PIN, ' '.join(cmd[:4])))
    if name not in REQUIRED and not cmd:
        print('film gate record: no command after -- for extra check %s' % name, file=sys.stderr)
        return REFUSED
    folder = chunk_folder(unit, chunk)
    bind, why = manifest_binding(folder)
    if bind is None:
        return _refuse(unit, chunk, name, why)
    extra, pin, m, facts = {}, None, None, None
    if name == 'draft-frames':
        argv, why = draft_frames_argv(unit, chunk)
        if argv is None:
            return _refuse(unit, chunk, name, why)
        cmd = [sys.executable] + argv
    elif name == 'every-frame-compare':
        m, why = chunk_manifest(unit, chunk)
        pin, pin_sha, why2 = (None, None, why) if m is None else read_pin(unit, chunk)
        if pin is None:
            return _refuse(unit, chunk, name, why2)
        script = os.path.join(PROJECT, pin['script'])
        if sha256(script) != pin['script_sha256']:
            return _refuse(unit, chunk, name, 'compare script %s edited after it was pinned (sha256 %s.. != pin %s..)' % (
                pin['script'], sha256(script)[:12], pin['script_sha256'][:12]))
        why = inputs_problem(pin, 'after')
        if why:
            return _refuse(unit, chunk, name, why)
        facts, why = compare_inputs(unit, chunk, pin, m)
        if facts is None:
            return _refuse(unit, chunk, name, why)
        if not os.path.isfile(TRACER):
            return _refuse(unit, chunk, name, 'open-tracer %s missing' % TRACER)
        proof = os.path.join(folder, PROOF)
        if os.path.lexists(proof):
            os.unlink(proof)     # the proof judged is the one this run writes, never an older or foreign file
        trace = os.path.join(folder, TRACE)
        cmd = [sys.executable, TRACER, trace] + compare_argv(pin, proof)
        extra = {'pin_sha256': pin_sha, 'script_sha256': pin['script_sha256'],
                 'gen_source_sha256': facts['gen_source_sha256'], 'gen_files_sha256': facts['gen_files_sha256'],
                 'gen_seal_sha256': facts['gen_seal_sha256'], 'ref_files_sha256': facts['ref_files_sha256'],
                 'inputs_sha256': dict(pin['inputs_sha256']), 'tracer_sha256': sha256(TRACER)}
        if 'retime_sha256' in facts:
            extra['retime_sha256'] = facts['retime_sha256']
    t0 = time.time()
    if name == 'every-frame-compare':
        rc, out = run_traced(cmd[1:][2:], trace)
    else:
        try:
            r = subprocess.run(cmd, cwd=PROJECT, capture_output=True, text=True)
            rc, out = r.returncode, (r.stdout or '') + (r.stderr or '')
        except OSError as e:
            rc, out = 127, 'could not start: %s' % e
    sys.stdout.write(out)
    reason = None
    if name == 'every-frame-compare':
        dd = os.path.join(PROJECT, pin['dump_dir'])
        pp, tp = os.path.join(folder, PROOF), os.path.join(folder, TRACE)
        if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:
            reason = 'compare script changed during the run'
        elif dump_files(dd, pin['gen_label']) != facts['gen_files_sha256'] or dump_files(
                os.path.join(PROJECT, ref_dump_dir(pin)), pin['ref_label']) != facts['ref_files_sha256']:
            reason = 'a dump file changed during the compare run'
        elif sha256(TRACER) != extra['tracer_sha256']:
            reason = 'open-tracer changed during the run'
        else:
            reason = (inputs_problem(pin, 'during the run, after') or trace_problem(tp, pin, pp)
                      or (proof_problem(pp, pin, m) if rc == 0 else None))
        extra['proof_sha256'] = sha256(pp) if os.path.isfile(pp) else None
        extra['trace_sha256'] = sha256(tp) if os.path.isfile(tp) else None
        if reason and rc == 0:
            rc = 1
    verdict = 'PASS' if rc == 0 else 'FAIL'
    checks, _ = read_checks(folder)
    checks = checks if checks is not None else {}   # a corrupt record is replaced, never merged into
    tail = [l for l in out.splitlines() if l.strip()][-5:] + (['film gate: ' + reason] if reason else [])
    checks[name] = dict({'verdict': verdict, 'rc': rc, 'cmd': cmd, 'time': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                         'seconds': round(time.time() - t0, 1), 'blend_sha256': bind[0], 'manifest_sha256': bind[1],
                         'built_by': 'film_gate' if name in REQUIRED else 'caller', 'tail': tail}, **extra)
    tmp = os.path.join(folder, CHECKS_FILE + '.tmp')
    with open(tmp, 'w') as f:
        json.dump({'unit': unit, 'chunk': chunk, 'checks': checks}, f, indent=1)
    os.replace(tmp, os.path.join(folder, CHECKS_FILE))
    log(dict({'entry': 'record', 'unit': unit, 'chunk': chunk, 'check': name, 'verdict': verdict, 'rc': rc},
             **({'reason': reason} if reason else {})))
    print('FILM CHECK %s %s %s: %s (rc %d)%s' % (unit, chunk, name, verdict, rc, (' - ' + reason) if reason else ''))
    return rc


# ---- Classified unit-gate FAIL (U3-GATE-CLASSB-DELIVERY, Dec 26 2026) -------------------------------
# A unit-gate FAIL whose every failing/flagged card pair is classified B (transient overlap while cards
# fly in or bounce) or C (clearance only) by a reviewed clearance job, with zero class A (settled
# overlap), is deliverable FOR HADI'S JUDGMENT: delivery must not be blocked by the very fly-over he
# has to judge. Anything else still refuses by name. film_gate re-judges the pairs itself at delivery:
# it re-runs the recorded gate command (strictly shaped, bound to this chunk's manifest blend, range
# and dump) and requires the classification record beside film-checks.json to cover exactly the pairs
# the gate itself reports (structured g11 in the gate --json, never the truncated message), every
# other gate row PASS. The record is written only by `film_gate.py classify` after the same checks;
# the delivery report and log carry the FAIL, the classification and the pending judgment.
CLASSIFICATION = 'gate-classification.json'
CLASS_KEYS = {'unit', 'chunk', 'check', 'blend_sha256', 'manifest_sha256', 'gate_script',
              'gate_script_sha256', 'classified_by', 'reviewed_by', 'judgment', 'pairs'}
PAIR_KEYS = {'card', 'point', 'class', 'reason'}
JOB_OK = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_')


def classification_record_problems(rec, unit, chunk, bind):
    """Shape/binding/vocabulary of a classification record (pure; pair coverage is judged against a
    fresh gate run in classified_unit_gate). Empty = well-formed."""
    if not isinstance(rec, dict) or set(rec) != CLASS_KEYS:
        return ['classification record keys %r != %r' % (
            sorted(rec) if isinstance(rec, dict) else rec, sorted(CLASS_KEYS))]
    bad = []
    if rec['unit'] != unit or rec['chunk'] != chunk:
        bad.append('classification record names %r %r, not %s %s (record for another chunk)' % (
            rec['unit'], rec['chunk'], unit, chunk))
    if rec['check'] != 'unit-gate':
        bad.append('classification record check %r != unit-gate' % (rec['check'],))
    if rec['blend_sha256'] != bind[0] or rec['manifest_sha256'] != bind[1]:
        bad.append('classification record belongs to an older draft of this chunk - reclassify')
    if not (isinstance(rec['gate_script'], str) and rec['gate_script']
            and not os.path.isabs(rec['gate_script']) and '..' not in rec['gate_script'].split('/')):
        bad.append('classification gate_script %r is not a project-relative path' % (rec['gate_script'],))
    if not _is_sha(rec['gate_script_sha256']):
        bad.append('classification gate_script_sha256 is not 64-hex')
    for k in ('classified_by', 'reviewed_by'):
        if not (isinstance(rec[k], str) and rec[k] and not set(rec[k]) - JOB_OK):
            bad.append('classification %s %r is not a job id' % (k, rec[k]))
    if rec['judgment'] != 'pending-hadi':
        bad.append('classification judgment %r != pending-hadi (a classified FAIL delivers only '
                   'for Hadi to judge)' % (rec['judgment'],))
    pairs = rec['pairs']
    if not (isinstance(pairs, list) and pairs):
        bad.append('classification pairs %r is not a non-empty list' % (pairs,))
        return bad
    seen = set()
    for e in pairs:
        if not isinstance(e, dict) or set(e) != PAIR_KEYS:
            bad.append('classification pair %r keys != %r' % (e, sorted(PAIR_KEYS)))
            continue
        card, point, cls, reason = e['card'], e['point'], e['class'], e['reason']
        if not (isinstance(card, str) and card and isinstance(point, str) and point):
            bad.append('classification pair card/point %r/%r not named' % (card, point))
            continue
        if (card, point) in seen:
            bad.append('classification pair %s vs %s listed twice' % (card, point))
        seen.add((card, point))
        if cls not in ('A', 'B', 'C', 'D'):
            bad.append('classification pair %s vs %s class %r not in A/B/C/D' % (card, point, cls))
        elif cls in ('A', 'D'):
            bad.append('classification pair %s vs %s is class %s: only B/C deliver for judgment'
                       % (card, point, cls))
        if not (isinstance(reason, str) and reason.strip()):
            bad.append('classification pair %s vs %s has no reason' % (card, point))
    return bad


def _gate_cmd(cmd, unit, m, bind):
    """(script_rel, dump_dir, why): the recorded unit-gate command, strictly shaped and bound to this
    chunk (gate script in unit<N>-build, range = chunk frames, one --blend = the manifest blend,
    dump header sealed to the manifest blend SHA)."""
    n = unit[1:] if unit.startswith('u') else ''
    if not (isinstance(cmd, list) and len(cmd) >= 2 and all(isinstance(x, str) for x in cmd)):
        return None, None, 'recorded unit-gate command %r malformed' % (cmd,)
    if os.path.basename(cmd[0]) not in PYTHONS and cmd[0] != sys.executable:
        return None, None, 'recorded unit-gate command starts %r, not python' % (cmd[0],)
    script = _project_file(cmd[1])
    if not (n.isdigit() and script and os.path.basename(os.path.dirname(script)) == 'unit%s-build' % n
            and os.path.basename(script).startswith('gate_')
            and os.path.basename(script).endswith('_gen.py')):
        return None, None, 'recorded unit-gate script %r is not unit%s-build/gate_*_gen.py' % (cmd[1], n or '<N>')
    opts, blends, args = {}, [], cmd[2:]
    i = 0
    while i < len(args):
        k = args[i]
        if k not in ('--dump-dir', '--range', '--blend', '--json') or i + 1 >= len(args) \
                or args[i + 1].startswith('--'):
            return None, None, 'recorded unit-gate option %r not allowed (only --dump-dir/--range/--blend/--json)' % (k,)
        if k == '--blend':
            blends.append(args[i + 1])
        elif k in opts:
            return None, None, 'recorded unit-gate option %s given twice' % k
        else:
            opts[k] = args[i + 1]
        i += 2
    if '--dump-dir' not in opts or '--range' not in opts or not blends:
        return None, None, 'recorded unit-gate command lacks --dump-dir/--range/--blend'
    if opts['--range'] != '%d-%d' % (m['start'], m['end']):
        return None, None, 'recorded unit-gate range %s != chunk frames %d-%d' % (
            opts['--range'], m['start'], m['end'])
    blend_paths = [os.path.abspath(os.path.join(PROJECT, b)) for b in blends]
    if os.path.abspath(m['blend']) not in blend_paths:
        return None, None, 'recorded unit-gate blends %r do not include the chunk manifest blend %s' % (
            blends, m['blend'])
    dd = os.path.abspath(os.path.join(PROJECT, opts['--dump-dir']))
    if not dd.startswith(PROJECT + os.sep) or not os.path.isdir(dd):
        return None, None, 'recorded unit-gate dump dir %r is not a folder inside the project' % (opts['--dump-dir'],)
    head, why = _header(dd, 'gen')
    if head is None:
        return None, None, why
    if head.get('sha256_before') != bind[0] or head.get('sha256_after') != bind[0]:
        return None, None, 'unit-gate dump is of blend %s, chunk drawn from %s' % (
            str(head.get('sha256_before'))[:12], bind[0][:12])
    return os.path.relpath(script, PROJECT), (dd, blends), None


def _gap_ok(v):
    return isinstance(v, dict) and set(v) == {'gap_px', 'frame'} \
        and type(v['gap_px']) in (int, float) and v['gap_px'] == v['gap_px'] \
        and abs(v['gap_px']) < 1e6 and _int(v['frame']) and 1 <= v['frame'] <= 1000000


def _rerun_gate(script_rel, dd_blends, m):
    """(gate_json, why): re-run the recorded gate with film_gate's own --json path; it must FAIL
    (rc 1) with G11 the only failing row and structured pairs."""
    dd, blends = dd_blends
    fd, jp = tempfile.mkstemp(prefix='fg-gate-', suffix='.json')
    os.close(fd)
    argv = [sys.executable, os.path.join(PROJECT, script_rel), '--dump-dir', dd,
            '--range', '%d-%d' % (m['start'], m['end'])]
    for b in blends:
        argv += ['--blend', os.path.abspath(os.path.join(PROJECT, b))]
    argv += ['--json', jp]
    try:
        r = subprocess.run(argv, cwd=PROJECT, capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, 'unit-gate re-run could not judge (%s)' % e.__class__.__name__
    finally:
        pass
    try:
        if r.returncode != 1:
            return None, 'unit-gate re-run rc %d, not FAIL 1: the recorded FAIL is stale - re-record' % r.returncode
        try:
            g = json.load(open(jp))
        except (OSError, ValueError) as e:
            return None, 'unit-gate re-run wrote no readable --json (%s): gate predates structured pairs' % (
                e.__class__.__name__,)
    finally:
        if os.path.lexists(jp):
            os.unlink(jp)
    if not isinstance(g, dict) or g.get('verdict') != 'FAIL' or not isinstance(g.get('rows'), list):
        return None, 'unit-gate re-run json verdict/rows malformed'
    codes = []
    for row in g['rows']:
        if not (isinstance(row, dict) and isinstance(row.get('code'), str)
                and type(row.get('ok')) is bool):
            return None, 'unit-gate re-run row %r malformed' % (row,)
        codes.append(row['code'])
        if not row['ok'] and row['code'] != 'G11':
            return None, 'unit-gate row %s also FAILs: only a G11-only FAIL can be classified' % row['code']
    if 'G11' not in codes or len(codes) != len(set(codes)):
        return None, 'unit-gate re-run rows %r carry no single G11 row' % (codes,)
    g11 = g.get('g11')
    if not (isinstance(g11, dict) and set(g11) == {'failing', 'flagged'}
            and isinstance(g11['failing'], list) and isinstance(g11['flagged'], list)):
        return None, 'unit-gate re-run json carries no structured g11 pairs: gate predates them'
    for e in g11['failing']:
        if not (isinstance(e, dict) and isinstance(e.get('card'), str) and e['card']):
            return None, 'unit-gate failing pair %r malformed' % (e,)
        if e.get('point') is None or 'error' in e:
            return None, 'unit-gate failing %s: %s (unclassifiable)' % (e['card'], e.get('error'))
        if not (isinstance(e['point'], str) and e['point']
                and (e.get('settled') is None or _gap_ok(e['settled']))
                and (e.get('moving') is None or _gap_ok(e['moving']))
                and (e.get('settled') is not None or e.get('moving') is not None)):
            return None, 'unit-gate failing pair %r malformed' % (e,)
    for e in g11['flagged']:
        if not (isinstance(e, dict) and isinstance(e.get('card'), str) and e['card']
                and isinstance(e.get('point'), str) and e['point']
                and _gap_ok({'gap_px': e.get('gap_px'), 'frame': e.get('frame')})):
            return None, 'unit-gate flagged pair %r malformed' % (e,)
    return g, None


def classified_unit_gate(unit, chunk, c, bind, rec=None):
    """(problems, note): a recorded unit-gate FAIL deliverable for Hadi's judgment only when a reviewed
    classification covers exactly the pairs a fresh gate run reports, all class B/C."""
    m, why = chunk_manifest(unit, chunk)
    if m is None:
        return [why], None
    if c.get('blend_sha256') != bind[0] or c.get('manifest_sha256') != bind[1]:
        return ['unit-gate FAIL belongs to an older draft of this chunk - re-record'], None
    if rec is None:
        p = os.path.join(chunk_folder(unit, chunk), CLASSIFICATION)
        if os.path.islink(p) or not os.path.isfile(p):
            return ['unit-gate FAIL with no classification record %s: classify every pair '
                    '(film_gate.py classify) or fix the film' % p], None
        try:
            rec = json.load(open(p))
        except (OSError, ValueError) as e:
            return ['classification record %s unreadable (%s)' % (p, e.__class__.__name__)], None
    bad = classification_record_problems(rec, unit, chunk, bind)
    if bad:
        return bad, None
    script_rel, dd_blends, why = _gate_cmd(c.get('cmd'), unit, m, bind)
    if why:
        return [why], None
    if rec['gate_script'] != script_rel:
        return ['classification gate_script %r != recorded unit-gate script %r' % (
            rec['gate_script'], script_rel)], None
    if sha256(os.path.join(PROJECT, script_rel)) != rec['gate_script_sha256']:
        return ['gate script %s edited after classification - reclassify' % script_rel], None
    g, why = _rerun_gate(script_rel, dd_blends, m)
    if why:
        return [why], None
    failing = {(e['card'], e['point']): e for e in g['g11']['failing']}
    flagged = {(e['card'], e['point']): e for e in g['g11']['flagged']}
    if len(failing) != len(g['g11']['failing']) or len(flagged) != len(g['g11']['flagged']) \
            or set(failing) & set(flagged):
        return ['unit-gate re-run pairs are duplicated or both failing and flagged'], None
    mine = {(e['card'], e['point']): e['class'] for e in rec['pairs']}
    bad = []
    for card, point in sorted(set(failing) | set(flagged)):
        if (card, point) not in mine:
            bad.append('unclassified pair %s vs %s (%s)' % (
                card, point, 'failing' if (card, point) in failing else 'flagged'))
    for card, point in sorted(mine):
        if (card, point) not in failing and (card, point) not in flagged:
            bad.append('classified pair %s vs %s is not a pair the gate reports' % (card, point))
    for (card, point), cls in sorted(mine.items()):
        if (card, point) in flagged and cls != 'C':
            bad.append('pair %s vs %s is clearance-only (flagged) but class %s, not C' % (card, point, cls))
        if (card, point) in failing:
            e = failing[(card, point)]
            overlap = any(e[k] is not None and e[k]['gap_px'] < 0 for k in ('settled', 'moving'))
            if overlap and cls != 'B':
                bad.append('pair %s vs %s overlaps (pixel overlap) but class %s, not B' % (card, point, cls))
    if bad:
        return bad, None
    nb = sum(1 for v in mine.values() if v == 'B')
    nc = sum(1 for v in mine.values() if v == 'C')
    note = ('%s %s: unit-gate FAIL (G11) delivered for Hadi judgment: %d class B + %d class C pairs '
            'classified by %s, reviewed by %s; judgment pending-hadi'
            % (unit, chunk, nb, nc, rec['classified_by'], rec['reviewed_by']))
    return [], note


def classify(unit, chunk, by, review, pairs_path):
    """Write gate-classification.json beside film-checks.json, only after the same checks delivery
    runs (fresh gate re-judgement, exact pair coverage, B/C only). Pairs input: {"pairs": [...]}."""
    if not (safe_name(unit) and safe_name(chunk)):
        print('film gate classify: unit/chunk %r %r unsafe' % (unit, chunk), file=sys.stderr)
        return REFUSED
    folder = chunk_folder(unit, chunk)
    bind, why = manifest_binding(folder)
    checks, cwhy = (None, why) if bind is None else read_checks(folder)
    c = (checks or {}).get('unit-gate')
    if bind is None or checks is None or not isinstance(c, dict) or c.get('verdict') != 'FAIL':
        why = why or cwhy or 'no recorded unit-gate FAIL for %s %s to classify' % (unit, chunk)
        print('CLASSIFY REFUSED (%s %s): %s' % (unit, chunk, why), file=sys.stderr)
        log({'entry': 'classify', 'unit': unit, 'chunk': chunk, 'verdict': 'REFUSED', 'reason': why})
        return REFUSED
    try:
        pairs = json.load(open(pairs_path))
        pairs = pairs['pairs'] if isinstance(pairs, dict) else pairs
    except (OSError, ValueError, KeyError, TypeError) as e:
        print('CLASSIFY REFUSED (%s %s): pairs file unreadable (%s)' % (unit, chunk, e.__class__.__name__),
              file=sys.stderr)
        return REFUSED
    m, why = chunk_manifest(unit, chunk)
    script_rel, _, why = (None, None, why) if m is None else _gate_cmd(c.get('cmd'), unit, m, bind)
    if why:
        print('CLASSIFY REFUSED (%s %s): %s' % (unit, chunk, why), file=sys.stderr)
        return REFUSED
    rec = {'unit': unit, 'chunk': chunk, 'check': 'unit-gate', 'blend_sha256': bind[0],
           'manifest_sha256': bind[1], 'gate_script': script_rel,
           'gate_script_sha256': sha256(os.path.join(PROJECT, script_rel)),
           'classified_by': by, 'reviewed_by': review, 'judgment': 'pending-hadi', 'pairs': pairs}
    bad, note = classified_unit_gate(unit, chunk, c, bind, rec=rec)
    if bad:
        print('CLASSIFY REFUSED (%s %s): %s' % (unit, chunk, '; '.join(bad)), file=sys.stderr)
        log({'entry': 'classify', 'unit': unit, 'chunk': chunk, 'verdict': 'REFUSED', 'reason': bad})
        return REFUSED
    tmp = os.path.join(folder, CLASSIFICATION + '.tmp')
    with open(tmp, 'w') as f:
        json.dump(rec, f, indent=1)
    os.replace(tmp, os.path.join(folder, CLASSIFICATION))
    log({'entry': 'classify', 'unit': unit, 'chunk': chunk, 'verdict': 'RECORDED', 'note': note})
    print('CLASSIFIED %s' % note)
    return 0


def chunk_problems(unit, chunk, blend_sha=None):
    """(problems, notes): every reason this chunk may not reach Hadi (empty = deliverable), plus a
    note per classified unit-gate FAIL delivered for his judgment."""
    if not (safe_name(unit) and safe_name(chunk)):
        return ['unit/chunk %r %r: names must be lowercase letters, digits, dashes (no / or ..)' % (unit, chunk)], []
    if not _is_sha(blend_sha):
        return ['%s %s: draft report carries no blend binding (blend_sha256)' % (unit, chunk)], []
    folder = chunk_folder(unit, chunk)
    bind, why = manifest_binding(folder)
    if bind is None:
        return ['%s %s: %s' % (unit, chunk, why)], []
    bad = []
    if blend_sha != bind[0]:
        bad.append('%s %s: assembled from blend %s but its frames were drawn from %s' % (
            unit, chunk, str(blend_sha)[:12], bind[0][:12]))
    checks, cwhy = read_checks(folder)
    if checks is None:
        return bad + ['%s %s: %s' % (unit, chunk, cwhy)], []
    for n in REQUIRED:
        if n not in checks:
            bad.append('%s %s: required film check %s not recorded' % (unit, chunk, n))
    notes = []
    for n, c in sorted(checks.items()):
        if not isinstance(c, dict):
            bad.append('%s %s: film check %s record malformed' % (unit, chunk, n))
        elif c.get('verdict') != 'PASS' and n == 'unit-gate' and c.get('verdict') == 'FAIL':
            probs, note = classified_unit_gate(unit, chunk, c, bind)
            if probs:
                bad += ['%s %s: film check unit-gate FAIL not deliverable: %s' % (unit, chunk, x)
                        for x in probs]
            else:
                notes.append(note)
        elif c.get('verdict') != 'PASS':
            bad.append('%s %s: film check %s %s (rc %s)' % (unit, chunk, n, c.get('verdict'), c.get('rc')))
        elif c.get('blend_sha256') != bind[0] or c.get('manifest_sha256') != bind[1]:
            bad.append('%s %s: film check %s PASS belongs to an older draft of this chunk - rerun it' % (unit, chunk, n))
        elif n in REQUIRED and required_problem(n, c, unit, chunk):
            bad.append('%s %s: required film check %s is not film_gate own run on this chunk (%s)' % (
                unit, chunk, n, required_problem(n, c, unit, chunk)))
    return bad, notes


def report_problems(report_path, seen=None):
    """(problems, judged chunks, unjudged locked parts) for one assemble_draft report. Every report is bound to the
    exact MP4 beside it (out_sha256), so a re-assembly that failed after writing cannot leave a new picture under an
    old passing report."""
    seen = set() if seen is None else seen
    rp = os.path.abspath(report_path)
    if rp in seen:
        return ['report cycle at %s' % rp], [], [], []
    seen.add(rp)
    try:
        rep = json.load(open(rp))
    except (OSError, ValueError) as e:
        return ['draft report unreadable: %s (%s)' % (rp, e.__class__.__name__)], [], [], []
    if not isinstance(rep, dict):
        return ['draft report %s is not an object' % rp], [], [], []
    mp4 = rp[:-len('.report.json')] if rp.endswith('.report.json') else None
    if mp4 is None or not os.path.isfile(mp4):
        return ['assembled draft missing beside its report: %s' % (mp4 or rp)], [], [], []
    if not _is_sha(rep.get('out_sha256')):
        return ['draft report %s carries no out_sha256 (made before KIT-BUILD-NO-CI-GATE-2): re-assemble' % rp], [], [], []
    if sha256(mp4) != rep['out_sha256']:
        return ['%s is not the picture its report judged (SHA-256 differs from out_sha256): re-assemble' % mp4], [], [], []
    kind = rep.get('kind')
    if kind == 'chunk':
        u, c = rep.get('unit'), rep.get('chunk')
        bad, notes = chunk_problems(u, c, rep.get('blend_sha256'))
        return bad, ['%s %s' % (u, c)], [], notes
    if kind == 'unit':
        u, ids = rep.get('unit'), rep.get('chunks') or []
        shas = rep.get('chunk_blend_sha256')
        if not ids:
            return ['unit report %s names no chunks' % rp], [], [], []
        if not isinstance(shas, dict):
            return ['unit report %s carries no per-chunk blend binding (chunk_blend_sha256)' % rp], [], [], []
        bad, notes = [], []
        for c in ids:
            b, nt = chunk_problems(u, c, shas.get(c))
            bad += b; notes += nt
        return bad, ['%s %s' % (u, c) for c in ids], [], notes
    if kind == 'joined':
        parts, psha = rep.get('parts') or [], rep.get('part_sha256')
        if not isinstance(psha, list) or len(psha) != len(parts):
            return ['joined report %s carries no part_sha256 for its parts' % rp], [], [], []
        locked, lwhy = locked_parts()
        bad, judged, unjudged, notes = [], [], [], []
        for p, ps in zip(parts, psha):
            if not (isinstance(p, str) and os.path.isabs(p)):
                bad.append('joined part %r is not an absolute path' % (p,))
                continue
            if not os.path.isfile(p):
                bad.append('joined part missing: %s' % p)
                continue
            got = sha256(p)
            if got != ps:
                bad.append('joined part %s changed after the joined film was assembled' % p)
                continue
            pr = p + '.report.json'
            if os.path.isfile(pr):
                b, j, u, nt = report_problems(pr, seen)
                bad += b; judged += j; unjudged += u; notes += nt
            elif locked is None:
                bad.append('joined part %s has no draft report and %s' % (p, lwhy))
            elif got in locked:
                unjudged.append('%s (locked: %s)' % (p, locked[got]))
            else:
                bad.append('joined part %s has no draft report and is not a recorded locked deliverable' % p)
        if not judged and not bad:
            bad.append('joined report %s has no part with a draft report - nothing to judge' % rp)
        return bad, judged, unjudged, notes
    return ['draft report %s has unknown kind %r' % (rp, kind)], [], [], []


def deliver(report_path, dest):
    rp = os.path.abspath(report_path)
    if not rp.endswith('.report.json'):
        print('film gate deliver: give the assembled draft report (<out>.report.json)', file=sys.stderr)
        return REFUSED
    src = rp[:-len('.report.json')]
    dest = os.path.abspath(dest)
    if os.path.isdir(dest):   # refuse before judging or copying: replace onto a directory crashed, temp left behind
        why = 'destination %s is a directory: give the file path to copy to' % dest
        log({'entry': 'deliver', 'report': rp, 'dest': dest, 'judged': [], 'unjudged_parts': [],
             'verdict': 'REFUSED', 'reason': [why]})
        print('DELIVERY REFUSED BY FILM GATE: %s' % why, file=sys.stderr)
        return REFUSED
    bad, judged, unjudged, notes = report_problems(rp)
    rec = {'entry': 'deliver', 'report': rp, 'dest': dest, 'judged': judged, 'unjudged_parts': unjudged,
           'classified_fails': notes}
    if bad:
        log(dict(rec, verdict='REFUSED', reason=bad))
        print('DELIVERY REFUSED BY FILM GATE: %s' % '; '.join(bad), file=sys.stderr)
        return REFUSED
    want = json.load(open(rp))['out_sha256']
    tmp = dest + '.film-gate-tmp'
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, tmp)
        got = sha256(tmp)
        if got != want:        # the file changed between judging and copying: deliver nothing
            os.unlink(tmp)
            log(dict(rec, verdict='REFUSED', reason=['source changed while copying']))
            print('DELIVERY REFUSED BY FILM GATE: %s changed while copying' % src, file=sys.stderr)
            return REFUSED
        os.replace(tmp, dest)
    except OSError as e:   # unwritable destination (parent is a file, no permission, ...): refuse by name, no temp left
        if os.path.lexists(tmp):
            os.unlink(tmp)
        why = 'could not copy to destination %s (%s: %s)' % (dest, e.__class__.__name__, e)
        log(dict(rec, verdict='REFUSED', reason=[why]))
        print('DELIVERY REFUSED BY FILM GATE: %s' % why, file=sys.stderr)
        return REFUSED
    log(dict(rec, verdict='ADMIT', sha256=got))
    print('FILM GATE OK (deliver): %d chunk(s) carry PASS film checks (%s); copied to %s (sha256 %s)%s' % (
        len(judged), ', '.join(REQUIRED), dest, got[:12],
        ('; locked parts matched by SHA-256, not re-judged: %s' % ', '.join(unjudged)) if unjudged else ''))
    for note in notes:
        print('FILM GATE CLASSIFIED FAIL: %s' % note)
    return 0


def main(argv):
    if len(argv) == 3 and argv[0] in ENTRIES:
        entry, unit, chunk = argv
        info = ci_info()
        log({'entry': entry, 'unit': unit, 'chunk': chunk, 'verdict': 'ADMIT', 'reason': info})
        print('FILM GATE OK (%s %s %s): Blender does not wait on code tests; %s' % (entry, unit, chunk, info))
        return 0
    if len(argv) == 4 and argv[0] == 'record':
        return record(argv[1], argv[2], argv[3], [])
    if len(argv) >= 5 and argv[0] == 'record' and argv[4] == '--':
        return record(argv[1], argv[2], argv[3], argv[5:])
    if len(argv) == 3 and argv[0] == 'deliver':
        return deliver(argv[1], argv[2])
    if len(argv) == 9 and argv[0] == 'classify' and argv[3] == '--by' and argv[5] == '--review' \
            and argv[7] == '--pairs':
        return classify(argv[1], argv[2], argv[4], argv[6], argv[8])
    print('usage: film_gate.py {draft|still} UNIT CHUNK | record UNIT CHUNK {draft-frames|every-frame-compare} | '
          'record UNIT CHUNK EXTRA-NAME -- CMD... | classify UNIT CHUNK --by JOB --review JOB --pairs PAIRS.json | '
          'deliver REPORT.json DEST',
          file=sys.stderr)
    return REFUSED


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
