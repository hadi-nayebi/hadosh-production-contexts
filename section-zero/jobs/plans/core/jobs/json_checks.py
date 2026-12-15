#!/usr/bin/env python3
"""json_checks — generic, video-agnostic proof commands for job-type deliverables (r-686).

Usage:
  json_checks.py ptr   FILE POINTER               exit 0 if the JSON pointer resolves (RFC 6901, '#' optional)
  json_checks.py ids   FILE POINTER --equal LIST  exit 0 if [x.id for x in FILE@POINTER] == ids in LIST (one per line, order kept)
  json_checks.py len   FILE POINTER --equal N | --min N   exit 0 if the list/object/string length matches
  json_checks.py eq    FILE POINTER VALUE         exit 0 if the value (JSON-parsed, else string) equals VALUE
  json_checks.py diff-scope BEFORE AFTER POINTER  exit 0 if BEFORE and AFTER differ only at or below POINTER
  json_checks.py selftest
Exit: 0 ok · 1 finding (printed) · 2 usage/unreadable.
"""
import json, os, sys, tempfile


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
        if len(a) != len(b): return [path]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff_paths(x, y, f'{path}/{i}')
        return out
    return [] if a == b else [path]


def cmd_diff_scope(before, after, ptr):
    # Noema ASSET-RELINK r1: an eq check on the swapped value passed while an
    # anchor offset and a sibling asset were tampered in the same commit.
    ptr = ptr.split('#', 1)[-1].rstrip('/')
    bad = [p for p in _diff_paths(json.load(open(before)), json.load(open(after)))
           if p != ptr and not p.startswith(ptr + '/')]
    if bad:
        print(f'diff-scope: changes outside {ptr}: {bad[:5]}'); return 1
    return 0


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
    print(f'json_checks selftest PASS {ok}/{ok}'); return 0


def main(a):
    try:
        if a[:1] == ['selftest']: return selftest()
        if len(a) == 3 and a[0] == 'ptr': return cmd_ptr(a[1], a[2])
        if len(a) == 5 and a[0] == 'ids' and a[3] == '--equal': return cmd_ids(a[1], a[2], a[4])
        if len(a) == 5 and a[0] == 'len' and a[3] in ('--equal', '--min'): return cmd_len(a[1], a[2], a[3], int(a[4]))
        if len(a) == 4 and a[0] == 'eq': return cmd_eq(a[1], a[2], a[3])
        if len(a) == 4 and a[0] == 'diff-scope': return cmd_diff_scope(a[1], a[2], a[3])
    except (OSError, ValueError) as e:
        print(f'json_checks: {e}', file=sys.stderr); return 2
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
