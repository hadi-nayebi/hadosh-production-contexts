#!/usr/bin/env python3
"""One gap list = plan/glossary.json (Hadi 2026-12-16 14:29: two gap lists, glossary had no owner).

Commands
  fold-spec   fold plan/spec_gaps.json rules into glossary.json (idempotent): each rule maps to one
              concept (spec_rules += R-xx; concept status becomes the stricter of the two) or becomes
              a new concept. Never duplicates.
  set <Cid> <STATUS> "<evidence>" [--by ravi|noema --note r-####|n-####]
              change one concept's status + stamp last_checked (hourly refresh uses this).
              --by/--note stamp last_checked_by ("ravi r-1128"); an IMPROVE (status toward
              IMPLEMENTED, deviation-dropping ->N-A, or N-A->IMPLEMENTED) is refused unless
              the cited note is a real file in hq/inbox_ravi/ or hq/inbox_noema/.
  check         validate glossary.json against CONCEPT_FIELDS (missing last_checked = never checked).
  md          regenerate plan/GLOSSARY.md from glossary.json.
  count [--log]  print deviation = PARTIAL + DESCRIBED-ONLY; --log appends to history jsonl.
  chart       time-series line chart of deviation (+ stacked status composition) from history.
  pdf         rebuild the glossary PDF (charts -> .src/build.py -> render_audit.mjs).
  selftest    planted tests (incl. paused-concept gate, C486).
"""
import json, os, re, glob, sys, collections, subprocess, datetime, shutil, tempfile, copy
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York')

P = os.path.expanduser('~/workspace/section-zero/polish/plans')
GJ = P + '/plan/glossary.json'
PAUSED_MD = P + '/plan/PAUSED_CONCEPTS.md'  # C486: graduation-paused concept list, gated vs glossary tags
SG = P + '/plan/spec_gaps.json'
GOAL = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space')
HIST = GOAL + '/hidden_files/specgap/glossary_history.jsonl'
SRC = GOAL + '/files/section-zero-glossary/.src'
PDF = GOAL + '/files/section-zero-glossary/section-zero-glossary.pdf'
CHART_DIR = GOAL + '/files/dashboard'
RANK = {'N-A': -1, 'IMPLEMENTED': 0, 'PARTIAL': 1, 'DESCRIBED-ONLY': 2}
STATUSES = list(RANK)

# Concept schema (the field list; glossary.json carries no schema of its own).
# last_checked: '%Y-%m-%dT%H:%M' in America/New_York, same convention as the history
# log's `t` (see log()). OPTIONAL: absent = never checked, so pre-existing
# glossary.json files stay valid. Stamped only by set_concept (the set/refresh
# path) -- never by fold/md/count, which touch concepts without checking them.
# last_checked_by: "<lead> <note-id>" ("ravi r-1128" / "noema n-2214"), stamped by
# set_concept only when the caller supplies lead+note; absent/untouched otherwise
# (never invented). An improve (is_improve) REQUIRES a cited note that resolves to
# a real file in an inbox -- deviation may not drop on an un-cited claim.
CONCEPT_FIELDS = {
 'id': 'C###, unique', 'term': 'name', 'level': 'STORY|FILM DATA|JOB|SYSTEM|TEAM|REPORTING',
 'group': 'sub-area', 'definition': 'what Hadi described', 'source': 'where he said it',
 'where': 'where it lives in git', 'status': '|'.join(STATUSES), 'evidence': 'proof for status',
 'aliases': 'other names', 'spec_rules': 'folded R-xx ids (spec carrier iff non-empty)',
 'spec_prove': 'R-xx -> how to prove it', 'status_before_fold': 'status before a stricter fold',
 'last_checked': 'when set/refresh last verified this concept; absent = never checked',
 'last_checked_by': 'who checked it, "<lead> <note-id>" e.g. "ravi r-1128"; absent = not recorded',
 'paused': 'true iff concept exists only for graduation/minting/stars/test rounds/Noema co-design '
           '(Hadi 2026-12-20 00:42-00:44 graduation paused); absent = not paused; listed in PAUSED_CONCEPTS.md',
}
OPTIONAL_FIELDS = {'spec_rules', 'spec_prove', 'status_before_fold', 'last_checked', 'last_checked_by', 'paused'}
LAST_CHECKED_FMT = '%Y-%m-%dT%H:%M'
LEAD_NOTE_PREFIX = {'ravi': 'r', 'noema': 'n'}  # hq/inbox_ravi r-####, hq/inbox_noema n-####
LAST_CHECKED_BY_RE = re.compile(r'^(ravi r|noema n)-[0-9]+$')
NOTE_ID_RE = re.compile(r'^[rn]-[0-9]+$')
INBOX_DIRS = [P + '/hq/inbox_ravi', P + '/hq/inbox_noema']
QUALITY = {'DESCRIBED-ONLY': 0, 'PARTIAL': 1, 'IMPLEMENTED': 2}  # N-A is off-scale


