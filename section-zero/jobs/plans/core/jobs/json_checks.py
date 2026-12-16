#!/usr/bin/env python3
"""json_checks — generic, video-agnostic proof commands for job-type deliverables (r-686).

Usage:
  json_checks.py ptr   FILE POINTER               exit 0 if the JSON pointer resolves (RFC 6901, '#' optional)
  json_checks.py ids   FILE POINTER --equal LIST  exit 0 if [x.id for x in FILE@POINTER] == ids in LIST (one per line, order kept)
  json_checks.py len   FILE POINTER --equal N | --min N   exit 0 if the list/object/string length matches
  json_checks.py eq    FILE POINTER VALUE         exit 0 if the value (JSON-parsed, else string) equals VALUE
  json_checks.py diff-scope BEFORE AFTER POINTER  exit 0 if BEFORE and AFTER differ only at or below POINTER
  json_checks.py diff-scope --before F --after F --paths P1 [P2 ...] [--require-change] [--min-depth N] [--leaf]
                 POINTER / each --paths item may also be one JSON list '["/unit/beats/3","/unit/scenes/0"]'
                 (a Python-repr list from an older mint is tolerated). Changes allowed only at or below a
                 listed pointer; --require-change refuses a no-op; --min-depth N refuses pointers with
                 fewer than N segments ('/' has 0); --leaf refuses any pointer resolving to a non-scalar
                 (object/list) in before or after, so a parent pointer cannot widen the diff scope
                 (Noema ASSET-RELINK r5).
  json_checks.py diff-scope ... --byte   (single pointer) exit 0 only if AFTER is
                 BEFORE with just that leaf's raw token replaced: every sibling
                 byte-identical, reformatting refused (Noema ASSET-RELINK r6)
  json_checks.py registry-swap REGISTRY OLD NEW
                 exit 0 if NEW is the one approved registry row, OLD is one row
                 approved or retired (relinking away from a retired asset is the
                 point; draft/rejected refuse), same known medium (audio|image|
                 video|blender|motion|data, as plan_check; unknown refuses),
                 role equal after case/space normalization (as plan_check),
                 width/height/duration_s present per medium and exactly equal.
                 Registry shape is the one ASSET-REGISTER writes: top-level
                 entries list (canonical across register, pack coverage and
                 relink; an assets list refuses; duplicate JSON keys at any
                 level refuse), dimensions read from each entry's measured{}
                 only (a top-level width/height/duration_s refuses), both
                 rows carry asset_path + asset_sha256 (full 64 hex) and the
                 NEW asset's file exists (relative to cwd or the registry
                 directory) and hashes to its asset_sha256, so an approved
                 record with no asset behind it refuses (ASSET-RELINK r11)
  json_checks.py file-sha FILE SHA256   exit 0 if sha256(FILE) == SHA256 (full 64 hex)
  json_checks.py check-all-held --config CFG --scope-unit UNIT --job-file JOB
                 exit 0 only if check_all over the whole video is clean AND JOB
                 lifecycle is SUBMITTED, OR every
                 finding/missing/legacy unit is outside UNIT and JOB is lifecycle
                 HELD with held_on naming each such unit (the HELD shape; a
                 SUBMITTED seal over out-of-scope findings refuses, root findings
                 always refuse, UNIT must be a units[].id in CFG) (ASSET-RELINK r7)
  json_checks.py before-at-sha BEFORE SHA256 --unit-file UNIT_FILE --sha SRC_SHA --job-file JOB
                 exit 0 only if BEFORE's bytes equal `git show SRC_SHA:<UNIT_FILE
                 in its repo>` byte for byte and sha256 of those bytes == SHA256,
                 so the pinned hash is tied to the source sha, not mint-trusted;
                 SRC_SHA full 40-hex and pinned by exactly one JOB front-matter
                 source entry for UNIT_FILE (duplicate pins refuse, even when
                 one matches; a second entry naming UNIT_FILE in any spelling
                 or form -- (TYPE)-suffixed string, non-normalised path,
                 capitalised dict key, list form -- refuses as duplicate or
                 unparseable, never ignored) (ASSET-RELINK r7, r9, r10, r11)
  json_checks.py claimed-head JOB CLAIMED_HEAD
                 exit 0 only if JOB front matter claimed_head == CLAIMED_HEAD
                 (full 40 hex, claimed_by non-empty beside it, claimed_at a
                 timezone-aware instant not before that commit's time
                 (120 s skew) and not future, no duplicate keys in any
                 case/indent spelling) and CLAIMED_HEAD is the parent (or
                 ancestor with no intervening commit predating
                 claimed_at, TLDR-1232) of the first commit that
                 introduces the claimed_head line into JOB — bound to the
                 claim itself, so a stale ancestor refuses (AD-HOC r6);
                 an uncommitted claim refuses
  json_checks.py choreo-add --before F --after F --beat-index N --choreo-index N --target T --kind K
                 --anchor-word W --config CFG --config-sha256 H --standards-file F --standards-sha256 H
                 exit 0 only if AFTER adds exactly one choreo item (append at choreo_index, prior items
                 and everything else identical, no deletion/replacement/no-op), item exact shape
                 {target,kind,anchor:{word,off},duration} bound to minted target/kind/word, off/duration
                 finite (NaN/Infinity/duplicate JSON keys refused) and inside the beat, config sha-pinned
                 and listing AFTER as a unit, config standards = the sha-pinned flat standards file
                 (pulse_min_spacing_s/pulse_duration_s top-level positive numbers; a nested
                 {"standards": {...}} wrapper refuses, negative/zero refuse for any kind),
                 beat/choreo indexes non-negative, and check_all --config exits 0 (r4, r5)
  json_checks.py validate SCHEMA INSTANCE [--schema-id ID] [--expect-refuse]
                 exit 0 only if INSTANCE structurally validates against SCHEMA
                 (JSON-Schema subset: type/const/enum/required/properties/
                 additionalProperties/items/minItems/maxItems/uniqueItems/
                 minLength/maxLength/pattern/minimum/maximum/exclusive*/
                 minProperties/maxProperties/allOf/anyOf/oneOf/not; bool is
                 not integer/number; const/enum type-sensitive). Unknown
                 schema keywords and malformed schemas exit 2, never a
                 silent pass; duplicate keys / NaN / unreadable files exit 2.
                 --schema-id binds SCHEMA.schema == ID. --expect-refuse
                 inverts only a structural verdict (refused=0, valid=1) so
                 old-shape refusal never passes on a missing file the way
                 a bare `! validate ...` does (SCHEMA-CHANGE HELD plan job).
  json_checks.py selftest
Exit: 0 ok · 1 finding (printed) · 2 usage/unreadable.
"""
import copy, hashlib, json, math, os, re, subprocess, sys, tempfile


def resolve(doc, ptr):
    ptr = ptr.split('#', 1)[-1]
    if ptr in ('', '/'):
        return doc
    cur = doc
    for raw in ptr.lstrip('/').split('/'):
        tok = raw.replace('~1', '/').replace('~0', '~')
        if isinstance(cur, list):
            if not tok.isdigit() or int(tok) >= len(cur):
                raise KeyError(f'index {tok} not in list of {len(cur)}')
            cur = cur[int(tok)]
        elif isinstance(cur, dict):
            if tok not in cur:
                raise KeyError(f'key {tok!r} missing')
            cur = cur[tok]
        else:
            raise KeyError(f'{tok!r} below a scalar')
    return cur


def cmd_ptr(f, p):
    try:
        resolve(json.load(open(f)), p); return 0
    except KeyError as e:
        print(f'ptr {f}#{p}: {e}'); return 1


def cmd_ids(f, p, listfile):
    want = [l.strip() for l in open(listfile) if l.strip()]
    try:
        got = [x.get('id') for x in resolve(json.load(open(f)), p)]
    except (KeyError, AttributeError, TypeError) as e:
        print(f'ids {f}#{p}: {e}'); return 1
    if got != want:
        extra = [i for i in got if i not in want]; miss = [i for i in want if i not in got]
        print(f'ids {f}#{p}: order/content differs; missing {miss} extra {extra}' if (extra or miss) else f'ids {f}#{p}: same ids, wrong order')
        return 1
    return 0


def cmd_len(f, p, op, n):
    try:
        k = len(resolve(json.load(open(f)), p))
    except (KeyError, TypeError) as e:
        print(f'len {f}#{p}: {e}'); return 1
    ok = (k == n) if op == '--equal' else (k >= n)
    if not ok: print(f'len {f}#{p}: {k}, want {op[2:]} {n}')
    return 0 if ok else 1


def cmd_eq(f, p, v):
    # UNIT-AUDIO-PASS r4: duplicate audio_line_status/unit keys sealed
    # last-wins through eq; strict load and type-sensitive equality
    # (true != 1, 100.0 != 100).
    try:
        got = resolve(_strict_json(f), p)
    except (KeyError, ValueError, OSError) as e:
        print(f'eq {f}#{p}: {e}'); return 1
    try: want = json.loads(v)
    except ValueError: want = v
    same = type(got) is type(want) and got == want
    if not same: print(f'eq {f}#{p}: {got!r} != {want!r}')
    return 0 if same else 1


def _diff_paths(a, b, path=''):
    if type(a) is not type(b):
        return [path] if a != b else []
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = path + '/' + k.replace('~', '~0').replace('/', '~1')
            if k not in a or k not in b: out.append(p)
            else: out += _diff_paths(a[k], b[k], p)
        return out
    if isinstance(a, list):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff_paths(x, y, f'{path}/{i}')
        # appended / removed tail items are reported per index, so a pointer at the
        # new item (e.g. /unit/scenes/3) covers an append without opening the whole list
        for i in range(min(len(a), len(b)), max(len(a), len(b))):
            out.append(f'{path}/{i}')
        return out
    return [] if a == b else [path]


def _parse_ptrs(items):
    """Flatten pointer arguments: plain pointers, JSON lists, or Python-repr lists."""
    import ast
    out = []
    for it in items:
        t = it.strip()
        if t.startswith('['):
            try: lst = json.loads(t)
            except ValueError:
                try: lst = ast.literal_eval(t)
                except (ValueError, SyntaxError): raise ValueError(f'unparseable pointer list: {t!r}')
            if not isinstance(lst, list) or not all(isinstance(x, str) for x in lst):
                raise ValueError(f'pointer list must be a list of strings: {t!r}')
            out += lst
        else:
            out.append(t)
    if not out: raise ValueError('no pointers given')
    return [p.split('#', 1)[-1].rstrip('/') for p in out]


def _depth(ptr):
    return len([x for x in ptr.split('/') if x != '']) if ptr else 0


def _leaf_span(text, ptr):
    """(start, end) raw span of the scalar token at RFC6901 ptr, or None."""
    toks = [t.replace('~1', '/').replace('~0', '~') for t in ptr.lstrip('/').split('/')] if ptr.strip('/') else []
    dec = json.JSONDecoder()
    def skip(i):
        while i < len(text) and text[i] in ' \t\r\n': i += 1
        return i
    def walk(i, path):
        i = skip(i)
        if path == toks:
            _, end = dec.raw_decode(text, i); return (i, end)
        if text[i] == '{':
            i = skip(i + 1)
            if text[i] == '}': return None
            while True:
                i = skip(i); key, i = dec.raw_decode(text, i); i = skip(i)
                assert text[i] == ':'; i += 1
                r = walk(i, path + [key])
                if r: return r
                # advance past this member value
                _, vend = dec.raw_decode(text, skip(i)); i = skip(vend)
                if text[i] == ',': i += 1; continue
                return None
        if text[i] == '[':
            i = skip(i + 1); idx = 0
            if text[i] == ']': return None
            while True:
                r = walk(i, path + [str(idx)])
                if r: return r
                _, vend = dec.raw_decode(text, skip(i)); i = skip(vend)
                if text[i] == ',': i += 1; idx += 1; continue
                return None
        return None
    return walk(0, [])


def cmd_byte_diff(before, after, ptr):
    btext, atext = open(before).read(), open(after).read()
    span = _leaf_span(btext, ptr)
    if not span:
        print(f'diff-scope --byte: pointer {ptr} unresolved in before'); return 1
    lo, hi = span
    if not (atext.startswith(btext[:lo]) and atext.endswith(btext[hi:])
            and len(atext) >= lo + len(btext[hi:])):
        print('diff-scope --byte: bytes outside the leaf token differ (siblings not byte-identical)')
        return 1
    mid = atext[lo:len(atext) - len(btext[hi:])] if len(btext[hi:]) else atext[lo:]
    try:
        new_val = json.loads(mid)
    except ValueError:
        print(f'diff-scope --byte: replacement token {mid!r} is not one JSON value'); return 1
    if isinstance(new_val, (dict, list)):
        print('diff-scope --byte: replacement is not a scalar leaf'); return 1
    if new_val == json.loads(btext[lo:hi]):
        print('diff-scope --byte: leaf unchanged (no-op refused)'); return 1
    return 0


def _norm_role(x): return ' '.join(str(x).strip().casefold().split())


MEDIA = ('audio', 'image', 'video', 'blender', 'motion', 'data')  # plan_check MEDIA


def _entry_dims(a):
    """({k: value}, error) dimensions from measured{} ONLY (ASSET-REGISTER
    shape; ASSET-RELINK r11: top-level-only dimensions passed, so a
    top-level width/height/duration_s refuses instead of falling back)."""
    if 'measured' in a and not isinstance(a['measured'], dict):
        return None, f"measured {a['measured']!r} is not an object"
    measured = a.get('measured') or {}
    dims = {}
    for k in ('width', 'height', 'duration_s'):
        if k in a:
            return None, (f'{k} at entry top level; dimensions live in '
                          'measured{} only (ASSET-REGISTER shape)')
        if k in measured:
            dims[k] = measured[k]
    return dims, None


