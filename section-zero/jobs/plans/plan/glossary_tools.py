#!/usr/bin/env python3
"""One gap list = plan/glossary.json (Hadi 2026-12-16 14:29: two gap lists, glossary had no owner).

Commands
  fold-spec   fold plan/spec_gaps.json rules into glossary.json (idempotent): each rule maps to one
              concept (spec_rules += R-xx; concept status becomes the stricter of the two) or becomes
              a new concept. Never duplicates.
  set <Cid> <STATUS> "<evidence>"   change one concept's status (hourly refresh uses this).
  md          regenerate plan/GLOSSARY.md from glossary.json.
  count [--log]  print deviation = PARTIAL + DESCRIBED-ONLY; --log appends to history jsonl.
  chart       time-series line chart of deviation (+ stacked status composition) from history.
  pdf         rebuild the glossary PDF (charts -> .src/build.py -> render_audit.mjs).
  selftest    planted tests.
"""
import json, os, sys, collections, subprocess, datetime, shutil, tempfile, copy
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York')

P = os.path.expanduser('~/workspace/section-zero/polish/plans')
GJ = P + '/plan/glossary.json'
SG = P + '/plan/spec_gaps.json'
GOAL = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space')
HIST = GOAL + '/hidden_files/specgap/glossary_history.jsonl'
SRC = GOAL + '/files/section-zero-glossary/.src'
PDF = GOAL + '/files/section-zero-glossary/section-zero-glossary.pdf'
CHART_DIR = GOAL + '/files/dashboard'
RANK = {'N-A': -1, 'IMPLEMENTED': 0, 'PARTIAL': 1, 'DESCRIBED-ONLY': 2}
STATUSES = list(RANK)

# rule -> existing concept id, chosen by meaning (2026-12-16 14:3x, Ravi). None = new concept below.
MAP = {
 'R-01': 'C147', 'R-02': 'C146', 'R-03': 'C152', 'R-04': 'C151', 'R-05': 'C154', 'R-06': 'C156',
 'R-07': 'C125', 'R-08': 'C143', 'R-09': 'C188', 'R-10': 'C189', 'R-11': 'C164', 'R-12': 'C012',
 'R-13': 'C162', 'R-14': 'C068', 'R-15': 'C209', 'R-16': 'C194', 'R-17': 'C115', 'R-18': 'C109',
 'R-19': 'C406', 'R-20': None, 'R-21': 'C276', 'R-22': 'C166', 'R-23': 'C177', 'R-24': None,
 'R-25': 'C167', 'R-26': 'C135', 'R-27': 'C278', 'R-28': 'C145', 'R-29': 'C139', 'R-30': 'C141',
 'R-31': 'C140', 'R-32': 'C163', 'R-33': 'C174', 'R-34': 'C198', 'R-35': 'C165', 'R-36': 'C217',
 'R-37': 'C158', 'R-38': 'C104', 'R-39': 'C169', 'R-40': None, 'R-41': None, 'R-42': 'C247',
 'R-43': 'C260', 'R-44': 'C272', 'R-45': 'C249', 'R-46': 'C219', 'R-47': 'C290', 'R-48': 'C289',
 'R-49': 'C293', 'R-50': 'C181', 'R-51': 'C241', 'R-52': 'C243',
}
NEW = {  # rule -> (term, level, group)
 'R-20': ('Whole-session review', 'JOB', 'review'),
 'R-24': ('Production seal + lead spot-check', 'JOB', 'review'),
 'R-40': ('Judge skill defines good', 'JOB', 'testing'),
 'R-41': ('Stage inputs for judges', 'JOB', 'testing'),
}


def load(p=GJ):
    return json.load(open(p))


def save(d, p=GJ):
    json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False)
    open(p, 'a').write('\n')


def fold(d, rules):
    C = d['concepts']; byid = {c['id']: c for c in C}
    mapped = new = stricter = 0
    for r in rules:
        rid = r['id']
        if rid not in MAP:
            raise SystemExit(f'unmapped rule {rid}: add it to MAP or NEW')
        cid = MAP[rid]
        if cid is None:
            have = [c for c in C if rid in c.get('spec_rules', [])]
            if have:
                c = have[0]
            else:
                term, level, group = NEW[rid]
                if any(x['term'].lower() == term.lower() for x in C):
                    raise SystemExit(f'duplicate term {term}')
                nid = 'C%03d' % (max(int(x['id'][1:]) for x in C) + 1)
                c = dict(term=term, level=level, group=group, definition=r['req'] + '.',
                         source='Hadi ' + r['hadi'], where=r['where'], status=r['status'],
                         evidence=r['evidence'], aliases='', id=nid, spec_rules=[])
                C.append(c); byid[nid] = c; new += 1
        else:
            c = byid[cid]; mapped += 1 if rid not in c.get('spec_rules', []) else 0
        sr = c.setdefault('spec_rules', [])
        if rid not in sr:
            sr.append(rid)
        if RANK[r['status']] > RANK[c['status']]:
            c.setdefault('status_before_fold', c['status'])
            c['status'] = r['status']
            c['evidence'] = f"{rid} {r['status']}: {r['evidence']} | was: {c['evidence']}"
            stricter += 1
        c.setdefault('spec_prove', {})[rid] = r.get('prove', '')
    d['spec_folded'] = sorted({x for c in C for x in c.get('spec_rules', [])})
    return mapped, new, stricter


