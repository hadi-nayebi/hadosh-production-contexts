"""Draft renders until lock (Hadi, Dec 25 2026 15:28-15:29, request H143). Plain Python, no Blender.

Hadi: until a unit is locked every render is a fast DRAFT -- 40% resolution (512x288), Cycles samples 1
(measured benchmark DRAFT-BENCH-RES, reviewed right way Dec 25 17:09; H149), every STEP-th frame
on a global grid (default 3 = 10 fps, H147 16:31), each held to the next rendered frame in the encode, the SAME Cycles look as kit/render_preset, rendered per
chunk (a scene of several beats, ~15-30 s) so a fix re-draws only its chunk. Final-quality renders only for locked
units, queued until all video work is done. Method and sources: DRAFT-METHOD.md.

This module holds everything that can be decided without Blender:
  DRAFT_OVERRIDES               default percent 40 and samples 1; percent, samples (H149) and frame step are the
                                ONLY draft parameters that may differ from kit/render_preset.PRESET
  draft_size()                  (512, 288) by default, derived from the preset, never typed twice
  preset_diff(rows)             judges kit render_preset.check(scene) rows for a draft scene
  validate_chunks(table, n)     a unit's chunk table: contiguous tiling of 1..n (no parity rule since H147),
                                unique ids, known keys only -> list of problems (empty = valid)
  render_frames(chunk, step)    grid frames (+ off-grid first frame) rendered for one chunk
  chunk_folder(root, unit, id)  draft/<unit>/<chunk>/
  frame_problems(folder, chunk) {frame: reason} for every rendered frame of the chunk missing, failing png_check at
                                draft size (a 1280x720 final frame in a draft folder is refused by name), or stale:
                                a valid PNG older than the manifest/blend binding predates the rebuild and is
                                refused by name (provenance_anchor; quarantine moves it so a re-draw replaces it)
  chunk_audio_window(chunk)     (start_s, end_s) of the chunk on the unit timeline, frame-exact
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
KIT = os.path.join(PROJECT, 'kit')
PREVIEW = os.path.join(PROJECT, 'unit2-build', 'preview')
for _p in (KIT, PREVIEW):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import render_preset   # noqa: E402  (kit, read-only)
import preview as PV   # noqa: E402  (png_check + hold-twice method, read-only)

FPS = render_preset.PRESET['fps']
DRAFT_OVERRIDES = {'percent': 40, 'samples': 1}
# H147 (Hadi 16:31 Dec 25): draft frame STEP is a parameter, default 3 (10 fps), on a GLOBAL frame grid
# (frames f with (f-1) % step == 0: 1, 4, 7, ...), each rendered frame held up to `step` times to 30 fps.
# A chunk whose first frame is off the grid also renders its first frame (no parity rule on chunk edges).
# The grid is global (a chunk boundary never shifts it). Hadi 16:46 (H149) allowed smaller/grainier drafts;
# the measured benchmark (DRAFT-BENCH-RES, reviewed right way Dec 25 17:09) picked percent 40 / samples 1
# (512x288, 0.74 s/frame vs 2.54 at 50/3; 30/1 is the faster fallback). Draft frames are never reused in a
# final -- finals render every frame at 100%. Percent/samples stay parameters and, with step, are recorded
# in the chunk manifest, so an old 50/3 chunk re-draws under the new default.
DEFAULT_STEP = 3
STEP_RANGE = (1, 10)
PERCENT_RANGE = (10, 100)
PATTERN = PV.PATTERN  # f_%04d.png
CHUNK_KEYS = {'id', 'start', 'end', 'beats', 'note'}
CHUNK_REQUIRED = {'id', 'start', 'end'}
UNIT_RE = re.compile(r'u[0-9]{1,2}\Z', re.ASCII)
# beat ids B### with optional sub-beat .N (B035.1, B052.1, B053.1, B059.1 are real locked beats; never renamed)
BEAT_RE = re.compile(r'B[0-9]{3}(\.[0-9]{1,2})?\Z', re.ASCII)
MANIFEST = 'manifest.json'
MANIFEST_KEYS = {'unit', 'chunk', 'start', 'end', 'percent', 'step', 'samples', 'blend', 'blend_sha256', 'inputs'}
# DRAFT-PRESET-4 (Hadi H149, 16:46 Dec 25): drafts may be smaller AND grainier. Cycles samples is a recorded draft
# parameter like step and percent: default DRAFT_OVERRIDES['samples'] = 1 (benchmark above), never more than
# the final preset (a draft is never dearer than the final), bound in the manifest so a change re-draws the chunk.
SAMPLES_MIN = 1
SHA_RE = re.compile(r'[0-9a-f]{64}\Z', re.ASCII)
# DRAFT-PRESET-3: frames are bound to EVERY input that decides the picture, not only the shot blend
# (REV-DRAFT-PRESET-2 P1: a linked-library fix left the shot SHA unchanged and old frames were kept).
# 'inputs' is None between prep and the Blender stage (pending = unknown provenance), then a list of
# {'kind', 'path', 'sha256'} sorted by path, written by draft_preset.py inside Blender (bind_inputs).
INPUT_KEYS = {'kind', 'path', 'sha256'}
INPUT_KINDS = {'library', 'image', 'font', 'volume', 'cache', 'movieclip', 'script'}
SCRIPT_INPUTS = tuple(os.path.normpath(p) for p in (os.path.join(KIT, 'render_preset.py'),
                                                       os.path.join(HERE, 'draft_preset.py'),
                                                       os.path.join(HERE, 'draft_core.py')))


def _step(step):
    step = DEFAULT_STEP if step is None else step
    if not (type(step) is int and STEP_RANGE[0] <= step <= STEP_RANGE[1]):
        raise ValueError('draft step %r not an int in %d..%d' % (step, STEP_RANGE[0], STEP_RANGE[1]))
    return step


def _pct(percent):
    percent = DRAFT_OVERRIDES['percent'] if percent is None else percent
    if not (type(percent) is int and PERCENT_RANGE[0] <= percent <= PERCENT_RANGE[1]):
        raise ValueError('draft percent %r not an int in %d..%d' % (percent, PERCENT_RANGE[0], PERCENT_RANGE[1]))
    w, h = render_preset.PRESET['resolution']
    if (w * percent) % 100 or (h * percent) % 100 or (w * percent // 100) % 2 or (h * percent // 100) % 2:
        raise ValueError('draft percent %d gives a non-even size from %dx%d (libx264 yuv420p needs even)' % (percent, w, h))
    return percent


def _samples(samples):
    top = render_preset.PRESET['samples']
    samples = DRAFT_OVERRIDES['samples'] if samples is None else samples
    if not (type(samples) is int and SAMPLES_MIN <= samples <= top):
        raise ValueError('draft samples %r not an int in %d..%d (kit preset)' % (samples, SAMPLES_MIN, top))
    return samples


def draft_size(percent=None):
    w, h = render_preset.PRESET['resolution']
    pct = _pct(percent)
    return (w * pct // 100, h * pct // 100)


def preset_diff(rows, percent=None, samples=None):
    """rows = render_preset.check(scene) on a scene after draft apply. Every row must be ok except 'percent' and
    'samples', which must read exactly the draft percent / samples (defaults: DRAFT_OVERRIDES percent 40,
    samples 1). Frame step is not a scene row (it is the -j CLI arg). Returns list of problems (empty = draft look == final
    look). An unknown or missing row name fails, so a preset row added to the kit later is never skipped."""
    want = {'engine', 'samples', 'resolution', 'percent', 'fps', 'filter type', 'filter width', 'view',
            'motion blur off', 'denoise off'}
    bad, seen = [], set()
    for r in rows:
        if not (isinstance(r, (tuple, list)) and len(r) == 3 and isinstance(r[0], str)):
            bad.append('malformed row %r' % (r,)); continue
        name, ok, val = r
        seen.add(name)
        if name == 'percent':
            if not (type(val) is int and val == _pct(percent)):
                bad.append('percent %r != draft %d' % (val, _pct(percent)))
        elif name == 'samples':
            if not (type(val) is int and val == _samples(samples)):
                bad.append('samples %r != draft %d' % (val, _samples(samples)))
        elif name == 'dof off':
            if ok is not True:
                bad.append('dof off differs from preset (%r)' % (val,))
        elif name not in want:
            bad.append('unknown preset row %r (draft judge must be updated with the kit)' % name)
        elif ok is not True:
            bad.append('%s differs from preset (%r): the draft look must equal the final look' % (name, val))
    for name in sorted(want - seen):
        bad.append('preset row %r missing' % name)
    return bad


def validate_chunks(table, n, unit=None):
    """table = {'unit': 'u<N>', 'frames': n, 'chunks': [{'id': 'c01'.., 'start', 'end', 'beats'?, 'note'?}]}.
    unit (when given) must equal the table's unit exactly. Chunk ids are c01, c02, ... in order (exact ASCII).
    beats, when present, is a non-empty list of exact beat ids B### (documentary: frames come from start/end)."""
    bad = []
    if not isinstance(table, dict):
        return ['chunk table must be an object']
    extra = set(table) - {'unit', 'frames', 'chunks', 'source', 'note'}
    if extra:
        bad.append('unknown table keys %s' % sorted(extra))
    u = table.get('unit')
    if not (isinstance(u, str) and UNIT_RE.match(u)):
        bad.append('unit %r is not u<N>' % (u,))
    elif unit is not None and u != unit:
        bad.append('table unit %r != %r' % (u, unit))
    if not (type(n) is int and n >= 2):
        return bad + ['n must be an int >= 2, got %r' % (n,)]
    if not (type(table.get('frames')) is int and table['frames'] == n):
        bad.append('frames %r != unit length %d' % (table.get('frames'), n))
    ch = table.get('chunks')
    if not (isinstance(ch, list) and ch):
        return bad + ['chunks must be a non-empty list']
    ids, expect = set(), 1
    for i, c in enumerate(ch):
        tag = 'chunk #%d' % i
        if not isinstance(c, dict):
            bad.append('%s not an object' % tag); expect = None; continue
        tag = 'chunk %r' % (c.get('id'),)
        if set(c) - CHUNK_KEYS:
            bad.append('%s unknown keys %s' % (tag, sorted(set(c) - CHUNK_KEYS)))
        if CHUNK_REQUIRED - set(c):
            bad.append('%s missing %s' % (tag, sorted(CHUNK_REQUIRED - set(c)))); expect = None; continue
        cid, s, e = c['id'], c['start'], c['end']
        want_id = 'c%02d' % (i + 1)
        if not (isinstance(cid, str) and cid == want_id):
            bad.append('%s id must be %r (chunks numbered c01, c02, ... in order)' % (tag, want_id))
        elif cid in ids:
            bad.append('%s duplicate id' % tag)
        else:
            ids.add(cid)
        if not (type(s) is int and type(e) is int):
            bad.append('%s start/end must be ints' % tag); expect = None; continue
        if not (1 <= s <= e <= n):
            bad.append('%s range %d-%d outside 1..%d' % (tag, s, e, n))
        if expect is not None and s != expect:
            bad.append('%s starts at %d, expected %d (gap or overlap)' % (tag, s, expect))
        expect = e + 1
        if 'beats' in c:
            b = c['beats']
            if not (isinstance(b, list) and b and all(isinstance(x, str) and BEAT_RE.match(x) for x in b)
                    and len(set(b)) == len(b)):
                bad.append('%s beats must be a non-empty list of unique beat ids B### or B###.N' % tag)
        if 'note' in c and not isinstance(c['note'], str):
            bad.append('%s note must be text' % tag)
    if expect is not None and expect != n + 1:
        bad.append('chunks end at %d, unit has %d frames (not covered to the end)' % (expect - 1, n))
    return bad


