#!/usr/bin/env python3
"""Video tree panel (Hadi, 2026-12-11 15:51): units → collections (4–6 beats, = fragment files) → beats,
each with completeness from its context file, a link to that file, and a synced-with-public-repo check.

Sources (read at run time, nothing typed):
  units      : live root JSON `units` (id, name, start, end) on muse/section-zero-polish
  beat times : plans/.sz_jobs_base/jobs/P062-full-video/final_script.json (`start`); beat → unit by start time;
               beats with no start (new ending B108/B109) join the last timed unit
  collection : beat number → b001-005 … (suffix beats join their number's group, so groups grow to 6+)
  context    : plans/context/<BEAT>.md (body sections + cited pass ids) and plans/context/<coll>.style.md
  sync       : local file git-blob sha == blob sha at section-zero/jobs/plans/context/<file> on muse/sz-jobs
Completeness = the 11 requirement rows Hadi set 2026-12-11 12:47 (+ plan-ready shown separately):
  clock, cut every 0.5 s (EVENTS), our frames (P), live sync (STABLE), ChatGPT files (PICTURE/PROPOSED from W/CODE),
  Hadi words, style, concepts, audio/pulses, assets, hand-off. A row counts when the beat file has that section
  with at least one non-empty line, or cites a pass of that family (CLK-, CTX-C-, CTX-P-, …). Style counts when the
  collection's style sheet exists. Score = rows present / 11.
"""
import os, re, glob, json, hashlib

REQ = [  # key, label, section headings, pass-family regex
    ('clock',    'Clock',         ['CLOCK'],                      r'\bCLK-'),
    ('cut',      'Cut 0.5 s',     ['EVENTS'],                     r'\bCTX-C-'),
    ('frames',   'Our frames',    ['FRAMES', 'OUR FRAMES'],       r'\bCTX-P-'),
    ('live',     'Live sync',     ['STABLE'],                     r'\bCTX-L-'),
    ('chatgpt',  'ChatGPT files', ['PICTURE', 'PROPOSED'],        r'\bCTX-(W2?|CODE)-'),
    ('hadi',     'Hadi words',    ['HADI'],                       r'\bCTX-(H2?|DOC)-'),
    ('style',    'Style',         ['STYLE'],                      r'\bSTYLE-'),
    ('concepts', 'Concepts',      ['CONCEPTS'],                   r'\bCPT-'),
    ('audio',    'Audio',         ['AUDIO', 'AUD', 'PULSES'],     r'\bCTX-AUD-'),
    ('assets',   'Assets',        ['ASSETS', 'ASSET'],            r'\bCTX-ASSET-'),
    ('handoff',  'Hand-off',      ['HANDOFF', 'HAND-OFF'],        r'\bCTX-HAND-'),
]
LINK = 'https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/'
PRE = 'section-zero/jobs/plans/context/'

