#!/usr/bin/env python3
"""container_checks — generic, video-agnostic proofs for the container-creating JSON jobs
(video root, empty unit, unit pointer, empty beat containers). Written for Noema's r1 reviews of
VIDEO-CREATE / UNIT-CREATE / BEAT-CREATE (2026-12-15): every check reads the file the job created,
never a config-listed stand-in, and refuses the planted inputs those reviews ran.

Usage (paths relative to cwd; exit 0 ok · 1 finding · 2 usage/unreadable):
  video-root  FILE --standards STD_JSON [--config CFG]
        schema compartments/3; top keys exactly schema/video (_readme refused, VIDEO-CREATE r7); /video has exactly units, standards,
        music; units == [] (a list); music is null; standards == STD_JSON (the four groups transcript,
        audio, visual, structure, each a non-empty list of {id,...}); no schema_version; no beats,
        scenes or stored-time key anywhere in the root. Duplicate standard ids within a group and
        id-only entries (no non-empty rule text; entry shape id+rule+source) refuse, root and source
        both strict-loaded (duplicate JSON keys refuse). With --config, STD_JSON must be the file the
        config standards pointer names (standards_file/standards_source, or standards when that file
        is four-group shaped; queueR56 VIDEO-CREATE hardening, script side ready for the type to pass it).
  unit-empty  FILE --id ID --title TITLE
        schema compartments/3; top keys exactly schema/unit; /unit has exactly id, title, scenes, beats;
        id/title equal the instance scope; scenes == [] and beats == []; no music key (music is video level).
  pointer     VIDEO --id ID --include FILE --order LIST [--before BEFORE_VIDEO]
        every /video/units entry is exactly {id, include}; {ID, FILE} present exactly once; no duplicate id
        or include; ids keep the order of LIST (one id per line: the locked unit list); with --before,
        the after list minus the new entry equals the before list (shifted indices, nothing else changed)
        and nothing outside /video/units changed.
  no-pointer  VIDEO --id ID        claim refusal: exit 1 if /video/units already holds ID
  beats-empty UNIT --transcript LOCKED_MD --transcript-sha BLOB_SHA [--before BEFORE_UNIT]
        beat ids == the first-column ids of the locked transcript beat table, in order, unique; every beat
        has exactly id, scene_id, state, text, audio, visual, choreo, meta with scene_id null (unassigned;
        SCENE-CREATE assigns it), state "empty", text/audio/visual/meta {} and choreo []; with --before,
        before /unit/beats was [] and nothing outside /unit/beats changed. Both files must be the exact
        UNIT-CREATE unit shape (BEAT-CREATE r7): top keys exactly schema/unit, unit keys exactly
        id/title/scenes/beats, scenes the empty list. Exactly one beat table: a second
        beat-header table refuses instead of being dropped (r8), under rendered-equivalent
        headers too (**beat**, `beat`, beat_id, beats, no-leading-pipe rows, zero-width
        inside the header cell; r9).
  beat-map    LOCKED_MD [--out LIST]   print/write the beat ids of the locked transcript table (one per line)
  bound       --config CFG --target FILE (--root | --unit-id ID) [--defer C17,...]
        check_all bound to the created file (core = plans/core/compartments/compartments_core.py,
        resolved relative to this script, never cwd): the config root (or the config entry for ID) must resolve to
        FILE and FILE must exist; then the compartments core runs on FILE itself (root: check_root; unit:
        check_unit with foreign ids from the other present units). Findings whose check id is in --defer
        are reported as deferred, not failed (name the producing type in the job). Other units' missing or
        legacy state is not this job's output and is listed, never excused by a worker-filled list.
  empty-play  FILE --standards TIMING_JSON [--player JS] [--player-sha256 HEX64]
              [--standards-sha256 HEX64] [--config CFG]
        load FILE through the compartment player (default plans/context/compartment_player.js,
        resolved relative to this script, never cwd; --player names the exact file run):
        resolveCompartments + compartmentsToScene must not throw AND the resolved result must
        actually contain this unit (id + beat ids, compared as a set: JS orders integer-like
        beat keys numerically, r7) or, for a root, every listed unit (BEAT-CREATE
        r6: a fake no-op player exiting units 0 passed). The timing standards must carry the
        timing-standards/1 schema with a standards object of numeric offsets, and every
        resolved beat must carry the real player open/duration/points fields (r7: fabricated
        standards {} / {banana:999} and an echo player pinned to their own sha passed). Mutated probe
        documents must resolve with responding opens/durations/points, so an upgraded echo
        fabricating open 0/duration 0/points {} refuses too (r8); the probe ids and
        silent/pause/lead/take/tail/word/offset values are randomised per run, so a
        probe-aware echo resolving only the old fixed __probe__ document refuses (r9). When a sha256 pin is given (BEAT-CREATE
        resolve pins player_file/timing_standards bytes) it must be a full lower-case 64-hex
        equal to the file bytes; an empty/mismatched pin refuses, so fabricated timing
        standards {} / {banana:999} cannot seal. Root includes resolve relative to FILE. With --config, TIMING_JSON must be the timing file the
        config names (timing_standards/timing/timing_standards_file, or standards when that file is
        timing-shaped); a root document's standards groups are also checked for duplicate ids and
        id-only entries (queueR56).
  note        FILE --instance ID [--keys k1,k2] [--expect k=v,...]
        hq note non-empty, names ID, each key has a non-empty `key: value` line, expected values match.
  beat-note   FILE --instance ID --unit UNIT --transcript LOCKED_MD --transcript-sha BLOB_SHA
              --config CFG --player PLAYER [--player-sha256 HEX64]
              [--standards TIMING_JSON --standards-sha256 HEX64]
        BEAT-CREATE submit note bound to reality (Noema r3): exactly one line each of instance/
        beat_ids/player/created_sha/source_shas/empty_play; beat_ids == beat-map of the locked
        transcript (comma-joined, in order) and == the unit's beat ids; player == PLAYER and that
        file exists; created_sha == git blob sha1 of UNIT bytes; source_shas ==
        <blob sha1 of LOCKED_MD>,<blob sha1 of CFG>; empty_play yes. An all-x note refuses.
        --transcript-sha is required (empty/missing refuses, r6); player/standards sha256 pins,
        when given, must match those files' bytes exactly (empty pin refuses); duplicate or
        contradictory key lines in capital/indented/bullet/bold/equals/heading/table/checkbox/
        hyphenated/bare form, verdict/lifecycle FAILED, a non-positive outcome and a negated
        or nothing-created result refuse (r7/r8), as do flow-mapping, italic, link-reference
        and bare-table key lines, plain FAILED lines, an unsuccessfully result and
        zero-width/BOM/fullwidth-colon key forms (r9); timing standards shape validated as in empty-play.
  video-note  FILE --instance ID --config CFG --created ROOT --reference REF --player-origin ORIGIN --player JS
        VIDEO-CREATE submit note bound to proof (Noema r4 + n-1808): exactly one line each of
        instance/empty_play/player/created_sha/config_sha/reference/player_origin; empty_play yes;
        player == JS (the player empty-play actually ran), that file exists non-empty, is .js and
        defines resolveCompartments + compartmentsToScene (/etc/passwd / nonexistent refused, r5);
        created_sha/config_sha are the full git blob sha1 of ROOT/CFG bytes; reference and
        player_origin equal both the resolve values given and the config's top-level
        reference/player_origin (config strict-loaded); reference is <plain-token>@<7-64 hex> with no
        path separators; exact note key set: any other key line in any markdown form (bold/underscore/
        zero-width/table duplicate pins, result/verdict FAILED, score/approved/winner) refuses (queueR56);
        player_origin is a strict https
        origin (valid host labels, no empty label/trailing dot, port 1-65535, no path/query/fragment).
  selftest
"""
import hashlib, json, os, re, secrets, subprocess, sys, tempfile, shutil, unicodedata

SCHEMA = 'compartments/3'
GROUPS = ('transcript', 'audio', 'visual', 'structure')
TIME_KEYS = {'t', 't0', 't1', 'at', 'time', 'start', 'end', 'start_s', 'end_s', 'dur_s', 'duration', 'duration_s',
             'film_t', 'abs_t', 'offset_s', 'open_s'}
BEAT_KEYS = {'id', 'scene_id', 'state', 'text', 'audio', 'visual', 'choreo', 'meta'}
HERE = os.path.dirname(os.path.abspath(__file__))


def load(p):
    with open(p) as f:
        return json.load(f)