def is_improve(old, new):
    """Status move that claims progress: quality rise, deviation-dropping move to
    N-A (from PARTIAL/DESCRIBED-ONLY), or N-A -> IMPLEMENTED. Same-status refresh,
    worsening, IMPLEMENTED -> N-A and N-A -> PARTIAL/DESCRIBED-ONLY are not improves."""
    if old in QUALITY and new in QUALITY:
        return QUALITY[new] > QUALITY[old]
    if new == 'N-A':
        return old in ('PARTIAL', 'DESCRIBED-ONLY')
    return old == 'N-A' and new == 'IMPLEMENTED'


def note_exists(note, inbox_dirs=None):
    """Cited note id -> real file: <id>.md or <id>-<slug>.md (e.g. r-1128.md,
    n-2214-queueR287.md) in either inbox."""
    if not NOTE_ID_RE.match(note or ''):
        return False
    return any(glob.glob(os.path.join(d, note + '.md')) or
               glob.glob(os.path.join(d, note + '-*.md'))
               for d in (inbox_dirs or INBOX_DIRS))


def stamp_checked(c, now=None):
    c['last_checked'] = (now or datetime.datetime.now(NY)).strftime(LAST_CHECKED_FMT)
    return c['last_checked']


def set_concept(d, cid, st, ev, now=None, by=None, note=None, inbox_dirs=None):
    assert st in STATUSES, st
    c = [x for x in d['concepts'] if x['id'] == cid][0]
    old = c['status']
    # Gate BEFORE mutating: a refused set leaves the concept byte-identical.
    if (by is None) != (note is None):
        raise SystemExit(f'refused: {cid} supply both --by <lead> and --note <id>, or neither')
    if by is not None:
        if by not in LEAD_NOTE_PREFIX or not re.match(rf'^{LEAD_NOTE_PREFIX[by]}-[0-9]+$', note):
            raise SystemExit(f'refused: {cid} bad --by/--note {by!r} {note!r} '
                             f'(want "ravi r-####" or "noema n-####")')
        if not note_exists(note, inbox_dirs):
            raise SystemExit(f'refused: {cid} evidence note {note} not found in '
                             f'hq/inbox_ravi/ or hq/inbox_noema/ (no {note}.md / {note}-*.md)')
    elif is_improve(old, st):
        raise SystemExit(f'refused: {cid} improve {old} -> {st} needs an evidence note: '
                         f'--by ravi|noema --note r-####|n-#### (a real inbox file)')
    c['status'] = st; c['evidence'] = ev; stamp_checked(c, now)
    if by is not None:
        c['last_checked_by'] = f'{by} {note}'
    return c, old