def cmd_registry_swap(reg_file, old, new, unit_files=()):
    # r11: duplicate JSON keys (old status draft-then-retired, entries
    # []-then-good) passed on last-wins parsing; strict parse refuses.
    try:
        reg = _strict_json(reg_file)
    except ValueError as e:
        print(f'registry-swap: {e}'); return 1
    # r10: canonical registry key is entries (what ASSET-REGISTER writes);
    # assets was the relink/pack-coverage spelling and refuses here.
    rows = reg.get('entries') if isinstance(reg, dict) else None
    if not isinstance(rows, list) or (isinstance(reg, dict) and 'assets' in reg):
        print('registry-swap: registry has no canonical entries list '
              '(ASSET-REGISTER shape; assets list refuses)'); return 1
    # r12: exact registry record -- entry extra approved: false /
    # status2: draft / banana keys and a case-variant duplicate id
    # NEW1 draft entry sealed; every entry is checked, ids fold case.
    if set(reg) != {'entries'}:
        print(f"registry-swap: registry top-level keys {sorted(reg)} != "
              "['entries'] (exact registry record refused)"); return 1
    _ENTRY_KEYS = {'id', 'plan_row', 'status', 'medium', 'role', 'unit',
                   'pdf_sha', 'plan_sha', 'asset_path', 'asset_sha256',
                   'producer_instance', 'register_instance', 'provenance',
                   'measured', 'reason', 'reuse_approved_for'}
    _seen_ids = set()
    for _e in rows:
        if not isinstance(_e, dict) or not isinstance(_e.get('id'), str) \
                or not _e['id'].strip():
            print(f'registry-swap: registry entry without a string id: {_e!r}')
            return 1
        if set(_e) - _ENTRY_KEYS:
            print(f"registry-swap: entry {_e['id']} unknown keys "
                  f"{sorted(set(_e) - _ENTRY_KEYS)} (exact entry key set)")
            return 1
        if _e['id'].strip().casefold() in _seen_ids:
            print(f"registry-swap: duplicate registry id {_e['id']} "
                  '(case-insensitive)'); return 1
        _seen_ids.add(_e['id'].strip().casefold())
        _m = _e.get('measured')
        if _m is not None:
            _MEASURED_KEYS = {'width', 'height', 'duration_s', 'bytes',
                              'size_bytes', 'rows', 'columns', 'fps',
                              'sample_rate', 'channels', 'format'}
            if not isinstance(_m, dict) or set(_m) - _MEASURED_KEYS:
                print(f"registry-swap: entry {_e['id']} measured keys "
                      f"{sorted(set(_m) - _MEASURED_KEYS) if isinstance(_m, dict) else _m!r} "
                      'outside the known measured key set'); return 1
    if old == new:
        print('registry-swap: old and new asset identical'); return 1
    olds = [a for a in rows if isinstance(a, dict) and a.get('id') == old]
    news = [a for a in rows if isinstance(a, dict) and a.get('id') == new]
    if len(olds) != 1 or len(news) != 1:
        print(f'registry-swap: want exactly one row each, old={len(olds)} new={len(news)}'); return 1
    oa, na = olds[0], news[0]
    if na.get('status') != 'approved':
        print(f"registry-swap: new asset status {na.get('status')!r} != approved"); return 1
    if oa.get('status') not in ('approved', 'retired'):
        print(f"registry-swap: old asset status {oa.get('status')!r} not approved/retired"); return 1
    if oa.get('medium') != na.get('medium'):
        print('registry-swap: medium differs'); return 1
    if na.get('medium') not in MEDIA:  # r10: banana medium escaped every dimension proof
        print(f"registry-swap: medium {na.get('medium')!r} not in known media {list(MEDIA)}"); return 1
    if _norm_role(oa.get('role', '')) != _norm_role(na.get('role', '')) or not _norm_role(na.get('role', '')):
        print('registry-swap: role differs after normalization'); return 1
    od, oerr = _entry_dims(oa)
    nd, nerr = _entry_dims(na)
    if oerr or nerr:
        print(f'registry-swap: {oerr or nerr}'); return 1
    for k in ('width', 'height', 'duration_s'):
        if (k in od) != (k in nd):
            print(f'registry-swap: {k} present on one asset only'); return 1
        if k in od and not (isinstance(od[k], (int, float)) and not isinstance(od[k], bool)
                            and isinstance(nd[k], (int, float)) and not isinstance(nd[k], bool)
                            and math.isfinite(od[k]) and math.isfinite(nd[k])
                            and od[k] > 0 and od[k] == nd[k]):
            print(f'registry-swap: {k} {od.get(k)!r} != {nd.get(k)!r} or not positive number'); return 1
    if na['medium'] in ('image', 'video', 'blender', 'motion') and not ('width' in nd and 'height' in nd):
        print('registry-swap: width/height missing for visual medium'); return 1
    if na['medium'] in ('audio', 'video') and 'duration_s' not in nd:
        print('registry-swap: duration_s missing for audio/video'); return 1
    # r12: data medium, role banana on both rows, no dimensions sealed;
    # ASSET-REGISTER measured{} is a non-empty object for every medium.
    for _label, _a in (('old', oa), ('new', na)):
        if not isinstance(_a.get('measured'), dict) or not _a['measured']:
            print(f"registry-swap: {_label} entry measured "
                  f"{_a.get('measured')!r} is not a non-empty object "
                  '(every medium records measured values)'); return 1
    # r11: entries with no asset_path/asset_sha256, and a new asset_path
    # naming a missing file, passed -- the JSON could point at an approved
    # record with no asset behind it. Both rows carry the canonical
    # ASSET-REGISTER asset_path + asset_sha256; the NEW file must exist
    # (cwd- or registry-relative, as composite coverage resolves it),
    # be non-empty and hash to asset_sha256. The old file is not opened:
    # a retired asset's file may legitimately be gone.
    for label, a in (('old', oa), ('new', na)):
        if not isinstance(a.get('asset_path'), str) or not a['asset_path'].strip():
            print(f'registry-swap: {label} entry has no asset_path'); return 1
        if not re.fullmatch(r'[0-9a-f]{64}', str(a.get('asset_sha256') or '')):
            print(f'registry-swap: {label} entry asset_sha256 is not full 64 hex')
            return 1
    apath = na['asset_path']
    cand = [apath, os.path.join(os.path.dirname(os.path.abspath(reg_file)), apath)]
    real = next((c for c in cand if os.path.isfile(c)), None)
    if real is None:
        print(f'registry-swap: new asset_path {apath!r} does not exist'); return 1
    if os.path.getsize(real) == 0:
        print(f'registry-swap: new asset_path {apath!r} is zero-byte'); return 1
    # r12: .mp3 file on an image row, asset_path in /tmp, and
    # unit_before.json itself as the new asset all sealed.
    _MEDIA_EXT = {'audio': {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.opus'},
                  'image': {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.avif'},
                  'video': {'.mp4', '.webm', '.mov', '.mkv'},
                  'blender': {'.blend', '.glb', '.gltf', '.obj', '.fbx', '.png'},
                  'motion': {'.json', '.html', '.svg', '.mp4', '.webm'},
                  'data': {'.json', '.csv', '.txt', '.md'}}
    _ext = os.path.splitext(real)[1].lower()
    if _ext not in _MEDIA_EXT[na['medium']]:
        print(f"registry-swap: new asset {apath!r} extension {_ext!r} "
              f"does not match medium {na['medium']!r}"); return 1
    real = os.path.realpath(real)
    def _tree_root(_d):
        _d = os.path.realpath(_d); _cur = _d
        while True:
            if os.path.exists(os.path.join(_cur, '.git')):
                return _cur
            _parent = os.path.dirname(_cur)
            if _parent == _cur:
                return _d
            _cur = _parent
    _roots = [_tree_root(os.getcwd()),
              _tree_root(os.path.dirname(os.path.abspath(reg_file)))]
    if not any(real == _r or real.startswith(_r + os.sep) for _r in _roots):
        print(f'registry-swap: new asset_path {apath!r} is outside the '
              'repo tree'); return 1
    for _other in (reg_file,) + tuple(unit_files or ()):
        if _other and os.path.exists(_other) and \
                (real == os.path.realpath(_other)
                 or os.path.samefile(real, _other)):
            print(f'registry-swap: new asset_path {apath!r} is the '
                  f'unit/registry file {_other!r} itself, not an asset')
            return 1
    digest = hashlib.sha256(open(real, 'rb').read()).hexdigest()
    if digest != na['asset_sha256']:
        print(f'registry-swap: new asset file sha256 {digest[:12]} != '
              f"asset_sha256 {na['asset_sha256'][:12]}"); return 1
    return 0

def cmd_file_sha(f, sha):
    if len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha.lower()):
        print('file-sha: expected sha is not full 64 hex'); return 1
    real = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    if real != sha.lower():
        print(f'file-sha: {real[:12]} != {sha[:12]}'); return 1
    return 0


_FM_TOP_KEYS = frozenset(
    'type_id title group subgroup version status kind children owner '
    'default_lane side_chats filter_tags ready_when pick_when '
    'do_not_pick_when inputs output estimated_minutes size_bucket '
    'kill_at_minutes reviewer review_method film_or_system skills_to_load '
    'standards_groups instance_fill info_flow compartment deliverables '
    'hadi_verdict git_schema written_by reviewed_by instance_id '
    'type_version lifecycle held_on objective source scope target_files '
    'target_paths may_create_paths depends_on_instances parent_instance '
    'redo_of deadline claimed_by claimed_at claimed_head maker_run '
    'held_since held_minutes done_at own_minutes attempts resolve'.split())


_FM_TOP_NORM = frozenset(re.sub(r'[-_]', '', k) for k in _FM_TOP_KEYS)


def _front_matter(path):
    """(fields, duplicate_keys) from the first --- block; values unquoted.
    ASSET-RELINK r11: duplicate detection canonicalises case and indent --
    an indented duplicate claimed_by and a capitalised Claimed_By beside
    the good line passed claimed-head while the exact duplicate refused.
    Only column-0 exact keys are stored (a sole variant spelling reads as
    missing and refuses there); an indented/capitalised/quoted line whose
    folded key repeats a stored key or names a known top-level field is a
    duplicate. Indented nested keys that are not top-level fields (scope
    unit, source path/sha) are not duplicates."""
    lines = open(path).read().splitlines()
    if not lines or lines[0].strip() != '---':
        raise ValueError(f'{path}: no front matter')
    fields, dupes = {}, []
    # AD-HOC r9: quoted and space-before-colon duplicate claimed_head /
    # claimed_by sealed while YAML last-wins read the bogus value.
    # Strict YAML node walk: duplicate keys at any level, in quoted,
    # space-before-colon, flow or nested spellings, are duplicates.
    try:
        import yaml as _yaml
        _fm_text = "\n".join(lines[1:next(
            i for i in range(1, len(lines)) if lines[i].strip() == '---')])
        def _resolved(node):
            # AD-HOC r10: duplicate identity is the RESOLVED YAML scalar,
            # not its spelling — scope {true: first, 1: second} is one
            # key (True == 1), as are 1/1.0/0x1/yes; '1' stays distinct.
            if isinstance(node, _yaml.ScalarNode):
                tag = node.tag.rsplit(':', 1)[-1]
                val = node.value
                if tag == 'bool':
                    return ('num', 1 if val.lower() in (
                        'true', 'yes', 'on', 'y') else 0)
                if tag == 'int':
                    s = val.replace('_', '')
                    try:
                        return ('num', int(s, 0))
                    except ValueError:
                        try:  # YAML 1.1 octal / sexagesimal spellings
                            return ('num', int(s, 8))
                        except ValueError:
                            return ('int', val)
                if tag == 'float':
                    try:
                        return ('num', float(val.replace('_', '')))
                    except ValueError:
                        return ('float', val.lower())
                if tag == 'null':
                    return ('null', None)
                return (tag, val)
            if isinstance(node, _yaml.SequenceNode):
                return ('seq', tuple(_resolved(v) for v in node.value))
            if isinstance(node, _yaml.MappingNode):
                return ('map', tuple(sorted(
                    ((_resolved(k), _resolved(v)) for k, v in node.value),
                    key=repr)))
            return ('node', repr(node))
        def _walk(node):
            if isinstance(node, _yaml.MappingNode):
                seen = set()
                for k, v in node.value:
                    ident = _resolved(k)
                    if ident in seen:
                        dupes.append(str(getattr(k, 'value', ident)))
                    seen.add(ident)
                    _walk(k); _walk(v)
            elif isinstance(node, _yaml.SequenceNode):
                for v in node.value:
                    _walk(v)
        _node = _yaml.compose(_fm_text)
        if _node is not None:
            _walk(_node)
    except Exception:
        # AD-HOC r10: a YAML compose failure was swallowed, so a flow /
        # complex-key duplicate claimed_head beside one tab-indented
        # broken line sealed, and unparseable front matter alone passed.
        # Unparseable front matter is itself a refusal (dupes channel:
        # every caller refuses on a non-empty dupes list).
        dupes.append('<unparseable front matter>')
    for line in lines[1:]:
        if line.strip() == '---':
            return fields, dupes
        # r12: hyphenated claimed-by: evil beside claimed_by sealed.
        m = re.match(r'^(\s*)["\']?([A-Za-z_][A-Za-z0-9_-]*)["\']?\s*:\s*(.*)$', line)
        if not m:
            # r12: a bare flow-map line {claimed_by: evil} beside the
            # good line sealed; flow keys naming a top-level field count.
            for _fk in re.findall(r'[{,]\s*["\']?([A-Za-z_][\w-]*)["\']?\s*:',
                                  line):
                if re.sub(r'[-_]', '', _fk.casefold()) in _FM_TOP_NORM:
                    dupes.append(_fk)
            continue
        indent, key, val = m.group(1), m.group(2), m.group(3)
        folded = key.casefold()
        _normk = re.sub(r'[-_]', '', folded)
        if not indent and key in _FM_TOP_KEYS:
            if key in fields:
                dupes.append(key)
            fields[key] = val.strip().strip('"').strip("'")
        elif _normk in _FM_TOP_NORM or folded in fields:
            dupes.append(key)
        # r12: flow-map duplicate bound keys under a non-container key
        # (extra: {claimed_by: evil}); scope/resolve/source/deliverables/
        # git_schema containers legitimately nest their own keys.
        if '{' in val and key not in ('scope', 'resolve', 'source',
                                      'deliverables', 'git_schema'):
            for _fk in re.findall(r'[{,]\s*["\']?([A-Za-z_][\w-]*)["\']?\s*:',
                                  val):
                if re.sub(r'[-_]', '', _fk.casefold()) in _FM_TOP_NORM:
                    dupes.append(_fk)
    raise ValueError(f'{path}: unterminated front matter')


def _git_root(path):
    d = os.path.dirname(os.path.abspath(path))
    r = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def cmd_check_all_held(config, scope_unit, job_file):
    # Noema ASSET-RELINK r7: bare check_all exit 0 can never pass in the HELD
    # out-of-scope case the type prose describes; this is that HELD shape.
    try:
        cfg = _strict_json(config)  # r12: duplicate top-level units key, last-wins
    except ValueError as e:
        print(f'check-all-held: {e}'); return 1
    unit_ids = [u.get('id') for u in cfg.get('units', []) if isinstance(u, dict)]
    if scope_unit not in unit_ids:
        print(f'check-all-held: scope unit {scope_unit!r} is not a units[].id in {config} {unit_ids}')
        return 1
    check_all = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             '..', 'compartments', 'check_all.py')
    if not os.path.exists(check_all):
        print(f'check-all-held: check_all.py not found at {check_all}', file=sys.stderr)
        return 2
    r = subprocess.run([sys.executable, check_all, '--config', config, '--summary'],
                       capture_output=True, text=True)
    if r.returncode not in (0, 1, 3):
        print(f'check-all-held: check_all exit {r.returncode} (usage/config/unreadable, mint defect): '
              f'{r.stderr.strip()[:200]}')
        return 2
    offenders = set()
    for line in r.stdout.splitlines():
        if line.strip():
            offenders.add(str(json.loads(line).get('unit') or 'root'))
    summary = {}
    for line in r.stderr.splitlines():
        try:
            summary = json.loads(line).get('summary', summary)
        except ValueError:
            pass
    offenders |= set(summary.get('missing_units') or [])
    offenders |= set(summary.get('not_compartments3') or [])
    if not offenders:
        if r.returncode != 0:
            print(f'check-all-held: check_all exit {r.returncode} with no named offender')
            return 1
        # Noema ASSET-RELINK r9: clean + lifecycle HELD exited 0; the seal
        # binds both ways — clean requires SUBMITTED, out-of-scope requires
        # HELD (below). A HELD seal over a clean video is a contradiction.
        fm, dupes = _front_matter(job_file)
        if dupes:
            print(f'check-all-held: duplicate front-matter keys {dupes} in {job_file}')
            return 1
        if fm.get('lifecycle') != 'SUBMITTED':
            print(f"check-all-held: clean but lifecycle {fm.get('lifecycle')!r} "
                  "!= SUBMITTED (clean seals SUBMITTED, never HELD)")
            return 1
        print('check-all-held: clean (check_all exit 0), lifecycle SUBMITTED')
        return 0
    if 'root' in offenders:
        print(f'check-all-held: root findings/legacy {sorted(offenders)} are whole-video, never HELD-shaped')
        return 1
    if scope_unit in offenders:
        print(f'check-all-held: findings/missing in scope unit {scope_unit} {sorted(offenders)}')
        return 1
    fm, dupes = _front_matter(job_file)
    if dupes:
        print(f'check-all-held: duplicate front-matter keys {dupes} in {job_file}')
        return 1
    if fm.get('lifecycle') != 'HELD':
        print(f"check-all-held: out-of-scope {sorted(offenders)} but lifecycle "
              f"{fm.get('lifecycle')!r} != HELD (never seal over them)")
        return 1
    held_on = fm.get('held_on', '')
    def _named(u):
        # r12: held_on "not unit-02, unit-02 is fine" named unit-02 by
        # substring; a mention under negation or dismissed as fine is
        # not a positive naming. One un-negated mention is required.
        for m in re.finditer(r'(?<![A-Za-z0-9_-])' + re.escape(u) +
                             r'(?![A-Za-z0-9_-])', held_on):
            before = held_on[max(0, m.start() - 40):m.start()]
            after = held_on[m.end():m.end() + 24]
            if re.search(r'\b(not|no|never|without|isn\'t|aren\'t)\b[^,;]*$',
                         before, re.I):
                continue
            if re.match(r'\s+(is\s+)?(fine|ok|okay|clean|good|healthy)\b',
                        after, re.I):
                continue
            return True
        return False
    unnamed = [u for u in sorted(offenders) if not _named(u)]
    if unnamed:
        print(f'check-all-held: HELD held_on {held_on!r} does not name {unnamed}')
        return 1
    print(f'check-all-held: HELD shape, only out-of-scope units {sorted(offenders)} named in held_on')
    return 0