def blob_sha(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def sections(body):
    out = {}
    for m in re.finditer(r'^## ([^\n]*)\n(.*?)(?=^## |\Z)', body, re.S | re.M):
        name = re.split(r'[\s(—]', m.group(1).strip().upper().replace('HAND-OFF', 'HANDOFF'), 1)[0]
        if any(l.strip() and not re.match(r'^\|?\s*-{3}', l) for l in m.group(2).splitlines()):
            out[name] = out.get(name, 0) + len(m.group(2))
    return out

def coll_of(beat):
    n = int(re.match(r'B(\d+)', beat).group(1)); lo = (n - 1) // 5 * 5 + 1
    return f'b{lo:03d}-{lo + 4:03d}'

def build(ctx_dir, root_json, final_script, remote_tree, now_hm):
    units = [u for u in root_json.get('units', []) if u.get('start') is not None]
    tree_ok = remote_tree is not None
    beats_out = {}
    order = []
    last_unit = units[-1]['id'] if units else None
    for b in final_script:
        bid = b['id']; s = b.get('start')
        uid = next((u['id'] for u in units if s is not None and u['start'] <= s < u['end']), None) or last_unit
        p = os.path.join(ctx_dir, bid + '.md')
        d = {'id': bid, 'unit': uid, 'collection': coll_of(bid), 'start': s, 'text': (b.get('text') or '')[:160],
             'file': bid + '.md', 'link': LINK + bid + '.md'}
        if not os.path.exists(p):
            d.update({'exists': False, 'rows': {k: False for k, *_ in REQ}, 'score': 0, 'synced': None if not tree_ok else False})
        else:
            raw = open(p, 'rb').read(); t = raw.decode('utf-8', 'replace')
            m = re.match(r'^---\n(.*?)\n---\n', t, re.S); fm = m.group(1) if m else ''; body = t[m.end():] if m else t
            sec = sections(body)
            rows = {}
            for k, _, heads, rx in REQ:
                rows[k] = any(h in sec for h in heads) or bool(re.search(rx, body))
            rows['style'] = rows['style'] or os.path.exists(os.path.join(ctx_dir, coll_of(bid) + '.style.md'))
            g = lambda k: (re.search(rf'^{k}:\s*"?([^"\n]*)', fm, re.M) or [None, None])[1]
            pr = (g('plan_ready') or 'no').strip().lower().startswith('yes')
            d.update({'exists': True, 'rows': rows, 'score': round(sum(rows.values()) / len(REQ), 2), 'plan_ready': pr,
                      'passes_done': int(g('passes_done') or 0), 'gaps_open': int(g('gaps_open') or 0),
                      'updated': g('updated'), 'bytes': len(raw),
                      'synced': None if not tree_ok else remote_tree.get(PRE + bid + '.md') == blob_sha(raw)})
        beats_out[bid] = d; order.append(bid)
    def agg(ids):
        bs = [beats_out[i] for i in ids]
        syn = [b['synced'] for b in bs]
        return {'beats': len(bs), 'score': round(sum(b['score'] for b in bs) / len(bs), 2) if bs else 0,
                'plan_ready': sum(1 for b in bs if b.get('plan_ready')),
                'rows': {k: sum(1 for b in bs if b['rows'][k]) for k, *_ in REQ},
                'synced': None if any(s is None for s in syn) else sum(1 for s in syn if s)}
    colls = {}
    for bid in order:
        colls.setdefault((beats_out[bid]['unit'], beats_out[bid]['collection']), []).append(bid)
    unit_rows = []
    for u in root_json.get('units', []):
        cl = []
        for (uid, cid), ids in colls.items():
            if uid != u['id']: continue
            sp = os.path.join(ctx_dir, cid + '.style.md')
            style = None
            if os.path.exists(sp):
                raw = open(sp, 'rb').read()
                style = {'file': cid + '.style.md', 'link': LINK + cid + '.style.md',
                         'synced': None if not tree_ok else remote_tree.get(PRE + cid + '.style.md') == blob_sha(raw)}
            cl.append({'id': cid, **agg(ids), 'style': style, 'beat_list': [beats_out[i] for i in ids]})
        ids = [i for c in cl for i in [b['id'] for b in c['beat_list']]]
        unit_rows.append({'id': u['id'], 'name': u.get('name'), 'start': u.get('start'), 'end': u.get('end'),
                          'built': bool(u.get('beats')), **(agg(ids) if ids else {'beats': 0, 'score': 0, 'plan_ready': 0, 'synced': None, 'rows': {}}),
                          'collections': cl})
    allb = list(beats_out)
    return {'units': unit_rows, 'video': agg(allb), 'requirements': [{'key': k, 'label': l} for k, l, *_ in REQ],
            'sync_branch': 'muse/sz-jobs', 'sync_checked': tree_ok,
            'source': {'file': 'root JSON units (muse/section-zero-polish) + final_script.json + plans/context/B*.md + muse/sz-jobs tree',
                       'read_at': now_hm,
                       'rule': "completeness = Hadi's 11 requirement rows (12:47); synced = same bytes as muse/sz-jobs"}}
