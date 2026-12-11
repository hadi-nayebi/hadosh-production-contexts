"""ARC lens for the video tree (Hadi 16:35 skeleton + 16:47 13-arrow rule; Hadi 17:02 'show the tree in that depth').
ONE source: plans/context/HADI_ARC_20261211-1635.md (Context-owned; its ARC table) + a beat file's own
front matter `arc:` tag when Context's ARC map pass has written one (tag wins over the table's range).
Never invents a boundary: where the ARC table says '?' or 'B05x', the beats between the nearest firm ends form a
SHARED band between those steps (firm=False), shown as 'split not tagged yet'."""
import os, re

ARC_FILE = os.path.expanduser('~/workspace/section-zero/polish/plans/context/HADI_ARC_20261211-1635.md')

def _num(bid):
    m = re.match(r'[Bb](\d+)([a-z]?)', bid); return (int(m.group(1)), m.group(2)) if m else (0, '')

def parse_table(text):
    steps = []
    for line in text.splitlines():
        m = re.match(r'^\|\s*(\d+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]*)\|', line)
        if not m: continue
        n, unit, what, cam, hint = int(m.group(1)), m.group(2).strip(), m.group(3).strip(), m.group(4).strip(), m.group(5).strip()
        def one(part, carry=None):
            m = re.search(r'\b[Bb](\d{3})([a-z]?)\b', part)
            if m: return (int(m.group(1)), m.group(2))
            m = re.match(r'^\s*([a-z])\b', part)          # 'b094e–j' right side
            if m and carry: return (carry[0], m.group(1))
            return None                                     # '?', 'B05x', '' -> unknown
        h = re.sub(r'\(.*?\)', '', hint).strip()
        if '+' in h:                 # 'B078+' -> start only
            start, end = one(h), None
        elif re.search(r'[–-]', h):
            L, R = re.split(r'\s*[–-]\s*', h, 1)
            start = one(L); end = one(R, start)
        else:
            start = one(h); end = start if (start and not h.startswith('?')) else None
        steps.append({'n': n, 'id': f'ARC-{n}', 'unit': unit, 'what': what, 'camera': cam, 'hint': hint, 'start': start, 'end': end})
    return steps

def assign(steps, beat_ids, tags):
    """tags: {beat: n} from front matter. Returns {beat: (n_list, firm)}."""
    order = sorted(beat_ids, key=_num)
    out = {}
    def key(b): return _num(b)
    for b in order:
        if b in tags: out[b] = ([tags[b]], True); continue
        k = key(b)
        firm = [s for s in steps if s['start'] and s['end'] and s['start'] <= k <= s['end']]
        if firm: out[b] = ([firm[0]['n']], True); continue
        # shared band: last step whose known edge is <= k, through first step whose known edge is > k
        lo = max([s for s in steps if (s['end'] and s['end'] < k) or (s['start'] and s['start'] <= k)], key=lambda s: s['n'], default=steps[0])
        hi = min([s for s in steps if (s['start'] and s['start'] > k) or (s['end'] and s['end'] >= k)], key=lambda s: s['n'], default=steps[-1])
        a = lo['n'] if not (lo['end'] and lo['end'] < k) else lo['n'] + 1
        b2 = hi['n'] if not (hi['start'] and hi['start'] > k) else hi['n'] - 1
        if b2 < a: a, b2 = min(a, b2), max(a, b2)
        ns = list(range(a, b2 + 1)); out[b] = (ns, len(ns) == 1)
    return out

def open_gaps(text):
    sec = text.split('## OPEN gaps', 1)[1].split('\n## ', 1)[0] if '## OPEN gaps' in text else ''
    gaps = []
    for line in sec.splitlines():
        m = re.match(r'^\d+\.\s*(.+)', line.strip())
        if m: gaps.append({'text': m.group(1)[:220], 'resolved': '~~' in m.group(1) or 'RESOLVED' in m.group(1)})
    return gaps