def _source_pin_error(job_file, unit_file, src_sha):
    """None if JOB front-matter source pins UNIT_FILE at exactly SRC_SHA.
    Accepts dict entries {path, sha} (inline or block YAML) and string
    entries 'path @sha'. Noema ASSET-RELINK r9: unit_before at an old sha
    (front-matter source naming a newer sha) and a 7-char short sha both
    exited 0 — the resolve value was never compared to source. r10:
    duplicate pins. r11: a second pin naming the unit file in any other
    spelling or form -- (TYPE)-suffixed string, double-slash path,
    capitalised Path dict key, list-form entry -- was ignored instead of
    counted, reopening the duplicate-pin hole through spelling; every
    source entry naming the unit file now counts, and a non-canonical
    one refuses as unparseable."""
    text = open(job_file).read()
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    if not m:
        return f'{job_file}: no front matter; source pin unproved'
    try:
        _fm, dupes = _front_matter(job_file)
    except ValueError as e:
        return f'{e}; source pin unproved'
    if dupes:
        return f'{job_file}: duplicate front-matter keys {dupes}; source pin unproved'
    import yaml
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except Exception as e:
        return f'{job_file}: front matter unparseable ({e}); source pin unproved'
    if not isinstance(fm, dict):
        return f'{job_file}: front matter is not a mapping; source pin unproved'
    source = fm.get('source')
    if source is not None and not isinstance(source, list):
        return f'job file source {source!r} is not a list; source pin unproved'
    unit_norm = unit_file.replace(os.sep, '/')

    def norm(p):
        p = str(p).strip().replace('\\', '/')
        while p.startswith('./'):
            p = p[2:]
        # r12: trailing-dot / decorated segments (unit-07.json.) are
        # the same file spelling for counting pins.
        p = '/'.join(seg.strip().rstrip('.') for seg in p.split('/'))
        return re.sub(r'/+', '/', p).strip('/')

    def names_unit(p):
        # Basename equality counts as naming the unit file (r11:
        # 'units//unit.json' beside the honest pin normalised to a path
        # that suffix-matches nothing, yet plainly names the same file);
        # a canonical pin additionally suffix-matches the unit path.
        p = norm(p)
        u = norm(unit_norm)
        # r12: Units/Unit-07.JSON beside the honest pin escaped the
        # case-sensitive basename compare.
        return bool(p) and p.rsplit('/', 1)[-1].casefold() == \
            u.rsplit('/', 1)[-1].casefold()

    def suffix_match(p):
        p = norm(p)
        u = norm(unit_norm)
        return p == u or u.endswith('/' + p) or p.endswith('/' + u)

    def strings(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, dict):
            for k, v in x.items():
                yield str(k)
                yield from strings(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                yield from strings(v)

    def entry_names_unit(entry):
        # Any string in the entry that names the unit file, as a whole
        # token or as the path part of a 'path @sha ...' string.
        for tok in strings(entry):
            if names_unit(tok) or names_unit(tok.split('@')[0].split()[0]
                                             if tok.split() else ''):
                return True
        return False

    pins, bad = [], []
    for entry in source or []:
        if isinstance(entry, dict) and set(entry) <= {'path', 'sha'} \
                and isinstance(entry.get('path'), str):
            if names_unit(entry['path']):
                if not suffix_match(entry['path']) or \
                        norm(entry['path']) != entry['path'].strip().strip('/'):
                    bad.append(entry)  # non-normalised/other-dir spelling (r11)
                else:
                    pins.append((entry['path'], str(entry.get('sha') or '')))
        elif isinstance(entry, str):
            pm = re.match(r'^\s*(\S+)\s*@\s*([0-9a-fA-F]+)\s*$', entry)
            if pm and names_unit(pm.group(1)):
                if not suffix_match(pm.group(1)) or \
                        norm(pm.group(1)) != pm.group(1).strip('/'):
                    bad.append(entry)  # double-slash / ./ / other-dir spelling (r11)
                else:
                    pins.append((pm.group(1), pm.group(2)))
            elif entry_names_unit(entry):
                bad.append(entry)  # (TYPE) suffix or other decoration (r11)
        elif entry_names_unit(entry):
            bad.append(entry)  # capitalised Path key, list form, ... (r11)
    if bad:
        return (f'job file source has unparseable/non-canonical entr'
                f'{"y" if len(bad) == 1 else "ies"} naming {unit_file}: '
                f'{bad!r}; exactly one canonical source pin required')
    if not pins:
        return f'job file source does not pin {unit_file} at any sha'
    if len(pins) != 1:  # r10: duplicate pins (old matching + newer) reopened the stale pin
        return (f'job file source pins {unit_file} {len(pins)} times at '
                f'{[s for _, s in pins]}; exactly one source pin required')
    if pins[0][1].lower() != src_sha.lower():
        return (f'job file source pins {unit_file} at '
                f'{[s for _, s in pins]}, not unit_before_sha {src_sha}')
    return None

def cmd_before_at_sha(before, sha256, unit_file, src_sha, job_file=None):
    # Noema ASSET-RELINK r7: file-sha alone trusts the mint; tie the pinned
    # hash to the bytes git holds for the unit file at the source sha.
    # r9: full 40-hex only, and tied to the job file's front-matter source.
    if cmd_file_sha(before, sha256):
        return 1
    if not re.fullmatch(r'[0-9a-f]{40}', src_sha or ''):
        print(f'before-at-sha: source sha {src_sha!r} is not a full 40-hex sha')
        return 1
    if not job_file:
        print('before-at-sha: --job-file required; unit_before_sha must tie '
              'to the job file front-matter source (ASSET-RELINK r9)')
        return 1
    err = _source_pin_error(job_file, unit_file, src_sha)
    if err:
        print(f'before-at-sha: {err}')
        return 1
    root = _git_root(unit_file)
    if not root:
        print(f'before-at-sha: {unit_file} is not in a git repo; source sha cannot be checked')
        return 1
    rel = os.path.relpath(os.path.abspath(unit_file), root)
    if rel.startswith('..'):
        print(f'before-at-sha: {unit_file} is outside repo {root}')
        return 1
    r = subprocess.run(['git', '-C', root, 'show', f'{src_sha}:{rel}'], capture_output=True)
    if r.returncode:
        print(f'before-at-sha: git show {src_sha}:{rel} failed: '
              f'{r.stderr.decode(errors="replace").strip()[:200]}')
        return 1
    if hashlib.sha256(r.stdout).hexdigest() != sha256.lower():
        print(f'before-at-sha: {rel} at {src_sha} hashes '
              f'{hashlib.sha256(r.stdout).hexdigest()[:12]} != pinned {sha256[:12]} '
              f'(mint pinned a different before file)')
        return 1
    if open(before, 'rb').read() != r.stdout:
        print(f'before-at-sha: {before} bytes differ from {rel} at {src_sha}')
        return 1
    return 0


def cmd_claimed_head(job_file, claimed_head):
    # Noema ASSET-RELINK r7: claimed_head was written and never read back.
    if not re.fullmatch(r'[0-9a-f]{40}', claimed_head or ''):
        print(f'claimed-head: {claimed_head!r} is not a full 40-hex sha')
        return 1
    fm, dupes = _front_matter(job_file)
    if dupes:
        print(f'claimed-head: duplicate front-matter keys {dupes} in {job_file}')
        return 1
    if fm.get('claimed_head') != claimed_head:
        print(f"claimed-head: job file claimed_head {fm.get('claimed_head')!r} != {claimed_head!r}")
        return 1
    for k in ('claimed_by', 'claimed_at'):
        if not fm.get(k):
            print(f'claimed-head: {k} empty beside claimed_head in {job_file}')
            return 1
    # r12: type_id BANANA + lifecycle FAILED passed claimed-head; the
    # record it binds is checked -- a catalog type and a known
    # non-failed lifecycle.
    _life = fm.get('lifecycle', '')
    if _life not in ('PLANNED', 'PENDING', 'HELD', 'FROZEN', 'CLAIMABLE',
                     'CLAIMED', 'RUNNING', 'BLOCKED', 'SUBMITTED', 'SEALED',
                     'IN_REVIEW', 'DONE', 'LANDED', 'CONDENSED'):
        print(f"claimed-head: lifecycle {_life!r} is not a known "
              'non-failed lifecycle'); return 1
    _tid = fm.get('type_id', '')
    _catalog = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            '..', '..', 'job_types')
    if os.path.isdir(_catalog):
        import glob as _glob
        if not _glob.glob(os.path.join(_catalog, '*', _tid + '.md')):
            print(f'claimed-head: type_id {_tid!r} is not a catalog type')
            return 1
    elif not re.fullmatch(r'[A-Z][A-Z0-9-]*', _tid or ''):
        print(f'claimed-head: type_id {_tid!r} malformed'); return 1
    root = _git_root(job_file)
    if not root:
        print(f'claimed-head: {job_file} is not in a git repo; claimed_head cannot be verified')
        return 1
    if subprocess.run(['git', '-C', root, 'cat-file', '-e', f'{claimed_head}^{{commit}}'],
                      capture_output=True).returncode:
        print(f'claimed-head: {claimed_head} is not a commit in {root}')
        return 1
    if subprocess.run(['git', '-C', root, 'merge-base', '--is-ancestor', claimed_head, 'HEAD'],
                      capture_output=True).returncode:
        print(f'claimed-head: {claimed_head} is not an ancestor of HEAD in {root} '
              f'(not the head this history was claimed from)')
        return 1
    # Noema ASSET-RELINK r9: claimed_at "banana" and a 2020 claimed_at
    # beside an old ancestor both exited 0; it was only non-empty-checked.
    # Parse it as a timezone-aware instant, not before the claimed head's
    # commit time (120 s clock skew, as commit_check claim skew) and not
    # in the future.
    from datetime import datetime, timezone, timedelta
    try:
        claimed_at = datetime.fromisoformat(
            str(fm.get('claimed_at')).strip().replace('Z', '+00:00'))
    except ValueError:
        claimed_at = None
    if claimed_at is None or claimed_at.tzinfo is None:
        print(f"claimed-head: claimed_at {fm.get('claimed_at')!r} is not a "
              'timezone-aware ISO instant')
        return 1
    head_time = subprocess.run(
        ['git', '-C', root, 'show', '-s', '--format=%cI', claimed_head],
        capture_output=True, text=True).stdout.strip()
    try:
        head_at = datetime.fromisoformat(head_time.replace('Z', '+00:00'))
    except ValueError:
        print(f'claimed-head: cannot read commit time of {claimed_head}')
        return 1
    if claimed_at < head_at - timedelta(seconds=120):
        print(f'claimed-head: claimed_at {fm.get("claimed_at")} predates the '
              f'claimed head commit {head_time} (claimed before that head existed)')
        return 1
    if claimed_at > datetime.now(timezone.utc) + timedelta(seconds=120):
        print(f'claimed-head: claimed_at {fm.get("claimed_at")} is in the future')
        return 1
    # Noema AD-HOC r6: a stale ancestor planted as claimed_head passed;
    # ancestor-of-HEAD proves nothing about the claim. Bind it to the
    # claim commit: the first commit introducing the claimed_head line
    # must descend from claimed_head with no intervening commit
    # predating claimed_at (TLDR-1232: batch-pusher distance is arbitrary).
    rel = os.path.relpath(os.path.abspath(job_file), root)
    log = subprocess.run(['git', '-C', root, 'log', '--reverse', '--format=%H',
                          f'-S{claimed_head}', '--', rel],
                         capture_output=True, text=True)
    claim_commit = None
    claim_blob = ''
    for commit in log.stdout.split():
        show = subprocess.run(['git', '-C', root, 'show', f'{commit}:{rel}'],
                              capture_output=True, text=True)
        if show.returncode == 0 and re.search(
                rf'^claimed_head:\s*"?{claimed_head}"?\s*$', show.stdout, re.M):
            claim_commit = commit
            claim_blob = show.stdout
            break
    if not claim_commit:
        print(f'claimed-head: no commit introduces claimed_head {claimed_head} '
              f'into {rel}; the claim is not committed, so claimed_head is '
              f'not bound to any claim')
        return 1
    # TLDR-1232: distance (parent/grandparent) is arbitrary under the
    # batch pusher; freshness is time. Ancestor of the claim commit
    # with no intervening commit predating claimed_at (120 s skew).
    if subprocess.run(['git', '-C', root, 'merge-base', '--is-ancestor',
                       claimed_head, claim_commit],
                      capture_output=True).returncode:
        print(f'claimed-head: {claimed_head} is not an ancestor of the '
              f'claim commit {claim_commit[:12]} that introduces it')
        return 1
    between = subprocess.run(
        ['git', '-C', root, 'rev-list', '--format=%cI',
         f'{claimed_head}..{claim_commit}'],
        capture_output=True, text=True).stdout
    times = [ln for ln in between.splitlines() if not ln.startswith('commit ')]
    for tline in times[1:]:  # first is the claim commit itself
        try:
            t = datetime.fromisoformat(tline.replace('Z', '+00:00'))
        except ValueError:
            print(f'claimed-head: cannot read intervening commit time {tline!r}')
            return 1
        if t < claimed_at - timedelta(seconds=120):
            print(f'claimed-head: {claimed_head} was already superseded '
                  f'before claimed_at (intervening commit {tline}; stale '
                  'ancestor, not the head checked at claim)')
            return 1
    # AD-HOC r10: claimed_by swapped to someone-else in a later commit
    # sealed; claim identity is bound to the claim commit that
    # introduces claimed_head, where claimed_by/claimed_at were written
    # beside it. A later swap (or absence there) refuses.
    for k in ('claimed_by', 'claimed_at'):
        m = re.search(rf'^{k}:\s*(.*?)\s*$', claim_blob, re.M)
        at_claim = m.group(1).strip().strip('"').strip("'") if m else ''
        if not at_claim or at_claim != fm.get(k):
            print(f'claimed-head: {k} {fm.get(k)!r} != {at_claim!r} in the '
                  f'claim commit {claim_commit[:12]} that introduces '
                  'claimed_head (claim identity swapped after the claim)')
            return 1
    return 0