def validate(d):
    errs, seen = [], set()
    for c in d['concepts']:
        for f in CONCEPT_FIELDS:
            if f not in OPTIONAL_FIELDS and f not in c:
                errs.append(f"{c.get('id', '?')}: missing {f}")
        if c.get('id') in seen:
            errs.append(f"{c.get('id')}: duplicate id")
        seen.add(c.get('id'))
        if c.get('status') not in STATUSES:
            errs.append(f"{c.get('id')}: bad status {c.get('status')!r}")
        if 'last_checked' in c:
            try:
                datetime.datetime.strptime(c['last_checked'], LAST_CHECKED_FMT)
            except (TypeError, ValueError):
                errs.append(f"{c.get('id')}: bad last_checked {c['last_checked']!r}")
        if 'paused' in c and c['paused'] is not True:
            errs.append(f"{c.get('id')}: bad paused {c['paused']!r} (only true; absent = not paused)")
        if 'last_checked_by' in c and not LAST_CHECKED_BY_RE.match(str(c['last_checked_by'])):
            errs.append(f"{c.get('id')}: bad last_checked_by {c['last_checked_by']!r} "
                        f'(want "ravi r-####" or "noema n-####")')
    return errs


PAUSE_DATE = '2026-12-20'  # Hadi 2026-12-20 00:42-00:44: graduation paused, capacity to deliverables
GRAD_EVIDENCE_RE = re.compile(r'graduat|\bstar|mint|test round', re.I)
DATE_RE = re.compile(r'20\d\d-\d\d-\d\d')


def paused_md_ids(md_text):
    """Ids in PAUSED_CONCEPTS.md's '## Paused' table (the untagged/doubt section is not counted)."""
    ids, in_paused = [], False
    for line in md_text.splitlines():
        if line.startswith('## '):
            in_paused = line.startswith('## Paused')
        elif in_paused:
            m = re.match(r'\|\s*(C\d{3})\s*\|', line)
            if m:
                ids.append(m.group(1))
    return ids


def paused_errors(d, md_text):
    """C486 gate: PAUSED_CONCEPTS.md and glossary `paused` tags must agree exactly, and no
    paused concept may be IMPLEMENTED on post-pause graduation/star/mint/test-round evidence
    (a paused gap closed by graduation work after 2026-12-20; pre-pause IMPLEMENTED paused
    concepts keep their true status, per the audit body)."""
    errs = []
    tagged = [c['id'] for c in d['concepts'] if c.get('paused') is True]
    listed = paused_md_ids(md_text)
    if len(listed) != len(set(listed)):
        errs.append('PAUSED_CONCEPTS.md: duplicate ids in Paused table')
    for cid in sorted(set(tagged) - set(listed)):
        errs.append(f'{cid}: paused in glossary.json but not in PAUSED_CONCEPTS.md')
    for cid in sorted(set(listed) - set(tagged)):
        errs.append(f'{cid}: in PAUSED_CONCEPTS.md but not tagged paused in glossary.json')
    for c in d['concepts']:
        if c.get('paused') is True and c.get('status') == 'IMPLEMENTED':
            ev = str(c.get('evidence', ''))
            if GRAD_EVIDENCE_RE.search(ev) and any(t >= PAUSE_DATE for t in DATE_RE.findall(ev)):
                errs.append(f"{c['id']}: paused but IMPLEMENTED on post-pause graduation evidence")
    return errs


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


ORDER = ['IMPLEMENTED', 'PARTIAL', 'DESCRIBED-ONLY', 'N-A']
COL = {'IMPLEMENTED': '#2ecc71', 'PARTIAL': '#f5a623', 'DESCRIBED-ONLY': '#ff4d4d', 'N-A': '#7f8c9a'}
LBL = {'IMPLEMENTED': 'implemented', 'PARTIAL': 'partial', 'DESCRIBED-ONLY': 'described only', 'N-A': 'idea'}
PROJ_H = 5  # projection = the deviation cron's 5-hour round (sz-deviation-top10, Hadi 13:54)