def on_grid(f, step=None):
    return (f - 1) % _step(step) == 0


def render_frames(chunk, step=None):
    """Frames rendered for one chunk: the global grid frames (f-1) % step == 0 inside start..end, plus the
    chunk's first frame when it is off the grid (so no output frame ever holds a frame from another chunk)."""
    st = _step(step); s, e = chunk['start'], chunk['end']
    first = s + (-(s - 1)) % st
    out = list(range(first, e + 1, st))
    return out if (out and out[0] == s) else [s] + out


chunk_frames = render_frames   # older name (probes, DRAFT-PRESET-2 callers)


def held_frames(chunk, step=None):
    """Source image for every output frame start..end: the nearest earlier rendered frame (held up to step times)."""
    rf = render_frames(chunk, step); out, k = [], 0
    for t in range(chunk['start'], chunk['end'] + 1):
        while k + 1 < len(rf) and rf[k + 1] <= t:
            k += 1
        out.append(rf[k])
    return out


def chunk_folder(root, unit, cid):
    return os.path.join(root, unit, cid)


def provenance_anchor(folder):
    """(anchor_mtime, None) or (None, reason): a frame drawn for the chunk's current binding is newer than
    the manifest that binds it (written at prep, rewritten at bind before any frame is drawn; a rewrite
    after frames exist supersedes them). A valid PNG older than that anchor predates the rebuild/binding --
    stale provenance, however good its pixels (KIT-DRAFTFRAMES-PROVENANCE: quarantine + manifest SHA alone
    could not tell it from a fresh frame). The blend's own mtime is NOT the anchor: the manifest already
    binds the blend by SHA-256 (a changed blend refuses in manifest_problems), and the blend path may since
    have been rebuilt in place for a later chunk while this chunk's frames honestly came from the named SHA
    (selftest mixed-blends unit). A missing/malformed manifest is unjudged provenance and refuses by name."""
    m, why = read_manifest(folder)
    if m is None:
        return None, 'provenance unjudged: %s' % why
    return os.path.getmtime(os.path.join(folder, MANIFEST)), None