def cmd_diff_scope(before, after, ptr, require_change=False, min_depth=None, leaf=False, byte=False):
    # Noema ASSET-RELINK r1: an eq check on the swapped value passed while an
    # anchor offset and a sibling asset were tampered in the same commit.
    # Ravi SCENE-CREATE r3 / UNIT-APPLY r2: several target pointers per instance.
    ptrs = _parse_ptrs(ptr if isinstance(ptr, list) else [ptr])
    if byte:
        if len(ptrs) != 1:
            print('diff-scope --byte: exactly one pointer required'); return 1
        rc = cmd_byte_diff(before, after, ptrs[0])
        if rc: return rc
    if min_depth is not None:
        shallow = [p or '/' for p in ptrs if _depth(p) < min_depth]
        if shallow:
            print(f'diff-scope: pointer(s) shallower than {min_depth} segments refused: {shallow}'); return 1
    before_doc, after_doc = json.load(open(before)), json.load(open(after))
    if leaf:
        for p in ptrs:
            for label, doc in (('before', before_doc), ('after', after_doc)):
                try: v = resolve(doc, p)
                except KeyError as e:
                    print(f'diff-scope: --leaf pointer {p or "/"} unresolved in {label}: {e}'); return 1
                if isinstance(v, (dict, list)):
                    print(f'diff-scope: --leaf pointer {p or "/"} is a {type(v).__name__} in {label}, not a scalar leaf'); return 1
    diffs = _diff_paths(before_doc, after_doc)
    inside = lambda p: any(p == q or p.startswith(q + '/') for q in ptrs)
    bad = [p for p in diffs if not inside(p)]
    if bad:
        print(f'diff-scope: changes outside {ptrs}: {bad[:5]}'); return 1
    if require_change and not diffs:
        print(f'diff-scope: no change under {ptrs} (no-op refused)'); return 1
    return 0


def _diff_scope_args(a):
    """diff-scope argv after the subcommand; positional or flag form."""
    if len(a) == 3 and not any(x.startswith('--') for x in a):
        return dict(before=a[0], after=a[1], ptr=[a[2]])
    kw = dict(before=None, after=None, ptr=[], require_change=False, min_depth=None, leaf=False, byte=False)
    i = 0; pos = []
    while i < len(a):
        x = a[i]
        if x == '--before': kw['before'] = a[i + 1]; i += 2
        elif x == '--after': kw['after'] = a[i + 1]; i += 2
        elif x == '--require-change': kw['require_change'] = True; i += 1
        elif x == '--min-depth': kw['min_depth'] = int(a[i + 1]); i += 2
        elif x == '--leaf': kw['leaf'] = True; i += 1
        elif x == '--byte': kw['byte'] = True; i += 1
        elif x == '--paths':
            i += 1
            while i < len(a) and not a[i].startswith('--'): kw['ptr'].append(a[i]); i += 1
        else: pos.append(x); i += 1
    if pos:  # positional BEFORE AFTER POINTER... mixed with flags
        if len(pos) < 3 or kw['before'] or kw['after']: raise ValueError(f'diff-scope: unexpected args {pos}')
        kw['before'], kw['after'] = pos[0], pos[1]; kw['ptr'] += pos[2:]
    if not (kw['before'] and kw['after'] and kw['ptr']): raise ValueError('diff-scope needs BEFORE, AFTER and at least one pointer')
    return kw


def _strict_json(path):
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out: raise ValueError(f'duplicate JSON key {k!r} in {path}')
            out[k] = v
        return out
    def bad_const(x): raise ValueError(f'non-finite JSON constant {x} in {path}')
    return json.load(open(path), object_pairs_hook=hook, parse_constant=bad_const)

def cmd_choreo_add(before, after, beat_index, choreo_index, target, kind, anchor_word,
                   config, config_sha256, standards_file, standards_sha256):
    def refuse(msg):
        print(f'choreo-add REFUSED: {msg}'); return 1
    for f, h, what in ((config, config_sha256, 'config'), (standards_file, standards_sha256, 'standards')):
        if not re.fullmatch(r'[0-9a-f]{64}', h or ''): return refuse(f'{what} sha256 not full 64 hex')
        if hashlib.sha256(open(f, 'rb').read()).hexdigest() != h:
            return refuse(f'{what} file sha256 != pinned {what}_sha256 (worker-swapped {what})')
    if not isinstance(beat_index, int) or isinstance(beat_index, bool) or beat_index < 0:
        return refuse(f'beat_index {beat_index!r} negative/not an index (target_paths names /beats/<n>)')
    if not isinstance(choreo_index, int) or isinstance(choreo_index, bool) or choreo_index < 0:
        return refuse(f'choreo_index {choreo_index!r} negative/not an index')
    cfg = _strict_json(config); std_doc = _strict_json(standards_file)
    # Noema r5: unwrapping {"standards": {...}} let a nested 999 stand in for
    # the flat standard; flat top-level only, positive for motion and pulse.
    if not isinstance(std_doc, dict) or 'standards' in std_doc:
        return refuse('standards file is not flat top-level (nested standards wrapper refuses)')
    stds = std_doc
    for k in ('pulse_min_spacing_s', 'pulse_duration_s'):
        v = stds.get(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            return refuse(f'standards file lacks flat positive {k} (grouped/non-positive refuse)')
    base = cfg.get('base') or '.'
    base = base if os.path.isabs(base) else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(config)), base))
    def cfg_path(x): return x if os.path.isabs(x) else os.path.normpath(os.path.join(base, x))
    if os.path.abspath(cfg_path(cfg.get('standards') or '')) != os.path.abspath(standards_file):
        return refuse('config standards path is not the pinned standards_file')
    unit_files = [os.path.abspath(cfg_path(u.get('file') or '')) for u in cfg.get('units', []) if isinstance(u, dict)]
    if os.path.abspath(after) not in unit_files:
        return refuse('config units do not list this unit_file (empty/foreign config)')
    bdoc, adoc = _strict_json(before), _strict_json(after)
    try:
        bbeat = bdoc['unit']['beats'][beat_index]; abeat = adoc['unit']['beats'][beat_index]
    except (KeyError, IndexError, TypeError):
        return refuse(f'beat_index {beat_index} not in before/after unit beats')
    if not isinstance(bbeat, dict) or not isinstance(abeat, dict):
        return refuse('beat is not an object in before/after unit')
    # BEAT-CHOREO-ADD r6: a falsy non-list before choreo ({}, "", 0) collapsed
    # to [] via `or []` and sealed as a first-add; only an ABSENT choreo key
    # is the empty list (creating choreo itself), present-but-not-a-list
    # refuses on either side.
    bch = bbeat.get('choreo', []); ach = abeat.get('choreo', [])
    if not isinstance(bch, list):
        return refuse(f'before choreo present but not a list ({type(bch).__name__}: {bch!r}); only an absent choreo key is the empty list')
    if not isinstance(ach, list):
        return refuse(f'after choreo present but not a list ({type(ach).__name__}: {ach!r})')
    if len(ach) != len(bch) + 1:
        return refuse(f'choreo count {len(bch)} -> {len(ach)}: add exactly one (no-op/replacement/deletion refuse)')
    if choreo_index != len(bch):
        return refuse(f'choreo_index {choreo_index} != append index {len(bch)}')
    if ach[:len(bch)] != bch: return refuse('prior choreo items changed (replacement/deletion)')
    bstrip, astrip = copy.deepcopy(bdoc), copy.deepcopy(adoc)
    bstrip['unit']['beats'][beat_index].pop('choreo', None)
    astrip['unit']['beats'][beat_index].pop('choreo', None)
    if bstrip != astrip: return refuse('document changed outside beats[beat_index].choreo')
    item = ach[choreo_index]
    if not isinstance(item, dict) or set(item) != {'target', 'kind', 'anchor', 'duration'}:
        return refuse(f'item keys {sorted(item) if isinstance(item, dict) else type(item).__name__} != exact shape')
    if item['target'] != target or item['kind'] != kind:
        return refuse(f"item target/kind {item['target']!r}/{item['kind']!r} != minted {target!r}/{kind!r}")
    anchor = item['anchor']
    if not isinstance(anchor, dict) or set(anchor) != {'word', 'off'}:
        return refuse('anchor keys != exact {word, off}')
    if anchor['word'] != anchor_word:
        return refuse(f"anchor word {anchor['word']!r} != minted {anchor_word!r}")
    if item in bch: return refuse('item identical to an existing choreo item on this beat')
    def num(v, what):
        if isinstance(v, str) and v.startswith('std:'):
            sv = stds.get(v[4:])
            if isinstance(sv, bool) or not isinstance(sv, (int, float)) or not math.isfinite(sv):
                raise ValueError(f'{what} {v} not a flat finite standard')
            return float(sv)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError(f'{what} {v!r} not a finite number or std:<name>')
        return float(v)
    try:
        off = num(anchor['off'], 'anchor.off'); dur = num(item['duration'], 'duration')
    except ValueError as e:
        return refuse(str(e))
    if dur <= 0: return refuse('duration <= 0')
    audio = abeat.get('audio') or {}
    words = ((audio.get('words') or {}).get('items') or [])
    wmap = {w.get('id'): w for w in words if isinstance(w, dict)}
    if anchor_word not in wmap: return refuse(f'anchor word {anchor_word} not in beat audio words')
    lead = audio.get('lead_s', 0.0)
    if isinstance(lead, bool) or not isinstance(lead, (int, float)) or not math.isfinite(lead):
        return refuse('beat audio lead_s not finite')
    if 'dur_s' in abeat: beat_dur = abeat['dur_s']
    elif 'silent_s' in audio: beat_dur = audio['silent_s']
    else: beat_dur = lead + audio.get('take_dur_s', 0) + audio.get('tail_s', 0)
    if isinstance(beat_dur, bool) or not isinstance(beat_dur, (int, float)) or not math.isfinite(beat_dur):
        return refuse('beat duration not finite')
    t0 = wmap[anchor_word].get('t0')
    if isinstance(t0, bool) or not isinstance(t0, (int, float)) or not math.isfinite(t0):
        return refuse('anchor word t0 not finite')
    start = lead + t0 + off
    if start < -1e-9 or start + dur > beat_dur + 1e-9:
        return refuse(f'choreo [{start:.3f}, {start+dur:.3f}] outside beat [0, {beat_dur}]')
    check_all = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'compartments', 'check_all.py')
    r = subprocess.run([sys.executable, check_all, '--config', config], capture_output=True, text=True)
    if r.returncode != 0:
        return refuse(f'check_all --config exit {r.returncode}: {(r.stdout + r.stderr).strip()[:400]}')
    print(f'choreo-add OK {target} {kind} @{anchor_word} count {len(bch)}->{len(ach)} check_all 0')
    return 0