def _window(t):
    """x window: last 24 h of history at most (at least 6 h back) through +6 h ahead."""
    last = t[-1]
    start = max(t[0] - datetime.timedelta(hours=1), last - datetime.timedelta(hours=24))
    start = min(start, last - datetime.timedelta(hours=6))
    return start, last + datetime.timedelta(hours=6)


def chart(out=None, rows=None, info=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    import matplotlib.dates as mdt
    if rows is None:
        rows = [json.loads(l) for l in open(HIST)] if os.path.exists(HIST) else []
    if not rows:
        raise SystemExit('no history')
    rows = sorted(rows, key=lambda r: r['t'])
    t = [datetime.datetime.fromisoformat(r['t']) for r in rows]
    dev = [r['deviation'] for r in rows]
    out = out or f"{CHART_DIR}/glossary-deviation-{rows[-1]['t'].replace('-', '').replace('T', '-').replace(':', '')}.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    x0, x1 = _window(t)
    span_h = (x1 - x0).total_seconds() / 3600
    bg, fg = '#10151f', '#e8edf2'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 22, 'text.color': fg, 'axes.labelcolor': fg,
                         'xtick.color': fg, 'ytick.color': fg})
    fig, (a, b) = plt.subplots(2, 1, figsize=(18, 14), facecolor=bg, gridspec_kw=dict(height_ratios=[3, 2]))
    for ax in (a, b):
        ax.set_facecolor(bg); [s.set_visible(False) for s in ax.spines.values()]
    # top: deviation line + projection + target
    a.plot(t, dev, color='#ff4d4d', lw=5, marker='o', ms=12, label='deviation', zorder=3)
    if len(t) >= 2:
        dt = (t[-1] - t[0]).total_seconds() / 3600
        slope = (dev[-1] - dev[0]) / dt if dt > 0 else 0.0
        tp = t[-1] + datetime.timedelta(hours=PROJ_H)
        yp = min(max(0, dev[-1] + slope * PROJ_H), rows[-1].get('total', dev[-1]))
        a.plot([t[-1], tp], [dev[-1], yp], color='#ff4d4d', lw=4, ls='--', label=f'next {PROJ_H} h at this pace')
    a.axhline(0, color='#2ecc71', lw=3, label='target 0')
    a.set_ylim(-0.04 * max(dev), max(dev) * 1.25)
    a.set_title(f'Deviation {dev[-1]}', loc='left', fontsize=44, weight='bold')
    a.legend(frameon=False, fontsize=20, labelcolor=fg, loc='lower left', ncol=3); a.grid(alpha=.15)
    # bottom: stacked composition, one bar per time bin (last reading in each bin)
    nb = 48
    bw = (x1 - x0) / nb
    bins = collections.OrderedDict()
    for r, ti in zip(rows, t):
        bins[int((ti - x0) / bw)] = (ti, r)
    xs = [mdt.date2num(x0 + bw * (k + 0.5)) for k in bins]
    width = mdt.date2num(x0 + bw * 0.85) - mdt.date2num(x0)
    bottom = [0] * len(xs)
    n_art = 0
    for s in ORDER:
        vals = [r.get(s, 0) for _, r in bins.values()]
        cont = b.bar(xs, vals, width=width, bottom=bottom, color=COL[s], label=LBL[s], zorder=2)
        n_art += sum(1 for p in cont.patches if p.get_height() > 0)
        bottom = [u + v for u, v in zip(bottom, vals)]
    b.set_ylim(0, max(bottom) * 1.35)
    b.legend(frameon=False, fontsize=18, labelcolor=fg, loc='upper left', ncol=4); b.set_ylabel('concepts')
    b.grid(alpha=.15, axis='y', zorder=0)
    step = max(1, int(round(span_h / 8)))
    for ax in (a, b):
        ax.set_xlim(x0, x1)
        ax.xaxis.set_major_locator(mdt.HourLocator(interval=step))
        ax.xaxis.set_major_formatter(mdt.DateFormatter('%H:%M'))
        ax.axvline(t[-1], color=fg, lw=1.5, alpha=.35)
    fig.canvas.draw()
    labels = [l.get_text() for l in b.get_xticklabels() if l.get_text()]
    if info is not None:
        info.update(composition=n_art, ticks=labels)
    plt.tight_layout(); plt.savefig(out, dpi=100, facecolor=bg); plt.close(fig)
    return out