def frame_problems(folder, chunk, step=None, percent=None):
    w, h = draft_size(percent)
    anchor, why = provenance_anchor(folder)
    out = {}
    for f in render_frames(chunk, step):
        q = os.path.join(folder, PATTERN % f)
        ok, reason = PV.png_check(q, w, h)
        if not ok:
            out[f] = reason
        elif why is not None:
            out[f] = why
        elif os.path.getmtime(q) < anchor:
            out[f] = ('stale frame: mtime %.3f predates the chunk binding %.3f (manifest); '
                      'drawn before the current blend was bound, provenance stale' %
                      (os.path.getmtime(q), anchor))
    return out


def chunk_audio_window(chunk):
    return ((chunk['start'] - 1) / FPS, chunk['end'] / FPS)


def output_frames(chunk):
    """Frames in the chunk's 30 fps draft video: every timeline frame start..end (each rendered image held until
    the next rendered frame, draft_core.held_frames)."""
    return chunk['end'] - chunk['start'] + 1


# ---- chunk tables + CLI (used by render_chunk.sh and assemble_draft.py)
def table_path(root, unit):
    return os.path.join(root, unit, 'chunks.json')


def load_table(root, unit, n):
    import json
    p = table_path(root, unit)
    try:
        t = json.load(open(p))
    except (OSError, ValueError) as e:
        raise SystemExit('chunk table %s unreadable: %s' % (p, e))
    bad = validate_chunks(t, n, unit)
    if bad:
        raise SystemExit('chunk table %s REFUSED: %s' % (p, '; '.join(bad)))
    return t