_VALIDATE_KEYWORDS = {'type', 'const', 'enum', 'required', 'properties',
    'additionalProperties', 'items', 'minItems', 'maxItems', 'uniqueItems',
    'minLength', 'maxLength', 'pattern', 'minimum', 'maximum',
    'exclusiveMinimum', 'exclusiveMaximum', 'minProperties', 'maxProperties',
    'allOf', 'anyOf', 'oneOf', 'not', '$schema', '$id', 'title', 'description',
    'schema'}
_VALIDATE_TYPES = {'object', 'array', 'string', 'number', 'integer', 'boolean', 'null'}
# Annotation/id keywords constrain nothing; a top-level schema carrying only
# these validates every instance (id-only trap, n-1938 wake2008: {"schema":
# "unit-v2"} passed {"banana": true} exit 0). Nested subschemas may stay
# vacuous ({ } = free-form field, legitimate), so the guard is top-level only.
_VALIDATE_ANNOTATION = {'$schema', '$id', 'title', 'description', 'schema'}


def _constrains(sch):
    """True if this (sub)schema can refuse some instance. Composition and
    empty containers can spell vacuity with structural keywords:
    {"allOf":[{}]}, {"anyOf":[{"title":"x"}]}, {"properties":{}} and
    {"required":[]} all validated {"banana":true} exit 0 (wake2018 plants,
    r-877 guard follow-up)."""
    if not isinstance(sch, dict):
        return True  # malformed: _schema_errors refuses it on its own line
    for k, v in sch.items():
        if k in _VALIDATE_ANNOTATION:
            continue
        if k == 'allOf' and isinstance(v, list):
            if any(_constrains(s) for s in v):
                return True
        elif k == 'anyOf' and isinstance(v, list) and v:
            if all(_constrains(s) for s in v):
                return True
        elif k == 'oneOf' and isinstance(v, list) and v:
            if len(v) > 1 or _constrains(v[0]):
                return True
        elif k in ('properties', 'required'):
            if v:
                return True
        elif k in ('additionalProperties', 'items'):
            if isinstance(v, bool) or _constrains(v):
                return True
        else:
            return True
    return False


def _schema_errors(sch, path='$schema'):
    """Malformed/unsupported schema -> errors (exit 2), never silent pass."""
    if not isinstance(sch, dict):
        return [f'{path}: schema is not an object']
    errs = [f'{path}: unknown keyword {k!r}' for k in sorted(set(sch) - _VALIDATE_KEYWORDS)]
    if path == '$schema' and not _constrains(sch):
        errs.append(f'{path}: vacuous schema, no structural keyword '
                    f'(annotation/id only validates anything)')
    t = sch.get('type')
    if t is not None and not (isinstance(t, str) and t in _VALIDATE_TYPES
            or isinstance(t, list) and t and all(isinstance(x, str) and x in _VALIDATE_TYPES for x in t)
            and len(set(t)) == len(t)):
        errs.append(f'{path}.type: not a type name or unique list of type names')
    if 'enum' in sch and not (isinstance(sch['enum'], list) and sch['enum']):
        errs.append(f'{path}.enum: not a non-empty list')
    if 'required' in sch and not (isinstance(sch['required'], list)
            and all(isinstance(x, str) for x in sch['required'])
            and len(set(sch['required'])) == len(sch['required'])):
        errs.append(f'{path}.required: not a list of unique strings')
    if 'properties' in sch:
        if not isinstance(sch['properties'], dict):
            errs.append(f'{path}.properties: not an object')
        else:
            for k, v in sorted(sch['properties'].items()):
                errs += _schema_errors(v, f'{path}.properties.{k}')
    ap = sch.get('additionalProperties')
    if isinstance(ap, dict):
        errs += _schema_errors(ap, f'{path}.additionalProperties')
    elif ap is not None and not isinstance(ap, bool):
        errs.append(f'{path}.additionalProperties: not a boolean or schema')
    if 'items' in sch:
        errs += _schema_errors(sch['items'], f'{path}.items')
    for kw in ('minItems', 'maxItems', 'minLength', 'maxLength', 'minProperties', 'maxProperties'):
        if kw in sch and not (isinstance(sch[kw], int) and not isinstance(sch[kw], bool) and sch[kw] >= 0):
            errs.append(f'{path}.{kw}: not a non-negative integer')
    if 'uniqueItems' in sch and not isinstance(sch['uniqueItems'], bool):
        errs.append(f'{path}.uniqueItems: not a boolean')
    if 'pattern' in sch:
        if not isinstance(sch['pattern'], str):
            errs.append(f'{path}.pattern: not a string')
        else:
            try: re.compile(sch['pattern'])
            except re.error as e: errs.append(f'{path}.pattern: invalid regex {e}')
    for kw in ('minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum'):
        if kw in sch and not (isinstance(sch[kw], (int, float)) and not isinstance(sch[kw], bool)
                              and math.isfinite(sch[kw])):
            errs.append(f'{path}.{kw}: not a finite number')
    for kw in ('allOf', 'anyOf', 'oneOf'):
        if kw in sch:
            if not (isinstance(sch[kw], list) and sch[kw]):
                errs.append(f'{path}.{kw}: not a non-empty list of schemas')
            else:
                for i, sub in enumerate(sch[kw]):
                    errs += _schema_errors(sub, f'{path}.{kw}[{i}]')
    if 'not' in sch:
        errs += _schema_errors(sch['not'], f'{path}.not')
    return errs


def _type_ok(v, t):
    return {'object': isinstance(v, dict), 'array': isinstance(v, list),
            'string': isinstance(v, str), 'boolean': isinstance(v, bool),
            'null': v is None,
            'integer': isinstance(v, int) and not isinstance(v, bool),
            'number': isinstance(v, (int, float)) and not isinstance(v, bool)
                      and math.isfinite(v)}[t]


def _validate(v, sch, path='$'):
    errs = []
    t = sch.get('type')
    if t is not None:
        types = [t] if isinstance(t, str) else t
        if not any(_type_ok(v, x) for x in types):
            return [f'{path}: expected type {"|".join(types)}, got {type(v).__name__}']
    if 'const' in sch and not (type(v) is type(sch['const']) and v == sch['const']):
        errs.append(f'{path}: != const {sch["const"]!r}')
    if 'enum' in sch and not any(type(v) is type(e) and v == e for e in sch['enum']):
        errs.append(f'{path}: {v!r} not in enum')
    if isinstance(v, dict):
        for k in sch.get('required', []):
            if k not in v: errs.append(f'{path}: missing required key {k!r}')
        props = sch.get('properties', {})
        for k in sorted(v):
            if k in props:
                errs += _validate(v[k], props[k], f'{path}.{k}')
            elif sch.get('additionalProperties') is False:
                errs.append(f'{path}: additional key {k!r} refused')
            elif isinstance(sch.get('additionalProperties'), dict):
                errs += _validate(v[k], sch['additionalProperties'], f'{path}.{k}')
        if 'minProperties' in sch and len(v) < sch['minProperties']:
            errs.append(f'{path}: fewer than {sch["minProperties"]} properties')
        if 'maxProperties' in sch and len(v) > sch['maxProperties']:
            errs.append(f'{path}: more than {sch["maxProperties"]} properties')
    if isinstance(v, list):
        if 'items' in sch:
            for i, x in enumerate(v):
                errs += _validate(x, sch['items'], f'{path}[{i}]')
        if 'minItems' in sch and len(v) < sch['minItems']:
            errs.append(f'{path}: fewer than {sch["minItems"]} items')
        if 'maxItems' in sch and len(v) > sch['maxItems']:
            errs.append(f'{path}: more than {sch["maxItems"]} items')
        if sch.get('uniqueItems'):
            seen = [json.dumps(x, sort_keys=True) for x in v]
            if len(set(seen)) != len(seen): errs.append(f'{path}: duplicate items')
    if isinstance(v, str):
        if 'minLength' in sch and len(v) < sch['minLength']:
            errs.append(f'{path}: shorter than {sch["minLength"]}')
        if 'maxLength' in sch and len(v) > sch['maxLength']:
            errs.append(f'{path}: longer than {sch["maxLength"]}')
        if 'pattern' in sch and not re.search(sch['pattern'], v):
            errs.append(f'{path}: {v!r} does not match pattern {sch["pattern"]!r}')
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if 'minimum' in sch and v < sch['minimum']: errs.append(f'{path}: below minimum')
        if 'maximum' in sch and v > sch['maximum']: errs.append(f'{path}: above maximum')
        if 'exclusiveMinimum' in sch and v <= sch['exclusiveMinimum']:
            errs.append(f'{path}: not above exclusiveMinimum')
        if 'exclusiveMaximum' in sch and v >= sch['exclusiveMaximum']:
            errs.append(f'{path}: not below exclusiveMaximum')
    for sub in sch.get('allOf', []):
        errs += _validate(v, sub, path)
    if 'anyOf' in sch and not any(not _validate(v, sub, path) for sub in sch['anyOf']):
        errs.append(f'{path}: matches no anyOf schema')
    if 'oneOf' in sch and sum(1 for sub in sch['oneOf'] if not _validate(v, sub, path)) != 1:
        errs.append(f'{path}: does not match exactly one oneOf schema')
    if 'not' in sch and not _validate(v, sch['not'], path):
        errs.append(f'{path}: matches the refused not schema')
    return errs


def cmd_validate(schema_file, instance_file, schema_id=None, expect_refuse=False):
    try:
        sch = _strict_json(schema_file); inst = _strict_json(instance_file)
    except (OSError, ValueError) as e:
        print(f'validate: {e}', file=sys.stderr); return 2
    serrs = _schema_errors(sch)
    if schema_id is not None and sch.get('schema') != schema_id:
        serrs.append(f'schema id {sch.get("schema")!r} != pinned {schema_id!r}')
    if serrs:
        for e in serrs: print(f'validate SCHEMA REFUSED: {e}', file=sys.stderr)
        return 2
    errs = _validate(inst, sch)
    if expect_refuse:
        if errs:
            print(f'validate {instance_file}: refused as expected ({errs[0]})'); return 0
        print(f'validate {instance_file}: VALID but refusal was expected'); return 1
    for e in errs: print(f'validate REFUSED: {e}')
    return 1 if errs else 0