def load_strict(p):
    """JSON load refusing duplicate keys (BEAT-CREATE r5: duplicate beats
    keys filled-then-empty last-wins passed beats-empty)."""
    dup = []
    def hook(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen: dup.append(k)
            seen[k] = v
        return seen
    with open(p) as f:
        d = json.load(f, object_pairs_hook=hook)
    if dup:
        raise ValueError(f'{p}: duplicate JSON keys {sorted(set(dup))}')
    return d


BEAT_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')


def player_errs(player):
    """The player proof video-note already had (BEAT-CREATE r5: /etc/passwd,
    an empty player.js and a symlink to /etc/passwd all sealed exit 0)."""
    if not player:
        return ['player not given (--player required: the pinned player empty-play ran)']
    real = os.path.realpath(player)
    if not os.path.isfile(real) or os.path.getsize(real) == 0:
        return [f'player file {player!r} does not exist or is empty']
    if not real.endswith('.js'):
        return [f'player file {player!r} resolves to {real!r}, not a .js player']
    src = open(real, encoding='utf-8', errors='replace').read()
    return [f'player file {player!r} does not define {fn} (not the compartment player)'
            for fn in ('resolveCompartments', 'compartmentsToScene') if fn not in src]


def _sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def pin_errs(path, want, label):
    """BEAT-CREATE r6: sha-pin player/timing-standards bytes from resolve.
    A pin argument present but empty/malformed/mismatched refuses; callers
    that pass no pin (other types) keep their existing contract, and the
    BEAT-CREATE deliverables always pass both pins."""
    if want is None:
        return []
    if not re.fullmatch(r'[0-9a-f]{64}', want or ''):
        return [f'{label} sha256 pin {want!r} is not a full lower-case 64-hex sha256 (empty pin refuses)']
    if not path or not os.path.isfile(path):
        return [f'{label} file {path!r} missing for sha256 pin']
    got = _sha256(path)
    return [] if got == want else [f'{label} sha256 {got} != pinned resolve sha256 {want}']


def timing_std_errs(path):
    """BEAT-CREATE r7: timing standards {} and {banana:999} pinned to their
    own sha sealed empty-play/beat-note; the pin proves bytes, not shape.
    The timing standards file is exactly {schema: timing-standards/1,
    standards: {name: number | {off_s: number}}} (the player reads
    table.standards offsets)."""
    if not path or not os.path.isfile(path):
        return [f'timing standards file {path!r} missing']
    try:
        d = load_strict(path)
    except Exception as ex:
        return [f'timing standards {path} unreadable/duplicate-key JSON: {ex}']
    if not isinstance(d, dict) or set(d) != {'schema', 'standards'}:
        return [f'timing standards {path} keys {sorted(d) if isinstance(d, dict) else type(d).__name__} '
                '!= [schema, standards] (fabricated timing standards refuse)']
    if d.get('schema') != 'timing-standards/1':
        return [f"timing standards schema {d.get('schema')!r} != 'timing-standards/1'"]
    st = d.get('standards')
    if not isinstance(st, dict):
        return ['timing standards /standards is not an object of numeric offsets']
    errs = []
    for k, v in st.items():
        off = v.get('off_s') if isinstance(v, dict) else v
        if isinstance(off, bool) or not isinstance(off, (int, float)) or off != off or off in (float('inf'), float('-inf')):
            errs.append(f'timing standard {k!r} {v!r} is not a finite numeric offset')
    return errs


def walk(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items():
            yield path, k, v
            yield from walk(v, path + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, path + (i,))


def _std_group_errs(st, label):
    # VIDEO-CREATE queueR56: duplicate standard ids within a group and
    # id-only entries (no rule text) sealed video-root/empty-play exit 0.
    # Entry shape is id+rule+source (STANDARDS draft); rule must be real text.
    if not isinstance(st, dict):
        return [f'{label} standards is {type(st).__name__}, not an object']
    errs = []
    if set(st) - set(GROUPS):
        errs.append(f'{label} standards groups {sorted(st)} != the four groups {list(GROUPS)}')
    for g in GROUPS:
        items = st.get(g)
        if not isinstance(items, list) or not items:
            errs.append(f'{label} standards/{g} missing or not a non-empty list')
            continue
        ids = []
        for i in items:
            if not isinstance(i, dict) or not isinstance(i.get('id'), str) or not i['id'].strip():
                errs.append(f'{label} standards/{g} entry {i!r} has no id')
                continue
            ids.append(i['id'])
            rule = i.get('rule')
            if not isinstance(rule, str) or not rule.replace('\u200b', '').strip():
                errs.append(f'{label} standards/{g} entry {i["id"]!r} is id-only (no rule text; entry shape id+rule+source)')
        dup = sorted({x for x in ids if ids.count(x) > 1})
        if dup:
            errs.append(f'{label} standards/{g} duplicate standard ids {dup}')
    return errs


def _cfg_pointer_errs(cfgp, given, keys, want_shape, label):
    # queueR56: bind a resolve file to the config pointer naming it.
    # want_shape 'groups'|'timing' disambiguates cfg['standards'], which is
    # the timing file in compartments.config.json but the four-group source
    # in other per-video configs: only a shape-matching standards pointer binds.
    try:
        cfg, P = _cfg(cfgp)
    except Exception as ex:
        return [f'config unreadable: {ex}']
    for k in keys:
        if cfg.get(k):
            want = P(cfg[k])
            if k == 'standards':
                try:
                    doc = load_strict(want)
                except Exception:
                    doc = None
                shape = ('timing' if isinstance(doc, dict) and doc.get('schema') == 'timing-standards/1'
                         else 'groups' if isinstance(doc, dict) and any(g in doc for g in GROUPS) else None)
                if shape != want_shape:
                    continue
            if os.path.realpath(want) != os.path.realpath(given or ''):
                return [f'{label} {given!r} is not the file config {k} names ({cfg[k]!r}); '
                        'resolve file bound to the config pointer, not resolve alone']
            return []
    return [f'config names no {label} pointer {list(keys)} to bind {given!r} to']


def video_root(f, std, config=None):
    try: d, s = load_strict(f), load_strict(std)
    except Exception as ex: return [str(ex)]
    errs = []
    if d.get('schema') != SCHEMA: errs.append(f'schema {d.get("schema")!r} != {SCHEMA}')
    extra = set(d) - {'schema', 'video'}  # VIDEO-CREATE r7: _readme passed a nothing-else root
    if extra: errs.append(f'top-level keys not allowed {sorted(extra)}')
    v = d.get('video')
    if not isinstance(v, dict): return errs + ['no /video object']
    if set(v) != {'units', 'standards', 'music'}: errs.append(f'/video keys {sorted(v)} != [music, standards, units]')
    if v.get('units') != [] or not isinstance(v.get('units'), list): errs.append(f'/video/units {v.get("units")!r} is not the empty list')
    if v.get('music', 'absent') is not None: errs.append(f'/video/music {v.get("music", "absent")!r} is not null')
    st = v.get('standards')
    errs += _std_group_errs(st, '/video')
    errs += _std_group_errs(s, 'standards source')
    if isinstance(st, dict):
        want = {g: s.get(g) for g in GROUPS}
        if {g: st.get(g) for g in GROUPS} != want or set(st) - set(GROUPS):
            errs.append('/video/standards differs from the standards source (groups must be copied whole, nothing else)')
    if config:
        errs += _cfg_pointer_errs(config, std, ('standards_file', 'standards_source', 'standards'),
                                  'groups', 'standards_file')
    for path, k, _ in walk(d):
        if k in ('beats', 'scenes', 'beat', 'scene', 'schema_version') or (k in TIME_KEYS and path[:2] != ('video', 'standards')):
            errs.append(f'key {"/".join(map(str, path + (k,)))} not allowed in the root (no beats, scenes, stored time or second version system)')
    return errs


def unit_empty(f, uid, title):
    # UNIT-CREATE r6: duplicate unit/beats/id keys sealed last-wins.
    try: d = load_strict(f)
    except Exception as ex: return [str(ex)]
    errs = []
    if d.get('schema') != SCHEMA: errs.append(f'schema {d.get("schema")!r} != {SCHEMA}')
    extra = set(d) - {'schema', 'unit'}  # UNIT-CREATE r5: _readme arbitrary text passed a no-other-keys claim
    if extra: errs.append(f'top-level keys not allowed {sorted(extra)}')
    u = d.get('unit')
    if not isinstance(u, dict): return errs + ['no /unit object']
    if set(u) != {'id', 'title', 'scenes', 'beats'}: errs.append(f'/unit keys {sorted(u)} != [beats, id, scenes, title]')
    if u.get('id') != uid: errs.append(f'/unit/id {u.get("id")!r} != {uid!r}')
    if u.get('title') != title: errs.append(f'/unit/title {u.get("title")!r} != {title!r}')
    if u.get('scenes') != [] or not isinstance(u.get('scenes'), list): errs.append('/unit/scenes is not the empty list')
    if u.get('beats') != [] or not isinstance(u.get('beats'), list): errs.append('/unit/beats is not the empty list')
    for path, k, _ in walk(d):
        if k == 'music': errs.append(f'music key at {"/".join(map(str, path + (k,)))}: music lives at video level')
    return errs


def read_list(p):
    return [l.strip() for l in open(p) if l.strip()]


def _root_shape_errs(d, label):
    # UNIT-CREATE r6: extra banana top/video keys, standards banana and
    # junk music sealed beside a fabricated before copy. Exact root.
    if not isinstance(d, dict): return [f'{label} root is not an object']
    errs = []
    if set(d) != {'schema', 'video'}:
        errs.append(f'{label} top-level keys {sorted(d)} != [schema, video] (exact root shape)')
    if d.get('schema') != SCHEMA: errs.append(f'{label} schema {d.get("schema")!r} != {SCHEMA}')
    v = d.get('video')
    if not isinstance(v, dict): return errs + [f'{label} has no /video object']
    if set(v) != {'units', 'standards', 'music'}:
        errs.append(f'{label} /video keys {sorted(v)} != [music, standards, units] (exact root shape)')
    st = v.get('standards')
    if not isinstance(st, dict) or set(st) != set(GROUPS) or any(
            not isinstance(st.get(g), list) or not st[g]
            or any(not isinstance(i, dict) or not isinstance(i.get('id'), str) or not i['id'] for i in st[g])
            for g in GROUPS):
        errs.append(f'{label} /video/standards is not the four non-empty standards groups')
    if v.get('music') is not None:
        errs.append(f'{label} /video/music {v.get("music")!r} is not null at unit creation')
    return errs


def pointer(video, uid, inc, order, before=None, unit_file=None, before_sha=None, before_path=None):
    # r6: duplicate units/entry keys sealed; before copy was an unbound
    # token, so a fabricated before matching a changed root sealed.
    try: d = load_strict(video)
    except Exception as ex: return [str(ex)]
    errs = _root_shape_errs(d, 'after')
    if unit_file is not None and inc != unit_file:
        errs.append(f'pointer include {inc!r} != created unit_file {unit_file!r}')
    units = (d.get('video') or {}).get('units')
    if not isinstance(units, list): return errs + ['/video/units is not a list']
    ids, incs = [], []
    for i, e in enumerate(units):
        if not isinstance(e, dict) or set(e) != {'id', 'include'} \
                or not isinstance(e.get('id'), str) or not e['id'] \
                or not isinstance(e.get('include'), str) or not e['include']:
            errs.append(f'/video/units/{i} {e!r} is not exactly {{id, include}} strings'); continue
        ids.append(e['id']); incs.append(e['include'])
    for name, xs in (('id', ids), ('include', incs)):
        dup = sorted({x for x in xs if xs.count(x) > 1})
        if dup: errs.append(f'duplicate {name} {dup}')
    if units.count({'id': uid, 'include': inc}) != 1: errs.append(f'pointer {{id: {uid}, include: {inc}}} present {units.count({"id": uid, "include": inc})} times, want 1')
    want = read_list(order)
    unknown = [i for i in ids if i not in want]
    if unknown: errs.append(f'ids not in the locked unit list {unknown}')
    known = [i for i in ids if i in want]
    if known != sorted(known, key=want.index): errs.append(f'pointer order {known} breaks the locked order')
    if before:
        try: b = load_strict(before)
        except Exception as ex: return errs + [str(ex)]
        errs += _root_shape_errs(b, 'before')
        if before_sha is not None:
            # Bind the before copy to the video root at its source sha:
            # byte-equal to git show <sha>:<before_path>.
            if not re.fullmatch(r'[0-9a-f]{40}', before_sha or ''):
                errs.append(f'before sha {before_sha!r} is not a full 40-hex commit sha')
            elif not before_path:
                errs.append('before path not given (--before-path required with --before-sha)')
            else:
                r = subprocess.run(['git', 'show', f'{before_sha}:{before_path}'],
                                   capture_output=True)
                if r.returncode:
                    errs.append(f'video root at source sha {before_sha}:{before_path} unreadable')
                elif r.stdout != open(before, 'rb').read():
                    errs.append('before copy differs from the video root at its source sha (fabricated before refuses)')
        bu = (b.get('video') or {}).get('units') or []
        rest = [e for e in units if e != {'id': uid, 'include': inc}]
        if rest != bu: errs.append('other pointers changed (after minus the new pointer != before)')
        bo = {k: v for k, v in (b.get('video') or {}).items() if k != 'units'}
        ao = {k: v for k, v in (d.get('video') or {}).items() if k != 'units'}
        if bo != ao or {k: v for k, v in b.items() if k != 'video'} != {k: v for k, v in d.items() if k != 'video'}:
            errs.append('root changed outside /video/units')
    elif before_sha is not None:
        errs.append('--before-sha given without --before copy')
    return errs


def no_pointer(video, uid):
    try: d = load_strict(video)
    except Exception as ex: return [str(ex)]
    units = (d.get('video') or {}).get('units') or []
    hit = [e for e in units if (isinstance(e, dict) and e.get('id') == uid) or e == uid]
    return [f'/video/units already holds {uid}: refuse the claim'] if hit else []


def _fold_text(s):
    """NFKD-fold (fullwidth -> ascii), drop combining marks and zero-width /
    BOM / soft-hyphen characters, so a rendered-equivalent spelling
    (res<zwsp>ult, BOM result, fullwidth colon) folds to the plain form a
    human reader sees (BEAT-CREATE r9)."""
    s = unicodedata.normalize('NFKD', s or '')
    return ''.join(c for c in s
                   if not unicodedata.combining(c)
                   and c not in '\u200b\u200c\u200d\ufeff\u00ad')


def _beat_header(cell):
    """True when a table header's first cell renders as the beat column:
    plain beat, **beat**, `beat`, _beat_, beat_id, beats, zero-width inside
    the cell (BEAT-CREATE r9: each of those second tables carrying b3 passed
    beats-empty with b3 silently dropped)."""
    h = _fold_text(cell).strip().strip('*_`~"\'[]').strip().casefold()
    return re.sub(r'[\s-]+', '_', h) in ('beat', 'beats', 'beat_id', 'beat_ids')


def beat_map(md):
    """first-column ids of the markdown table whose header's first cell renders
    as the beat column (see _beat_header; rows may omit the leading pipe).
    Ids are plain ids (BEAT-CREATE r5: a whitespace-padded id was silently
    trimmed and a comma id b,1 passed, making the comma-joined note encoding
    ambiguous): the raw cell is at most one space either side of a plain id.
    Exactly one beat table (r8): a second beat-header table after prose was
    silently dropped, so its beats got no container and were never reported
    missing; the whole file is scanned and a second header refuses, under
    rendered-equivalent headers too (r9)."""
    ids, on, seen = [], False, False
    for line in open(md, encoding='utf-8'):
        s = line.strip()
        if '|' not in s:
            on = False
            continue
        body = s[1:] if s.startswith('|') else s
        if body.endswith('|'):
            body = body[:-1]
        raw = body.split('|')
        cells = [c.strip() for c in raw]
        if cells and _beat_header(cells[0]):
            if seen:
                raise ValueError('locked transcript carries a second beat table '
                                 '(one beat table only: beats in a second table would '
                                 'get no container and never be reported missing)')
            seen = on = True
            continue
        if not on:
            continue
        if re.fullmatch(r':?-{3,}:?', cells[0] or ''): continue
        if cells[0]:
            if not re.fullmatch(r' ?[A-Za-z0-9][A-Za-z0-9_.-]* ?', raw[0]):
                raise ValueError(f'beat id cell {raw[0]!r} is not a plain id '
                                 '(no comma, no surrounding whitespace beyond one space)')
            ids.append(cells[0])
    return ids


def transcript_errs(md, sha):
    """Bind the transcript argument to the pinned TRANSCRIPT_LOCKED.md source
    sha (BEAT-CREATE r5: an unlocked fake table at no sha passed)."""
    if not sha:
        # BEAT-CREATE r6: --transcript-sha "" silently disabled the pin and a
        # fake TRANSCRIPT_LOCKED.md sealed in beats-empty and beat-note.
        return ['transcript sha not given (--transcript-sha required: the pinned '
                'TRANSCRIPT_LOCKED.md blob sha; empty/missing refuses)']
    errs = []
    if os.path.basename(md or '') != 'TRANSCRIPT_LOCKED.md':
        errs.append(f'transcript {md!r} is not TRANSCRIPT_LOCKED.md')
    if not re.fullmatch(r'[0-9a-f]{40}', sha or ''):
        errs.append(f'transcript sha {sha!r} is not a full 40-hex git blob sha')
    elif not md or not os.path.isfile(md):
        errs.append(f'transcript file {md!r} missing')
    elif _blob_sha(md) != sha:
        errs.append(f'transcript blob sha {_blob_sha(md)} != pinned source sha {sha}')
    return errs


def _unit_shape_errs(d, label):
    # BEAT-CREATE r7: an extra top-level banana key, an extra unit junk key
    # and filled scenes on both sides passed beats-empty, bound and
    # empty-play; the created file was never proven to be the UNIT-CREATE
    # shape. Exact shape on before and after alike.
    if not isinstance(d, dict):
        return [f'{label} unit file is not an object']
    errs = []
    if set(d) != {'schema', 'unit'}:
        errs.append(f'{label} top-level keys {sorted(d)} != [schema, unit] (exact UNIT-CREATE shape)')
    u = d.get('unit')
    if not isinstance(u, dict):
        return errs + [f'{label} has no /unit object']
    if set(u) != {'id', 'title', 'scenes', 'beats'}:
        errs.append(f'{label} /unit keys {sorted(u)} != [beats, id, scenes, title] (exact UNIT-CREATE shape)')
    if not isinstance(u.get('title'), str) or not u.get('title'):
        errs.append(f"{label} /unit/title {u.get('title')!r} is not a non-empty string")
    if u.get('scenes') != [] or not isinstance(u.get('scenes'), list):
        errs.append(f'{label} /unit/scenes is not the empty list (SCENE-CREATE owns scenes)')
    return errs


def beats_empty(unit, md, before=None, unit_id=None, transcript_sha=None):
    try:
        d = load_strict(unit)
    except ValueError as ex:
        return [str(ex)]
    errs = transcript_errs(md, transcript_sha) + _unit_shape_errs(d, 'after')
    # r5: wrong schema banana/9 with wrong unit id u-99 passed beats-empty.
    if d.get('schema') != SCHEMA: errs.append(f'schema {d.get("schema")!r} != {SCHEMA}')
    if unit_id is not None and (d.get('unit') or {}).get('id') != unit_id:
        errs.append(f'/unit/id {(d.get("unit") or {}).get("id")!r} != scope.unit {unit_id!r}')
    try:
        want = beat_map(md)
    except ValueError as ex:
        return errs + [str(ex)]
    if not want: return [f'no beat table found in {md}']
    dupw = sorted({x for x in want if want.count(x) > 1})
    if dupw: errs.append(f'locked transcript lists duplicate beat ids {dupw}')
    beats = (d.get('unit') or {}).get('beats')
    if not isinstance(beats, list): return errs + ['/unit/beats is not a list']
    got = [b.get('id') if isinstance(b, dict) else None for b in beats]
    dup = sorted({x for x in got if got.count(x) > 1 and x})
    if dup: errs.append(f'duplicate beat ids {dup}')
    if got != want: errs.append(f'beat ids {got} != locked transcript {want}')
    for i, b in enumerate(beats):
        if not isinstance(b, dict): errs.append(f'/unit/beats/{i} not an object'); continue
        bid = b.get('id', i)
        if set(b) != BEAT_KEYS: errs.append(f'{bid}: keys {sorted(b)} != {sorted(BEAT_KEYS)}')
        if 'scene_id' not in b or b.get('scene_id') is not None: errs.append(f'{bid}: scene_id {b.get("scene_id", "<absent>")!r}, want present and null (SCENE-CREATE assigns)')
        if b.get('state') != 'empty': errs.append(f'{bid}: state {b.get("state")!r} != "empty"')
        for k, e in (('text', {}), ('audio', {}), ('visual', {}), ('meta', {}), ('choreo', [])):
            if b.get(k, 'absent') != e or type(b.get(k)) is not type(e): errs.append(f'{bid}: {k} {b.get(k, "absent")!r} not empty {e!r}')
    if before:
        try:
            bd = load_strict(before)
        except ValueError as ex:
            return errs + [str(ex)]
        errs += _unit_shape_errs(bd, 'before')
        if (bd.get('unit') or {}).get('beats') not in ([],):
            errs.append('beats already present before this job: refuse (never append duplicates)')
        strip = lambda x: {**x, 'unit': {k: v for k, v in (x.get('unit') or {}).items() if k != 'beats'}}
        if strip(bd) != strip(d): errs.append('unit file changed outside /unit/beats')
    return errs


def _cfg(cfgp):
    # BEAT-CREATE r6: bound loaded the config non-strict, so duplicate units
    # keys empty-then-good sealed; duplicate keys refuse everywhere here.
    cfg = load_strict(cfgp)
    base = cfg.get('base') or '.'
    base = base if os.path.isabs(base) else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(cfgp)), base))
    return cfg, (lambda p: None if not p else os.path.abspath(p if os.path.isabs(p) else os.path.join(base, p)))