def build(beats_out, agg, coll_of, ctx_dir, link, now_hm):
    text = open(ARC_FILE, encoding='utf-8').read()
    fm = text.split('---\n', 2)[1] if text.startswith('---') else ''
    status = (re.search(r'^status:\s*(.+)$', fm, re.M) or [None, ''])[1]
    steps = parse_table(text)
    tags = {}; tag_kind = {}
    for bid in beats_out:
        p = os.path.join(ctx_dir, bid + '.md')
        if os.path.exists(p):
            head = open(p, encoding='utf-8', errors='replace').read(1500)
            m = re.search(r'^arc:\s*"?ARC-?(\d+)', head.split('---\n', 2)[1] if head.startswith('---') else '', re.M)
            if m: tags[bid] = int(m.group(1)); tag_kind[bid] = 'front matter'; continue
            body = open(p, encoding='utf-8', errors='replace').read()
            m2 = re.search(r'^- \*\*arc\*\*:\s*ARC-(\d+)', body, re.M)   # Context's ARC tag pass 17:24 (PROPOSED, raw)
            if m2: tags[bid] = int(m2.group(1)); tag_kind[bid] = 'proposed (raw)'; continue
        st = ((beats_out[bid].get('dec') or {}).get('arc_steps') or [])
        st = sorted({int(x) for x in st if str(x).isdigit()})
        if len(st) == 1: tags[bid] = st[0]; tag_kind[bid] = 'mention'   # beat body names exactly one ARC step (decisions.py arc row)
    asg = assign(steps, list(beats_out), tags)
    rows = []
    for s in steps:
        ids = [b for b, (ns, firm) in asg.items() if s['n'] in ns]
        ids.sort(key=_num)
        shared = sorted({n for b in ids for n in asg[b][0]} - {s['n']})
        firm_ids = [b for b in ids if asg[b][1]]
        colls = {}
        for b in ids: colls.setdefault(coll_of(b), []).append(b)
        rows.append({'id': s['id'], 'n': s['n'], 'unit': s['unit'], 'what': s['what'], 'camera': s['camera'], 'hint': s['hint'],
                     'firm': bool(ids) and len(firm_ids) == len(ids), 'tagged': sum(1 for b in ids if b in tags),
                     'proposed_only': bool(ids) and all(tag_kind.get(b) != 'front matter' for b in ids),
                     'shared_with': [f'ARC-{n}' for n in shared],
                     'range': f"{ids[0]}–{ids[-1]}" if ids else None,
                     **(agg(ids) if ids else {'beats': 0, 'score': 0, 'plan_ready': 0, 'synced': None, 'rows': {}}),
                     'collections': [{'id': c, **agg(v), 'beat_ids': v} for c, v in colls.items()]})
    me = re.search(r'^## ENDING EXPANSION.*?\n(.*?)(?=^## )', text, re.M | re.S)
    ending = [l[2:].strip()[:240] for l in (me.group(1).splitlines() if me else []) if l.startswith('- ')]
    return {'steps': rows, 'open_gaps': open_gaps(text), 'ending_expansion': ending,
            'tag_kinds': {k: sum(1 for v in tag_kind.values() if v == k) for k in ('front matter', 'proposed (raw)', 'mention')}, 'status': status.strip(),
            'tagged_beats': len(tags), 'firm_beats': sum(1 for b, (ns, f) in asg.items() if f),
            'source': {'file': 'plans/context/HADI_ARC_20261211-1635.md (ARC table) + beat front matter arc:', 'link': link + 'HADI_ARC_20261211-1635.md',
                       'read_at': now_hm,
                       'rule': "Beats go to an ARC step by their own 'arc:' tag, else by the ARC file's beat range; where the file says '?' the beats are SHARED by the neighbouring steps until Context tags them. Scores = the one scorer (completeness.score_beat)."}}