def selftest():
    d = tempfile.mkdtemp(); f = os.path.join(d, 'u.json'); L = os.path.join(d, 'l.txt')
    json.dump({'unit': {'beats': [{'id': 'a'}, {'id': 'b'}], 'a/b': 1}}, open(f, 'w'))
    ok = 0
    assert cmd_ptr(f, '#/unit/beats/1') == 0; ok += 1
    assert cmd_ptr(f, '/unit/beats/2') == 1; ok += 1          # planted: index past end
    assert cmd_ptr(f, '/unit/a~1b') == 0; ok += 1              # escaped slash
    assert cmd_ptr(f, '/unit/nope') == 1; ok += 1              # planted: missing key
    open(L, 'w').write('a\nb\n'); assert cmd_ids(f, '/unit/beats', L) == 0; ok += 1
    open(L, 'w').write('b\na\n'); assert cmd_ids(f, '/unit/beats', L) == 1; ok += 1   # planted: wrong order
    open(L, 'w').write('a\nb\nc\n'); assert cmd_ids(f, '/unit/beats', L) == 1; ok += 1  # planted: missing id
    assert cmd_len(f, '/unit/beats', '--min', 1) == 0; ok += 1
    json.dump({'video': {'units': [], 'standards': {}}}, open(f, 'w'))
    assert cmd_ptr(f, '/video/units') == 0; ok += 1                       # the gap: ptr alone passes an empty list
    assert cmd_len(f, '/video/standards', '--min', 1) == 1; ok += 1       # planted: empty standards refused
    assert cmd_len(f, '/video/units', '--equal', 0) == 0; ok += 1
    json.dump({'video': {'units': ['unit-01.json']}}, open(f, 'w'))
    assert cmd_eq(f, '/video/units/0', 'unit-01.json') == 0; ok += 1
    assert cmd_eq(f, '/video/units/0', 'unit-02.json') == 1; ok += 1      # planted: wrong pointer value
    _dup = os.path.join(d, 'dup_eq.json'); open(_dup, 'w').write('{"unit":{"audio_line_status":"failed","audio_line_status":"done"}}')
    assert cmd_eq(_dup, '/unit/audio_line_status', 'done') == 1; ok += 1  # planted: duplicate keys last-wins
    _bool = os.path.join(d, 'bool_eq.json'); open(_bool, 'w').write('{"unit":{"flag":true,"n":100.0}}')
    assert cmd_eq(_bool, '/unit/flag', '1') == 1; ok += 1                 # planted: true == 1
    assert cmd_eq(_bool, '/unit/n', '100') == 1; ok += 1                  # planted: 100.0 == 100
    g = os.path.join(d, 'g.json')
    json.dump({'beats': [{'asset': 'a1', 'off': -0.02}, {'asset': 'a2'}]}, open(f, 'w'))
    json.dump({'beats': [{'asset': 'a9', 'off': -0.02}, {'asset': 'a2'}]}, open(g, 'w'))
    assert cmd_diff_scope(f, g, '/beats/0/asset') == 0; ok += 1
    json.dump({'beats': [{'asset': 'a9', 'off': 0.5}, {'asset': 'a2'}]}, open(g, 'w'))
    assert cmd_diff_scope(f, g, '/beats/0/asset') == 1; ok += 1          # planted: anchor tampered too (Noema ASSET-RELINK r1)
    json.dump({'beats': [{'asset': 'a9', 'off': -0.02}, {'asset': 'zz'}]}, open(g, 'w'))
    assert cmd_diff_scope(f, g, '/beats/0/asset') == 1; ok += 1          # planted: sibling tampered too
    # multi-pointer diff-scope (Ravi SCENE-CREATE r3 / UNIT-APPLY r2)
    u = {'unit': {'name': 'U', 'scenes': [{'id': 's1'}], 'beats': [{'id': 'B1', 'scene_id': None}, {'id': 'B2', 'scene_id': None}]}}
    json.dump(u, open(f, 'w'))
    v = json.loads(json.dumps(u)); v['unit']['scenes'].append({'id': 's2'}); v['unit']['beats'][1]['scene_id'] = 's2'
    json.dump(v, open(g, 'w'))
    assert cmd_diff_scope(f, g, ['/unit/scenes/1', '/unit/beats/1/scene_id']) == 0; ok += 1      # multi-path good (append covered by item pointer)
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '/unit/scenes/1', '/unit/beats/1/scene_id', '--require-change', '--min-depth', '2']) == 0; ok += 1
    assert cmd_diff_scope(f, g, ['["/unit/scenes/1","/unit/beats/1/scene_id"]']) == 0; ok += 1  # JSON-list form
    assert main(['diff-scope', f, g, "['/unit/scenes/1', '/unit/beats/1/scene_id']"]) == 0; ok += 1  # Python-repr list from old mint
    v['unit']['name'] = 'renamed'; json.dump(v, open(g, 'w'))
    assert cmd_diff_scope(f, g, ['/unit/scenes/1', '/unit/beats/1/scene_id']) == 1; ok += 1      # planted: change outside all paths
    assert cmd_diff_scope(f, g, ['/unit/scenes/1']) == 1; ok += 1                                # planted: second change not listed
    json.dump(u, open(g, 'w'))
    assert cmd_diff_scope(f, g, ['/unit/scenes/1'], require_change=True) == 1; ok += 1          # planted: no-op refused
    assert cmd_diff_scope(f, g, ['/unit/scenes/1']) == 0; ok += 1                                # no-op allowed without flag
    assert cmd_diff_scope(f, g, ['/'], min_depth=2) == 1; ok += 1                                 # planted: root pointer refused
    assert cmd_diff_scope(f, g, ['/unit'], min_depth=2) == 1; ok += 1                             # planted: /unit too shallow
    json.dump({'unit': {'beats': [{'visual': {'asset': 'a1'}, 'off': -0.02}]}}, open(f, 'w'))
    json.dump({'unit': {'beats': [{'visual': {'asset': 'a9'}, 'off': 0.5}]}}, open(g, 'w'))
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '/unit/beats/0', '--require-change', '--leaf']) == 1; ok += 1  # planted: parent pointer widens scope, anchor tampered too (Noema ASSET-RELINK r5)
    json.dump({'unit': {'beats': [{'visual': {'asset': 'a9'}, 'off': -0.02}]}}, open(g, 'w'))
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '/unit/beats/0/visual/asset', '--require-change', '--leaf']) == 0; ok += 1  # leaf pointer, one-path swap accepted
    assert main(['diff-scope', '--before', f, '--after', g, '--paths']) == 2; ok += 1            # planted: no pointers → usage
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '[1,2]']) == 2; ok += 1   # planted: non-string list
    # ASSET-RELINK r6: byte-identical siblings, retired old, role normalization
    open(f, 'w').write('{\n  "unit": {"beats": [{"visual": {"asset": "old1"}, "off": -0.02}]}}\n')
    open(g, 'w').write('{\n  "unit": {"beats": [{"visual": {"asset": "new1"}, "off": -0.02}]}}\n')
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '/unit/beats/0/visual/asset', '--require-change', '--leaf', '--byte']) == 0; ok += 1  # in-place token swap, siblings byte-identical
    json.dump(json.load(open(g)), open(g, 'w'), indent=4, sort_keys=True)
    assert main(['diff-scope', '--before', f, '--after', g, '--paths', '/unit/beats/0/visual/asset', '--require-change', '--leaf', '--byte']) == 1; ok += 1  # planted: whole-file reformat refused (r6)
    open(g, 'w').write('{\n  "unit": {"beats": [{"visual": {"asset": "new1"}, "off": 0.5}]}}\n')
    assert cmd_byte_diff(f, g, '/unit/beats/0/visual/asset') == 1; ok += 1  # planted: sibling byte tamper refused
    regf = os.path.join(d, 'reg.json')
    for _rid in ('old1', 'new1'):  # r11: canonical rows bind a real asset file
        open(os.path.join(d, _rid + '.png'), 'wb').write((_rid + ' bytes').encode())
    def reg(old_status, old_role, new_role, ow=640, nw=640, medium='image', key='entries', dims=True):
        def row(rid, status, role, w):
            r = {'id': rid, 'status': status, 'medium': medium, 'role': role,
                 'asset_path': rid + '.png',
                 'asset_sha256': hashlib.sha256(
                     open(os.path.join(d, rid + '.png'), 'rb').read()).hexdigest()}
            if dims:
                r['measured'] = {'width': w, 'height': 360}
            return r
        json.dump({key: [row('old1', old_status, old_role, ow),
                         row('new1', 'approved', new_role, nw)]}, open(regf, 'w'))
    reg('retired', 'Hero', ' hero '); assert cmd_registry_swap(regf, 'old1', 'new1') == 0; ok += 1  # entries+measured honest; retired old + role normalized (r6, r10)
    reg('approved', 'hero', 'hero', key='assets'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r10): assets-shaped registry refused, entries canonical
    reg('approved', 'hero', 'hero', medium='banana', dims=False); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r10): unknown medium, no dimensions, refused
    reg('approved', 'hero', 'hero', medium='audio'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r10): audio without duration_s refused
    reg('approved', 'hero', 'hero', medium='data', dims=False)
    _doc = json.load(open(regf))
    for _r in _doc['entries']:
        _r['measured'] = {'rows': 10}; _r['asset_path'] = _r['id'] + '.json'
        open(os.path.join(d, _r['asset_path']), 'w').write(_r['id'])
        _r['asset_sha256'] = hashlib.sha256(_r['id'].encode()).hexdigest()
    json.dump(_doc, open(regf, 'w'))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 0; ok += 1  # data medium: measured rows, no frame/duration
    reg('draft', 'hero', 'hero'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: draft old refused
    reg('approved', 'hero', 'villain'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: role mismatch refused
    reg('approved', 'hero', 'hero', nw=320); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: width mismatch refused
    # ASSET-RELINK r11 registry plants: duplicate JSON keys, top-level dims,
    # unbound asset_path/sha, missing/mismatched new asset file
    reg('approved', 'hero', 'hero')
    _good_reg = open(regf).read()
    open(regf, 'w').write(_good_reg.replace('"status": "approved", "medium"',
                                            '"status": "draft", "status": "approved", "medium"', 1))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): duplicate status key draft-then-approved refused
    open(regf, 'w').write('{"entries": [], ' + _good_reg[1:])
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): duplicate entries key []-then-good refused
    def regmut(fn):
        reg('approved', 'hero', 'hero')
        doc = json.load(open(regf)); fn(doc); json.dump(doc, open(regf, 'w'))
    regmut(lambda doc: [r.update(width=r.pop('measured')['width'], height=360)
                        for r in doc['entries']])
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): top-level-only width/height, no measured{}, refused
    regmut(lambda doc: doc['entries'][1].update(width=640))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): top-level width beside measured{} refused
    regmut(lambda doc: [r.pop('asset_path') for r in doc['entries']])
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): entries with no asset_path refused
    regmut(lambda doc: [r.pop('asset_sha256') for r in doc['entries']])
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): entries with no asset_sha256 refused
    regmut(lambda doc: doc['entries'][1].update(asset_path='missing-new1.bin'))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): new asset_path naming a missing file refused
    regmut(lambda doc: doc['entries'][1].update(asset_sha256='0' * 64))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r11): new asset file hash != asset_sha256 refused
    regmut(lambda doc: doc['entries'][0].update(asset_path='gone-old1.bin'))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 0; ok += 1  # old (retired-able) file may be gone; only the new asset is opened
    assert cmd_file_sha(f, hashlib.sha256(open(f, 'rb').read()).hexdigest()) == 0; ok += 1
    assert cmd_file_sha(f, '0' * 64) == 1; ok += 1  # planted: all-zero hash refused
    assert cmd_file_sha(f, 'abc') == 1; ok += 1  # planted: short hash refused
    # ASSET-RELINK r7: HELD shape for check_all, before tied to source sha, claimed_head read back
    def unit_file(uid, beats):
        p = os.path.join(d, uid + '.json')
        json.dump({'schema': 'compartments/3', 'unit': {'id': uid, 'beats': beats}}, open(p, 'w'))
        return p
    unit_file('unit-01', []); unit_file('unit-02', [{'id': 'B1'}])  # unit-02 beats lack background/audio: findings
    def cfg(name, units, root=None):
        p = os.path.join(d, name)
        json.dump({'video': 't', 'base': d, 'root': root, 'standards': None, 'take_root': None,
                   'units': units}, open(p, 'w'))
        return p
    job = os.path.join(d, 'job.md')
    def jobfile(lifecycle, held_on):
        open(job, 'w').write(f'---\nlifecycle: {lifecycle}\nheld_on: "{held_on}"\n---\n')
    clean = cfg('clean.json', [{'id': 'unit-01', 'file': 'unit-01.json'}])
    missing = cfg('missing.json', [{'id': 'unit-01', 'file': 'unit-01.json'},
                                   {'id': 'unit-02', 'file': 'nope.json'}])
    finding = cfg('finding.json', [{'id': 'unit-01', 'file': 'unit-01.json'},
                                   {'id': 'unit-02', 'file': 'unit-02.json'}])
    jobfile('SUBMITTED', '')
    assert cmd_check_all_held(clean, 'unit-01', job) == 0; ok += 1  # clean seals SUBMITTED
    jobfile('HELD', 'check_all: nothing')
    assert cmd_check_all_held(clean, 'unit-01', job) == 1; ok += 1  # planted (r9): clean + HELD refused, seal binds both ways
    jobfile('RUNNING', '')
    assert cmd_check_all_held(clean, 'unit-01', job) == 1; ok += 1  # planted (r9): clean + RUNNING refused
    jobfile('SUBMITTED', '')
    assert cmd_check_all_held(missing, 'unit-01', job) == 1; ok += 1  # planted: SUBMITTED over missing unit-02 refused
    assert cmd_check_all_held(finding, 'unit-01', job) == 1; ok += 1  # planted: SUBMITTED over unit-02 findings refused
    jobfile('HELD', 'check_all: unit-02 missing/findings')
    assert cmd_check_all_held(missing, 'unit-01', job) == 0; ok += 1  # HELD shape, missing unit named
    assert cmd_check_all_held(finding, 'unit-01', job) == 0; ok += 1  # HELD shape, finding unit named
    jobfile('HELD', 'check_all: unit-021 missing')
    assert cmd_check_all_held(missing, 'unit-01', job) == 1; ok += 1  # planted: unit-021 does not name unit-02
    jobfile('HELD', 'check_all: unit-02')
    assert cmd_check_all_held(finding, 'unit-02', job) == 1; ok += 1  # planted: findings in scope unit refused
    assert cmd_check_all_held(clean, 'unit-99', job) == 1; ok += 1  # planted: scope unit not in config refused
    json.dump({'schema': 'legacy'}, open(os.path.join(d, 'root.json'), 'w'))
    legacy_root = cfg('legacy.json', [{'id': 'unit-01', 'file': 'unit-01.json'}], root='root.json')
    jobfile('HELD', 'check_all: root legacy')
    assert cmd_check_all_held(legacy_root, 'unit-01', job) == 1; ok += 1  # planted: root legacy never HELD-shaped
    repo = os.path.join(d, 'repo'); os.makedirs(repo)
    def git(*args):
        return subprocess.run(['git', '-C', repo, '-c', 'user.email=t@t', '-c', 'user.name=t'] + list(args),
                              capture_output=True, text=True)
    git('init', '-q')
    # TLDR-1232: head1/head2 are hours old at claim time (real timing),
    # so the stale-ancestor plant below has intervening commits that
    # predate claimed_at, as a real stale claim would.
    from datetime import datetime, timezone, timedelta
    _old = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    os.environ['GIT_AUTHOR_DATE'] = os.environ['GIT_COMMITTER_DATE'] = _old
    live = os.path.join(repo, 'unit.json')
    open(live, 'w').write('{"unit": {"beats": [{"visual": {"asset": "old1"}}]}}\n')
    git('add', '-A'); git('commit', '-qm', 'one')
    head1 = git('rev-parse', 'HEAD').stdout.strip()
    before = os.path.join(d, 'before.json'); open(before, 'wb').write(open(live, 'rb').read())
    pin = hashlib.sha256(open(before, 'rb').read()).hexdigest()
    srcjob = os.path.join(repo, 'src-job.md')
    def srcjobfile(sha, form='dict'):
        src = (f'[{{path: "unit.json", sha: "{sha}"}}]' if form == 'dict'
               else f'["unit.json @{sha}"]')
        open(srcjob, 'w').write(f'---\nsource: {src}\n---\n')
    srcjobfile(head1)
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 0; ok += 1  # extraction tied to source sha in job file
    srcjobfile(head1, form='string')
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 0; ok += 1  # string source pin form accepted (r9)
    assert cmd_before_at_sha(before, pin, live, head1[:7], srcjob) == 1; ok += 1  # planted (r9): 7-char short sha refused
    assert cmd_before_at_sha(before, pin, live, head1) == 1; ok += 1  # planted (r9): no job file, source tie unproved
    fake = os.path.join(d, 'fake.json'); open(fake, 'w').write('{"unit": {"beats": []}}\n')
    fake_pin = hashlib.sha256(open(fake, 'rb').read()).hexdigest()
    assert cmd_file_sha(fake, fake_pin) == 0; ok += 1  # the r7 hole: self-hash alone passes
    assert cmd_before_at_sha(fake, fake_pin, live, head1, srcjob) == 1; ok += 1  # planted: mint-pinned fake before refused
    open(live, 'w').write('{"unit": {"beats": [{"visual": {"asset": "new1"}}]}}\n')
    git('add', '-A'); git('commit', '-qm', 'two')
    head2 = git('rev-parse', 'HEAD').stdout.strip()
    del os.environ['GIT_AUTHOR_DATE']; del os.environ['GIT_COMMITTER_DATE']
    srcjobfile(head2)
    assert cmd_before_at_sha(before, pin, live, head2, srcjob) == 1; ok += 1  # planted: before not the file at that sha
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r9): before at old sha, source pins newer sha, refused
    open(srcjob, 'w').write(f'---\nsource: [{{path: "unit.json", sha: "{head1}"}}, '
                            f'{{path: "unit.json", sha: "{head2}"}}]\n---\n')
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r10): duplicate pins old+newer refused
    # ASSET-RELINK r11: second pin naming the unit file in any spelling/form
    for _extra, _label in [
            (f'"unit.json @{head2} (ASSET-RELINK)"', '(TYPE)-suffixed string pin'),
            (f'"./unit.json @{head2}"', 'dot-slash path pin'),
            (f'{{Path: "unit.json", sha: "{head2}"}}', 'capitalised Path dict pin'),
            (f'["unit.json", "{head2}"]', 'list-form pin'),
            (f'{{path: "unit.json", sha: "{head2}", note: "x"}}', 'extra-key dict pin')]:
        open(srcjob, 'w').write(f'---\nsource: [{{path: "unit.json", sha: "{head1}"}}, '
                                f'{_extra}]\n---\n')
        assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r11): second pin in another spelling/form refused, never ignored
    open(srcjob, 'w').write(f'---\nsource: ["unit.json @{head1}", '
                            f'"units//unit.json @{head2}"]\n---\n')
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r11): double-slash second pin refused
    open(srcjob, 'w').write(f'---\nsource: [{{path: "unit.json", sha: "{head1}"}}]\n'
                            f'source: [{{path: "unit.json", sha: "{head2}"}}]\n---\n')
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r11): duplicate source YAML key refused
    srcjobfile(head1)
    srcjobfile('0' * 40)
    assert cmd_before_at_sha(before, pin, live, '0' * 40, srcjob) == 1; ok += 1  # planted: source sha not a commit
    ijob = os.path.join(repo, 'job.md')
    def ijobfile(claimed_head, by='worker-1', path=None, at=None):
        from datetime import datetime, timezone
        at = at or datetime.now(timezone.utc).isoformat()
        open(path or ijob, 'w').write(
            f'---\ntype_id: ASSET-RELINK\nlifecycle: RUNNING\n'
            f'claimed_by: {by}\nclaimed_at: "{at}"\n'
            f'claimed_head: {claimed_head}\n---\n')
    # AD-HOC r6: claimed_head bound to the claim commit's parent. Fresh
    # head at claim is head2; the claim commit introducing it has parent
    # head2, so it passes only once committed.
    ijobfile(head2)
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted: uncommitted claim refuses
    git('add', 'job.md'); git('commit', '-qm', 'claim')
    assert cmd_claimed_head(ijob, head2) == 0; ok += 1  # claimed_head = claim commit parent
    assert cmd_claimed_head(ijob, head1) == 1; ok += 1  # planted: job file disagrees with resolve
    stale = os.path.join(repo, 'job-stale.md')
    ijobfile(head1, path=stale)
    git('add', 'job-stale.md'); git('commit', '-qm', 'stale claim')
    assert cmd_claimed_head(stale, head1) == 1; ok += 1  # planted (AD-HOC r6): stale ancestor refuses
    ijobfile('f' * 40)
    assert cmd_claimed_head(ijob, 'f' * 40) == 1; ok += 1  # planted: invented claimed_head not a commit
    ijobfile(head2, by='')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted: claimed_by empty beside claimed_head
    assert cmd_claimed_head(ijob, head2[:12]) == 1; ok += 1  # planted: short claimed_head refused
    ijobfile(head2, at='banana')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r9): claimed_at banana refused
    ijobfile(head2, at='2020-01-01T00:00:00+00:00')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r9): claimed_at 2020 predates claimed head commit
    ijobfile(head2, at='2999-01-01T00:00:00+00:00')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r9): claimed_at in the future refused
    ijobfile(head2, at='2026-12-15T14:00')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r9): naive claimed_at (no timezone) refused
    # ASSET-RELINK r11: _front_matter duplicate detection folds case/indent
    for _dup in ('  claimed_by: mallory', 'Claimed_By: mallory',
                 '"claimed_by": mallory', 'claimed_by : mallory',
                 '"claimed_head": ' + '0' * 40,
                 'claimed_head : ' + '0' * 40,
                 'resolve: {a: 1, a: 2}',
                 'scope: {unit: u1, unit: u2}'):
        ijobfile(head2)
        _txt = open(ijob).read()
        open(ijob, 'w').write(_txt.replace('\n---\n', f'\n{_dup}\n---\n'))
        assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r11): indented/capitalised duplicate claimed_by refused
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r11): capitalised Claimed_By duplicate refused
    ijobfile(head2)

    # ASSET-RELINK r12 plants
    for _mut, _label in [
            (lambda doc: doc['entries'][1].update(approved=False), 'entry approved false'),
            (lambda doc: doc['entries'][1].update(status2='draft'), 'entry status2 draft'),
            (lambda doc: doc['entries'][1].update(banana=1), 'entry banana key'),
            (lambda doc: doc['entries'].append(dict(doc['entries'][1], id='NEW1', status='draft')), 'case-variant duplicate NEW1'),
            (lambda doc: doc['entries'][1]['measured'].update(banana=1), 'measured banana key'),
            (lambda doc: doc.update(banana=1), 'banana top-level key')]:
        regmut(_mut)
        assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r12): exact registry record
    regmut(lambda doc: doc['entries'][1].update(asset_path='new1.mp3'))
    open(os.path.join(d, 'new1.mp3'), 'wb').write(b'new1 bytes')
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r12): .mp3 on image row
    _outside = os.path.join(os.path.dirname(d), f'relink-outside-{os.getpid()}.png')
    open(_outside, 'wb').write(b'new1 bytes')
    regmut(lambda doc: doc['entries'][1].update(asset_path=_outside))
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r12): asset_path outside tree
    os.remove(_outside)
    def _unit_itself(doc):
        for r in doc['entries']:
            r.update(medium='data', measured={'rows': 10})
        doc['entries'][1].update(
            asset_path=os.path.join(d, 'unit_before.json'),
            asset_sha256=hashlib.sha256(b'{}').hexdigest())
    regmut(_unit_itself)
    open(os.path.join(d, 'unit_before.json'), 'w').write('{}')
    assert cmd_registry_swap(regf, 'old1', 'new1',
                             unit_files=(os.path.join(d, 'unit_before.json'),)) == 1; ok += 1  # planted (r12): unit_before itself as asset
    regmut(lambda doc: [r.update(medium='data', role='banana') or r.pop('measured')
                        for r in doc['entries']])
    assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted (r12): data role banana, no measured
    reg('approved', 'hero', 'hero')
    assert cmd_registry_swap(regf, 'old1', 'new1') == 0; ok += 1  # r12 honest registry again
    for _extra in (f'"Units/UNIT.JSON @{head2}"', f'"units/unit.json. @{head2}"',
                   f'{{path: "Units/UNIT.JSON", sha: "{head2}"}}'):
        open(srcjob, 'w').write(f'---\nsource: [{{path: "unit.json", sha: "{head1}"}}, '
                                f'{_extra}]\n---\n')
        assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r12): decorated second pin
    open(srcjob, 'w').write(f'---\nsource: [{{path: "unit.json", sha: "{head1}"}}]\n'
                            'scope: {unit: u1, unit: u2}\n---\n')
    assert cmd_before_at_sha(before, pin, live, head1, srcjob) == 1; ok += 1  # planted (r12): flow scope duplicate unit
    srcjobfile(head1)
    for _dup in ('claimed-by: mallory', 'extra: {claimed_by: mallory}',
                 '{claimed_by: mallory}'):
        ijobfile(head2)
        _t = open(ijob).read()
        open(ijob, 'w').write(_t.replace('\n---\n', f'\n{_dup}\n---\n'))
        assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r12): hyphenated/flow duplicate claimed_by
    ijobfile(head2)
    _t = open(ijob).read()
    open(ijob, 'w').write(_t.replace('type_id: ASSET-RELINK', 'type_id: BANANA')
                          .replace('lifecycle: RUNNING', 'lifecycle: FAILED'))
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r12): BANANA type, FAILED lifecycle
    # AD-HOC r10: unparseable front matter swallowed the strict walk
    # (flow/complex-key duplicate claimed_head beside a tab line, and
    # unparseable alone, sealed); duplicate identity is the resolved
    # YAML scalar (true == 1); claimed_by swapped after claim sealed.
    for _extra in (f'extra: {{claimed_head: {head2}, claimed_head: {head2}}}\n\tbroken: [',
                   '? [claimed_head, x]\n: 1\n? [claimed_head, x]\n: 2\n\tbroken: [',
                   '\tbroken: [',
                   'scope: {true: first, 1: second}'):
        ijobfile(head2)
        _t = open(ijob).read()
        open(ijob, 'w').write(_t.replace('\n---\n', f'\n{_extra}\n---\n'))
        assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r10): unparseable/resolved-duplicate front matter
    _claim_blob = git('show', 'HEAD:job.md').stdout
    _claim_at = re.search(r'^claimed_at:\s*"?(.*?)"?\s*$', _claim_blob, re.M).group(1)
    ijobfile(head2, by='someone-else', at=_claim_at)
    git('add', 'job.md'); git('commit', '-qm', 'swap claimed_by')
    assert cmd_claimed_head(ijob, head2) == 1; ok += 1  # planted (r10): claimed_by swapped after claim
    ijobfile(head2, at=_claim_at)  # honest identity restored, uncommitted
    assert cmd_claimed_head(ijob, head2) == 0; ok += 1  # r10 honest: identity bound to claim commit
    ijobfile(head2)
    jobfile('HELD', 'not unit-02, unit-02 is fine')
    assert cmd_check_all_held(missing, 'unit-01', job) == 1; ok += 1  # planted (r12): negated held_on
    _dupcfg = os.path.join(d, 'dupcfg.json')
    open(_dupcfg, 'w').write('{"units": [], "units": [{"id": "unit-01", "file": "unit-01.json"}],'
                             f' "base": "{d}", "root": null, "standards": null, "take_root": null}}')
    jobfile('SUBMITTED', '')
    assert cmd_check_all_held(_dupcfg, 'unit-01', job) == 1; ok += 1  # planted (r12): duplicate units key in config
    # BEAT-CHOREO-ADD r4: add-one bound to minted item/config/standards
    cdir = os.path.join(d, 'choreo'); os.makedirs(cdir)
    def cbeat(choreo=None):
        items = [{'id': 'a1.w1', 'w': 'w1', 't0': 0.0, 't1': 0.3},
                 {'id': 'a1.w2', 'w': 'w2', 't0': 0.4, 't1': 0.7, 'stressed': True}]
        b = {'id': 'a1', 'audio': {'take': 'takes/a1.wav', 'take_sha256': 'a'*64, 'take_dur_s': 3.0,
             'lead_s': 0.25, 'tail_s': 0.2, 'pause_after_s': 0.0, 'transcript': 'w1 w2',
             'words': {'take_sha256': 'a'*64, 'items': items}},
             'visual': {'layers': [{'id': 'dot', 'time': [0.0, 2.0]}, {'id': 'glow', 'time': [0.0, 2.0]}]}}
        if choreo is not None: b['choreo'] = choreo
        return {'schema': 'compartments/3', 'unit': {'id': 'u-a',
                'visual': {'background': {'asset': 'bg'}}, 'beats': [b]}}
    good_item = {'target': 'dot', 'kind': 'pulse', 'anchor': {'word': 'a1.w2', 'off': 0.0}, 'duration': 0.4}
    cbefore = os.path.join(cdir, 'before.json'); cafter = os.path.join(cdir, 'u-a.json')
    cstd = os.path.join(cdir, 'standards.json'); ccfg = os.path.join(cdir, 'config.json')
    json.dump({'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0.4}, open(cstd, 'w'))
    def cwrite(after_doc, units=None, std_name='standards.json'):
        json.dump(cbeat(), open(cbefore, 'w')); json.dump(after_doc, open(cafter, 'w'))
        json.dump({'video': 't', 'base': cdir, 'root': None, 'standards': std_name, 'take_root': None,
                   'units': units if units is not None else [{'id': 'u-a', 'file': 'u-a.json'}]}, open(ccfg, 'w'))
    def crun(**kw):
        a = dict(before=cbefore, after=cafter, beat_index=0, choreo_index=0, target='dot',
                 kind='pulse', anchor_word='a1.w2', config=ccfg,
                 config_sha256=hashlib.sha256(open(ccfg, 'rb').read()).hexdigest(),
                 standards_file=cstd,
                 standards_sha256=hashlib.sha256(open(cstd, 'rb').read()).hexdigest())
        a.update(kw); return cmd_choreo_add(**a)
    cwrite(cbeat([good_item])); assert crun() == 0; ok += 1  # good first add, choreo created
    cwrite(cbeat([])); assert crun() == 1; ok += 1  # planted: empty choreo no-op
    cwrite(cbeat([dict(good_item, target='glow')])); assert crun() == 1; ok += 1  # planted: glow vs minted dot
    cwrite(cbeat([dict(good_item, anchor={'word': 'a1.w2', 'off': -999.0})])); assert crun() == 1; ok += 1  # planted: off -999
    cwrite(cbeat([dict(good_item, duration=9999.0)])); assert crun() == 1; ok += 1  # planted: duration 9999
    cwrite(cbeat([dict(good_item, anchor={'word': 'a1.w2', 'banana': 1})])); assert crun() == 1; ok += 1  # planted: anchor missing off + extra key
    cwrite(cbeat([good_item]), units=[]); assert crun() == 1; ok += 1  # planted: config units empty
    cwrite(cbeat([good_item])); assert crun(standards_sha256='0'*64) == 1; ok += 1  # planted: worker standards unpinned
    json.dump({'visual': {'pulse_duration_s': 999}}, open(cstd, 'w'))
    cwrite(cbeat([dict(good_item, duration=9.0)])); assert crun() == 1; ok += 1  # planted: grouped/worker standards 999
    json.dump({'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0.4}, open(cstd, 'w'))
    # Noema r5 plants: nested wrapper, flat+nested, non-positive, negative indexes
    json.dump({'standards': {'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 999}}, open(cstd, 'w'))
    cwrite(cbeat([dict(good_item, duration=2.0)])); assert crun() == 1; ok += 1  # planted: nested wrapper only
    json.dump({'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0.4,
               'standards': {'pulse_duration_s': 999}}, open(cstd, 'w'))
    cwrite(cbeat([dict(good_item, duration=2.0)])); assert crun() == 1; ok += 1  # planted: flat + nested 999
    json.dump({'pulse_min_spacing_s': -0.5, 'pulse_duration_s': -0.4}, open(cstd, 'w'))
    cwrite(cbeat([dict(good_item, kind='motion')])); assert crun(kind='motion') == 1; ok += 1  # planted: negative standards, motion
    json.dump({'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0}, open(cstd, 'w'))
    cwrite(cbeat([good_item])); assert crun() == 1; ok += 1  # planted: zero pulse_duration_s
    json.dump({'pulse_min_spacing_s': 0.5, 'pulse_duration_s': 0.4}, open(cstd, 'w'))
    cwrite(cbeat([good_item])); assert crun(beat_index=-1) == 1; ok += 1  # planted: --beat-index -1
    cwrite(cbeat([good_item])); assert crun(choreo_index=-1) == 1; ok += 1  # planted: choreo_index -1
    cwrite(cbeat([good_item]))
    open(cafter, 'w').write(open(cafter).read().replace('"duration": 0.4', '"duration": NaN'))
    assert main(['choreo-add', '--before', cbefore, '--after', cafter, '--beat-index', '0',
                 '--choreo-index', '0', '--target', 'dot', '--kind', 'pulse', '--anchor-word', 'a1.w2',
                 '--config', ccfg, '--config-sha256', hashlib.sha256(open(ccfg, 'rb').read()).hexdigest(),
                 '--standards-file', cstd, '--standards-sha256',
                 hashlib.sha256(open(cstd, 'rb').read()).hexdigest()]) == 2; ok += 1  # planted: NaN refused
    cwrite(cbeat([good_item]))
    open(cafter, 'w').write(open(cafter).read().replace('"target": "dot"', '"target": "ghost", "target": "dot"'))
    assert main(['choreo-add', '--before', cbefore, '--after', cafter, '--beat-index', '0',
                 '--choreo-index', '0', '--target', 'dot', '--kind', 'pulse', '--anchor-word', 'a1.w2',
                 '--config', ccfg, '--config-sha256', hashlib.sha256(open(ccfg, 'rb').read()).hexdigest(),
                 '--standards-file', cstd, '--standards-sha256',
                 hashlib.sha256(open(cstd, 'rb').read()).hexdigest()]) == 2; ok += 1  # planted: duplicate JSON keys refused
    # BEAT-CHOREO-ADD r6 plants: falsy non-list before/after choreo
    for bad_choreo in ({}, '', 0, False, None):
        cwrite(cbeat([good_item]))
        bdoc = cbeat(); bdoc['unit']['beats'][0]['choreo'] = bad_choreo
        json.dump(bdoc, open(cbefore, 'w'))
        assert crun() == 1; ok += 1  # planted: before choreo present, not a list
        adoc = cbeat(); adoc['unit']['beats'][0]['choreo'] = bad_choreo
        cwrite(adoc); assert crun() == 1; ok += 1  # planted: after choreo present, not a list
    cwrite(cbeat([good_item]))
    bdoc = cbeat(); bdoc['unit']['beats'][0]['choreo'] = []
    json.dump(bdoc, open(cbefore, 'w'))
    assert crun() == 0; ok += 1  # good: before choreo [] appends at index 0
    # validate mode (SCHEMA-CHANGE HELD plan job): new shape passes, old refused
    vsch = os.path.join(d, 'schema.json'); vinst = os.path.join(d, 'inst.json')
    json.dump({'schema': 'unit-v2', 'type': 'object', 'required': ['schema', 'beats'],
               'additionalProperties': False,
               'properties': {'schema': {'const': 'unit-v2'},
                              'beats': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                                        'items': {'type': 'object', 'required': ['id', 'off'],
                                                  'additionalProperties': False,
                                                  'properties': {'id': {'type': 'string', 'pattern': '^B[0-9]+$'},
                                                                 'off': {'type': 'number', 'minimum': 0}}}}}},
              open(vsch, 'w'))
    json.dump({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': 0.5}]}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst, schema_id='unit-v2') == 0; ok += 1  # new shape passes
    assert main(['validate', vsch, vinst, '--schema-id', 'unit-v2']) == 0; ok += 1
    json.dump({'schema': 'unit-v1', 'beats': [{'id': 'B1'}]}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst) == 1; ok += 1  # planted: old shape refused by structure
    assert cmd_validate(vsch, vinst, expect_refuse=True) == 0; ok += 1  # old-shape refusal proof
    json.dump({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': 0.5}]}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst, expect_refuse=True) == 1; ok += 1  # planted: valid, refusal expected
    # 'missing.json' is taken above as a check-all-held config name; a plant
    # reusing it read that file and the selftest failed on the real tree.
    assert not os.path.exists(os.path.join(d, 'no-such-inst.json'))
    assert cmd_validate(vsch, os.path.join(d, 'no-such-inst.json'), expect_refuse=True) == 2; ok += 1  # missing file never proves refusal
    json.dump({'schema': 'unit-v2'}, open(vsch, 'w'))
    json.dump({'banana': True}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst, schema_id='unit-v2') == 2; ok += 1  # planted: id-only vacuous schema (n-1938)
    assert cmd_validate(vsch, vinst, schema_id='unit-v2', expect_refuse=True) == 2; ok += 1  # vacuous never proves refusal either
    json.dump({'$schema': 'x', 'title': 't', 'description': 'd'}, open(vsch, 'w'))
    assert cmd_validate(vsch, vinst) == 2; ok += 1  # planted: annotation-only schema
    json.dump({'type': 'object', 'properties': {'free': {}}}, open(vsch, 'w'))
    json.dump({'free': {'anything': 1}}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst) == 0; ok += 1  # nested vacuous = free-form field, still legal
    json.dump({'banana': True}, open(vinst, 'w'))
    for vac in ({'allOf': [{}]}, {'anyOf': [{'title': 'x'}]}, {'oneOf': [{}]},
                {'properties': {}}, {'required': []},
                {'additionalProperties': {}}, {'items': {}}):
        json.dump(vac, open(vsch, 'w'))
        assert cmd_validate(vsch, vinst) == 2, vac; ok += 1  # planted: vacuity spelled structurally (wake2018)
    json.dump({'allOf': [{'type': 'object', 'required': ['a']}]}, open(vsch, 'w'))
    assert cmd_validate(vsch, vinst) == 1; ok += 1  # real composition still validates structurally
    json.dump({'schema': 'unit-v2', 'type': 'object', 'required': ['schema', 'beats'],
               'additionalProperties': False,
               'properties': {'schema': {'const': 'unit-v2'},
                              'beats': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                                        'items': {'type': 'object', 'required': ['id', 'off'],
                                                  'additionalProperties': False,
                                                  'properties': {'id': {'type': 'string', 'pattern': '^B[0-9]+$'},
                                                                 'off': {'type': 'number', 'minimum': 0}}}}}}, open(vsch, 'w'))
    assert cmd_validate(vsch, vinst, schema_id='unit-v9') == 2; ok += 1  # planted: schema id unpinned
    for bad_inst, why in [
            ({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': True}]}, 'bool is not number'),
            ({'schema': 'unit-v2', 'beats': [{'id': 'banana', 'off': 0}]}, 'id pattern'),
            ({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': -1}]}, 'off below minimum'),
            ({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': 0, 'extra': 1}]}, 'additional key'),
            ({'schema': 'unit-v2', 'beats': []}, 'minItems'),
            ({'schema': 'unit-v2', 'beats': [{'id': 'B1', 'off': 0}, {'id': 'B1', 'off': 0}]}, 'uniqueItems'),
            ({'schema': 'unit-v2'}, 'missing required beats')]:
        json.dump(bad_inst, open(vinst, 'w'))
        assert cmd_validate(vsch, vinst) == 1, why; ok += 1  # planted per class
    open(vinst, 'w').write('{"schema": "unit-v2", "schema": "unit-v1", "beats": []}')
    assert cmd_validate(vsch, vinst) == 2; ok += 1  # planted: duplicate keys unreadable, not structural
    json.dump({'type': 'object', 'bananaKeyword': True}, open(vsch, 'w'))
    json.dump({}, open(vinst, 'w'))
    assert cmd_validate(vsch, vinst) == 2; ok += 1  # planted: unknown schema keyword, no silent pass
    json.dump({'type': 'banana'}, open(vsch, 'w'))
    assert cmd_validate(vsch, vinst) == 2; ok += 1  # planted: malformed schema type
    print(f'json_checks selftest PASS {ok}/{ok}'); return 0


def main(a):
    try:
        if a[:1] == ['selftest']: return selftest()
        if len(a) == 3 and a[0] == 'ptr': return cmd_ptr(a[1], a[2])
        if len(a) == 5 and a[0] == 'ids' and a[3] == '--equal': return cmd_ids(a[1], a[2], a[4])
        if len(a) == 5 and a[0] == 'len' and a[3] in ('--equal', '--min'): return cmd_len(a[1], a[2], a[3], int(a[4]))
        if len(a) == 4 and a[0] == 'eq': return cmd_eq(a[1], a[2], a[3])
        if a[:1] == ['diff-scope']: return cmd_diff_scope(**_diff_scope_args(a[1:]))
        if a[:1] == ['registry-swap'] and len(a) >= 4:
            _kw = dict(zip(a[4::2], a[5::2]))
            return cmd_registry_swap(a[1], a[2], a[3],
                                     unit_files=tuple(v for k, v in _kw.items()
                                                      if k in ('--unit-file', '--unit-before')))
        if len(a) == 3 and a[0] == 'file-sha': return cmd_file_sha(a[1], a[2])
        if a[:1] == ['check-all-held']:
            kw = dict(zip(a[1::2], a[2::2]))
            return cmd_check_all_held(kw['--config'], kw['--scope-unit'], kw['--job-file'])
        if a[:1] == ['before-at-sha']:
            kw = dict(zip(a[3::2], a[4::2]))
            return cmd_before_at_sha(a[1], a[2], kw['--unit-file'], kw['--sha'],
                                     kw.get('--job-file'))
        if len(a) == 3 and a[0] == 'claimed-head': return cmd_claimed_head(a[1], a[2])
        if a[:1] == ['choreo-add']:
            kw = dict(zip(a[1::2], a[2::2]))
            return cmd_choreo_add(kw['--before'], kw['--after'], int(kw['--beat-index']),
                                  int(kw['--choreo-index']), kw['--target'], kw['--kind'],
                                  kw['--anchor-word'], kw['--config'], kw['--config-sha256'],
                                  kw['--standards-file'], kw['--standards-sha256'])
        if a[:1] == ['validate'] and len(a) >= 3:
            _rest = a[3:]; _sid = None; _refuse = False
            while _rest:
                if _rest[:1] == ['--expect-refuse']: _refuse = True; _rest = _rest[1:]
                elif _rest[:1] == ['--schema-id'] and len(_rest) >= 2:
                    _sid = _rest[1]; _rest = _rest[2:]
                else: raise ValueError(f'validate: unexpected args {_rest}')
            return cmd_validate(a[1], a[2], schema_id=_sid, expect_refuse=_refuse)
    except (IndexError, KeyError):
        print('json_checks: missing value after a flag', file=sys.stderr); return 2
    except (OSError, ValueError) as e:
        print(f'json_checks: {e}', file=sys.stderr); return 2
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