def chart_selftest():
    ok = 0
    base = dict(total=413, deviation=238, **{'IMPLEMENTED': 150, 'PARTIAL': 214, 'DESCRIBED-ONLY': 24, 'N-A': 25})
    d0 = os.path.expanduser('~/workspace/scratch/gloss/selftest')
    for n in (1, 3):
        rows = []
        for i in range(n):
            r = dict(base, t=(datetime.datetime(2026, 12, 16, 14, 0) + datetime.timedelta(hours=2 * i)).strftime('%Y-%m-%dT%H:%M'))
            r['PARTIAL'] -= 10 * i; r['deviation'] -= 10 * i; r['IMPLEMENTED'] += 10 * i
            rows.append(r)
        info = {}
        chart(out=f'{d0}/chart-{n}pt.png', rows=rows, info=info)
        assert info['composition'] > 0, f'{n}pt: empty composition'; ok += 1
        assert len(info['ticks']) >= 3 and len(set(info['ticks'])) > 1, f'{n}pt: ticks {info["ticks"]}'; ok += 1
    return ok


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
    # last_checked: set stamps it; untouched concepts keep old/absent value
    d = copy.deepcopy(base)
    d['concepts'].append(dict(base['concepts'][0], id='C002', term='old', last_checked='2026-01-01T00:00'))
    d['concepts'].append(dict(base['concepts'][0], id='C003', term='never'))
    c, old = set_concept(d, 'C001', 'PARTIAL', 'ev2',
                         now=datetime.datetime(2026, 12, 16, 14, 37, tzinfo=NY))
    assert c['last_checked'] == '2026-12-16T14:37' and old == 'IMPLEMENTED'; ok += 1  # set stamps
    assert d['concepts'][1]['last_checked'] == '2026-01-01T00:00'; ok += 1            # untouched keeps old
    assert 'last_checked' not in d['concepts'][2]; ok += 1                            # untouched stays absent
    assert 'last_checked' in CONCEPT_FIELDS and 'last_checked' in OPTIONAL_FIELDS; ok += 1
    assert validate(d) == []; ok += 1                                                 # absent is valid
    d['concepts'][0]['last_checked'] = 'yesterday'
    assert len(validate(d)) == 1; ok += 1                                             # bad format caught
    # last_checked_by + evidence gate on improves (temp inboxes, real filename patterns:
    # r-1128.md plain, n-2214-queueR287.md slug). Refused = SystemExit + concept unchanged.
    tmp = tempfile.mkdtemp(prefix='gloss-inbox-')
    inbox = [os.path.join(tmp, 'inbox_ravi'), os.path.join(tmp, 'inbox_noema')]
    for x in inbox:
        os.makedirs(x)
    open(os.path.join(inbox[0], 'r-1128.md'), 'w').write('evidence')
    open(os.path.join(inbox[1], 'n-2214-queueR287.md'), 'w').write('evidence')
    def fresh(status, **kw):
        dd = copy.deepcopy(base); dd['concepts'][0]['status'] = status
        dd['concepts'][0].update(kw); return dd
    def refused(dd, st, **kw):
        before = copy.deepcopy(dd)
        try:
            set_concept(dd, 'C001', st, 'ev-new', inbox_dirs=inbox, **kw)
        except SystemExit:
            assert dd == before, 'refused set mutated the concept'
            return True
        return False
    d = fresh('DESCRIBED-ONLY')
    c, old = set_concept(d, 'C001', 'PARTIAL', 'ev2', by='ravi', note='r-1128', inbox_dirs=inbox,
                         now=datetime.datetime(2026, 12, 16, 14, 50, tzinfo=NY))
    assert c['status'] == 'PARTIAL' and c['last_checked_by'] == 'ravi r-1128'; ok += 1  # improve+note allowed, by stamped
    assert c['last_checked'] == '2026-12-16T14:50'; ok += 1                            # ... and last_checked stamped
    d = fresh('PARTIAL')
    c, _ = set_concept(d, 'C001', 'IMPLEMENTED', 'ev2', by='noema', note='n-2214', inbox_dirs=inbox)
    assert c['last_checked_by'] == 'noema n-2214'; ok += 1                             # slug filename resolves
    assert refused(fresh('PARTIAL'), 'IMPLEMENTED', by='ravi', note='r-999999'); ok += 1  # improve+fake note refused
    assert refused(fresh('DESCRIBED-ONLY'), 'IMPLEMENTED'); ok += 1                    # improve, no note, refused
    assert refused(fresh('PARTIAL'), 'N-A'); ok += 1                                   # deviation-drop to N-A is an improve
    d = fresh('PARTIAL')
    c, _ = set_concept(d, 'C001', 'PARTIAL', 'refresh', inbox_dirs=inbox)
    assert 'last_checked_by' not in c; ok += 1                                         # non-improve, no note: allowed, by absent
    d = fresh('IMPLEMENTED', last_checked_by='noema n-2214')
    c, _ = set_concept(d, 'C001', 'PARTIAL', 'regressed', inbox_dirs=inbox)
    assert c['last_checked_by'] == 'noema n-2214'; ok += 1                             # worsen, no note: allowed, by untouched
    d = fresh('IMPLEMENTED')
    c, _ = set_concept(d, 'C001', 'PARTIAL', 'regressed', by='ravi', note='r-1128', inbox_dirs=inbox)
    assert c['last_checked_by'] == 'ravi r-1128'; ok += 1                              # non-improve with note stamps by
    assert refused(fresh('PARTIAL'), 'IMPLEMENTED', by='ravi', note='n-2214'); ok += 1  # lead/note prefix mismatch
    assert refused(fresh('PARTIAL'), 'PARTIAL', by='ravi'); ok += 1                     # --by without --note
    assert refused(fresh('PARTIAL'), 'PARTIAL', note='r-1128'); ok += 1                 # --note without --by
    assert refused(fresh('PARTIAL'), 'PARTIAL', by='ravi', note='r-999999'); ok += 1     # fake note never stamped
    assert (is_improve('DESCRIBED-ONLY', 'PARTIAL') and is_improve('PARTIAL', 'IMPLEMENTED')
            and is_improve('DESCRIBED-ONLY', 'N-A') and is_improve('N-A', 'IMPLEMENTED')
            and not is_improve('IMPLEMENTED', 'N-A') and not is_improve('N-A', 'PARTIAL')
            and not is_improve('PARTIAL', 'DESCRIBED-ONLY') and not is_improve('PARTIAL', 'PARTIAL')); ok += 1
    assert note_exists('r-1128', inbox) and note_exists('n-2214', inbox) \
        and not note_exists('r-112', inbox) and not note_exists('r-999999', inbox) \
        and not note_exists('../r-1128', inbox); ok += 1                               # exact id, no prefix/traversal match
    assert 'last_checked_by' in CONCEPT_FIELDS and 'last_checked_by' in OPTIONAL_FIELDS; ok += 1
    d = fresh('PARTIAL', last_checked_by='ravi r-1128'); assert validate(d) == []; ok += 1
    for bad in ('ravi', 'r-1128', 'ravi n-2214', 'noema r-1128', 'bob r-1', 'ravi r-'):
        d = fresh('PARTIAL', last_checked_by=bad)
        assert len(validate(d)) == 1, bad
    ok += 1                                                                            # bad last_checked_by formats caught
    shutil.rmtree(tmp)
    # C486 paused gate: clean agrees, planted mismatch fails, post-pause graduation
    # IMPLEMENTED fails, and the real glossary.json/PAUSED_CONCEPTS.md agree.
    md_clean = '## Paused (tagged)\n\n| C001 | A | PARTIAL | star rule |\n\n## Left untagged\n\n- C002: doubt\n'
    d = fresh('PARTIAL', paused=True)
    assert paused_errors(d, md_clean) == []; ok += 1                          # clean paused passes
    assert paused_errors(d, md_clean.replace('C001', 'C009')); ok += 1        # planted mismatch fails
    d = fresh('IMPLEMENTED', paused=True,
              evidence='2026-12-21 fifth star landed, type graduated')
    assert paused_errors(d, md_clean); ok += 1                                # post-pause graduation IMPLEMENTED fails
    d = fresh('IMPLEMENTED', paused=True, evidence='star ledger landed 2026-12-17')
    assert paused_errors(d, md_clean) == []; ok += 1                          # pre-pause IMPLEMENTED keeps true status
    real = load()
    assert paused_errors(real, open(PAUSED_MD).read()) == []; ok += 1         # real list and tags agree
    assert sum(1 for c in real['concepts'] if c.get('paused') is True) > 0; ok += 1  # tagging actually present
    ok += chart_selftest()                                                    # 1pt + 3pt: bars drawn, ticks distinct
    print(f'selftest {ok}/40 PASS'); return 0 if ok == 40 else 1