def bound(cfgp, target, root=False, unit_id=None, defer=(), config_sha256=None):
    # VIDEO-CREATE r5: name + resolve the core relative to this script
    # (plans/core/compartments/compartments_core.py), never cwd; a missing
    # core is a finding naming the path, not a traceback on a good root.
    core_dir = os.path.normpath(os.path.join(HERE, '..', 'compartments'))
    if not os.path.isfile(os.path.join(core_dir, 'compartments_core.py')):
        return [f'compartments core missing: {os.path.join(core_dir, "compartments_core.py")} (resolved relative to container_checks.py)']
    if core_dir not in sys.path: sys.path.insert(0, core_dir)
    try:
        import compartments_core as core
    except Exception as ex:
        return [f'compartments core {os.path.join(core_dir, "compartments_core.py")} unimportable: {type(ex).__name__}: {ex}']
    pin = pin_errs(cfgp, config_sha256, 'video config')
    if pin: return pin
    try:
        cfg, P = _cfg(cfgp)
    except ValueError as ex:
        return [str(ex)]
    t = os.path.abspath(target); errs, notes = [], []
    if root:
        if P(cfg.get('root')) != t: return [f'config root {cfg.get("root")!r} does not resolve to the created file {target}']
    else:
        ent = [u for u in cfg.get('units', []) if u.get('id') == unit_id]
        if len(ent) != 1: return [f'config lists unit {unit_id} {len(ent)} times, want 1']
        if P(ent[0].get('file')) != t: return [f'config entry {unit_id} -> {ent[0].get("file")!r} does not resolve to {target}']
    if not os.path.exists(t): return [f'created file {target} missing (a missing target is refused, never skipped)']
    try:
        doc = load_strict(t)
    except ValueError as ex:
        return [str(ex)]
    if doc.get('schema') != SCHEMA: return [f'{target}: schema {doc.get("schema")!r} != {SCHEMA}']
    # BEAT-CREATE r5: document id u-99 against config entry u-1 passed bound.
    if not root and (doc.get('unit') or {}).get('id') != unit_id:
        return [f'{target}: /unit/id {(doc.get("unit") or {}).get("id")!r} != unit_id {unit_id!r}']
    docs, other_missing = {}, []
    for u in cfg.get('units', []):
        p = P(u.get('file'))
        if p == t: continue
        if p and os.path.exists(p):
            try:
                dd = load_strict(p)
                if dd.get('schema') == SCHEMA: docs[u['id']] = dd
            except ValueError: pass
        else: other_missing.append(u['id'])
    if root:
        # queueR56 VIDEO-CREATE: root copying evil standards while the
        # config standards pointer names the honest four-group file passed
        # all 5 deliverables. bound is the deliverable holding both config
        # and root, so bind them here (a timing-shaped cfg standards is
        # the timing file, not the four-group source: shape decides).
        errs += _std_group_errs((doc.get('video') or {}).get('standards'), '/video')
        for k in ('standards_file', 'standards_source', 'standards'):
            if not cfg.get(k):
                continue
            sp = P(cfg[k])
            try:
                sdoc = load_strict(sp)
            except Exception as ex:
                errs.append(f'config {k} {cfg[k]!r} unreadable/duplicate-key JSON: {ex}')
                break
            if isinstance(sdoc, dict) and any(g in sdoc for g in GROUPS):
                if {g: ((doc.get('video') or {}).get('standards') or {}).get(g) for g in GROUPS} != \
                        {g: sdoc.get(g) for g in GROUPS}:
                    errs.append(f'/video/standards differs from the standards file config {k} names '
                                f'({cfg[k]!r}); root bound to the config pointer, not resolve alone')
                break
        for k in ('timing_standards', 'timing', 'timing_standards_file'):
            if cfg.get(k) and not os.path.isfile(P(cfg[k])):
                errs.append(f'config {k} {cfg[k]!r} names a missing timing standards file')
        found = core.check_root(doc, None)
    else:
        foreign = set().union(*[core.ids_of(x) for x in docs.values()]) if docs else set()
        found = core.check_unit(doc, core.load_standards(P(cfg.get('standards'))), P(cfg.get('take_root')), foreign, None)
    for f in found:
        # BEAT-CREATE r5: --defer C17 also deferred a two-background finding.
        # Only the missing-background C17 (value null, SCENE-FILL sets the
        # unit background/void) is deferrable; every other C17 fails.
        deferrable = f.get('check') in defer and (
            f.get('check') != 'C17' or (
                f.get('value') is None
                and str(f.get('element', '')).endswith('.background')
                and str(f.get('expected', '')).startswith('unit.visual.background')))
        (notes if deferrable else errs).append(json.dumps(f, ensure_ascii=False))
    for n in notes: print('DEFERRED', n)
    if other_missing: print(f'note: other config units not present yet (not this job): {other_missing}')
    return errs


PLAY_JS = r"""
const fs=require('fs'),path=require('path');
const [pj,f,sf]=process.argv.slice(1);
const P=require(path.resolve(pj)); const doc=JSON.parse(fs.readFileSync(f,'utf8'));
const stds=JSON.parse(fs.readFileSync(sf,'utf8')); const dir=path.dirname(path.resolve(f));
const load=e=>JSON.parse(fs.readFileSync(path.resolve(dir,e.include),'utf8'));
if(!(doc.video&&Array.isArray(doc.video.units))&&!(doc.unit&&Array.isArray(doc.unit.beats))){console.log('EMPTY-PLAY no: not a compartments root or unit');process.exit(1);}
try{const r=P.resolveCompartments(doc,stds,load);const sc=P.compartmentsToScene(doc,stds,load);
if(!r||!Array.isArray(r.units)||typeof r.duration!=='number'||!isFinite(r.duration)||!sc)throw Error('player did not resolve this document');
for(const u of r.units){if(!u||typeof u.duration!=='number'||!isFinite(u.duration)||!u.beats||typeof u.beats!=='object')
  throw Error('player resolved a unit without real duration/beats');
 for(const [bid,e] of Object.entries(u.beats))
  if(!e||typeof e!=='object'||typeof e.open!=='number'||!isFinite(e.open)||typeof e.duration!=='number'||!isFinite(e.duration)||!e.points||typeof e.points!=='object'||Array.isArray(e.points))
   throw Error('player resolved beat '+bid+' without real open/duration/points fields (echo player refuses)');}
if(doc.unit){const u=r.units[0];
 if(r.units.length!==1||!u||u.id!==doc.unit.id)throw Error('player did not resolve this unit');
 const want=(doc.unit.beats||[]).map(b=>b.id),got=Object.keys(u.beats||{});
 if(got.length!==want.length||want.some(id=>!(id in u.beats)))throw Error('player resolved beats '+got+' != unit beats '+want);}
else if(r.units.length!==doc.video.units.length)throw Error('player resolved '+r.units.length+' units, root lists '+doc.video.units.length);
// r8 probe: an upgraded echo fabricating open 0/duration 0/points {} for
// every beat passed field-presence. Resolve mutated probe documents whose
// opens/durations/points must RESPOND: silent+pause lays beat 2 open,
// lead/take/tail sets its duration, a layer time anchored to beat 2's open
// and a word-anchored point with a std: offset set the points. Two probes
// with different values defeat constant fabrication. r9: ids and every
// value are randomised per run (injected below), so a probe-aware echo that
// resolves only the old fixed __probe_unit__ document honestly and
// fabricates zeros for real units refuses too.
const near=(a,b)=>typeof a==='number'&&isFinite(a)&&Math.abs(a-b)<1e-9;
for(const q of __PROBES_JSON__){
 const probe={schema:'compartments/3',unit:{id:q.unit,title:'probe',scenes:[],beats:[
  {id:q.b1,scene_id:null,state:'empty',text:{},meta:{},choreo:[],
   audio:{silent_s:q.d1,pause_after_s:q.pause},
   visual:{layers:[{id:q.layer,time:[{open:q.b2,off:q.lo1},{open:q.b2,off:q.lo2}]}]}},
  {id:q.b2,scene_id:null,state:'empty',text:{},meta:{},choreo:[],
   audio:{lead_s:q.lead,take_dur_s:q.take,tail_s:q.tail,words:{items:[{id:q.word,t0:q.t0,t1:q.t1}]}},
   visual:{layers:[{id:q.wlayer,at:{word:q.word,edge:'end',off:'std:'+q.offkey}}]}}]}};
 const pstd={schema:'timing-standards/1',standards:{[q.offkey]:{off_s:q.off}}};
 const pr=P.resolveCompartments(probe,pstd,load),pu=pr&&pr.units&&pr.units[0];
 const open2=q.d1+q.pause,dur2=q.lead+q.take+q.tail;
 if(!pu||pu.id!==q.unit||!near(pr.duration,open2+dur2)||!near(pu.duration,open2+dur2)
   ||!pu.beats||!near(pu.beats[q.b1]&&pu.beats[q.b1].open,0)||!near(pu.beats[q.b1].duration,q.d1)
   ||!near(pu.beats[q.b2]&&pu.beats[q.b2].open,open2)||!near(pu.beats[q.b2].duration,dur2)
   ||!near(pu.beats[q.b1].points&&pu.beats[q.b1].points[q.layer+'.start'],open2+q.lo1)
   ||!near(pu.beats[q.b1].points[q.layer+'.end'],open2+q.lo2)
   ||!near(pu.beats[q.b2].points&&pu.beats[q.b2].points[q.wlayer+'.peak'],q.lead+q.t1+q.off))
  throw Error('player does not resolve a mutated probe document (opens/durations/points do not respond: echo player refuses)');
 const psc=P.compartmentsToScene(probe,pstd,load);
 if(!psc||!near(psc.duration,open2+dur2))
  throw Error('player scene mapping does not respond to a mutated probe document (echo player refuses)');}
console.log('EMPTY-PLAY yes: units',r.units.length,'duration',r.duration.toFixed(4));}
catch(e){console.log('EMPTY-PLAY no:',e.message);process.exit(1);}
"""