def find_chunk(table, cid):
    for c in table['chunks']:
        if c['id'] == cid:
            return c
    raise SystemExit('no chunk %r in table (have %s)' % (cid, [c['id'] for c in table['chunks']]))


def sha256_file(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def want_manifest(unit, chunk, blend, blend_sha, inputs=None, step=None, percent=None, samples=None):
    return {'unit': unit, 'chunk': chunk['id'], 'start': chunk['start'], 'end': chunk['end'],
            'percent': _pct(percent), 'step': _step(step), 'samples': _samples(samples), 'blend': os.path.abspath(blend), 'blend_sha256': blend_sha,
            'inputs': inputs}


# ---- input set (DRAFT-PRESET-3). Plain Python over a bpy.data-like object so it is tested with a fake bpy.
def resolve_path(path, owner_lib, blend_path):
    """Blender path semantics AFTER LOAD (DRAFT-PRESET-4, REV-DRAFT-PRESET-3 H1-H3):
    - every Library.filepath, direct OR indirect, that is relative ('//...') is relative to the MAIN (shot) blend:
      Blender's readfile.cc fix_relpaths_library re-makes each relative library path from its absolute path
      relative to the main file at load, so an indirect library is never resolved against its parent library;
    - a path owned by a linked datablock (image/font/... with .library set) is relative to that library's file,
      whose own path is resolved as above.
    This is exactly bpy.path.abspath(lib.filepath) for libraries and bpy.path.abspath(fp, library=idb.library) for
    owned data (scripts/modules/bpy/path.py: start = dirname(abspath(library.filepath))). owner_lib=None means
    local data of the shot blend; pass owner_lib=None for a Library's own filepath."""
    if not isinstance(path, str) or not path:
        raise ValueError('empty file path')
    if path.startswith('//'):
        if owner_lib is None:
            base = blend_path
        else:
            base = resolve_path(getattr(owner_lib, 'filepath', ''), None, blend_path)
        path = os.path.join(os.path.dirname(base), path[2:])
    return os.path.normpath(os.path.abspath(path))


def abspath_mismatches(data, blend_path, abspath):
    """Fidelity check run INSIDE Blender with abspath=bpy.path.abspath, before binding: the (kind, path) set that
    input_files resolved must equal the set Blender's own bpy.path.abspath gives for the same datablocks
    (libraries: abspath(lib.filepath); owned data: abspath(fp, library=idb.library)). Returns the differences by
    name (empty = our path rule is Blender's). Refusals (sequences, missing paths) stay input_files' job."""
    groups = (('image', 'images'), ('font', 'fonts'), ('volume', 'volumes'), ('cache', 'cache_files'),
              ('movieclip', 'movieclips'))
    theirs = set()
    for lib in getattr(data, 'libraries', []) or []:
        if not _packed(lib):
            theirs.add(('library', os.path.normpath(os.path.abspath(abspath(lib.filepath)))))
    for kind, attr in groups:
        for idb in getattr(data, attr, []) or []:
            fp = getattr(idb, 'filepath', '')
            if (not isinstance(fp, str) or not fp or getattr(idb, 'users', 1) == 0 or _packed(idb)
                    or (kind == 'font' and fp == '<builtin>')
                    or (kind == 'image' and getattr(idb, 'source', 'FILE') in ('GENERATED', 'VIEWER'))):
                continue
            lib = getattr(idb, 'library', None)
            theirs.add((kind, os.path.normpath(os.path.abspath(abspath(fp, library=lib) if lib is not None
                                                               else abspath(fp)))))
    ours = {(k, p) for k, p, _ in input_files(data, blend_path)}
    return (['ours only: %s %s' % x for x in sorted(ours - theirs)] +
            ['blender only: %s %s' % x for x in sorted(theirs - ours)])


def _packed(idb):
    return bool(getattr(idb, 'packed_file', None)) or bool(list(getattr(idb, 'packed_files', None) or []))


def input_files(data, blend_path):
    """[(kind, abs_path, who)] for every external file the render reads, beyond the shot blend itself:
    every library (direct + indirect) and every used (users > 0), unpacked image / font / volume / cache file /
    movie clip, resolved against its owner. Packed data lives inside a blend that is already hashed. A file
    pattern that names many files (image SEQUENCE/TILED (UDIM), volume sequence) is refused by name: one hash
    would not cover every file it reads. Scripts are added by collect_inputs."""
    out = []
    for lib in getattr(data, 'libraries', []) or []:
        if _packed(lib):
            continue
        out.append(('library', resolve_path(lib.filepath, None, blend_path),
                    'library %r' % getattr(lib, 'name', lib.filepath)))
    groups = (('image', 'images'), ('font', 'fonts'), ('volume', 'volumes'), ('cache', 'cache_files'),
              ('movieclip', 'movieclips'))
    for kind, attr in groups:
        for idb in getattr(data, attr, []) or []:
            name = getattr(idb, 'name', '?')
            if getattr(idb, 'users', 1) == 0 or _packed(idb):
                continue
            fp = getattr(idb, 'filepath', '')
            if kind == 'font' and fp == '<builtin>':
                continue
            if kind == 'image':
                src = getattr(idb, 'source', 'FILE')
                if src in ('GENERATED', 'VIEWER'):
                    continue
                if src not in ('FILE', 'MOVIE'):
                    raise SystemExit('draft inputs REFUSED: image %r source %s names many files (one hash cannot '
                                     'bind them)' % (name, src))
            if kind == 'volume' and getattr(idb, 'is_sequence', False):
                raise SystemExit('draft inputs REFUSED: volume %r is a file sequence' % name)
            try:
                path = resolve_path(fp, getattr(idb, 'library', None), blend_path)
            except ValueError:
                raise SystemExit('draft inputs REFUSED: %s %r has no file path' % (kind, name))
            out.append((kind, path, '%s %r' % (kind, name)))
    return out


def collect_inputs(data, blend_path):
    """Manifest input list: input_files + SCRIPT_INPUTS, each hashed. A missing/unreadable file is refused by
    name (the render would read a missing texture or library: a broken picture, never a draft)."""
    seen = {}
    for kind, path, who in input_files(data, blend_path) + [('script', p, 'script') for p in SCRIPT_INPUTS]:
        if os.path.normpath(path) == os.path.normpath(os.path.abspath(blend_path)):
            continue  # the shot blend is bound by blend_sha256
        if path in seen:
            continue
        if not os.path.isfile(path):
            raise SystemExit('draft inputs REFUSED: %s file missing: %s' % (who, path))
        try:
            sha = sha256_file(path)
        except OSError as e:
            raise SystemExit('draft inputs REFUSED: %s unreadable: %s (%s)' % (who, path, e))
        seen[path] = {'kind': kind, 'path': path, 'sha256': sha}
    return [seen[p] for p in sorted(seen)]


def inputs_shape_problems(inputs):
    """A recorded input set must be a list of {kind, path, sha256}, sorted by unique absolute path, known kinds,
    hex SHA-256, and must name every SCRIPT_INPUTS file as a script (a set without them binds nothing about the
    look)."""
    if not isinstance(inputs, list):
        return ['manifest inputs is %s, not a list' % type(inputs).__name__]
    bad, paths = [], []
    for i, x in enumerate(inputs):
        if not (isinstance(x, dict) and set(x) == INPUT_KEYS):
            bad.append('manifest input #%d malformed (keys must be %s)' % (i, sorted(INPUT_KEYS))); continue
        if not (isinstance(x['kind'], str) and x['kind'] in INPUT_KINDS):
            bad.append('manifest input #%d kind %r unknown' % (i, x['kind']))
        if not (isinstance(x['path'], str) and os.path.isabs(x['path']) and os.path.normpath(x['path']) == x['path']):
            bad.append('manifest input #%d path %r not a normalised absolute path' % (i, x['path'])); continue
        if not (isinstance(x['sha256'], str) and SHA_RE.match(x['sha256'])):
            bad.append('manifest input %s sha256 malformed' % x['path'])
        paths.append(x['path'])
    if paths != sorted(set(paths)):
        bad.append('manifest input paths not unique + sorted')
    scripts = {x['path'] for x in inputs if isinstance(x, dict) and x.get('kind') == 'script'
               and isinstance(x.get('path'), str)}
    for p in SCRIPT_INPUTS:
        if p not in scripts:
            bad.append('manifest input set lacks script %s' % p)
    return bad


def input_problems(inputs):
    """Re-hash every recorded input. Each changed / missing / unreadable file is named."""
    if inputs is None:
        return ['manifest input set missing (frames not yet bound to libraries/images/fonts/presets by the '
                'Blender stage: unknown provenance)']
    bad = inputs_shape_problems(inputs)
    if bad:
        return bad
    for x in inputs:
        p = x['path']
        if not os.path.isfile(p):
            bad.append('input %s %s missing' % (x['kind'], p)); continue
        try:
            sha = sha256_file(p)
        except OSError as e:
            bad.append('input %s %s unreadable (%s)' % (x['kind'], p, e)); continue
        if sha != x['sha256']:
            bad.append('input %s %s changed (sha256 %s.. != recorded %s..)' % (x['kind'], p, sha[:12], x['sha256'][:12]))
    return bad


def read_manifest(folder):
    """-> (dict, None) or (None, reason). Malformed = unknown provenance."""
    import json
    p = os.path.join(folder, MANIFEST)
    if not os.path.lexists(p):
        return None, 'manifest missing'
    try:
        m = json.load(open(p))
    except (OSError, ValueError) as e:
        return None, 'manifest unreadable (%s)' % e
    if not isinstance(m, dict) or set(m) != MANIFEST_KEYS:
        return None, 'manifest keys %r != %r' % (sorted(m) if isinstance(m, dict) else type(m).__name__,
                                                   sorted(MANIFEST_KEYS))
    if not (isinstance(m['blend_sha256'], str) and SHA_RE.match(m['blend_sha256'])):
        return None, 'manifest blend_sha256 malformed'
    for k in ('start', 'end', 'percent', 'step', 'samples'):
        if type(m[k]) is not int:
            return None, 'manifest %s not an int' % k
    if not (isinstance(m['unit'], str) and isinstance(m['chunk'], str) and isinstance(m['blend'], str)):
        return None, 'manifest unit/chunk/blend not text'
    if m['inputs'] is not None:
        bad = inputs_shape_problems(m['inputs'])
        if bad:
            return None, '; '.join(bad)
    return m, None


def manifest_problems(folder, unit, chunk, blend_sha, step=None, percent=None, samples=None):
    """Frames in a chunk folder are trusted only when its manifest names exactly this unit, chunk, range,
    draft percent and blend SHA-256. Every difference is named (empty = frames were drawn by this blend)."""
    m, why = read_manifest(folder)
    if m is None:
        return [why]
    bad = []
    for k, v in (('unit', unit), ('chunk', chunk['id']), ('start', chunk['start']), ('end', chunk['end']),
                 ('percent', _pct(percent)), ('step', _step(step)), ('samples', _samples(samples)),
                 ('blend_sha256', blend_sha)):
        if m[k] != v or type(m[k]) is not type(v):
            bad.append('manifest %s %r != %r' % (k, m[k], v))
    return bad + input_problems(m['inputs'])


def supersede_chunk(folder, reason):
    """Move EVERY frame (and the old manifest) of the chunk folder to folder/_superseded/<time>/ (recoverable),
    so a no-overwrite render re-draws all of them. Returns frame names moved."""
    import shutil, time
    names = sorted(x for x in os.listdir(folder) if x.startswith('f_') and x.endswith('.png'))
    mp = os.path.join(folder, MANIFEST)
    if not names and not os.path.lexists(mp):
        return []
    base = os.path.join(folder, '_superseded', time.strftime('%Y%m%d-%H%M%S') + '-%d' % os.getpid())
    dest, k = base, 0
    while os.path.lexists(dest):
        k += 1; dest = '%s-%d' % (base, k)
    os.makedirs(dest)
    for x in names:
        shutil.move(os.path.join(folder, x), os.path.join(dest, x))
    if os.path.lexists(mp):
        shutil.move(mp, os.path.join(dest, MANIFEST))
    with open(os.path.join(dest, 'WHY.txt'), 'w') as f:
        f.write(reason + '\n')
    return names


def quarantine_chunk(folder, chunk, unit=None, blend_sha=None, step=None, percent=None, samples=None):
    """Before a (re)draw. (1) Provenance: unless the manifest names exactly this unit/chunk/range/percent/blend
    SHA AND every recorded input (libraries, images, fonts, preset scripts) still hashes the same, every existing
    frame is moved to _superseded/ (a missing manifest, or a call without blend_sha, is
    unknown provenance and supersedes too). (2) Damaged/placeholder rendered frames go to _damaged/ (AGENTS.md resume
    rule). Returns sorted rendered-frame numbers moved out of the chunk range."""
    import shutil, time
    os.makedirs(folder, exist_ok=True)
    moved = set()
    p = manifest_problems(folder, unit, chunk, blend_sha, step, percent, samples) if blend_sha else ['no blend SHA given']
    if p:
        for x in supersede_chunk(folder, '; '.join(p)):
            try:
                moved.add(int(x[2:-4]))
            except ValueError:
                pass
    w, h = draft_size(percent)
    anchor, _why = provenance_anchor(folder)
    for f in render_frames(chunk, step):
        q = os.path.join(folder, PATTERN % f)
        # damaged/placeholder, or stale provenance (valid PNG predating the binding): either way the
        # no-overwrite render would keep it, so it moves out and the re-draw replaces it
        if os.path.lexists(q) and (not PV.png_check(q, w, h)[0]
                                   or (anchor is not None and os.path.getmtime(q) < anchor)):
            d = os.path.join(folder, '_damaged'); os.makedirs(d, exist_ok=True)
            shutil.move(q, os.path.join(d, (PATTERN % f) + '.' + time.strftime('%Y%m%d-%H%M%S'))); moved.add(f)
    rf = set(render_frames(chunk, step))
    return sorted(f for f in moved if f in rf)


def _write_manifest(folder, m):
    import json
    tmp = os.path.join(folder, MANIFEST + '.tmp')
    with open(tmp, 'w') as f:
        json.dump(m, f, indent=1)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, os.path.join(folder, MANIFEST))


