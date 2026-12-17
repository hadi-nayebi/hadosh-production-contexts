#!/usr/bin/env python3
"""pipeline_board.py -- the two-flow pipeline board with follow-ons (Hadi 2026-12-16 04:08/04:10, D25).

Hadi 04:10: "always have a list of jobs that you are testing [and] a list of jobs that are
graduated and working until there is no more work ... start with the most important layers
building the context and as it becomes ready other parts can start."

Companion to core/jobs/pipeline.py (Noema, queueR186 c009d8aca): that script lists the three
lists; this one adds what it does not compute -- per-side round state + next mint owed,
production buckets with version-mismatch blocking, follow-ons (needs_mint), NEXT-TO-TEST ranked
by real unlock counts with the four-condition test, and the lane TLDR/resp pairing gate.
Proposed to merge into pipeline.py once both leads agree (one board, not two).

Reads instance + type files (read-only, stdlib only) and writes plan/PIPELINE_BOARD.md with:
  1. TESTING        types with test instances, not graduated: stars, round state per side, next mint owed
  2. GRADUATED      graduated types at their graduated version: production instance buckets
                    + follow-ons (which downstream instances each DONE production output unlocks,
                    and which are not minted yet = needs_mint)
  3. NEXT-TO-TEST   candidate types ranked by unlock value (real instances opened now), layer tiebreak
  4. UNPAIRED       lane TLDRs in hq/lane_tldr/<Lane>/ with no paired -resp file

Usage (cwd anywhere):
  python3 core/jobs/pipeline_board.py                   # read working tree, write plan/PIPELINE_BOARD.md
  python3 core/jobs/pipeline_board.py --root <extracted fresh-git plans dir> --sha <git sha>
  python3 core/jobs/pipeline_board.py --check-pairs [--grace 10]   # gate: exit 1 if any unpaired TLDR
  python3 core/jobs/pipeline_board.py --selftest        # planted tree, prints PASS n/n
  --stdout   print the board instead of writing it;  --out <path> write elsewhere

Never executes anything from --root; it only reads files there.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(os.path.dirname(HERE))          # .../plans
TZ_NAME = 'America/New_York'
OUT_NAME = 'PIPELINE_BOARD.md'

# ---------------------------------------------------------------------------------------------
# Overrides (empty unless the star ledger cannot say). Each entry names its source.
# GRADUATED_OVERRIDE: {type: (graduated_version, source)} -- used only when star_ledger.json has
# no entry for the type.
GRADUATED_OVERRIDE = {}
# CANONICAL_SOURCES: DONE test instances whose output is the canonical production input for a
# scope (their follow-ons are counted like a DONE production instance's).
CANONICAL_SOURCES = {
    'PDF-SEGMENT-U9-ravi-R6': 'COMMON brief 04:10 "Unit 9 canonical = PDF-SEGMENT-U9-ravi-R6"; '
                              'CONTEXT U9S2-S5 PROD objectives cite the U9 graduated output',
}
# Approved units with no APPROVED.md file in context/units/unit-NN (source: MEMORY.md
# "Units 1-5 PDFs are approved 100%"; units 02-05 carry APPROVED.md).
APPROVED_UNIT_OVERRIDE = {'unit-01': 'MEMORY.md "Units 1-5 PDFs are approved 100%" (no APPROVED.md in unit-01)'}

# Follow-on edges among production types (downstream minted per derived scope).
# SEGMENT done -> CONTEXT per segment of its segments.json; CONTEXT done -> DRAFT same segment;
# DRAFT done -> PANEL-IMAGE per panel of that segment. needs_mint only once downstream graduated.
EDGES = [('PDF-SEGMENT', 'PDF-SEG-CONTEXT', 'segment'),
         ('PDF-SEG-CONTEXT', 'PDF-SEG-DRAFT', 'same'),
         ('PDF-SEG-DRAFT', 'PDF-PANEL-IMAGE', 'panel')]

# Layer order for the NEXT-TO-TEST tiebreak (Hadi 04:10: most important layers first).
LAYER_OF_FLOW = {'transcript': 1, 'conversation->standards': 1, 'transcript->PDF': 1,
                 'ops': 1, 'review': 1,          # serve every layer; ranked with the upstream layer
                 'assets+PDF->JSON': 2, 'assets->JSON': 2,
                 'PDF->assets': 3, 'transcript->assets': 3, 'assets->assets': 3,
                 'JSON->live': 4, 'A/B': 4}
LAYER_NAME = {1: 'transcript/context/PDF', 2: 'JSON', 3: 'assets', 4: 'delivery'}

# NEXT-TO-TEST seed, from plan/MORE_TESTS_0359.md (line refs). Four-condition result as scanned
# there: (1) lane can pick, (2) real input in git, (3) check runs, (4) both sides can run the same
# input without writing the same file. Condition 2 is recomputed from git (count>0).
CANDIDATES = [
    # type, source line, counter, cond1, cond3, cond4, blocker[, requires: type that needs a DONE instance for cond 2]
    ('OPS-INSTANCE-CREATE', 'MORE_TESTS_0359.md:11', 'needs_mint', True, False, False,
     'engine only flips existing PENDING/HELD (jobs.py:316) so mints are judgement [L:engine]; both sides would mint the same instance'),
    ('REV-ROW', 'MORE_TESTS_0359.md:12', 'submitted', False, True, False,
     'no reviewer-role lane cron; verdict path plans/hq/reviews/<id>-verdict.md same for both sides [L:fm]'),
    ('REV-GATE-BUILD', 'MORE_TESTS_0359.md:13', 'fixed0', True, True, False,
     'needs >=2 LESSONS ids for one class (only RAVI_MISTAKES 269); both sides edit the same tool file'),
    ('ASSET-PLAN', 'MORE_TESTS_0359.md:14', 'approved_units', False, True, True,
     'lead role (no lane picks it); needs a PDF-STAMP80 DONE instance (U1-5 approvals never recorded as stamps)', 'PDF-STAMP80'),
    ('PDF-STAMP80', 'MORE_TESTS_0359.md:19', 'approved_units', False, True, True,
     'lead job with Hadi-Ref: record Hadi\'s existing U1-5 approvals as stamp instances (root blocker 2)'),
    ('SCHEMA-DIAGNOSE', 'MORE_TESTS_0359.md:15', 'fixed1', False, True, True,
     'lead role; real symptom: compartments 01-03,05-14 hand-made, 04 missing'),
    ('PDF-ASSEMBLE', 'MORE_TESTS_0359.md:20', 'assemble_units', True, True, True,
     'needs SEG-IMAGE DONE for every segment of one unit'),
    ('ASSET producers (IMG/MG/BL/AUD, per panel)', 'MORE_TESTS_0359.md:19', 'approved_panels', True, True, True,
     'need an ASSET-PLAN DONE (itself behind PDF-STAMP80/FINAL100, root blocker 2); count is the panels those plans would open', 'ASSET-PLAN'),
]
# In-test ungraduated types that also get an unlock count (their graduation opens these now).
INTEST_COUNTERS = {'PDF-SEG-IMAGE': 'segimage_ready', 'PDF-PANEL-IMAGE': 'panel_ready'}

PROD_BUCKETS = [('waiting', {'CLAIMABLE'}), ('running', {'CLAIMED', 'RUNNING'}),
                ('submitted', {'SUBMITTED'}), ('done', {'DONE'}),
                ('blocked', {'HELD', 'BLOCKED', 'PENDING', 'PLANNED'}), ('escalated', {'ESCALATED'}),
                ('rejected/invalidated', {'REJECTED', 'INVALIDATED', 'FAILED'})]
DEAD = {'INVALIDATED', 'REJECTED', 'FAILED'}

NAME_RX = re.compile(r'^(?P<scope>U\d+(?:S\d+)?(?:P\d+)?)-(?P<side>ravi|noema)(?:-(?P<suffix>.+))?$')
TLDR_RX = re.compile(r'^(\d{8}-\d{4})\.md$')
RESP_RX = re.compile(r'^(\d{8}-\d{4})-resp\.md$')


# ------------------------------------------------------------------------------- readers
def front_matter(path):
    """Top-level `key: value` lines of the first front-matter block, plus history lines."""
    fm, hist = {}, []
    try:
        lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    except OSError:
        return fm, hist
    if not lines or lines[0].strip() != '---':
        return fm, hist
    in_hist = False
    for ln in lines[1:]:
        if ln.strip() == '---':
            break
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):\s?(.*)$', ln)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in '\'"':
                v = v[1:-1]
            fm.setdefault(k, v)
            in_hist = (k == 'history')
        elif in_hist and ln.startswith('- '):
            hist.append(ln[2:].strip())
        elif not ln.startswith((' ', '-')):
            in_hist = False
    return fm, hist


def _int(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


def load_types(root):
    types = {}
    jt = os.path.join(root, 'job_types')
    for g in sorted(os.listdir(jt)) if os.path.isdir(jt) else []:
        gd = os.path.join(jt, g)
        if g.startswith(('_', '.')) or not os.path.isdir(gd):
            continue
        for f in sorted(os.listdir(gd)):
            if not f.endswith('.md'):
                continue
            fm, _ = front_matter(os.path.join(gd, f))
            tid = fm.get('type_id')
            if tid and tid == f[:-3]:
                types[tid] = {'version': _int(fm.get('version')), 'info_flow': fm.get('info_flow', ''),
                              'group': g, 'lane': fm.get('default_lane', ''), 'role': fm.get('role', '')}
    return types


def load_instances(root, types):
    out = {}
    d = os.path.join(root, 'job_instances')
    if not os.path.isdir(d):
        return out
    tnames = sorted(types, key=len, reverse=True)
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'):
            continue
        iid = f[:-3]
        fm, hist = front_matter(os.path.join(d, f))
        t = fm.get('type_id') or next((x for x in tnames if iid.startswith(x + '-')), None)
        if not t or not iid.startswith(t + '-'):
            continue
        m = NAME_RX.match(iid[len(t) + 1:])
        if not m:
            continue
        suffix = m.group('suffix') or ''
        prod = fm.get('run_kind', '') == 'production' or re.search(r'(^|-)PROD($|-)', suffix) is not None
        out[iid] = {'id': iid, 'type': t, 'scope': m.group('scope'), 'side': m.group('side'),
                    'suffix': suffix, 'lifecycle': fm.get('lifecycle', '?') or '?',
                    'version': _int(fm.get('type_version') or fm.get('version')),
                    'prod': prod, 'minted': hist[0][:25] if hist else '',
                    'dir': os.path.join(d, iid)}
    return out


def load_ledger(root):
    p = os.path.join(root, 'job_types', '_plan_jobs', 'star_ledger.json')
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return {'jobs': [], 'totals': {}}


def campaign_stars(root):
    """Newest '### Status' block of plan/first-run-campaign-draft.md: short-name N/5 counts."""
    p = os.path.join(root, 'plan', 'first-run-campaign-draft.md')
    try:
        lines = open(p, encoding='utf-8').read().split('\n')
    except OSError:
        return {}, ''
    start = next((i for i, l in enumerate(lines) if l.startswith('### Status')), None)
    if start is None:
        return {}, ''
    block = []
    for l in lines[start + 1:]:
        if l.startswith('### '):
            break
        block.append(l)
    text = ' '.join(block)
    short = {'SEG-IMAGE': ['PDF-SEG-IMAGE'], 'PANEL-IMAGE': ['PDF-PANEL-IMAGE'], 'PANEL': ['PDF-PANEL-IMAGE'],
             'SEGMENT': ['PDF-SEGMENT'], 'CONTEXT': ['PDF-SEG-CONTEXT'], 'DRAFT': ['PDF-SEG-DRAFT'],
             'OPS pair': ['OPS-LANE-WAKEUP', 'OPS-LANE-RESPOND']}  # WAKEUP rename (D61): was OPS-LANE-TLDR
    res = {}
    for k in sorted(short, key=len, reverse=True):
        rx = r'(?<![A-Z-])' + re.escape(k) + r'\s+(\d)/5'
        for m in re.finditer(rx, text):
            for t in short[k]:
                res.setdefault(t, int(m.group(1)))
        text = re.sub(rx, ' ', text)
    return res, 'plan/first-run-campaign-draft.md:%d (%s)' % (start + 1, lines[start][4:].strip()[:40])


# ------------------------------------------------------------------------------- model
def graduation(ledger, instances):
    """{type: {'graduated', 'confirmation', 'stars', 'version' (graduated), ...}} from star_ledger.json."""
    g = {}
    for j in ledger.get('jobs', []):
        t = j.get('type')
        gv = None
        star_rounds = [r for r in j.get('rounds', []) if r.get('result') == 'star']
        if star_rounds:
            last = star_rounds[-1]
            vs = [instances[x]['version'] for x in (last.get('ravi'), last.get('noema'))
                  if x in instances and instances[x]['version'] is not None]
            gv = max(vs) if vs else None
        if gv is None and j.get('stars'):
            gv = _int(j['stars'][-1].get('version_ravi'))
        g[t] = {'graduated': bool(j.get('graduated')), 'confirmation': bool(j.get('confirmation')),
                'stars': len(j.get('stars', [])), 'version': gv, 'current': j.get('current_version'),
                'source': 'star_ledger.json graduated=%s confirmation=%s' % (
                    bool(j.get('graduated')), bool(j.get('confirmation')))}
    for t, (v, src) in GRADUATED_OVERRIDE.items():
        if t not in g:
            g[t] = {'graduated': True, 'confirmation': True, 'stars': 5, 'version': v, 'current': None,
                    'source': 'override: ' + src}
    return g


def round_key(inst):
    return (inst['scope'], re.sub(r'(-R)+$', '', inst['suffix']) if inst['suffix'] != 'R' else '')


def sort_key(inst):
    m = re.search(r'(\d+)', inst['suffix'] or '0')
    return (inst['minted'] or '', int(m.group(1)) if m else 0, inst['id'])


def testing_list(types, instances, grad, camp):
    rows = []
    tset = sorted({i['type'] for i in instances.values() if not i['prod']} |
                  {t for t, v in grad.items() if not v['graduated']})
    for t in tset:
        if grad.get(t, {}).get('graduated'):
            continue
        tests = [i for i in instances.values() if i['type'] == t and not i['prod']]
        live = [i for i in tests if i['lifecycle'] not in DEAD]
        side_state = {}
        for side in ('ravi', 'noema'):
            mine = sorted([i for i in live if i['side'] == side], key=sort_key)
            side_state[side] = '%s %s v%s' % (mine[-1]['id'], mine[-1]['lifecycle'], mine[-1]['version']) if mine else '-'
        stars = grad.get(t, {}).get('stars', 0)
        owed = '-'
        if live:
            newest = sorted(live, key=sort_key)[-1]
            rk = round_key(newest)
            group = [i for i in live if round_key(i) == rk]
            missing = {'ravi', 'noema'} - {i['side'] for i in group}
            if missing:
                owed = 'mint %s-%s-%s%s (round needs this side)' % (
                    t, rk[0], sorted(missing)[0], ('-' + rk[1]) if rk[1] else '')
            elif all(i['lifecycle'] == 'DONE' for i in group):
                if stars >= 5 and not grad.get(t, {}).get('confirmation'):
                    owed = 'confirmation round owed both sides (D19, own lane pairs, skill pinned)'
                elif stars >= 5:
                    owed = 'graduation check (5 stars + confirmation recorded)'
                else:
                    owed = 'round %s %s closed; next round mint owed both sides (fresh input)' % rk
            else:
                owed = 'none (round %s %s open)' % rk
        elif not tests:
            owed = 'runs are lane TLDR files (no job_instances); see UNPAIRED'
        cs = camp.get(t)
        rows.append({'type': t, 'version': types.get(t, {}).get('version'), 'stars': stars,
                     'campaign': cs if (cs is not None and cs != stars) else None,
                     'ravi': side_state['ravi'], 'noema': side_state['noema'], 'owed': owed,
                     'n_tests': len(tests)})
    return rows


def segments_of(inst):
    try:
        d = json.load(open(os.path.join(inst['dir'], 'segments.json')))
        return [(str(s.get('id')), [str(pp.get('id')) for pp in s.get('panels', [])]) for s in d.get('segments', [])]
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def unit_of(scope):
    return int(re.match(r'U(\d+)', scope).group(1))


def unit_segments(instances):
    """unit number -> (source instance id, [(seg id, [panel ids])]) from DONE production/canonical SEGMENT."""
    res = {}
    cands = [i for i in instances.values() if i['type'] == 'PDF-SEGMENT' and i['lifecycle'] == 'DONE'
             and (i['prod'] or i['id'] in CANONICAL_SOURCES)]
    for i in sorted(cands, key=lambda x: (x['side'] != 'ravi', x['id'])):
        segs = segments_of(i)
        if segs is not None and unit_of(i['scope']) not in res:
            res[unit_of(i['scope'])] = (i['id'], segs)
    return res


def covered(instances, t, scope):
    return [i for i in instances.values() if i['type'] == t and i['scope'] == scope and i['lifecycle'] not in DEAD]


def graduated_list(types, instances, grad):
    useg = unit_segments(instances)
    out = []
    for t in sorted(t for t, v in grad.items() if v['graduated']):
        gv = grad[t]['version']
        prods = [i for i in instances.values() if i['type'] == t and i['prod']]
        buckets = {b: [] for b, _ in PROD_BUCKETS}
        buckets['other'] = []
        for i in sorted(prods, key=lambda x: x['id']):
            lc = i['lifecycle']
            if lc not in DEAD and lc not in ('DONE', 'SUBMITTED') and gv is not None \
                    and i['version'] is not None and i['version'] != gv:
                buckets['blocked'].append('%s (version-mismatch v%s != graduated v%s; %s)' % (i['id'], i['version'], gv, lc))
                continue
            for b, s in PROD_BUCKETS:
                if lc in s:
                    buckets[b].append('%s (%s)' % (i['id'], lc) if b in ('blocked', 'rejected/invalidated') else i['id'])
                    break
            else:
                buckets['other'].append('%s (%s)' % (i['id'], lc))
        out.append({'type': t, 'gv': gv, 'current': types.get(t, {}).get('version'),
                    'source': grad[t]['source'], 'minted': len(prods), 'buckets': buckets})
    follow = []
    for up, down, mode in EDGES:
        down_grad = grad.get(down, {}).get('graduated', False)
        srcs = [i for i in instances.values() if i['type'] == up and i['lifecycle'] == 'DONE'
                and (i['prod'] or i['id'] in CANONICAL_SOURCES)]
        for s in sorted(srcs, key=lambda x: x['id']):
            u = unit_of(s['scope'])
            if mode == 'segment':
                segs = segments_of(s)
                if segs is None:
                    follow.append({'from': s['id'], 'down': down, 'scope': '?', 'state': 'segments.json unreadable'})
                    continue
                scopes = ['U%d%s' % (u, sid) for sid, _ in segs]
            elif mode == 'same':
                scopes = [s['scope']]
            else:
                seg = s['scope'][len('U%d' % u):]
                panels = next((pl for sid, pl in useg.get(u, (None, []))[1] if sid == seg), None)
                if panels is None:
                    follow.append({'from': s['id'], 'down': down, 'scope': s['scope'] + 'P?',
                                   'state': 'no canonical segments.json for unit %d' % u})
                    continue
                scopes = [s['scope'] + p for p in panels]
            for sc in scopes:
                cov = covered(instances, down, sc)
                if cov:
                    state = 'minted: ' + ', '.join('%s %s' % (c['id'], c['lifecycle']) for c in sorted(cov, key=lambda x: x['id']))
                elif not down_grad:
                    state = 'waits %s graduation' % down
                else:
                    state = 'needs_mint'
                follow.append({'from': s['id'], 'down': down, 'scope': sc, 'state': state})
    return out, follow, useg


def approved_units(root):
    d = os.path.join(root, 'context', 'units')
    res = {}
    for u in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not re.match(r'^unit-\d\d$', u):
            continue
        ap = os.path.join(d, u, 'APPROVED.md')
        if os.path.isfile(ap):
            m = re.search(r'(\d+)\s+panels', open(ap, encoding='utf-8', errors='replace').read())
            res[u] = (int(m.group(1)) if m else None, '%s/APPROVED.md' % u)
        elif u in APPROVED_UNIT_OVERRIDE:
            try:
                panels = len(json.load(open(os.path.join(d, u, 'panel_list.json'))).get('panels', []))
            except (OSError, ValueError, AttributeError):
                panels = None
            res[u] = (panels, APPROVED_UNIT_OVERRIDE[u] + '; panels from %s/panel_list.json' % u)
    return res


def next_to_test(types, instances, grad, follow, useg, root, testing):
    def done_png(scope):
        return any(i['lifecycle'] == 'DONE' and os.path.isdir(i['dir'])
                   and any(f.endswith('.png') for f in os.listdir(i['dir']))
                   for i in covered(instances, 'PDF-PANEL-IMAGE', scope))
    seg_ready, seg_open = [], []
    for u, (_, segs) in sorted(useg.items()):
        for sid, pl in segs:
            sc = 'U%d%s' % (u, sid)
            if pl and all(done_png(sc + p) for p in pl):
                (seg_open if covered(instances, 'PDF-SEG-IMAGE', sc) else seg_ready).append(sc)
    draft_done = sorted({i['scope'] for i in instances.values() if i['type'] == 'PDF-SEG-DRAFT' and i['lifecycle'] == 'DONE'})
    panel_ready = []
    for sc in draft_done:
        u = unit_of(sc)
        pl = next((p for sid, p in useg.get(u, (None, []))[1] if 'U%d%s' % (u, sid) == sc), [])
        panel_ready += [sc + p for p in pl if not covered(instances, 'PDF-PANEL-IMAGE', sc + p)]
    assemble = [u for u, (_, segs) in useg.items() if segs and all(
        any(i['lifecycle'] == 'DONE' for i in covered(instances, 'PDF-SEG-IMAGE', 'U%d%s' % (u, sid))) for sid, _ in segs)]
    appr = approved_units(root)
    counters = {
        'needs_mint': (sum(1 for f in follow if f['state'] == 'needs_mint'), 'follow-on needs_mint rows (section 2)'),
        'submitted': (sum(1 for i in instances.values() if i['lifecycle'] == 'SUBMITTED'), 'SUBMITTED instances awaiting a verdict'),
        'fixed0': (0, 'no class with >=2 lesson ids (MORE_TESTS_0359.md:13)'),
        'fixed1': (1, 'one schema decision'),
        'approved_units': (len(appr), 'approved units: ' + ', '.join(sorted(appr))),
        'approved_panels': (sum(p or 0 for p, _ in appr.values()),
                            'panel counts from APPROVED.md "N panels" (unit-05 includes 26 TARGET panels) / unit-01 panel_list.json: ' + ', '.join('%s=%s' % (u, appr[u][0]) for u in sorted(appr))),
        'assemble_units': (len(assemble), 'units with SEG-IMAGE DONE on every segment: ' + (', '.join('U%d' % u for u in sorted(assemble)) or 'none')),
        'segimage_ready': (len(seg_ready), 'segments with every panel PNG DONE and no SEG-IMAGE instance: ' + (', '.join(seg_ready) or 'none')
                           + ('; already minted: ' + ', '.join(seg_open) if seg_open else '')),
        'panel_ready': (len(panel_ready), 'panels of DRAFT-DONE segments with no PANEL-IMAGE instance: ' + (', '.join(panel_ready[:40]) or 'none')
                        + (' ...' if len(panel_ready) > 40 else '')),
    }
    rows = []
    in_test = {r['type'] for r in testing}
    for t, ctr in INTEST_COUNTERS.items():
        if grad.get(t, {}).get('graduated'):
            continue
        n, how = counters[ctr]
        rows.append({'type': t + (' (in test)' if t in in_test else ''), 'count': n, 'how': how,
                     'layer': LAYER_OF_FLOW.get(types.get(t, {}).get('info_flow', ''), 9),
                     'flow': types.get(t, {}).get('info_flow', ''),
                     'cond': '1Y 2%s 3Y 4Y' % ('Y' if n else 'N'), 'pass': bool(n),
                     'blocker': 'in test: graduate it (stars %s/5)' % grad.get(t, {}).get('stars', 0), 'src': 'star_ledger.json'})
    for cand in CANDIDATES:
        t, src, ctr, c1, c3, c4, blocker = cand[:7]
        req = cand[7] if len(cand) > 7 else None
        n, how = counters[ctr]
        flow = types.get(t, {}).get('info_flow', 'PDF->assets' if t.startswith('ASSET') else '')
        c2 = n > 0 and (req is None or any(i['type'] == req and i['lifecycle'] == 'DONE' for i in instances.values()))
        if req:
            how += '; cond 2 also needs a DONE %s instance (%s)' % (req, 'present' if c2 else 'none in git')
        rows.append({'type': t, 'count': n, 'how': how, 'layer': LAYER_OF_FLOW.get(flow, 9), 'flow': flow,
                     'cond': '1%s 2%s 3%s 4%s' % tuple('Y' if c else 'N' for c in (c1, c2, c3, c4)),
                     'pass': all((c1, c2, c3, c4)), 'blocker': blocker, 'src': src})
    rows.sort(key=lambda r: (-r['count'], r['layer'], r['type']))
    return rows


def now_local():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo(TZ_NAME)).replace(tzinfo=None)
    except Exception:
        return dt.datetime.now()


def unpaired(root, grace_min=10, since='20261216-0000', now=None):
    """Lane TLDR files (YYYYMMDD-HHMM.md, local EST stamp) without YYYYMMDD-HHMM-resp.md.
    TLDRs younger than grace_min are 'pending' (response not due yet), not unpaired."""
    now = now or now_local()
    d = os.path.join(root, 'hq', 'lane_tldr')
    dw = os.path.join(root, 'hq', 'lane_wakeup')  # WAKEUP rename: both dirs, merged per lane (Hadi 22:19-22:22)
    res = {}
    lanes = set(os.listdir(d)) if os.path.isdir(d) else set()
    lanes |= set(os.listdir(dw)) if os.path.isdir(dw) else set()
    for lane in sorted(lanes):
        lds = [x for x in (os.path.join(d, lane), os.path.join(dw, lane)) if os.path.isdir(x)]
        if not lds:
            continue
        files = set().union(*(os.listdir(x) for x in lds))
        tl = sorted(m.group(1) for m in (TLDR_RX.match(f) for f in files) if m)
        rs = {m.group(1) for m in (RESP_RX.match(f) for f in files) if m}
        un, pend = [], []
        for stamp in tl:
            if stamp in rs:
                continue
            try:
                age = (now - dt.datetime.strptime(stamp, '%Y%m%d-%H%M')).total_seconds() / 60
            except ValueError:
                age = 1e9
            (pend if age < grace_min else un).append(stamp)
        res[lane] = {'tldr': len(tl), 'paired': sum(1 for s in tl if s in rs), 'unpaired': un, 'pending': pend,
                     'unpaired_since': [s for s in un if s >= since], 'orphan_resp': sorted(rs - set(tl))}
    return res


# ------------------------------------------------------------------------------- render
def render(root, sha, stamp, grace):
    types = load_types(root)
    instances = load_instances(root, types)
    ledger = load_ledger(root)
    grad = graduation(ledger, instances)
    camp, camp_src = campaign_stars(root)
    testing = testing_list(types, instances, grad, camp)
    gl, follow, useg = graduated_list(types, instances, grad)
    ntt = next_to_test(types, instances, grad, follow, useg, root, testing)
    up = unpaired(root, grace)
    tot = ledger.get('totals', {})
    L = []
    w = L.append
    w('# PIPELINE BOARD — testing + graduated + follow-ons (generated by core/jobs/pipeline_board.py, do not hand-edit)')
    w('')
    w('State: git %s · generated %s · source %s · star_ledger.json generated %s (git_ref %s): %s stars, %s/%s graduated.' % (
        sha or 'working-tree', stamp, 'fresh-git extract (read-only)' if sha else 'working tree',
        ledger.get('generated', '?'), ledger.get('git_ref', '?'), tot.get('stars', '?'), tot.get('graduated', '?'), tot.get('total_jobs', '?')))
    w('Rule (Hadi 2026-12-16 04:08/04:10, D25): always a TESTING list and a GRADUATED list; graduated work runs until there is no more; NEXT-TO-TEST ranked by real instances its graduation opens now, upstream layers first. Companion to plan/PIPELINE.md (core/jobs/pipeline.py, Noema c009d8aca); merge proposed.')
    w('')
    w('## 1. TESTING (%d types)' % len(testing))
    w('| Type | v | Stars (ledger) | Ravi newest test | Noema newest test | Next mint owed |')
    w('|---|---|---|---|---|---|')
    for r in testing:
        st = '%d/5' % r['stars'] + (' (campaign draft %d/5, %s)' % (r['campaign'], camp_src) if r['campaign'] is not None else '')
        w('| %s | %s | %s | %s | %s | %s |' % (r['type'], r['version'], st, r['ravi'], r['noema'], r['owed']))
    w('')
    w('## 2. GRADUATED (%d types)' % len(gl))
    for g in gl:
        b = g['buckets']
        w('### %s — graduated v%s (type file now v%s) · %s' % (g['type'], g['gv'], g['current'], g['source']))
        w('Production: minted %d · waiting %d · running %d · submitted %d · done %d · blocked %d · escalated %d · rejected/invalidated %d%s' % (
            g['minted'], len(b['waiting']), len(b['running']), len(b['submitted']), len(b['done']), len(b['blocked']),
            len(b['escalated']), len(b['rejected/invalidated']), (' · other %d' % len(b['other'])) if b['other'] else ''))
        if g['current'] is not None and g['gv'] is not None and g['current'] != g['gv']:
            w('- **Type moved past its graduated version (v%s -> v%s): open production at v%s is blocked until re-confirmed, or mint at v%s.**' % (
                g['gv'], g['current'], g['current'], g['gv']))
        for k, _ in PROD_BUCKETS + [('other', None)]:
            if b[k]:
                w('- %s: %s' % (k, ', '.join(b[k])))
        w('')
    nm = [f for f in follow if f['state'] == 'needs_mint']
    n_minted = sum(1 for f in follow if f['state'].startswith('minted'))
    n_wait = sum(1 for f in follow if f['state'].startswith('waits'))
    w('### Follow-ons (%d derived: %d needs_mint · %d minted · %d wait downstream graduation · %d other)' % (
        len(follow), len(nm), n_minted, n_wait, len(follow) - len(nm) - n_minted - n_wait))
    w('Edges: SEGMENT DONE -> CONTEXT per segment (its segments.json); CONTEXT DONE -> DRAFT same segment; DRAFT DONE -> PANEL-IMAGE per panel; needs_mint only once the downstream type is graduated. "minted" = any non-dead instance on that scope (test or production). Sources: DONE production instances + canonical %s.' % (
        '; '.join('%s (%s)' % (k, v) for k, v in CANONICAL_SOURCES.items())))
    w('')
    w('needs_mint (%d):' % len(nm))
    for down in sorted({f['down'] for f in nm}):
        sc = [f for f in nm if f['down'] == down]
        w('- %s ×%d: %s' % (down, len(sc), ', '.join('%s (from %s)' % (f['scope'], f['from']) for f in sc)))
    if not nm:
        w('- none')
    w('')
    w('| From (DONE) | Downstream | Scope | State |')
    w('|---|---|---|---|')
    for f in follow:
        w('| %s | %s | %s | %s |' % (f['from'], f['down'], f['scope'], f['state']))
    w('')
    w('## 3. NEXT-TO-TEST (%d candidates, ranked by unlock value, then layer upstream-first)' % len(ntt))
    w('Seed: plan/MORE_TESTS_0359.md. Four-condition test: 1 a running lane can pick it · 2 real input in git now (recomputed: count>0) · 3 its check runs · 4 both sides run the same input without writing the same file.')
    w('')
    w('| # | Type | Unlocks now | Layer | 4-cond | All pass | Blocker | Source | How counted |')
    w('|---|---|---|---|---|---|---|---|---|')
    for n, r in enumerate(ntt, 1):
        w('| %d | %s | %d | %s | %s | %s | %s | %s | %s |' % (n, r['type'], r['count'], '%s (%s)' % (LAYER_NAME.get(r['layer'], '?'), r.get('flow') or '?'),
                                                           r['cond'], 'yes' if r['pass'] else 'no', r['blocker'], r['src'], r['how']))
    w('')
    tu = sum(len(v['unpaired']) for v in up.values())
    w('## 4. UNPAIRED lane TLDRs (%d unpaired; grace %d min for the newest; `YYYYMMDD-HHMM.md` pairs with `YYYYMMDD-HHMM-resp.md`)' % (tu, grace))
    w('| Lane | TLDRs | Paired | Unpaired | Pending (<grace) | Unpaired since 2026-12-16 00:00 | Orphan resp |')
    w('|---|---|---|---|---|---|---|')
    for lane, v in up.items():
        w('| %s | %d | %d | %d | %s | %s | %s |' % (lane, v['tldr'], v['paired'], len(v['unpaired']), ', '.join(v['pending']) or '-',
                                                 ', '.join(v['unpaired_since']) or '-', ', '.join(v['orphan_resp']) or '-'))
    w('')
    summary = {'testing': len(testing), 'graduated': len(gl), 'needs_mint': len(nm), 'follow': len(follow),
               'next': len(ntt), 'unpaired': tu, 'up': up, 'gl': gl, 'testing_rows': testing, 'ntt': ntt, 'follow_rows': follow}
    return '\n'.join(L) + '\n', summary


def gate_rc(summary):
    return 1 if summary['unpaired'] else 0


# ------------------------------------------------------------------------------- selftest
def selftest():
    global now_local
    st = os.path.expanduser('~/workspace/scratch/pipe10/st')
    shutil.rmtree(st, ignore_errors=True)

    def wr(rel, txt):
        p = os.path.join(st, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(txt)

    def tfile(t, v):
        wr('job_types/pdf/%s.md' % t, '---\ntype_id: %s\nversion: %d\ninfo_flow: "transcript->PDF"\n---\n' % (t, v))

    def inst(iid, t, v, lc, kind=''):
        wr('job_instances/%s.md' % iid, '---\ntype_id: %s\ntype_version: %d\nlifecycle: %s\nrun_kind: %s\nhistory:\n'
           '- 2026-12-16T01:00:00+00:00 PLANNED->PENDING minted\n---\n' % (t, v, lc, kind))
    for t, v in (('PDF-SEGMENT', 3), ('PDF-SEG-CONTEXT', 3), ('PDF-SEG-DRAFT', 1), ('PDF-PANEL-IMAGE', 1), ('PDF-SEG-IMAGE', 1)):
        tfile(t, v)
    ledger = {'generated': 'selftest', 'git_ref': 'st', 'totals': {'stars': 12, 'graduated': 2, 'total_jobs': 100}, 'jobs': [
        {'type': 'PDF-SEGMENT', 'graduated': True, 'confirmation': True, 'current_version': 3,
         'rounds': [{'ravi': 'PDF-SEGMENT-U1-ravi-R1', 'noema': 'PDF-SEGMENT-U1-noema-R1', 'result': 'star'}], 'stars': [{}] * 5},
        {'type': 'PDF-SEG-CONTEXT', 'graduated': True, 'confirmation': True, 'current_version': 3,
         'rounds': [{'ravi': 'PDF-SEG-CONTEXT-U1S1-ravi-R1', 'noema': 'PDF-SEG-CONTEXT-U1S1-noema-R1', 'result': 'star'}], 'stars': [{}] * 5},
        {'type': 'PDF-PANEL-IMAGE', 'graduated': False, 'confirmation': False, 'current_version': 1, 'rounds': [], 'stars': [{}] * 2}]}
    wr('job_types/_plan_jobs/star_ledger.json', json.dumps(ledger))
    inst('PDF-SEGMENT-U1-ravi-R1', 'PDF-SEGMENT', 3, 'DONE')
    inst('PDF-SEGMENT-U1-noema-R1', 'PDF-SEGMENT', 3, 'DONE')
    inst('PDF-SEG-CONTEXT-U1S1-ravi-R1', 'PDF-SEG-CONTEXT', 2, 'DONE')
    inst('PDF-SEG-CONTEXT-U1S1-noema-R1', 'PDF-SEG-CONTEXT', 2, 'DONE')
    inst('PDF-SEGMENT-U2-ravi-PROD', 'PDF-SEGMENT', 3, 'DONE', 'production')
    wr('job_instances/PDF-SEGMENT-U2-ravi-PROD/segments.json', json.dumps({'unit': 'unit-02', 'transcript_sha': 'x', 'segments': [
        {'id': 'S1', 'beats': [], 'panels': [{'id': 'P1'}], 'consolidations': []},
        {'id': 'S2', 'beats': [], 'panels': [{'id': 'P2'}, {'id': 'P3'}], 'consolidations': []}]}))
    inst('PDF-SEG-CONTEXT-U3S1-ravi-PROD', 'PDF-SEG-CONTEXT', 3, 'CLAIMABLE', 'production')   # graduated v2, type v3
    inst('PDF-PANEL-IMAGE-U1S1P1-ravi-R1', 'PDF-PANEL-IMAGE', 1, 'DONE')                      # round lacks noema side
    wr('hq/lane_tldr/Lane/20261216-0100.md', 'x')
    wr('hq/lane_tldr/Lane/20261216-0100-resp.md', 'x')
    wr('hq/lane_tldr/Lane/20261216-0110.md', 'x')                                               # planted unpaired
    wr('hq/lane_tldr/Lane/20261216-0158.md', 'x')                                               # inside grace
    wr('hq/lane_tldr/Lane/20261216-0110-xreview-noema.md', 'x')                                  # not a TLDR
    real_now = now_local
    now_local = lambda: dt.datetime(2026, 12, 16, 2, 0)
    try:
        md, s = render(st, 'selftest', '2026-12-16 02:00', 10)
    finally:
        now_local = real_now
    wr('plan/' + OUT_NAME, md)
    checks = []

    def case(label, cond):
        checks.append(bool(cond))
        print(('PASS ' if cond else 'FAIL ') + label)
    lane = s['up'].get('Lane', {})
    case('planted unpaired TLDR 20261216-0110 caught', lane.get('unpaired') == ['20261216-0110'])
    case('TLDR inside grace reads pending, not unpaired', lane.get('pending') == ['20261216-0158'])
    case('xreview file not counted as a TLDR', lane.get('tldr') == 3)
    nm = sorted(f['scope'] for f in s['follow_rows'] if f['state'] == 'needs_mint' and f['down'] == 'PDF-SEG-CONTEXT')
    case('DONE SEGMENT-PROD with 2 segments -> 2 CONTEXT needs_mint (U2S1, U2S2)', nm == ['U2S1', 'U2S2'])
    ctx = next(g for g in s['gl'] if g['type'] == 'PDF-SEG-CONTEXT')
    case('CLAIMABLE PROD at non-graduated version reads blocked (not waiting)', len(ctx['buckets']['blocked']) == 1
         and 'version-mismatch' in ctx['buckets']['blocked'][0] and not ctx['buckets']['waiting'])
    case('graduated version read from last star round instances (CONTEXT v2)', ctx['gv'] == 2)
    pr = next((r for r in s['testing_rows'] if r['type'] == 'PDF-PANEL-IMAGE'), None)
    case('TESTING: round missing a side owes that side a mint', pr is not None and pr['owed'].startswith('mint') and '-noema-' in pr['owed'])
    case('graduated type not listed in TESTING', not any(r['type'] == 'PDF-SEGMENT' for r in s['testing_rows']))
    case('--check-pairs gate exits nonzero on the planted unpaired TLDR', gate_rc(s) == 1)
    # watchdog1028: a missing/empty root rendered an empty board exit 0 (false
    # census), --out overwrote a job instance inside the root, an unwritable
    # --out tracebacked, and negative --grace was accepted on pristine code.
    case('missing root refused, no board written', main(['--root', os.path.join(st, 'NOPE'),
         '--out', os.path.join(st, 'plan', 'X.md')]) == 1
         and not os.path.exists(os.path.join(st, 'plan', 'X.md')))
    empty = os.path.join(st, 'empty'); os.makedirs(empty, exist_ok=True)
    case('root without job_instances/job_types refused', main(['--root', empty, '--stdout']) == 1)
    inst_p = os.path.join(st, 'job_instances', 'PDF-SEGMENT-U1-ravi-R1.md')
    before = open(inst_p).read()
    case('--out onto an instance inside root refused, instance intact',
         main(['--root', st, '--out', inst_p]) == 1 and open(inst_p).read() == before)
    link = os.path.join(st, 'plan', 'link.md')
    try: os.symlink(inst_p, link)
    except FileExistsError: pass
    case('--out symlink to an instance refused, instance intact',
         main(['--root', st, '--out', link]) == 1 and open(inst_p).read() == before)
    case('unwritable --out refused named, no traceback',
         main(['--root', st, '--out', os.path.join(os.path.dirname(st), 'no-dir1028', 'board.md')]) == 1)
    try:
        main(['--root', st, '--grace', '-5', '--check-pairs']); grace_rc = 0
    except SystemExit as e:
        grace_rc = e.code
    case('negative --grace is a usage refusal', grace_rc == 2)
    case('board path inside root still writable',
         main(['--root', st, '--out', os.path.join(st, 'plan', OUT_NAME)]) == 0)
    n = sum(checks)
    print(('PASS %d/%d' if n == len(checks) else 'FAIL %d/%d') % (n, len(checks)))
    return 0 if n == len(checks) else 1


def main(argv):
    ap = argparse.ArgumentParser(description='pipeline board (see module docstring)')
    ap.add_argument('--root', default=P)
    ap.add_argument('--sha', default='')
    ap.add_argument('--out', default=os.path.join(P, 'plan', OUT_NAME))
    ap.add_argument('--stdout', action='store_true')
    ap.add_argument('--grace', type=int, default=10)
    ap.add_argument('--check-pairs', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.grace < 0:
        ap.error('--grace must be >= 0')
    root = os.path.abspath(os.path.expanduser(a.root))
    # watchdog1028: never render a census from a root that is not a plans tree
    # (missing root read as 0 testing / 0 graduated, exit 0), and never let
    # --out destroy a source file inside the root -- the only writable path
    # in-tree is plan/PIPELINE_BOARD.md itself (symlinks resolved).
    if not os.path.isdir(root) or not all(
            os.path.isdir(os.path.join(root, d)) for d in ('job_instances', 'job_types')):
        print('refused: --root %s is not a plans tree (needs job_instances/ + job_types/)' % root)
        return 1
    if not a.stdout and not a.check_pairs:
        out_real = os.path.realpath(os.path.expanduser(a.out))
        board_real = os.path.realpath(os.path.join(root, 'plan', OUT_NAME))
        if out_real.startswith(os.path.realpath(root) + os.sep) and out_real != board_real:
            print('refused: --out %s is inside --root and is not plan/%s; '
                  'the board never overwrites a source file' % (a.out, OUT_NAME))
            return 1
    stamp = now_local().strftime('%Y-%m-%d %H:%M EST')
    md, s = render(root, a.sha, stamp, a.grace)
    if a.check_pairs:
        for lane, v in s['up'].items():
            print('%s: tldr %d paired %d unpaired %d pending %d%s' % (
                lane, v['tldr'], v['paired'], len(v['unpaired']), len(v['pending']),
                (' -> ' + ' '.join(v['unpaired'])) if v['unpaired'] else ''))
        return gate_rc(s)
    if a.stdout:
        sys.stdout.write(md)
    else:
        try:
            with open(a.out, 'w') as f:
                f.write(md)
        except OSError as e:
            print('refused: --out %s unwritable (%s)' % (a.out, e))
            return 1
        print('wrote %s: testing %d · graduated %d · follow-ons %d (needs_mint %d) · next-to-test %d · unpaired %d' % (
            a.out, s['testing'], s['graduated'], s['follow'], s['needs_mint'], s['next'], s['unpaired']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