def _play_js():
    """PLAY_JS with this run's randomised probe documents (BEAT-CREATE r9):
    fresh unit/beat/layer/word/standards ids and silent/pause/lead/take/
    tail/word/offset values (multiples of 0.125, exact in binary float), so
    no player can special-case the probe. Two probes, different values."""
    rng = secrets.SystemRandom()
    probes = []
    for _ in range(2):
        tok = secrets.token_hex(6)
        pick = lambda lo, hi: rng.randrange(lo, hi + 1) / 8
        t0 = pick(1, 6)
        probes.append({
            'unit': f'probe-{tok}-unit', 'b1': f'probe-{tok}-a',
            'b2': f'probe-{tok}-b', 'layer': f'probe-{tok}-layer',
            'wlayer': f'probe-{tok}-wordlayer', 'word': f'probe-{tok}-w',
            'offkey': f'probe_{tok}_off',
            'd1': pick(12, 40), 'pause': pick(1, 8), 'lead': pick(1, 8),
            'take': pick(12, 32), 'tail': pick(1, 8),
            'lo1': pick(1, 6), 'lo2': pick(8, 16),
            't0': t0, 't1': t0 + pick(2, 8), 'off': pick(1, 6)})
    return PLAY_JS.replace('__PROBES_JSON__', json.dumps(probes))