def prep_chunk(folder, unit, chunk, blend, step=None, percent=None, samples=None):
    """render_chunk.sh prep (outside Blender). Resume only when the manifest matches this blend/range AND every
    recorded input re-hashes equal: then the manifest (with its input set) is kept. Otherwise every frame is
    superseded and a manifest with inputs=None (pending) is written; the Blender stage (bind_inputs) fills it
    before any frame is drawn."""
    sha = sha256_file(blend)
    moved = quarantine_chunk(folder, chunk, unit, sha, step, percent, samples)
    m, _ = read_manifest(folder)
    if m is None or manifest_problems(folder, unit, chunk, sha, step, percent, samples):
        _write_manifest(folder, want_manifest(unit, chunk, blend, sha, None, step, percent, samples))
    return {'moved': moved, 'blend_sha256': sha, 'step': _step(step), 'percent': _pct(percent),
            'samples': _samples(samples)}


def bind_inputs(folder, unit, cid, blend, inputs, step=None, percent=None, samples=None):
    """Blender stage (draft_preset.py, before rendering): record the input set Blender actually loaded.
    The manifest must already be prep's for this unit/chunk/blend (else refuse: prep did not run or the blend
    changed after prep). Pending (None) with frames present, or a recorded set different from `inputs`
    (a file added/removed/changed), supersedes every frame -- same as a blend change -- then writes the set.
    Returns {'superseded': [...frame names], 'inputs': n}."""
    m, why = read_manifest(folder)
    if m is None:
        raise SystemExit('draft bind REFUSED: %s (run render_chunk.sh prep first)' % why)
    sha = sha256_file(blend)
    for k, v in (('unit', unit), ('chunk', cid), ('blend_sha256', sha), ('percent', _pct(percent)),
                 ('step', _step(step)), ('samples', _samples(samples))):
        if m[k] != v:
            raise SystemExit('draft bind REFUSED: manifest %s %r != %r (blend changed after prep?)' % (k, m[k], v))
    frames = [x for x in os.listdir(folder) if x.startswith('f_') and x.endswith('.png')]
    gone = []
    if inputs_shape_problems(inputs):
        raise SystemExit('draft bind REFUSED: ' + '; '.join(inputs_shape_problems(inputs)))
    if m['inputs'] != inputs:
        if frames:
            reason = ('input set pending at bind (unknown provenance)' if m['inputs'] is None else
                      'input set changed at bind: ' + '; '.join(_inputs_diff(m['inputs'], inputs)))
            gone = supersede_chunk(folder, reason)
        m = dict(m, inputs=inputs)
        _write_manifest(folder, m)
    return {'superseded': gone, 'inputs': len(inputs)}