def deviation(d):
    k = collections.Counter(c['status'] for c in d['concepts'])
    return k['PARTIAL'] + k['DESCRIBED-ONLY'], dict(k), len(d['concepts'])


def md(d):
    CH = {'IMPLEMENTED': '🟢', 'PARTIAL': '🟠', 'DESCRIBED-ONLY': '🔴', 'N-A': '⚪'}
    out = d['concepts']; c = collections.Counter(e['status'] for e in out)
    dev, _, n = deviation(d)
    L = ['# Section Zero concept glossary — the one gap list', '',
         f"Source of truth: `plan/glossary.json` (regenerated {datetime.datetime.now(NY).strftime('%Y-%m-%d %H:%M')}). {n} concepts. "
         'The 52 workflow-spec rules (R-xx) are folded in; `spec_gaps.json` is no longer a separate list. '
         'Status: 🟢 implemented · 🟠 partial · 🔴 described only · ⚪ idea (nothing to build).', '',
         f"Counts: {dict(c)} · **deviation (partial + described-only) = {dev}**", '', '## Information flows', '']
    for f in d['flows']:
        L.append(f"### {f['name']}")
        L += [f"{i}. {CH[s['status']]} **{s['step']}** — {s['evidence']}" for i, s in enumerate(f['steps'], 1)]
        L.append('')
    for lv in ['STORY', 'FILM DATA', 'JOB', 'SYSTEM', 'TEAM', 'REPORTING']:
        L += [f'## {lv}', '']
        for e in out:
            if e['level'] != lv:
                continue
            sr = f" _Spec:_ {', '.join(e['spec_rules'])}." if e.get('spec_rules') else ''
            L.append(f"- {CH[e['status']]} **{e['term']}** ({e['id']}, {e['group']}) — {e['definition']} _Source:_ {e['source']}. "
                     f"_Lives in:_ `{e['where']}`. _Status:_ {e['status']} — {e['evidence']}{sr}")
        L.append('')
    open(P + '/plan/GLOSSARY.md', 'w').write('\n'.join(L))


def log(d, fresh=''):
    dev, k, n = deviation(d)
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    row = dict(t=datetime.datetime.now(NY).strftime('%Y-%m-%dT%H:%M'), deviation=dev, total=n, fresh_git=fresh, **k)
    open(HIST, 'a').write(json.dumps(row) + '\n')
    return row


def chart(out=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    rows = [json.loads(l) for l in open(HIST)] if os.path.exists(HIST) else []
    if not rows:
        raise SystemExit('no history')
    t = [datetime.datetime.fromisoformat(r['t']) for r in rows]
    dev = [r['deviation'] for r in rows]
    out = out or f"{CHART_DIR}/glossary-deviation-{rows[-1]['t'].replace('-', '').replace('T', '-').replace(':', '')}.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bg, fg = '#10151f', '#e8edf2'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 22, 'text.color': fg, 'axes.labelcolor': fg,
                         'xtick.color': fg, 'ytick.color': fg})
    fig, (a, b) = plt.subplots(2, 1, figsize=(18, 14), facecolor=bg, gridspec_kw=dict(height_ratios=[3, 2]))
    for ax in (a, b):
        ax.set_facecolor(bg); [s.set_visible(False) for s in ax.spines.values()]
    a.plot(t, dev, color='#ff4d4d', lw=5, marker='o', ms=10, label='deviation')
    if len(t) >= 2:  # projection ahead: last-segment slope, 5 h
        dt = (t[-1] - t[0]).total_seconds() / 3600 or 1
        slope = (dev[-1] - dev[0]) / dt
        t2 = t[-1] + datetime.timedelta(hours=5)
        a.plot([t[-1], t2], [dev[-1], max(0, dev[-1] + slope * 5)], color='#ff4d4d', lw=4, ls='--', label='next 5 h at this pace')
    a.axhline(0, color='#2ecc71', lw=3, label='target 0')
    a.set_title(f'Deviation {dev[-1]}', loc='left', fontsize=44, weight='bold')
    a.legend(frameon=False, fontsize=20, labelcolor=fg, loc='upper right'); a.grid(alpha=.15)
    COL = {'IMPLEMENTED': '#2ecc71', 'PARTIAL': '#f5a623', 'DESCRIBED-ONLY': '#ff4d4d', 'N-A': '#7f8c9a'}
    b.stackplot(t, *[[r.get(s, 0) for r in rows] for s in ['IMPLEMENTED', 'PARTIAL', 'DESCRIBED-ONLY', 'N-A']],
                colors=[COL[s] for s in ['IMPLEMENTED', 'PARTIAL', 'DESCRIBED-ONLY', 'N-A']],
                labels=['implemented', 'partial', 'described only', 'idea'])
    b.legend(frameon=False, fontsize=18, labelcolor=fg, loc='lower left', ncol=4); b.set_ylabel('concepts')
    import matplotlib.dates as md_
    for ax in (a, b):
        ax.xaxis.set_major_formatter(md_.DateFormatter('%H:%M'))
    plt.tight_layout(); plt.savefig(out, dpi=100, facecolor=bg); plt.close()
    return out