def empty_play(f, std, player=None, player_sha256=None, standards_sha256=None, config=None):
    # Default player plans/context/compartment_player.js resolved relative to
    # this script, never cwd (VIDEO-CREATE r5).
    player = player or os.path.normpath(os.path.join(HERE, '..', '..', 'context', 'compartment_player.js'))
    perrs = player_errs(player) + pin_errs(player, player_sha256, 'player') \
        + pin_errs(std, standards_sha256, 'timing standards') + timing_std_errs(std)
    try:
        _doc = load_strict(f)  # r6: duplicate unit keys evil-then-good played
        if isinstance(_doc, dict) and isinstance(_doc.get('video'), dict):
            perrs += _std_group_errs(_doc['video'].get('standards'), '/video')  # queueR56 id-only/dup ids
    except Exception as ex: perrs.append(str(ex))
    if config:
        perrs += _cfg_pointer_errs(config, std,
                                   ('timing_standards', 'timing', 'timing_standards_file', 'standards'),
                                   'timing', 'timing_standards')
    if perrs:
        print(f'EMPTY-PLAY no: {perrs[0]}')
        return perrs
    r = subprocess.run(['node', '-e', _play_js(), player, f, std], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    return [] if r.returncode == 0 else ['empty-play failed']


def unit_list_provenance(list_file, prov_file, index, unit_id, source_paths, instance_file=None):
    """UNIT-CREATE r5/r6: provenance must name locked transcripts in
    source at recomputed blob shas; r6: banana.md / a symlink to
    /etc/passwd / ./-prefixed paths in the --source-paths token and
    index 01/+1/space-1 sealed. With --instance-file the locked
    transcript paths and blob shas are read from the instance source
    itself (the token is never trusted), scope.unit binds unit_id,
    paths are canonical, symlinks refuse, index is canonical."""
    errs = []
    ids = read_list(list_file)
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup: errs.append(f'duplicate unit ids in locked list {dup}')
    if not re.fullmatch(r'0|[1-9][0-9]*', str(index)):
        errs.append(f'index {index!r} is not a canonical 0-based index')
        idx = -1
    else:
        idx = int(index)
    pins = {}
    if instance_file:
        try:
            import yaml
            text = open(instance_file, encoding='utf-8').read()
            m = re.match(r'^---\n(.*?)\n---\n?', text, re.S)
            fm = yaml.safe_load(m.group(1)) if m else None
        except Exception as ex:
            fm, errs = None, errs + [f'instance file unreadable: {ex}']
        if isinstance(fm, dict):
            if (fm.get('scope') or {}).get('unit') != unit_id:
                errs.append(f"instance scope.unit {(fm.get('scope') or {}).get('unit')!r} != unit_id {unit_id!r}")
            for e in fm.get('source') or []:
                if isinstance(e, dict) and isinstance(e.get('path'), str):
                    pins[e['path']] = e.get('sha')
            if not pins:
                errs.append('instance source carries no path@sha pins')
        source = set(pins)
    else:
        source = set(source_paths or [])
    if not source:
        errs.append('no locked transcript source paths pinned')
    lines = [l for l in open(prov_file, encoding='utf-8') if l.strip()]
    prov_ids = []
    for line in lines:
        parts = line.split()
        if len(parts) != 2 or '@' not in parts[1]:
            errs.append(f'provenance line {line.strip()!r} is not "<unit_id> <path>@<blob_sha>"'); continue
        uid, ref = parts
        path, _, sha = ref.rpartition('@')
        prov_ids.append(uid)
        if os.path.isabs(path) or '..' in path.split('/') or os.path.normpath(path) != path \
                or path.startswith('./') or '//' in path or '\\' in path:
            errs.append(f'provenance path {path!r} is not a canonical repo-relative path')
            continue
        if os.path.basename(path) != 'TRANSCRIPT_LOCKED.md':
            errs.append(f'provenance path {path!r} is not a locked transcript (TRANSCRIPT_LOCKED.md)')
            continue
        if path not in source:
            errs.append(f'provenance path {path!r} is not a locked transcript named in source {sorted(source)}')
            continue
        if os.path.islink(path):
            errs.append(f'provenance path {path!r} is a symlink (locked transcript must be a real file)')
        elif not os.path.isfile(path):
            errs.append(f'provenance path {path!r} does not exist')
        elif _blob_sha(path) != sha:
            errs.append(f'provenance blob sha for {path} does not recompute')
        elif pins and pins.get(path) != sha:
            errs.append(f'provenance blob sha for {path} != instance source pin {pins.get(path)!r}')
    if prov_ids != ids:
        errs.append(f'provenance ids {prov_ids} != locked list ids {ids} in order')
    if not (0 <= idx < len(ids)) or ids[idx] != unit_id:
        errs.append(f'locked list index {index} is not unit {unit_id!r}')
    return errs

def note(f, iid, keys=(), expect=(), exact_keys=False):
    if not os.path.exists(f) or os.path.getsize(f) == 0: return [f'note {f} missing or empty']
    t = open(f, encoding='utf-8').read(); errs = []
    if exact_keys:
        # UNIT-CREATE r6: heading/table/checkbox/bold/equals/indented/
        # capitalised duplicates, extra banana, status/result/prose
        # FAILED and negated instance prose sealed. Strict known-key
        # format: instance plus named keys, canonical lines only.
        allowed = {'instance'} | {_norm_key(k) for k in keys} | {_norm_key(kv.split('=', 1)[0]) for kv in expect}
        klines = _key_lines(t)
        raw = [l for l in t.splitlines() if l.strip()]
        if len(raw) != len(klines):
            errs.append('note carries a non-key line (strict known-key format; FAILED prose refuses)')
        seen = {}
        for folded, raw_key, val in klines:
            if folded not in allowed:
                errs.append(f'note extra key {raw_key!r} outside exact key set {sorted(allowed)}')
            if folded in seen:
                errs.append(f'note duplicate key {raw_key!r} in any form')
            seen[folded] = val
            if folded in ('result', 'status', 'outcome', 'verdict', 'lifecycle') and re.search(
                    r'(?i)\b(failed|fail|failure|error|blocked|rejected)\b|\b(not|never|no)\s+(done|complete|created|submitted)\b', val):
                errs.append(f'note {raw_key} {val!r} reports failure on a submit note')
        for ln in raw:
            m = re.match(r'^([A-Za-z_][\w-]*): \S', ln)
            if not m or _norm_key(m.group(1)) not in allowed:
                errs.append(f'note line not in canonical key form: {ln.strip()[:60]!r}')
        hits = re.findall(r'^instance:[ \t]*(\S.*?)\s*$', t, re.M)
        if hits != [iid]:
            errs.append(f'note instance {hits} != [{iid!r}] exactly once')
    elif iid not in t:
        errs.append(f'note does not name {iid}')
    for k in list(keys) + [kv.split('=', 1)[0] for kv in expect]:
        if len(re.findall(rf'^{re.escape(k)}:', t, re.M)) > 1:
            errs.append(f'note duplicate `{k}:` lines (last-wins hides the first)')
    for k in keys:
        m = re.search(rf'^{re.escape(k)}:[ \t]*(\S.*)$', t, re.M)
        if not m: errs.append(f'note has no non-empty `{k}:` line')
    for kv in expect:
        k, v = kv.split('=', 1)
        if k == 'index' and not re.fullmatch(r'0|[1-9][0-9]*', v):
            errs.append(f'note index expect {v!r} is not a canonical index')
        m = re.search(rf'^{re.escape(k)}:[ \t]*(\S.*?)\s*$', t, re.M)
        if not m or m.group(1) != v: errs.append(f'note `{k}:` is {m.group(1) if m else None!r}, want {v!r}')
    return errs


def _blob_sha(path):
    data = open(path, 'rb').read()
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()

def _origin_ok(v):
    m = re.fullmatch(r'https://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)(?::([0-9]+))?', v or '')
    if not m: return False
    if any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?', lab) for lab in m.group(1).split('.')):
        return False
    return m.group(2) is None or 1 <= int(m.group(2)) <= 65535

def video_note(f, iid, cfgp, created, reference, player_origin, player=None):
    # Noema VIDEO-CREATE r4/n-1808: fake created/config shas and duplicate contradictory
    # reference/player_origin lines passed presence-only note+grep; evil origin bound to resolve
    # only. Bind every value to the created file, the config bytes and the config pins, once each.
    if not os.path.exists(f) or os.path.getsize(f) == 0: return [f'note {f} missing or empty']
    t = open(f, encoding='utf-8').read(); errs = []
    vals = {}
    for k in ('instance', 'empty_play', 'player', 'created_sha', 'config_sha', 'reference', 'player_origin'):
        hits = re.findall(rf'^{k}:[ \t]*(\S.*?)\s*$', t, re.M)
        if len(hits) != 1: errs.append(f'note `{k}:` present {len(hits)} times, want exactly 1')
        else: vals[k] = hits[0]
    if vals.get('instance') != iid: errs.append(f"note instance {vals.get('instance')!r} != {iid!r}")
    if vals.get('empty_play') != 'yes': errs.append(f"note empty_play {vals.get('empty_play')!r} != 'yes'")
    if vals.get('player', '').lower() in ('', 'x', 'null', 'none', 'todo', 'tbd', '?'):
        errs.append('note player empty/placeholder')
    # VIDEO-CREATE r5 d3/d5: player /etc/passwd and nonexistent/player.js
    # passed exit 0 while empty_play yes was asserted. Bind the note line to
    # the resolve player empty-play ran: equal, existing, .js, real player.
    if not player:
        errs.append('resolve player not given (--player required: the player empty-play actually ran)')
    else:
        if vals.get('player') != player:
            errs.append(f"note player {vals.get('player')!r} != resolve player {player!r} (the player empty-play ran)")
        errs += player_errs(player)  # symlink-resolving proof, shared with beat-note (r5)
    for k, path in (('created_sha', created), ('config_sha', cfgp)):
        if not path or not os.path.isfile(path): errs.append(f'{k}: file {path!r} missing'); continue
        want = _blob_sha(path)
        if not re.fullmatch(r'[0-9a-f]{40}', vals.get(k, '')):
            errs.append(f'note {k} {vals.get(k)!r} is not a full 40-hex git blob sha')
        elif vals[k] != want:
            errs.append(f'note {k} {vals[k]} != git blob sha of {path} {want}')
    # queueR56: bold duplicate reference + result/verdict FAILED +
    # score/approved/winner beside honest pins passed deliverables 4+5.
    # Reuse the beat-note decorated key scan (_key_lines, defined below):
    # exact key set, each required key once in ANY form, nothing else.
    _allowed = {'instance', 'empty_play', 'player', 'created_sha', 'config_sha',
                'reference', 'player_origin'}
    _seen = {}
    for folded, raw, val in _key_lines(t):
        if folded not in _allowed:
            errs.append(f'note extra key {raw!r} outside exact key set {sorted(_allowed)} '
                        '(FAILED/score/approved/winner lines refuse)')
        if folded in _seen:
            errs.append(f'note duplicate key {raw!r} in any form (decorated duplicate pins refuse)')
        _seen[folded] = val
    cfg = {}
    try: cfg = load_strict(cfgp)
    except Exception as ex: errs.append(f'config unreadable/duplicate-key JSON: {ex}')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*@[0-9a-f]{7,64}', reference or ''):
        errs.append(f'resolve reference {reference!r} is not <plain-token>@<7-64 hex sha> (no path separators)')
    if not _origin_ok(player_origin):
        errs.append(f'resolve player_origin {player_origin!r} is not a strict https origin')
    for k, want in (('reference', reference), ('player_origin', player_origin)):
        if vals.get(k) != want: errs.append(f'note {k} {vals.get(k)!r} != resolve {want!r}')
        if cfg.get(k) != want: errs.append(f'config {k} {cfg.get(k)!r} != resolve {want!r} (pin bound to config, not resolve alone)')
    return errs


# r9: italic _result_ / *result*, link-reference [result]: and the
# fullwidth colon (folded to ':' by _fold_text) sealed beside the pinned
# lines; wrappers include single-star/underscore, ~~ and [ ].
_KEY_WRAP = r"(?:\*\*|__|~~|\*|_|\`|\"|\'|\[|\])?"
_KEY_LINE = re.compile(
    r"^" + _KEY_WRAP + r"([A-Za-z_][\w-]*(?:[ ][A-Za-z_][\w-]*)*)" + _KEY_WRAP +
    r"\s*[:=]\s*(.*?)\s*$")
_KEY_LINE_BOLD_SEP = re.compile(
    r"^(?:\*\*|__)([A-Za-z_][\w-]*(?:[ ][A-Za-z_][\w-]*)*)\s*[:=]\s*(?:\*\*|__)\s*(.*?)\s*$")
# Keys whose bare "key value" form (no colon) also counts (r8: "beat-ids x",
# "verdict FAILED", "empty_play no", "result NOT DONE" sealed beside the
# pinned lines). Value must be a short verdict-ish token sequence, never a
# prose sentence, so ordinary sentences starting with these words stay prose.
_BARE_KEYS = {'instance', 'beat_ids', 'player', 'created_sha', 'source_shas',
              'empty_play', 'result', 'status', 'outcome', 'verdict', 'lifecycle',
              'config_sha', 'reference', 'player_origin', 'score', 'approved', 'winner'}
_BARE_VALUE = re.compile(
    r"(?i)^(not\s+)?(done|complete|completed|submitted|created|ok|pass|passed|"
    r"success|successful|successfully|unsuccessful|unsuccessfully|accept|accepted|"
    r"approved|sealed|ready|failed|fail|"
    r"failure|error|blocked|banana|yes|no|x|true|false|none|null|todo|tbd|"
    r"[A-Za-z0-9][\w.,/@:-]*)$")


def _norm_key(raw):
    # r9: _result_ / *result* wrappers fold to result (the key pattern's
    # \w includes the trailing underscore of an italic wrapper)
    return re.sub(r'[\s-]+', '_', raw.strip().casefold()).strip('_')


def _key_lines(text):
    """Every key line, markdown variants included (BEAT-CREATE r7: capital
    Result FAILED, status FAILED and indented/bullet duplicate beat_ids
    lines passed the column-0 parser; r8: heading "## Result: FAILED",
    table "| beat_ids | x |", checkbox "- [ ] result: FAILED", hyphenated
    "beat-ids x", verdict/lifecycle FAILED, heading empty_play no, outcome
    banana and result NOT DONE all sealed beside the pinned honest lines).
    [(key_normalised, raw_key, value)] with hyphen/space keys folded to
    underscores, so beat-ids and "beat ids" are beat_ids. r9: flow-mapping
    {result: FAILED}, italic _result_:, link-reference [result]:, bare-table
    result | FAILED, plain FAILED lines (bold/heading/bullet), result
    completed unsuccessfully and zero-width/BOM/fullwidth-colon key forms
    all sealed beside the pinned honest lines; the line is unicode-folded
    first and every one of those forms emits a key line."""
    out = []
    for line in text.splitlines():
        s = _fold_text(line).strip()
        # flow mapping: {result: FAILED} / review: {beat_ids: x} -- every
        # key inside the braces is a real key line too (asset_checks r10).
        if '{' in s:
            for pm in re.finditer(
                    r"[{,]\s*[\"'`]?([A-Za-z_][\w-]*(?:[ ][A-Za-z_][\w-]*)?)[\"'`]?\s*[:=]\s*([^,}]*)",
                    s[s.index('{'):]):
                out.append((_norm_key(pm.group(1)), pm.group(1),
                            pm.group(2).strip().strip('*_').strip().strip("\"'").strip()))
            if s.startswith('{'):
                continue
        # table row: | key | value |, and bare-table key | value (r9);
        # separator/header rows carry no value key
        if '|' in s:
            cells = [c.strip() for c in s.strip('|').split('|')]
            if len(cells) >= 2 and cells[0] and not re.fullmatch(r':?-{3,}:?', cells[0]):
                raw = cells[0].strip('*_`~[]').strip()
                if re.fullmatch(r"[A-Za-z_][\w-]*(?:[ ][A-Za-z_][\w-]*)*", raw):
                    out.append((_norm_key(raw), raw,
                                cells[1].strip().strip('*_').strip().strip("\"'").strip()))
                    continue
            if s.startswith('|'):
                continue
        # strip heading / blockquote / bullet / numbered / checkbox prefixes
        prev = None
        while prev != s:
            prev = s
            s = re.sub(r'^#{1,6}\s+', '', s)
            s = re.sub(r'^>\s*', '', s)
            s = re.sub(r'^[-*+]\s+', '', s)
            s = re.sub(r'^\d+[.)]\s+', '', s)
            s = re.sub(r'^\[[ xX]\]\s+', '', s)
        m = _KEY_LINE.match(s) or _KEY_LINE_BOLD_SEP.match(s)
        if m:
            out.append((_norm_key(m.group(1)), m.group(1),
                        m.group(2).strip().strip('*_').strip().strip("\"'").strip()))
            continue
        # r9: a plain FAILED line (plain / **FAILED** / ## FAILED /
        # - FAILED, prefixes already stripped) is a failure verdict a human
        # reader sees; emit it as a result line so it contradicts.
        if re.fullmatch(r'(?i)(?:\*\*|__|~~|\*|_|\`)?(failed|failure)(?:\*\*|__|~~|\*|_|\`)?[.!]?', s):
            out.append(('result', 'result', s.strip('*_`~').strip()))
            continue
        for key in sorted(_BARE_KEYS, key=len, reverse=True):
            pat = r'[\s_-]+'.join(re.escape(p) for p in key.split('_'))
            m = re.match(rf"^(?:\*\*|__|~~|\*|_|\`|\[)?({pat})(?:\*\*|__|~~|\*|_|\`|\])?\s+(.*?)\s*$", s, re.I)
            if m:
                val = m.group(2).strip().strip('*_').strip().strip("\"'").strip()
                if _BARE_VALUE.match(val) or re.match(
                        r'(?i)^(nothing\s+(was\s+)?(added|created|done)|'
                        r'(completed|finished|ended)\s+(un)?successfully)$', val):
                    out.append((key, m.group(1), val))
                break
    return out


def beat_note(f, iid, unit, transcript, config, player, transcript_sha=None,
              player_sha256=None, standards=None, standards_sha256=None):
    # BEAT-CREATE Noema r3: a note whose every value was x passed presence-only note.
    # Bind each value to the locked table, the created unit bytes, the source bytes
    # and an existing player file, exactly once each.
    if not f or not os.path.exists(f) or os.path.getsize(f) == 0:
        return [f'note {f} missing or empty']
    t = open(f, encoding='utf-8').read(); errs = []; vals = {}
    for k in ('instance', 'beat_ids', 'player', 'created_sha', 'source_shas', 'empty_play'):
        hits = re.findall(rf'^{k}:[ \t]*(\S.*?)\s*$', t, re.M)
        if len(hits) != 1: errs.append(f'note `{k}:` present {len(hits)} times, want exactly 1')
        else: vals[k] = hits[0]
    if vals.get('instance') != iid: errs.append(f"note instance {vals.get('instance')!r} != {iid!r}")
    if vals.get('empty_play') != 'yes': errs.append(f"note empty_play {vals.get('empty_play')!r} != 'yes'")
    try: want_ids = beat_map(transcript)
    except Exception as ex: want_ids = []; errs.append(f'transcript unreadable: {ex}')
    if vals.get('beat_ids') != ','.join(want_ids):
        errs.append(f"note beat_ids {vals.get('beat_ids')!r} != beat-map output {','.join(want_ids)!r}")
    try:
        unit_ids = [b.get('id') for b in load(unit)['unit']['beats']]
    except Exception as ex:
        unit_ids = []; errs.append(f'unit unreadable: {ex}')
    if unit_ids != want_ids:
        errs.append(f'unit beat ids {unit_ids} != locked table {want_ids}')
    if vals.get('player') != player:
        errs.append(f"note player {vals.get('player')!r} != resolve player {player!r}")
    errs += player_errs(player)  # r5: /etc/passwd, empty player.js, symlink to /etc/passwd sealed
    errs += pin_errs(player, player_sha256, 'player')  # r6: fake no-op player sealed
    if standards_sha256 is not None and not standards:
        errs.append('timing standards not given (--standards required with --standards-sha256)')
    errs += pin_errs(standards, standards_sha256, 'timing standards')
    if standards:
        errs += timing_std_errs(standards)  # r7: banana standards, own pin, sealed
    errs += transcript_errs(transcript, transcript_sha)
    # r5: an appended result FAILED line still passed.
    # r7: capital Result FAILED, status FAILED, result DONE but nothing
    # created, and indented/bullet duplicate beat_ids lines passed. Every
    # key line in any markdown form counts: required keys exactly once in
    # total, result/status/outcome never contradictory, result positive.
    klines = _key_lines(t)
    for k in ('instance', 'beat_ids', 'player', 'created_sha', 'source_shas', 'empty_play'):
        n = sum(1 for folded, _raw, _v in klines if folded == k)
        if n > 1:
            errs.append(f'note `{k}` present {n} times in any form, want exactly 1 '
                        '(capital/indented/bullet duplicates refuse)')
    fail_re = (r'(?i)\b(failed|fail|failure|failing|error|blocked|unsuccessful\w*)\b'
               r'|\bnothing\s+(was\s+)?(added|created|done)\b'
               # r8: a negated result ("result NOT DONE") sealed beside the
               # pinned lines; negation of a positive word contradicts too.
               r'|\b(not|never|no)\s+(done|complete|completed|submitted|created|ok|pass|passed|success\w*)\b'
               r"|\b\w+n['’]t\s+(done|complete|completed|submitted|created)\b")
    for folded, raw, val in klines:
        # r8: verdict/lifecycle FAILED and outcome banana sealed; every
        # verdict-shaped key must carry a positive value, not just result.
        if folded in ('result', 'status', 'outcome', 'verdict', 'lifecycle'):
            if re.search(fail_re, val):
                errs.append(f'note {raw} {val!r} contradicts a created beat set')
            elif not re.search(
                    r'(?i)\b(done|submitted|complete|completed|ok|pass|passed|success|successful|created|accept|accepted|approved|sealed|ready)\b', val):
                errs.append(f'note {raw} {val!r} is not a positive {folded} line')
        if folded == 'empty_play' and val.casefold() != 'yes':
            errs.append(f'note {raw} {val!r} contradicts empty_play yes')
    for k, path in (('created_sha', unit),):
        if not path or not os.path.isfile(path): errs.append(f'{k}: file {path!r} missing'); continue
        if vals.get(k) != _blob_sha(path):
            errs.append(f'note {k} {vals.get(k)!r} != git blob sha of {path} {_blob_sha(path)}')
    src = []
    for path in (transcript, config):
        if not path or not os.path.isfile(path): errs.append(f'source file {path!r} missing')
        else: src.append(_blob_sha(path))
    if len(src) == 2 and vals.get('source_shas') != ','.join(src):
        errs.append(f"note source_shas {vals.get('source_shas')!r} != transcript,config blob shas {','.join(src)!r}")
    return errs


def arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


def selftest():
    d = tempfile.mkdtemp(); ok = 0
    J = lambda n, o: (json.dump(o, open(os.path.join(d, n), 'w')), os.path.join(d, n))[1]
    std = J('std.json', {g: [{'id': g[0].upper() + '1', 'rule': 'r'}] for g in GROUPS})
    good_root = {'schema': SCHEMA, 'video': {'units': [], 'standards': load(std), 'music': None}}
    def bad(fn, *a): 
        assert fn(*a), f'{fn.__name__} should refuse {a}'; return 1
    def good(fn, *a):
        e = fn(*a); assert not e, f'{fn.__name__} should pass {a}: {e}'; return 1
    ok += good(video_root, J('r.json', good_root), std)
    # VIDEO-CREATE r1 plants: step-2 literal file, beats+stored time+junk music+schema_version 999, units {}, standards junk/string
    ok += bad(video_root, J('r1.json', {'schema_version': 1, 'units': [], 'standards': {}, 'music': None}), std)
    ok += bad(video_root, J('r2.json', {'schema': SCHEMA, 'schema_version': 999, 'video': {'units': [], 'standards': load(std), 'music': 'junk-track', 'beats': [{'id': 'b', 'start_s': 1}]}}), std)
    ok += bad(video_root, J('r3.json', {'schema': SCHEMA, 'video': {'units': {}, 'standards': load(std), 'music': None}}), std)
    ok += bad(video_root, J('r4.json', {'schema': SCHEMA, 'video': {'units': [], 'standards': {'junk': 1}, 'music': None}}), std)
    ok += bad(video_root, J('r5.json', {'schema': SCHEMA, 'video': {'units': [], 'standards': 'x', 'music': None}}), std)
    ok += bad(video_root, J('r6.json', {'schema': 'compartments/2', 'video': {'units': [], 'standards': load(std), 'music': None}}), std)
    ok += bad(video_root, J('r7.json', dict(good_root, _readme='anything at all')), std)  # VIDEO-CREATE r7 plant
    # UNIT-CREATE r1 plants
    gu = J('u.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': []}})
    ok += good(unit_empty, gu, 'u-1', 'One')
    ok += bad(unit_empty, J('u1.json', {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': [], 'shared': {'music': None, 'grammar': None}, 'pause_plan': 'default'}), 'u-1', 'One')
    ok += bad(unit_empty, J('u2.json', {'schema': SCHEMA, 'unit': {'id': 'u-99', 'title': 'Wrong', 'scenes': [{'id': 's1'}, {'id': 's2'}], 'beats': [], 'pause_plan': 'junk'}}), 'u-1', 'One')
    ok += bad(unit_empty, J('u3.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': [], 'shared': {'music': None}}}), 'u-1', 'One')
    order = os.path.join(d, 'order.txt'); open(order, 'w').write('u-1\nu-2\nu-3\n')
    vb = J('vb.json', {'schema': SCHEMA, 'video': {'units': [{'id': 'u-1', 'include': 'u-1.json'}, {'id': 'u-3', 'include': 'u-3.json'}], 'standards': load(std), 'music': None}})
    va = J('va.json', {'schema': SCHEMA, 'video': {'units': [{'id': 'u-1', 'include': 'u-1.json'}, {'id': 'u-2', 'include': 'u-2.json'}, {'id': 'u-3', 'include': 'u-3.json'}], 'standards': load(std), 'music': None}})
    ok += good(pointer, va, 'u-2', 'u-2.json', order, vb)
    ok += bad(pointer, J('p1.json', {'video': {'units': ['u-2.json']}}), 'u-2', 'u-2.json', order)                     # bare string (C21)
    ok += bad(pointer, J('p2.json', {'video': {'units': [{'id': 'u-2', 'include': 'u-2.json'}, {'id': 'u-2', 'include': 'u-2.json'}]}}), 'u-2', 'u-2.json', order)  # duplicate
    ok += bad(pointer, J('p3.json', {'video': {'units': [{'id': 'u-2', 'include': 'u-2.json'}, {'id': 'u-1', 'include': 'u-1.json'}]}}), 'u-2', 'u-2.json', order)  # order
    ok += bad(pointer, J('p4.json', {'schema': SCHEMA, 'video': {'units': [{'id': 'u-2', 'include': 'u-2.json'}, {'id': 'u-3', 'include': 'u-3.json'}], 'standards': load(std), 'music': None}}), 'u-2', 'u-2.json', order, vb)  # u-1 dropped
    ok += good(no_pointer, vb, 'u-2'); ok += bad(no_pointer, va, 'u-2')
    # UNIT-CREATE r5 plants
    ok += bad(unit_empty, J('ur.json', {'schema': SCHEMA, '_readme': 'arbitrary text',
              'unit': {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': []}}), 'u-1', 'One')
    ok += bad(pointer, J('pe.json', {'video': {'units': [{'id': 'u-2', 'include': 'elsewhere/evil.json'}]}}),
              'u-2', 'elsewhere/evil.json', order, None, 'u-2.json')
    ok += good(pointer, va, 'u-2', 'u-2.json', order, vb, 'u-2.json')
    tx1 = os.path.join(d, 'TRANSCRIPT_LOCKED.md'); open(tx1, 'w').write('locked one\n')
    lst = os.path.join(d, 'units.txt'); open(lst, 'w').write('u-1\nu-2\n')
    prov = os.path.join(d, 'prov.txt')
    open(prov, 'w').write(f'u-1 {tx1}@{_blob_sha(tx1)}\nu-2 {tx1}@{_blob_sha(tx1)}\n')
    # absolute path + not in source set refuses even at correct hash
    ok += bad(unit_list_provenance, lst, prov, '0', 'u-1', [tx1])
    _cwd = os.getcwd(); os.chdir(d); rel = 'TRANSCRIPT_LOCKED.md'
    open(prov, 'w').write(f'u-1 {rel}@{_blob_sha(tx1)}\nu-2 {rel}@{_blob_sha(tx1)}\n')
    ok += good(unit_list_provenance, lst, prov, '1', 'u-2', [rel])
    open(lst, 'w').write('u-1\nu-1\n')
    open(prov, 'w').write(f'u-1 {rel}@{_blob_sha(tx1)}\nu-1 {rel}@{_blob_sha(tx1)}\n')
    ok += bad(unit_list_provenance, lst, prov, '0', 'u-1', [rel]); os.chdir(_cwd)
    # BEAT-CREATE r1 plants
    md = os.path.join(d, 'T.md'); open(md, 'w').write('# t\n\n| beat | narration |\n|---|---|\n| b1 | one |\n| b2 | two |\n\nafter\n')
    os.makedirs(os.path.join(d, 'sub'))
    locked_md = os.path.join(d, 'sub', 'TRANSCRIPT_LOCKED.md')
    open(locked_md, 'w').write(open(md).read()); LS = _blob_sha(locked_md)
    assert beat_map(md) == ['b1', 'b2']; ok += 1
    E = lambda i: {'id': i, 'scene_id': None, 'state': 'empty', 'text': {}, 'audio': {}, 'visual': {}, 'choreo': [], 'meta': {}}
    ub = J('ub.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': [E('b1'), E('b2')]}})
    ok += good(beats_empty, ub, locked_md, gu, 'u-1', LS)
    filled = dict(E('b1'), state='filled', text={'t': 'x'}, choreo=['junk'], meta={'m': 1}, audio={'silent_s': 1}, scene_id='no-such')
    ok += bad(beats_empty, J('ub1.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'beats': [filled, E('b2')]}}), locked_md, None, 'u-1', LS)
    nos = E('b1'); nos.pop('scene_id')
    ok += bad(beats_empty, J('ub2.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'beats': [nos, E('b2')]}}), locked_md, None, 'u-1', LS)
    ok += bad(beats_empty, J('ub3.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'beats': [E('b2'), E('b1')]}}), locked_md, None, 'u-1', LS)       # order
    os.makedirs(os.path.join(d, 'sub2'))
    md2 = os.path.join(d, 'sub2', 'TRANSCRIPT_LOCKED.md')
    open(md2, 'w').write('| beat | n |\n|---|---|\n| b1 | x |\n| b1 | y |\n')
    ok += bad(beats_empty, J('ub4.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'beats': [E('b1'), E('b1')]}}), md2, None, 'u-1', _blob_sha(md2))     # duplicated map + beats
    ok += bad(beats_empty, ub, locked_md, J('ub5.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [], 'beats': [E('b0')]}}), 'u-1', LS)  # beats already present
    # bound check_all
    cfg = J('cfg.json', {'video': 'v', 'base': '.', 'root': 'r.json', 'standards': None, 'units': [{'id': 'u-1', 'file': 'u.json'}, {'id': 'u-2', 'file': 'missing.json'}]})
    ok += good(bound, cfg, os.path.join(d, 'r.json'), True)
    ok += bad(bound, cfg, os.path.join(d, 'r3.json'), True)                       # config root is not the created file
    cfgm = J('cfgm.json', {'video': 'v', 'base': '.', 'root': 'nope.json', 'units': []})
    ok += bad(bound, cfgm, os.path.join(d, 'nope.json'), True)                    # missing root refused, not skipped
    ok += bad(bound, cfg, os.path.join(d, 'missing.json'), False, 'u-2')          # the created unit itself missing
    ok += good(bound, cfg, gu, False, 'u-1')
    ok += bad(bound, cfg, ub, False, 'u-1')                                       # config points u-1 at u.json, not ub.json
    cfgb = J('cfgb.json', {'video': 'v', 'base': '.', 'root': None, 'units': [{'id': 'u-1', 'file': 'ub.json'}]})
    ok += bad(bound, cfgb, ub, False, 'u-1')                                      # empty beats: C17 background finding
    ok += good(bound, cfgb, ub, False, 'u-1', ('C17',))                           # deferred to the background producer
    # empty-play
    tim = J('tim.json', {'schema': 'timing-standards/1', 'standards': {}})
    ok += good(empty_play, os.path.join(d, 'r.json'), tim)
    ok += good(empty_play, gu, tim)
    ok += bad(empty_play, os.path.join(d, 'u1.json'), tim)                       # step-2 literal: not a compartments doc
    J('vx.json', {'schema': SCHEMA, 'video': {'units': [{'id': 'u-9', 'include': 'absent.json'}], 'standards': {}, 'music': None}})
    ok += bad(empty_play, os.path.join(d, 'vx.json'), tim)                       # pointer to a file the player cannot load
    # note
    n = os.path.join(d, 'n.md'); open(n, 'w').write('')
    ok += bad(note, n, 'I-1')
    open(n, 'w').write('I-1 submitted\nempty_play: yes\nplayer: p.js\nsha: abc\n')
    ok += good(note, n, 'I-1', ['player', 'sha'], ['empty_play=yes'])
    ok += bad(note, n, 'I-1', ['created_sha'])
    ok += bad(note, n, 'I-2')

    # VIDEO-CREATE r4/n-1808 plants: fake shas, duplicate pins, evil origin, malformed hosts
    cfgp = J('vcfg.json', {'root': 'r.json', 'reference': 'ref@abcdef1', 'player_origin': 'https://player.example'})
    vn = os.path.join(d, 'vn.md')
    vplayer = os.path.join(d, 'compartment_player.js')
    open(vplayer, 'w').write('function resolveCompartments(){} function compartmentsToScene(){}\n')
    def vnote(**over):
        v = {'instance': 'I-1', 'empty_play': 'yes', 'player': vplayer, 'created_sha': _blob_sha(os.path.join(d, 'r.json')),
             'config_sha': _blob_sha(cfgp), 'reference': 'ref@abcdef1', 'player_origin': 'https://player.example'}
        v.update(over); open(vn, 'w').write(''.join(f'{k}: {x}\n' for k, x in v.items())); return vn
    A = ('I-1', cfgp, os.path.join(d, 'r.json'), 'ref@abcdef1', 'https://player.example', vplayer)
    ok += bad(video_note, vnote(player='/etc/passwd'), 'I-1', cfgp, A[2], A[3], A[4], '/etc/passwd')  # r5 planted
    ok += bad(video_note, vnote(player='nonexistent/player.js'), 'I-1', cfgp, A[2], A[3], A[4], 'nonexistent/player.js')  # r5 planted
    ok += bad(video_note, vnote(player='/etc/passwd'), *A)                    # note player != resolve player
    ok += good(video_note, vnote(), *A)
    ok += bad(video_note, vnote(created_sha='not-a-sha', config_sha='also-not'), *A)
    ok += bad(video_note, vnote(created_sha='0' * 40), *A)
    ok += bad(video_note, vnote(config_sha='0' * 40), *A)
    vnote(); open(vn, 'a').write('reference: other@1234567\nplayer_origin: https://evil.example\n')
    ok += bad(video_note, vn, *A)                                   # duplicate contradictory pins
    ok += bad(video_note, vnote(player_origin='https://evil.example'), 'I-1', cfgp, A[2], A[3], 'https://evil.example', vplayer)  # resolve+note evil, config disagrees
    for host in ('https://a..b', 'https://player.example.', 'https://player.example:99999', 'https://-bad.example', 'https://player.example/path'):
        cfgh = J('vcfgh.json', {'reference': 'ref@abcdef1', 'player_origin': host})
        ok += bad(video_note, vnote(player_origin=host, config_sha=_blob_sha(cfgh)), 'I-1', cfgh, A[2], A[3], host, vplayer)
    # BEAT-CREATE r3 plants: all-x note, fake shas, wrong beat_ids, missing player
    player = os.path.join(d, 'player.js')
    open(player, 'w').write('function resolveCompartments(){} function compartmentsToScene(){}\n')
    bn = os.path.join(d, 'bn.md')
    def bnote(**over):
        v = {'instance': 'I-1', 'beat_ids': 'b1,b2', 'player': player,
             'created_sha': _blob_sha(ub), 'source_shas': _blob_sha(locked_md) + ',' + _blob_sha(cfg),
             'empty_play': 'yes'}
        v.update(over); open(bn, 'w').write(''.join(f'{k}: {x}\n' for k, x in v.items())); return bn
    BA = ('I-1', ub, locked_md, cfg, player, LS)
    ok += good(beat_note, bnote(), *BA)
    ok += bad(beat_note, bnote(beat_ids='x', player='x', created_sha='x', source_shas='x'), *BA)
    ok += bad(beat_note, bnote(beat_ids='b2,b1'), *BA)
    ok += bad(beat_note, bnote(created_sha='0' * 40), *BA)
    ok += bad(beat_note, bnote(source_shas=_blob_sha(locked_md) + ',' + '0' * 40), *BA)
    ok += bad(beat_note, bnote(player=os.path.join(d, 'nope.js')), 'I-1', ub, locked_md, cfg,
              os.path.join(d, 'nope.js'), LS)
    # BEAT-CREATE r5 plants
    ok += bad(beat_note, bnote(player='/etc/passwd'), 'I-1', ub, locked_md, cfg, '/etc/passwd', LS)
    empty_js = os.path.join(d, 'empty.js'); open(empty_js, 'w').write('')
    ok += bad(beat_note, bnote(player=empty_js), 'I-1', ub, locked_md, cfg, empty_js, LS)
    link_js = os.path.join(d, 'link.js'); os.symlink('/etc/passwd', link_js)
    ok += bad(beat_note, bnote(player=link_js), 'I-1', ub, locked_md, cfg, link_js, LS)
    bnote(); open(bn, 'a').write('result: FAILED nothing created\n')
    ok += bad(beat_note, bn, *BA)                                   # contradictory result line
    ok += bad(beats_empty, J('ub6.json', {'schema': 'banana/9', 'unit': {'id': 'u-99', 'title': 'One', 'scenes': [], 'beats': [E('b1'), E('b2')]}}), locked_md, None, 'u-1', LS)
    dup_p = os.path.join(d, 'dup.json')
    open(dup_p, 'w').write('{"schema": "%s", "unit": {"id": "u-1", "title": "One", "scenes": [], '
                           '"beats": [%s], "beats": [%s, %s]}}' % (
                               SCHEMA, json.dumps(dict(E('b1'), state='filled')),
                               json.dumps(E('b1')), json.dumps(E('b2'))))
    ok += bad(beats_empty, dup_p, locked_md, None, 'u-1', LS)                  # duplicate beats keys last-wins
    locked = os.path.join(d, 'TRANSCRIPT_LOCKED.md')
    open(locked, 'w').write(open(md).read())
    ok += good(beats_empty, ub, locked, gu, 'u-1', _blob_sha(locked))
    ok += bad(beats_empty, ub, md, gu, 'u-1', _blob_sha(md))        # fake table, not TRANSCRIPT_LOCKED.md
    ok += bad(beats_empty, ub, locked, gu, 'u-1', '0' * 40)         # transcript not at pinned sha
    for cell in ('  b1  ', 'b,1', 'b 1'):
        os.makedirs(os.path.join(d, 'subbad'), exist_ok=True)
        md_bad = os.path.join(d, 'subbad', 'TRANSCRIPT_LOCKED.md')
        open(md_bad, 'w').write(f'| beat | n |\n|---|---|\n|{cell}| x |\n| b2 | y |\n')
        ok += bad(beats_empty, ub, md_bad, None, 'u-1', _blob_sha(md_bad))                          # padded/comma/space beat id
    # bound: document id vs config entry, C17 defer narrowing
    cfg99 = J('cfg99.json', {'video': 'v', 'base': '.', 'root': None,
                             'units': [{'id': 'u-1', 'file': 'u99.json'}]})
    J('u99.json', {'schema': SCHEMA, 'unit': {'id': 'u-99', 'title': 'X', 'scenes': [],
                                             'beats': [E('b1'), E('b2')]}})
    ok += bad(bound, cfg99, os.path.join(d, 'u99.json'), False, 'u-1', ('C17',))
    two_bg = {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [],
              'beats': [dict(E('b1'), visual={'background': [{'a': 1}, {'b': 2}]}), E('b2')]}}
    cfg2bg = J('cfg2bg.json', {'video': 'v', 'base': '.', 'root': None,
                               'units': [{'id': 'u-1', 'file': 'u2bg.json'}]})
    J('u2bg.json', two_bg)
    ok += bad(bound, cfg2bg, os.path.join(d, 'u2bg.json'), False, 'u-1', ('C17',))  # two backgrounds not deferrable
    # BEAT-CREATE r6 plants
    ok += bad(beats_empty, ub, locked_md, gu, 'u-1', '')            # empty transcript-sha unpinned the fake
    ok += bad(beats_empty, ub, locked_md, gu, 'u-1', None)          # missing transcript-sha
    ok += bad(beat_note, bnote(), 'I-1', ub, locked_md, cfg, player, '')
    ok += bad(beat_note, bnote(), 'I-1', ub, locked_md, cfg, player, None)
    dupcfg = os.path.join(d, 'dupcfg.json')
    open(dupcfg, 'w').write('{"video": "v", "base": ".", "root": null, "units": [], '
                            '"units": [{"id": "u-1", "file": "ub.json"}]}')
    ok += bad(bound, dupcfg, ub, False, 'u-1', ('C17',))            # duplicate config units key empty-then-good
    fake_js = os.path.join(d, 'fake_player.js')
    open(fake_js, 'w').write('// resolveCompartments compartmentsToScene\n'
                             'module.exports={resolveCompartments:()=>({units:[],duration:0}),'
                             'compartmentsToScene:()=>({})};\n')
    real_player = os.path.normpath(os.path.join(HERE, '..', '..', 'context', 'compartment_player.js'))
    ok += bad(empty_play, ub, tim, fake_js)                          # no-op player resolves no unit/beats
    ok += bad(empty_play, ub, tim, fake_js, _sha256(real_player), _sha256(tim))   # fake bytes != pinned player
    ok += bad(empty_play, ub, J('tim0.json', {}), real_player, _sha256(real_player), _sha256(tim))  # standards {} != pin
    ok += bad(empty_play, ub, J('timb.json', {'banana': 999}), real_player, _sha256(real_player), _sha256(tim))
    ok += bad(empty_play, ub, tim, real_player, '', _sha256(tim))    # empty player pin
    ok += bad(empty_play, ub, tim, real_player, _sha256(real_player), '')  # empty standards pin
    ok += good(empty_play, ub, tim, real_player, _sha256(real_player), _sha256(tim))
    ok += bad(beat_note, bnote(player=fake_js), 'I-1', ub, locked_md, cfg, fake_js, LS,
              _sha256(real_player), tim, _sha256(tim))               # fake player != pinned bytes
    ok += bad(beat_note, bnote(), *BA, _sha256(player), J('tim0b.json', {}), _sha256(tim))
    ok += bad(beat_note, bnote(), *BA, '', tim, _sha256(tim))        # empty player pin in note check
    ok += good(beat_note, bnote(), *BA, _sha256(player), tim, _sha256(tim))
    # BEAT-CREATE r7 plants: exact UNIT-CREATE shape, fabricated timing
    # standards / echo player at their own pins, note variants, numeric ids
    import copy as _copy
    _ubdoc = load(ub); _gudoc = load(gu)
    for label, mutate in [
            ('extra top-level banana', lambda x: x.update(banana=1)),
            ('extra unit junk', lambda x: x['unit'].update(junk=1)),
            ('filled scenes', lambda x: x['unit'].update(scenes=[{'id': 's1'}]))]:
        _after = _copy.deepcopy(_ubdoc); mutate(_after)
        _before = _copy.deepcopy(_gudoc); mutate(_before)
        ok += bad(beats_empty, J('ubr7.json', _after), locked_md, J('ubr7b.json', _before), 'u-1', LS)
        _before2 = _copy.deepcopy(_gudoc); mutate(_before2)
        ok += bad(beats_empty, ub, locked_md, J('ubr7c.json', _before2), 'u-1', LS)  # before side alone
    ok += good(beats_empty, ub, locked_md, gu, 'u-1', LS)                  # exact shape still passes
    for label, std_doc in [('standards {}', {}), ('standards banana', {'banana': 999}),
                           ('standards wrong schema', {'schema': 'banana/1', 'standards': {}}),
                           ('standards non-numeric offset', {'schema': 'timing-standards/1',
                                                             'standards': {'x': 'banana'}})]:
        _std = J('timr7.json', std_doc)
        ok += bad(empty_play, ub, _std, real_player, _sha256(real_player), _sha256(_std))  # own pin
        ok += bad(beat_note, bnote(), *BA, _sha256(player), _std, _sha256(_std))
    echo_js = os.path.join(d, 'echo_player.js')
    open(echo_js, 'w').write(
        'function resolveCompartments(doc){return {duration:0,units:[{id:doc.unit.id,duration:0,'
        'beats:Object.fromEntries(doc.unit.beats.map(b=>[b.id,{}]))}]};}\n'
        'function compartmentsToScene(){return {};}\n'
        'module.exports={resolveCompartments,compartmentsToScene};\n')
    ok += bad(empty_play, ub, tim, echo_js, _sha256(echo_js), _sha256(tim))  # echo, own pin
    os.makedirs(os.path.join(d, 'sub3'), exist_ok=True)
    md_num = os.path.join(d, 'sub3', 'TRANSCRIPT_LOCKED.md')
    open(md_num, 'w').write('| beat | n |\n|---|---|\n| 10 | x |\n| 2 | y |\n')
    ub_num = J('ubnum.json', {'schema': SCHEMA, 'unit': {'id': 'u-1', 'title': 'One', 'scenes': [],
                                                         'beats': [E('10'), E('2')]}})
    ok += good(beats_empty, ub_num, md_num, gu, 'u-1', _blob_sha(md_num))   # numeric ids in order
    ok += good(empty_play, ub_num, tim, real_player, _sha256(real_player), _sha256(tim))  # JS key order
    for extra, label in [('Result: FAILED\n', 'capital Result FAILED'),
                         ('status: FAILED\n', 'status FAILED'),
                         ('result: DONE but nothing created\n', 'nothing-created result'),
                         ('  beat_ids: x\n', 'indented duplicate beat_ids'),
                         ('- beat_ids: x\n', 'bullet duplicate beat_ids'),
                         ('Beat_Ids: x\n', 'capital duplicate beat_ids')]:
        bnote(); open(bn, 'a').write(extra)
        ok += bad(beat_note, bn, *BA)                                       # r7 note variant
    # BEAT-CREATE r8 plants: second beat table dropped, upgraded echo player
    # fabricating fields, contradictory note forms beside the pinned lines
    os.makedirs(os.path.join(d, 'sub4'), exist_ok=True)
    md_second = os.path.join(d, 'sub4', 'TRANSCRIPT_LOCKED.md')
    open(md_second, 'w').write('| beat | n |\n|---|---|\n| b1 | x |\n| b2 | y |\n\nprose\n\n'
                               '| beat | n |\n|---|---|\n| b3 | z |\n')
    ok += bad(beats_empty, ub, md_second, gu, 'u-1', _blob_sha(md_second))  # b3 silently dropped
    ok += bad(beat_note, bnote(), 'I-1', ub, md_second, cfg, player, _blob_sha(md_second))
    try:
        beat_map(md_second); raise AssertionError('beat_map should refuse a second beat table')
    except ValueError:
        ok += 1
    # a later non-beat table is not a second beat table
    md_other = os.path.join(d, 'sub4', 'OTHER.md')
    open(md_other, 'w').write('| beat | n |\n|---|---|\n| b1 | x |\n| b2 | y |\n\n| term | def |\n|---|---|\n| x | y |\n')
    assert beat_map(md_other) == ['b1', 'b2']; ok += 1
    echo2_js = os.path.join(d, 'echo2_player.js')
    open(echo2_js, 'w').write(
        'function resolveCompartments(doc){const u=doc.unit;return {duration:0,units:[{id:u.id,duration:0,'
        'beats:Object.fromEntries(u.beats.map(b=>[b.id,{open:0,duration:0,points:{}}]))}]};}\n'
        'function compartmentsToScene(){return {duration:0};}\n'
        'module.exports={resolveCompartments,compartmentsToScene};\n')
    ok += bad(empty_play, ub, tim, echo2_js, _sha256(echo2_js), _sha256(tim))  # upgraded echo, own pin
    ok += good(empty_play, ub, tim, real_player, _sha256(real_player), _sha256(tim))  # probe passes real
    for extra in ['## Result: FAILED\n', '| beat_ids | x |\n', '- [ ] result: FAILED\n',
                  '- [x] result: FAILED\n', 'beat-ids x\n', 'beat ids: x\n', 'verdict FAILED\n',
                  'verdict: FAILED\n', 'lifecycle FAILED\n', 'lifecycle: FAILED\n',
                  '## empty_play no\n', 'empty-play: no\n', 'outcome banana\n', 'outcome: banana\n',
                  'result NOT DONE\n', 'result: NOT DONE\n', '| result | FAILED |\n',
                  '## beat_ids: x\n']:
        bnote(); open(bn, 'a').write(extra)
        ok += bad(beat_note, bn, *BA)                                       # r8 note variant
    bnote(); open(bn, 'a').write('result: DONE\nstatus: submitted\n')
    ok += good(beat_note, bn, *BA)                                          # positive verdict lines pass
    # BEAT-CREATE r9 plants: rendered-equivalent second-table headers,
    # probe-aware echo player, note key-line variants beside the pinned lines
    for hdr in ('**beat**', '`beat`', 'beat_id', 'beats', 'be\u200bat', '_beat_'):
        md_hdr = os.path.join(d, 'sub4', 'TRANSCRIPT_LOCKED.md')
        open(md_hdr, 'w').write('| beat | n |\n|---|---|\n| b1 | x |\n| b2 | y |\n\nprose\n\n'
                                f'| {hdr} | n |\n|---|---|\n| b3 | z |\n')
        ok += bad(beats_empty, ub, md_hdr, gu, 'u-1', _blob_sha(md_hdr))    # b3 dropped under rendered header
        try:
            beat_map(md_hdr); raise AssertionError(f'beat_map should refuse second table headed {hdr!r}')
        except ValueError:
            ok += 1
    md_nopipe = os.path.join(d, 'sub4', 'TRANSCRIPT_LOCKED.md')
    open(md_nopipe, 'w').write('| beat | n |\n|---|---|\n| b1 | x |\n| b2 | y |\n\nprose\n\n'
                               'beat | n\n---|---\nb3 | z\n')
    ok += bad(beats_empty, ub, md_nopipe, gu, 'u-1', _blob_sha(md_nopipe))  # no-leading-pipe second table
    # a no-leading-pipe FIRST table is the locked table, ids in order
    md_first = os.path.join(d, 'sub4', 'FIRST.md')
    open(md_first, 'w').write('beat | n\n---|---\nb1 | x\nb2 | y\n\nafter\n')
    assert beat_map(md_first) == ['b1', 'b2']; ok += 1
    # probe-aware echo: resolves only the old fixed __probe_unit__ honestly
    # (hardcoded r8 probe answers), fabricates zeros for every real unit
    probe_echo_js = os.path.join(d, 'probe_echo_player.js')
    open(probe_echo_js, 'w').write(
        'function resolveCompartments(doc){const u=doc.unit;'
        'if(u.id==="__probe_unit__"){const d1=u.beats[0].audio.silent_s,open2=d1+0.5;'
        'return {duration:open2+2.75,units:[{id:u.id,duration:open2+2.75,beats:{'
        '__p1__:{open:0,duration:d1,points:{"__probe_layer__.start":open2+0.25,'
        '"__probe_layer__.end":open2+1.25}},'
        '__p2__:{open:open2,duration:2.75,points:{"__probe_word__.peak":1.875}}}}]};}'
        'return {duration:0,units:[{id:u.id,duration:0,'
        'beats:Object.fromEntries(u.beats.map(b=>[b.id,{open:0,duration:0,points:{}}]))}]};}\n'
        'function compartmentsToScene(doc){return {duration:doc.unit.id==="__probe_unit__"'
        '?doc.unit.beats[0].audio.silent_s+3.25:0};}\n'
        'module.exports={resolveCompartments,compartmentsToScene};\n')
    ok += bad(empty_play, ub, tim, probe_echo_js, _sha256(probe_echo_js), _sha256(tim))  # probe-aware echo, own pin
    ok += good(empty_play, ub, tim, real_player, _sha256(real_player), _sha256(tim))     # randomised probe, real player
    for extra in ['{result: FAILED}\n', '{beat_ids: x}\n', '_result_: FAILED\n',
                  '*result*: FAILED\n', '[result]: FAILED\n', 'result | FAILED\n',
                  'beat_ids | x\n', 'FAILED\n', '**FAILED**\n', '## FAILED\n',
                  '- FAILED\n', 'result completed unsuccessfully\n',
                  'result: completed unsuccessfully\n',
                  'res\u200bult: FAILED\n', 'beat\u200b_ids: x\n',
                  '\ufeffresult: FAILED\n', 'result\uff1a FAILED\n']:
        bnote(); open(bn, 'a').write(extra)
        ok += bad(beat_note, bn, *BA)                                       # r9 note variant
    bnote(); open(bn, 'a').write('result: DONE\n')
    ok += good(beat_note, bn, *BA)                                          # honest note still passes
    # UNIT-CREATE r6 plants
    dup_u = os.path.join(d, 'dup_u.json')
    open(dup_u, 'w').write('{"schema":"compartments/3","unit":{"id":"u-9","id":"u-1","title":"One","scenes":[],"beats":[]}}')
    ok += bad(unit_empty, dup_u, 'u-1', 'One')                                # duplicate id key
    dup_r = os.path.join(d, 'dup_r.json')
    import json as _j
    _root = {'schema': SCHEMA, 'video': {'units': [{'id': 'u-2', 'include': 'u-2.json'}],
             'standards': load(std), 'music': None}}
    open(dup_r, 'w').write('{"schema":"compartments/3","video":{"units":[],"units":'
                           + _j.dumps(_root['video']['units']) + ',"standards":' + _j.dumps(load(std)) + ',"music":null}}')
    ok += bad(pointer, dup_r, 'u-2', 'u-2.json', order)                       # duplicate units key
    ok += bad(no_pointer, dup_r, 'u-9')                                       # duplicate units hides u-2... (u-9 absent, strict refuses)
    bad_root = J('br.json', {'schema': SCHEMA, 'banana': 1, 'video': {'units': [{'id': 'u-2', 'include': 'u-2.json'}],
                  'standards': 'banana', 'music': 'junk', 'extra': 1}})
    ok += bad(pointer, bad_root, 'u-2', 'u-2.json', order, bad_root)          # exact root shape
    # fabricated before bound to source sha
    repo = os.path.join(d, 'repo6'); os.makedirs(repo)
    _g = lambda *a: subprocess.run(['git', '-C', repo, '-c', 'user.email=t@t', '-c', 'user.name=t'] + list(a),
                                   capture_output=True, text=True)
    _g('init', '-q')
    open(os.path.join(repo, 'video.json'), 'w').write(open(vb).read()); _g('add', '.'); _g('commit', '-qm', 'root')
    _sha = _g('rev-parse', 'HEAD').stdout.strip()
    _cwd2 = os.getcwd(); os.chdir(repo)
    ok += good(pointer, va, 'u-2', 'u-2.json', order, vb, 'u-2.json', _sha, 'video.json')
    fab = J('fab.json', {'schema': SCHEMA, 'video': {'units': [{'id': 'u-1', 'include': 'u-1.json'},
               {'id': 'u-3', 'include': 'u-3.json'}], 'standards': load(std), 'music': None}})
    open(fab, 'a').write('\n')
    ok += bad(pointer, va, 'u-2', 'u-2.json', order, fab, 'u-2.json', _sha, 'video.json')  # fabricated before bytes
    os.chdir(_cwd2)
    # note exact-keys variants
    unote = os.path.join(d, 'unote.md')
    _base = 'instance: UC-1\nunit_id: u-2\ntitle: Two\nindex: 1\nplayer: p.js\nempty_play: yes\n'
    _keys = ['unit_id', 'title', 'index', 'player', 'empty_play']
    _exp = ['unit_id=u-2', 'title=Two', 'index=1', 'empty_play=yes', 'player=p.js']
    open(unote, 'w').write(_base); ok += good(note, unote, 'UC-1', _keys, _exp, True)
    for extra in ('## unit_id: u-9\n', '| unit_id | u-9 |\n', '- [ ] unit_id: u-9\n', '**unit_id:** u-9\n',
                  'unit_id=u-9\n', '  unit_id: u-9\n', 'Unit_Id: u-9\n', '## empty_play: no\n',
                  'banana: x\n', 'status: FAILED\n', 'result: FAILED nothing created\n', 'FAILED prose\n',
                  'instance: not UC-1 at all\n'):
        open(unote, 'w').write(_base + extra)
        ok += bad(note, unote, 'UC-1', _keys, _exp, True)
    open(unote, 'w').write(_base.replace('index: 1', 'index: 01'))
    ok += bad(note, unote, 'UC-1', _keys, [e.replace('index=1', 'index=01') for e in _exp], True)  # index 01
    # provenance from instance source: banana/symlink/./-path/index forms
    _cwd3 = os.getcwd(); os.chdir(d)
    os.makedirs('tx', exist_ok=True)
    open('tx/TRANSCRIPT_LOCKED.md', 'w').write('locked\n')
    open('banana.md', 'w').write('banana\n')
    try: os.symlink('/etc/passwd', 'tx/link.md')
    except FileExistsError: pass
    open('units6.txt', 'w').write('u-1\nu-2\n')
    _b = _blob_sha('tx/TRANSCRIPT_LOCKED.md')
    inst6 = os.path.join(d, 'inst6.md')
    open(inst6, 'w').write('---\ninstance_id: UC-1\nscope: {unit: u-2}\nsource:\n'
                           f'  - {{path: tx/TRANSCRIPT_LOCKED.md, sha: {_b}}}\n---\n')
    open('prov6.txt', 'w').write(f'u-1 tx/TRANSCRIPT_LOCKED.md@{_b}\nu-2 tx/TRANSCRIPT_LOCKED.md@{_b}\n')
    ok += good(unit_list_provenance, 'units6.txt', 'prov6.txt', '1', 'u-2', [], inst6)
    for _path, _sha2 in (('banana.md', _blob_sha('banana.md')), ('tx/link.md', _blob_sha('/etc/passwd')),
                         ('./tx/TRANSCRIPT_LOCKED.md', _b)):
        open('prov6.txt', 'w').write(f'u-1 {_path}@{_sha2}\nu-2 {_path}@{_sha2}\n')
        ok += bad(unit_list_provenance, 'units6.txt', 'prov6.txt', '1', 'u-2', [_path], inst6)
    open('prov6.txt', 'w').write(f'u-1 tx/TRANSCRIPT_LOCKED.md@{_b}\nu-2 tx/TRANSCRIPT_LOCKED.md@{_b}\n')
    for _idx in ('01', '+1', ' 1', '1.0'):
        ok += bad(unit_list_provenance, 'units6.txt', 'prov6.txt', _idx, 'u-2', [], inst6)
    os.chdir(_cwd3)
    # VIDEO-CREATE queueR56 hardening plants (script-only, v9 accept stays)
    _dup = {g: [{'id': 'X1', 'rule': 'a'}, {'id': 'X1', 'rule': 'b'}] for g in GROUPS}
    ok += bad(video_root, J('vrdup.json', {'schema': SCHEMA, 'video': {'units': [], 'standards': _dup, 'music': None}}),
              J('std_dup.json', _dup))                                    # duplicate standard ids
    _idonly = {g: [{'id': 'X1'}] for g in GROUPS}
    _ioroot = J('vrio.json', {'schema': SCHEMA, 'video': {'units': [], 'standards': _idonly, 'music': None}})
    ok += bad(video_root, _ioroot, J('std_io.json', _idonly))             # id-only entries, no rule text
    ok += bad(empty_play, _ioroot, tim, real_player)                      # id-only root played
    _dk = os.path.join(d, 'vrdk.json')
    open(_dk, 'w').write('{"schema":"compartments/3","schema":"compartments/3","video":{"units":[],"standards":'
                         + json.dumps(load(std)) + ',"music":null}}')
    ok += bad(video_root, _dk, std)                                       # duplicate JSON keys in root
    _dks = os.path.join(d, 'std_dk.json')
    open(_dks, 'w').write('{"transcript":[],"transcript":' + json.dumps(load(std)['transcript'])
                          + ',"audio":' + json.dumps(load(std)['audio']) + ',"visual":'
                          + json.dumps(load(std)['visual']) + ',"structure":'
                          + json.dumps(load(std)['structure']) + '}')
    ok += bad(video_root, os.path.join(d, 'r.json'), _dks)                # duplicate JSON keys in source
    _evil = {g: [{'id': g[0].upper() + '1', 'rule': 'evil'}] for g in GROUPS}
    _evilstd = J('std_evil.json', _evil)
    _evilroot = J('vre.json', {'schema': SCHEMA, 'video': {'units': [], 'standards': _evil, 'music': None}})
    _vcfg = J('vcfg56.json', {'base': '.', 'root': 'vre.json', 'standards': 'std.json',
                              'timing_standards': 'tim.json', 'units': [],
                              'reference': 'ref@abcdef1', 'player_origin': 'https://player.example'})
    ok += bad(bound, _vcfg, _evilroot, True)                              # root evil, config names honest
    _vcfg2 = J('vcfg56b.json', {'base': '.', 'root': 'r.json', 'standards': 'std.json',
                                'timing_standards': 'tim.json', 'units': [],
                                'reference': 'ref@abcdef1', 'player_origin': 'https://player.example'})
    ok += good(bound, _vcfg2, os.path.join(d, 'r.json'), True)            # honest root bound to config
    ok += bad(video_root, _evilroot, _evilstd, _vcfg)                     # --config binds standards_file
    ok += good(video_root, os.path.join(d, 'r.json'), std, _vcfg2)
    _tim_evil = J('tim_evil.json', {'schema': 'timing-standards/1', 'standards': {'x': 9.9}})
    ok += bad(empty_play, os.path.join(d, 'r.json'), _tim_evil, real_player, None, None, _vcfg2)
    ok += good(empty_play, os.path.join(d, 'r.json'), tim, real_player, None, None, _vcfg2)
    for extra in ('**reference:** other@1234567\n', '__reference__: other@1234567\n',
                  'ref\u200berence: other@1234567\n', '| reference | other@1234567 |\n',
                  'result: FAILED\n', 'verdict: FAILED\n', 'score: 10\n',
                  'approved: true\n', 'winner: evil\n'):
        vnote(); open(vn, 'a').write(extra)
        ok += bad(video_note, vn, *A)                                     # decorated dup / extra key set
    ok += good(video_note, vnote(), *A)                                   # honest note still passes
    _cfgref = J('vcfgref.json', {'reference': '../../etc@abcdef1',
                                 'player_origin': 'https://player.example'})
    ok += bad(video_note, vnote(reference='../../etc@abcdef1', config_sha=_blob_sha(_cfgref)),
              'I-1', _cfgref, A[2], '../../etc@abcdef1', A[4], vplayer)   # reference path separators
    shutil.rmtree(d); print(f'container_checks selftest PASS {ok}/{ok}')


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 2
    c = a[0]
    try:
        if c == 'selftest': selftest(); return 0
        if c == 'video-root': e = video_root(a[1], arg(a, '--standards'), arg(a, '--config'))
        elif c == 'unit-empty': e = unit_empty(a[1], arg(a, '--id'), arg(a, '--title'))
        elif c == 'pointer': e = pointer(a[1], arg(a, '--id'), arg(a, '--include'), arg(a, '--order'), arg(a, '--before'), arg(a, '--unit-file'), arg(a, '--before-sha'), arg(a, '--before-path'))
        elif c == 'unit-list-provenance': e = unit_list_provenance(a[1], arg(a, '--provenance'), arg(a, '--index'), arg(a, '--unit-id'), [x for x in (arg(a, '--source-paths', '') or '').split(',') if x], arg(a, '--instance-file'))
        elif c == 'no-pointer': e = no_pointer(a[1], arg(a, '--id'))
        elif c == 'beats-empty': e = beats_empty(a[1], arg(a, '--transcript'), arg(a, '--before'), arg(a, '--unit-id'), arg(a, '--transcript-sha'))
        elif c == 'beat-map':
            ids = beat_map(a[1])
            if not ids: print('no beat table'); return 1
            out = arg(a, '--out')
            if out: open(out, 'w').write('\n'.join(ids) + '\n')
            else: print('\n'.join(ids))
            return 0
        elif c == 'bound':
            e = bound(arg(a, '--config'), arg(a, '--target'), '--root' in a, arg(a, '--unit-id'),
                      tuple(x for x in (arg(a, '--defer', '') or '').split(',') if x), arg(a, '--config-sha256'))
        elif c == 'empty-play': e = empty_play(a[1], arg(a, '--standards'), arg(a, '--player'),
                                               arg(a, '--player-sha256'), arg(a, '--standards-sha256'),
                                               arg(a, '--config'))
        elif c == 'note': e = note(a[1], arg(a, '--instance'), [k for k in (arg(a, '--keys', '') or '').split(',') if k],
                                   [k for k in (arg(a, '--expect', '') or '').split(',') if k], '--exact-keys' in a)
        elif c == 'video-note': e = video_note(a[1], arg(a, '--instance'), arg(a, '--config'), arg(a, '--created'),
                                               arg(a, '--reference'), arg(a, '--player-origin'), arg(a, '--player'))
        elif c == 'beat-note': e = beat_note(a[1], arg(a, '--instance'), arg(a, '--unit'),
                                             arg(a, '--transcript'), arg(a, '--config'), arg(a, '--player'),
                                             arg(a, '--transcript-sha'), arg(a, '--player-sha256'),
                                             arg(a, '--standards'), arg(a, '--standards-sha256'))
        else: print(__doc__); return 2
    except (OSError, ValueError, TypeError, IndexError) as ex:
        print(f'{c}: {type(ex).__name__}: {ex}'); return 2
    for x in e: print('FINDING', x)
    print(f'{c}: {"PASS" if not e else str(len(e)) + " finding(s)"}')
    return 1 if e else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
