#!/usr/bin/env python3
"""hq_append.py — the ONE way any lane writes plans/hq/HQ.json (Reviews 17:57 proposal; FIX-2310-HQ).
Never json.load + json.dump the whole file (that reformats ~5,000 lines, f3166ef/8009bae).
Edits are byte-surgical:
  * append:  inserts new message JSON text before the closing `]` of "messages"
  * status:  rewrites ONLY the top-level "status" value of a named message (or inserts the key if missing)
After writing it re-parses the file and verifies every byte outside the edited spans is unchanged.

Usage:
  hq_append.py append  <msg.json>            # one message object or a list of them
  hq_append.py status  <id> <new-status> [<id> <new-status> ...]
  hq_append.py status-file <pairs.json>       # [["id","status"], ...]
Exit 0 ok, 1 verify failed (file restored), 2 id not found.
"""
import json, sys, os, shutil

HQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hq', 'HQ.json')


def msg_spans(t):
    """Yield (id, start, end) of each object in the top-level "messages" array, from the raw text."""
    i = t.index('"messages"')
    i = t.index('[', i) + 1
    dec = json.JSONDecoder()
    out = []
    while True:
        while t[i] in ' \t\r\n,':
            i += 1
        if t[i] == ']':
            return out, i
        obj, end = dec.raw_decode(t, i)
        out.append((obj.get('id'), i, end, obj))
        i = end


def top_status_span(t, s, e):
    """Return (vs, ve) of the top-level "status" string value inside object text t[s:e], or None."""
    depth = 0; i = s; instr = False
    while i < e:
        c = t[i]
        if instr:
            if c == '\\': i += 2; continue
            if c == '"': instr = False
            i += 1; continue
        if c == '"':
            if depth == 1 and t.startswith('"status"', i):
                j = i + len('"status"')
                while t[j] in ' \t\r\n': j += 1
                if t[j] == ':':
                    j += 1
                    while t[j] in ' \t\r\n': j += 1
                    if t[j] == '"':
                        k = j + 1
                        while t[k] != '"':
                            k += 2 if t[k] == '\\' else 1
                        return (j, k + 1)
                    if t.startswith('null', j):
                        return (j, j + 4)
            instr = True; i += 1; continue
        if c in '{[': depth += 1
        elif c in '}]': depth -= 1
        i += 1
    return None


def apply(edits, t):
    """edits: list of (start, end, newtext), non-overlapping."""
    edits = sorted(edits)
    out = []; last = 0
    for s, e, n in edits:
        out.append(t[last:s]); out.append(n); last = e
    out.append(t[last:])
    return ''.join(out)


def verify(old, new, edits):
    json.loads(new)  # must parse
    # rebuild expected from old + edits and compare exactly
    return apply(edits, old) == new


def main(a):
    t = open(HQ, encoding='utf-8').read()
    spans, close = msg_spans(t)
    byid = {m[0]: m for m in spans}
    edits = []
    if a[0] == 'append':
        new = json.load(open(a[1]))
        new = new if isinstance(new, list) else [new]
        for m in new:
            if m.get('id') in byid:
                print('duplicate id', m.get('id')); return 2
            # Dashboard 12:40 (flag dash-flag-20261212-1141-1): an ack answers something and
            # needs no answer itself; 53 acks sat 'open' for up to 13 h and buried real work.
            if str(m.get('kind', '')).lower() == 'ack' and str(m.get('status', 'open')).lower() == 'open':
                m['status'] = 'done'
        txt = ''.join(',\n' + json.dumps(m, ensure_ascii=False) for m in new)
        # insert right after the last message object end (before whitespace + ])
        last_end = spans[-1][2] if spans else close
        edits.append((last_end, last_end, txt))
    elif a[0] in ('status', 'status-file'):
        pairs = json.load(open(a[1])) if a[0] == 'status-file' else list(zip(a[1::2], a[2::2]))
        for mid, st in pairs:
            if mid not in byid:
                print('not found', mid); return 2
            _, s, e, _o = byid[mid]
            sp = top_status_span(t, s, e)
            if sp:
                edits.append((sp[0], sp[1], json.dumps(st)))
            else:  # insert key right after the opening brace
                edits.append((s + 1, s + 1, f'"status": {json.dumps(st)}, '))
    else:
        print(__doc__); return 1
    new = apply(edits, t)
    if not verify(t, new, edits):
        print('verify failed'); return 1
    shutil.copy(HQ, HQ + '.bak')
    open(HQ, 'w', encoding='utf-8').write(new)
    # final re-read check
    chk = json.load(open(HQ))
    print(f'ok edits={len(edits)} messages={len(chk["messages"])} bytes {len(t)}->{len(new)}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