def pdf():
    subprocess.run([sys.executable, os.path.expanduser('~/workspace/scratch/gloss/charts.py')], check=True)
    for f in ('chart_levels.png', 'flows.png'):
        shutil.copy(os.path.expanduser('~/workspace/scratch/gloss/' + f), SRC + '/media/' + f)
    subprocess.run([sys.executable, SRC + '/build.py'], check=True)
    r = subprocess.run(['bun', 'run', '/opt/muse/assets/artifacts/scripts/render_audit.mjs', '--html', SRC + '/index.html',
                        '--pdf', PDF, '--page-selector', '.page', '--fonts', 'Noto Sans:400,Noto Sans:700',
                        '--report-out', SRC + '/render_report.json'], capture_output=True, text=True)
    print(r.stdout[-400:], r.stderr[-400:])
    return r.returncode


def selftest():
    ok = 0
    base = dict(concepts=[dict(id='C001', term='A', level='JOB', group='g', definition='', source='', where='', status='IMPLEMENTED', evidence='e', aliases='')], flows=[])
    global MAP, NEW
    m0, n0 = MAP, NEW
    try:
        MAP = {'R-01': 'C001', 'R-02': None}; NEW = {'R-02': ('B', 'JOB', 'g')}
        rules = [dict(id='R-01', status='PARTIAL', req='x', hadi='h', where='w', evidence='gap', prove='p'),
                 dict(id='R-02', status='DESCRIBED-ONLY', req='y', hadi='h', where='w', evidence='none', prove='p')]
        d = copy.deepcopy(base); fold(d, rules)
        assert d['concepts'][0]['status'] == 'PARTIAL'; ok += 1            # stricter rule wins
        assert len(d['concepts']) == 2; ok += 1                              # new concept made
        fold(d, rules); assert len(d['concepts']) == 2 and d['concepts'][0]['spec_rules'] == ['R-01']; ok += 1  # idempotent
        assert deviation(d)[0] == 2; ok += 1
        d = copy.deepcopy(base); d['concepts'][0]['status'] = 'DESCRIBED-ONLY'
        fold(d, rules[:1]); assert d['concepts'][0]['status'] == 'DESCRIBED-ONLY'; ok += 1  # looser rule never loosens
        MAP = {}
        try:
            fold(copy.deepcopy(base), rules[:1]); raise AssertionError('unmapped accepted')
        except SystemExit:
            ok += 1                                                           # unmapped rule refused
    finally:
        MAP, NEW = m0, n0
    print(f'selftest {ok}/6 PASS'); return 0 if ok == 6 else 1


if __name__ == '__main__':
    a = sys.argv[1:] or ['count']
    if a[0] == 'fold-spec':
        d = load(); rules = load(SG)['rows']; m, n, s = fold(d, rules); save(d)
        print(f'rules {len(rules)}: mapped-to-existing {m}, new {n}, stricter-status {s}; deviation {deviation(d)}')
    elif a[0] == 'set':
        cid, st, ev = a[1], a[2], a[3]
        assert st in STATUSES, st
        d = load(); c = [x for x in d['concepts'] if x['id'] == cid][0]
        print(cid, c['status'], '->', st); c['status'] = st; c['evidence'] = ev; save(d)
    elif a[0] == 'md':
        md(load()); print('GLOSSARY.md written')
    elif a[0] == 'count':
        d = load(); print(deviation(d))
        if '--log' in a:
            print(log(d, a[a.index('--log') + 1] if len(a) > a.index('--log') + 1 else ''))
    elif a[0] == 'chart':
        print(chart())
    elif a[0] == 'pdf':
        sys.exit(pdf())
    elif a[0] == 'selftest':
        sys.exit(selftest())