if __name__ == '__main__':
    a = sys.argv[1:] or ['count']
    if a[0] == 'fold-spec':
        d = load(); rules = load(SG)['rows']; m, n, s = fold(d, rules); save(d)
        print(f'rules {len(rules)}: mapped-to-existing {m}, new {n}, stricter-status {s}; deviation {deviation(d)}')
    elif a[0] == 'set':
        cid, st, ev = a[1], a[2], a[3]
        by = note = None; rest = a[4:]
        while rest:
            if rest[0] == '--by' and len(rest) > 1:
                by, rest = rest[1], rest[2:]
            elif rest[0] == '--note' and len(rest) > 1:
                note, rest = rest[1], rest[2:]
            else:
                raise SystemExit(f'set: unknown arg {rest[0]!r} (want --by ravi|noema --note r-####|n-####)')
        d = load(); c, old = set_concept(d, cid, st, ev, by=by, note=note); save(d)
        print(cid, old, '->', st, 'last_checked', c['last_checked'],
              'last_checked_by', c.get('last_checked_by', '-'))
    elif a[0] == 'check':
        d = load(); errs = validate(d) + paused_errors(d, open(PAUSED_MD).read())
        checked = sum(1 for c in d['concepts'] if 'last_checked' in c)
        checked_by = sum(1 for c in d['concepts'] if 'last_checked_by' in c)
        paused_n = sum(1 for c in d['concepts'] if c.get('paused') is True)
        print(f"check {len(d['concepts'])} concepts, {checked} with last_checked, "
              f"{checked_by} with last_checked_by, {paused_n} paused, {len(errs)} errors")
        for e in errs:
            print(' ', e)
        sys.exit(1 if errs else 0)
    elif a[0] == 'md':
        md(load()); print('GLOSSARY.md written')
    elif a[0] == 'count':
        d = load(); print(deviation(d))
        if '--log' in a:
            print(log(d, a[a.index('--log') + 1] if len(a) > a.index('--log') + 1 else ''))
    elif a[0] == 'chart':
        print(chart(a[1] if len(a) > 1 else None))
    elif a[0] == 'pdf':
        sys.exit(pdf())
    elif a[0] == 'selftest':
        sys.exit(selftest())