def _inputs_diff(old, new):
    o = {x['path']: x for x in old or []}; n = {x['path']: x for x in new}
    out = ['added %s' % p for p in sorted(set(n) - set(o))] + ['removed %s' % p for p in sorted(set(o) - set(n))]
    out += ['changed %s' % p for p in sorted(set(o) & set(n)) if o[p] != n[p]]
    return out or ['same files, different record']


def blender_frame_args(chunk, step=None):
    """Blender CLI frame args (after -P) that render exactly render_frames(chunk, step): an off-grid first frame
    with -f, then the grid with -s/-e/-j/-a (Blender's frame Step from the first grid frame)."""
    st = _step(step); rf = render_frames(chunk, st); args = []
    grid = [f for f in rf if on_grid(f, st)]
    if rf[0] not in grid:
        args += ['-f', str(rf[0])]
    if grid:
        args += ['-s', str(grid[0]), '-e', str(chunk['end']), '-j', str(st), '-a']
    return args


def audio_samples(path):
    """(samples, rate, codec) of the first audio stream, via ffprobe duration_ts (exact for PCM wav)."""
    import json, subprocess
    o = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                                            'stream=codec_name,sample_rate,duration_ts,time_base', '-of', 'json',
                                            path]))
    st = (o.get('streams') or [None])[0]
    if not st:
        raise SystemExit('REFUSED audio %s: no audio stream' % path)
    rate = int(st['sample_rate'])
    tb = st.get('time_base', '1/%d' % rate)
    if tb != '1/%d' % rate:
        raise SystemExit('REFUSED audio %s: time_base %s is not 1/sample_rate' % (path, tb))
    return int(st['duration_ts']), rate, st['codec_name']


