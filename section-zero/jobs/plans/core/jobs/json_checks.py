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
                 point; draft/rejected refuse), same medium, role equal after
                 case/space normalization (as plan_check), width/height/
                 duration_s present per medium and exactly equal
  json_checks.py file-sha FILE SHA256   exit 0 if sha256(FILE) == SHA256 (full 64 hex)
  json_checks.py selftest
Exit: 0 ok · 1 finding (printed) · 2 usage/unreadable.
"""
import hashlib, json, os, sys, tempfile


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
    try:
        got = resolve(json.load(open(f)), p)
    except KeyError as e:
        print(f'eq {f}#{p}: {e}'); return 1
    try: want = json.loads(v)
    except ValueError: want = v
    if got != want: print(f'eq {f}#{p}: {got!r} != {want!r}')
    return 0 if got == want else 1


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


def cmd_registry_swap(reg_file, old, new):
    reg = json.load(open(reg_file))
    rows = reg.get('assets') if isinstance(reg, dict) else None
    if not isinstance(rows, list):
        print('registry-swap: registry has no assets list'); return 1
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
    if _norm_role(oa.get('role', '')) != _norm_role(na.get('role', '')) or not _norm_role(na.get('role', '')):
        print('registry-swap: role differs after normalization'); return 1
    for k in ('width', 'height', 'duration_s'):
        if (k in oa) != (k in na):
            print(f'registry-swap: {k} present on one asset only'); return 1
        if k in oa and not (isinstance(oa[k], (int, float)) and not isinstance(oa[k], bool)
                            and oa[k] > 0 and oa[k] == na[k]):
            print(f'registry-swap: {k} {oa.get(k)!r} != {na.get(k)!r} or not positive number'); return 1
    if na.get('medium') in ('image', 'video', 'blender', 'motion') and not ('width' in na and 'height' in na):
        print('registry-swap: width/height missing for visual medium'); return 1
    if na.get('medium') in ('audio', 'video') and 'duration_s' not in na:
        print('registry-swap: duration_s missing for audio/video'); return 1
    return 0


def cmd_file_sha(f, sha):
    if len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha.lower()):
        print('file-sha: expected sha is not full 64 hex'); return 1
    real = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    if real != sha.lower():
        print(f'file-sha: {real[:12]} != {sha[:12]}'); return 1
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
    def reg(old_status, old_role, new_role, ow=640, nw=640):
        json.dump({'assets': [
            {'id': 'old1', 'status': old_status, 'medium': 'image', 'role': old_role, 'width': ow, 'height': 360},
            {'id': 'new1', 'status': 'approved', 'medium': 'image', 'role': new_role, 'width': nw, 'height': 360}]}, open(regf, 'w'))
    reg('retired', 'Hero', ' hero '); assert cmd_registry_swap(regf, 'old1', 'new1') == 0; ok += 1  # retired old + role case/space normalized (r6)
    reg('draft', 'hero', 'hero'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: draft old refused
    reg('approved', 'hero', 'villain'); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: role mismatch refused
    reg('approved', 'hero', 'hero', nw=320); assert cmd_registry_swap(regf, 'old1', 'new1') == 1; ok += 1  # planted: width mismatch refused
    assert cmd_file_sha(f, hashlib.sha256(open(f, 'rb').read()).hexdigest()) == 0; ok += 1
    assert cmd_file_sha(f, '0' * 64) == 1; ok += 1  # planted: all-zero hash refused
    assert cmd_file_sha(f, 'abc') == 1; ok += 1  # planted: short hash refused
    print(f'json_checks selftest PASS {ok}/{ok}'); return 0


def main(a):
    try:
        if a[:1] == ['selftest']: return selftest()
        if len(a) == 3 and a[0] == 'ptr': return cmd_ptr(a[1], a[2])
        if len(a) == 5 and a[0] == 'ids' and a[3] == '--equal': return cmd_ids(a[1], a[2], a[4])
        if len(a) == 5 and a[0] == 'len' and a[3] in ('--equal', '--min'): return cmd_len(a[1], a[2], a[3], int(a[4]))
        if len(a) == 4 and a[0] == 'eq': return cmd_eq(a[1], a[2], a[3])
        if a[:1] == ['diff-scope']: return cmd_diff_scope(**_diff_scope_args(a[1:]))
        if len(a) == 4 and a[0] == 'registry-swap': return cmd_registry_swap(a[1], a[2], a[3])
        if len(a) == 3 and a[0] == 'file-sha': return cmd_file_sha(a[1], a[2])
    except IndexError:
        print('json_checks: missing value after a flag', file=sys.stderr); return 2
    except (OSError, ValueError) as e:
        print(f'json_checks: {e}', file=sys.stderr); return 2
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
