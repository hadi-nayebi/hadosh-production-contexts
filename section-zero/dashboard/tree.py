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
Scoring is ONE source (HQ decision 15:59, from Context ctx-20261211-1600): score_beat(path) from
plans/context/completeness.py. A row counts only on real content (clock = measured time, cut >=5 EVENTS
rows, concepts = C### id, Hadi = dated quote or 'none found', AUD/ASSET >=3 rows, HAND >=2, ...);
a heading alone NEVER counts. Rows can be None = not applicable (frames after B040, live after B039).
Score = met / applicable. This module only builds the hierarchy: groups > units > collections > beats,
links, and the sync check. Groups = the context units (17 since UNIT-ANCHOR-2303 2026-12-12 23:20) of plans/context/UNITS.md (completeness.py UNITS, since 2026-12-12 14:55).
"""
import os, re, glob, json, hashlib

REQ_LABEL = {}
import sys
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/plans/context'))
from completeness import score_beat, REQS, REQ_LABEL, UNITS, unit_of
# v65: score_beat + decisions re-scored 124 beat files per collect (tree 204s).
# Per-beat result cached by (beat file, completeness.py, decisions.py, CLOCK.md)
# mtimes — changed input = miss, never stale.
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panelcache as _PC
_CTXD = os.path.expanduser('~/workspace/section-zero/polish/plans/context')
_SCORE_EXTRA = (_CTXD + '/completeness.py', _CTXD + '/decisions.py', _CTXD + '/CLOCK.md')
def _score_cached(p):
    def _one():
        sc = score_beat(p)
        try:
            dc = _sd(p)
            dc = dc and {'rows': dc['rows'], 'score': dc['score'], 'arc_steps': dc.get('arc_steps', [])}
        except Exception:
            dc = None
        return {'rows': sc['rows'], 'score': sc['score'], 'plan_ready': sc['plan_ready'],
                'gaps_open': sc['gaps_open'], 'dec': dc}
    return _PC.cached('beatscore', _PC.file_key(p, _SCORE_EXTRA), _one)
REQ = [(k, REQ_LABEL[k], [], None) for k in REQS]
LINK = 'https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/context/'
PRE = 'section-zero/jobs/plans/context/'

def blob_sha(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def coll_of(beat):
    n = int(re.match(r'B(\d+)', beat).group(1)); lo = (n - 1) // 5 * 5 + 1
    return f'b{lo:03d}-{lo + 4:03d}'

try:
    from decisions import score_decisions as _sd, DKEYS as _DK, DLABEL as _DL
except Exception:
    _sd = None; _DK = []; _DL = {}

def build(ctx_dir, root_json, final_script, remote_tree, now_hm):
    # v130: audio compartments in live root have no 'id' (tree KeyError stale since 15:16)
    _raw_units = root_json.get('units', []) if isinstance(root_json, dict) else []
    for _i, _u in enumerate(_raw_units):
        if isinstance(_u, dict) and not _u.get('id'):
            _u['id'] = _u.get('unit') or _u.get('name') or ('U%02d' % (_i + 1))
    # v130: root lists U05-U10 twice (visual unit + audio compartment) -> tree 21 units
    _seen = {}
    for _u in _raw_units:
        if not isinstance(_u, dict): continue
        _k = _u['id']
        if _k not in _seen or (_u.get('start') is not None and _seen[_k].get('start') is None):
            _seen[_k] = _u
    _raw_units = list(_seen.values())
    units = [u for u in _raw_units if u.get('start') is not None and u.get('end') is not None]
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
            d.update({'exists': False, 'rows': {k: False for k in REQS}, 'score': 0, 'synced': None if not tree_ok else False})
        else:
            raw = open(p, 'rb').read()
            sc = _score_cached(p)
            dc = sc.get('dec')
            fm = dict(re.findall(r'^(\w+):\s*"?([^"\n]*)', raw.decode('utf-8', 'replace').split('---\n', 2)[1] if raw.decode('utf-8', 'replace').startswith('---') else '', re.M))
            d.update({'exists': True, 'rows': sc['rows'], 'score': sc['score'], 'plan_ready': sc['plan_ready'],
                      'passes_done': int(fm.get('passes_done') or 0), 'gaps_open': sc['gaps_open'],
                      'updated': fm.get('updated'), 'bytes': len(raw),
                      'synced': None if not tree_ok else remote_tree.get(PRE + bid + '.md') == blob_sha(raw),
                      'dec': dc})
        beats_out[bid] = d; order.append(bid)
    def agg(ids):
        bs = [beats_out[i] for i in ids]
        syn = [b['synced'] for b in bs]
        dsc = [b['dec']['score'] for b in bs if b.get('dec')]
        return {'dec_score': round(sum(dsc) / len(bs), 2) if bs and dsc else None,
                'dec_rows': {k: sum(1 for b in bs if (b.get('dec') or {}).get('rows', {}).get(k)) for k in _DK},
                'beats': len(bs), 'score': round(sum(b['score'] for b in bs) / len(bs), 2) if bs else 0,
                'plan_ready': sum(1 for b in bs if b.get('plan_ready')),
                'rows': {k: {'met': sum(1 for b in bs if b['rows'].get(k) is True), 'na': sum(1 for b in bs if b['rows'].get(k) is None)} for k in REQS},
                'synced': None if any(s is None for s in syn) else sum(1 for s in syn if s)}
    colls = {}
    for bid in order:
        colls.setdefault((beats_out[bid]['unit'], beats_out[bid]['collection']), []).append(bid)
    unit_rows = []
    for u in _raw_units:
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
                          'built': bool(u.get('beats') or u.get('compartment') or u.get('audio')), **(agg(ids) if ids else {'beats': 0, 'score': 0, 'plan_ready': 0, 'synced': None, 'rows': {}}),
                          'collections': cl})
    allb = list(beats_out)
    groups = []
    # v100: groups = unitmap units (UNITS.md + locked transcripts, locked order), not completeness number ranges
    # (completeness UNITS still had absorbed unit-08/09 and put B071/B076/B079/B081/B082 outside Unit 7).
    import unitmap as UM
    _um = UM.build()
    for u in _um['units']:
        gids = [b['id'] for b in u['beats'] if not b.get('hinge') and b['id'] in beats_out]
        ul = []
        for un in unit_rows:
            gb = [b for c in un['collections'] for b in c['beat_list'] if b['id'] in gids]
            if not gb: continue
            u2 = dict(un); u2['collections'] = []
            for c in un['collections']:
                cc = dict(c); cc['beat_list'] = [b for b in c['beat_list'] if b['id'] in gids]
                if cc['beat_list']: u2['collections'].append(cc)
            u2.update(agg([b['id'] for b in gb])); u2['beats'] = len(gb)
            ul.append(u2)
        groups.append({'id': f"U{u['n']}", 'name': u['title'], 'units': u['file'], 'state': u['state'], 'chips': u['chips'],
                       'first': gids[0] if gids else None, 'last': gids[-1] if gids else None,
                       **agg(gids), 'unit_list': ul})
    try:
        import arc as ARC
        arcl = ARC.build(beats_out, agg, coll_of, ctx_dir, LINK, now_hm)
    except Exception as e:
        arcl = {'error': f'arc: {e}'}
    return {'units': unit_rows, 'groups': groups, 'arc': arcl, 'video': agg(allb), 'requirements': [{'key': k, 'label': REQ_LABEL[k]} for k in REQS], 'decision_keys': [{'key': k, 'label': _DL[k]} for k in _DK],
            'sync_branch': 'muse/sz-jobs', 'sync_checked': tree_ok,
            'source': {'file': 'unitmap (UNITS.md + locked transcripts + BEAT_IDS) beats; root JSON film units; final_script.json start times only; plans/context/B*.md; muse/sz-jobs tree',
                       'read_at': now_hm,
                       'rule': "ONE scorer: completeness.score_beat (heading alone never counts; None = not applicable); synced = same bytes as muse/sz-jobs"}}