def audio_problems(path, frames):
    """The audio must be exactly `frames` video frames long: PCM to the sample; compressed (e.g. AAC in a
    published joined film) within one codec frame (1024 samples, < one video frame). Empty list = bound."""
    if not path or not os.path.isfile(path):
        return ['audio %r missing' % (path,)]
    samples, rate, codec = audio_samples(path)
    want = frames * rate / FPS
    tol = 0 if codec.startswith('pcm_') else 1024
    if want != int(want):
        return ['audio rate %d does not divide into %d fps frames' % (rate, FPS)]
    if abs(samples - int(want)) > tol:
        return ['audio %s is %d samples (%.3f s), expected %d (%d frames = %.3f s) +-%d' %
                (os.path.basename(path), samples, samples / rate, int(want), frames, frames / FPS, tol)]
    return []


if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['range', 'blender-args', 'prep', 'check'])
    ap.add_argument('unit'); ap.add_argument('chunk'); ap.add_argument('--frames', type=int, required=True)
    ap.add_argument('--step', type=int, default=None); ap.add_argument('--percent', type=int, default=None)
    ap.add_argument('--samples', type=int, default=None)
    ap.add_argument('--root', default=os.path.join(PROJECT, 'draft'))
    ap.add_argument('--blend')
    a = ap.parse_args()
    if a.cmd in ('prep', 'check') and not a.blend:
        raise SystemExit('%s needs --blend (frames are bound to the blend that drew them)' % a.cmd)
    c = find_chunk(load_table(a.root, a.unit, a.frames), a.chunk)
    folder = chunk_folder(a.root, a.unit, a.chunk)
    if a.cmd == 'range':
        print(c['start'], c['end'])
    elif a.cmd == 'blender-args':
        print(' '.join(blender_frame_args(c, a.step)))
    elif a.cmd == 'prep':
        print(json.dumps(prep_chunk(folder, a.unit, c, a.blend, a.step, a.percent, a.samples)))
    else:
        p = frame_problems(folder, c, a.step, a.percent)
        mp = manifest_problems(folder, a.unit, c, sha256_file(a.blend), a.step, a.percent, a.samples)
        print(json.dumps({'chunk': a.chunk, 'step': _step(a.step), 'percent': _pct(a.percent),
                          'samples': _samples(a.samples),
                          'rendered_frames': len(render_frames(c, a.step)), 'problems': len(p),
                          'first': sorted(p)[:10], 'manifest_problems': mp}))
        sys.exit(1 if (p or mp) else 0)
