#!/usr/bin/env python3
"""TRIAGE-1815: keep only pending jobs that close a missing score_beat() requirement; defer the rest.
Front matter only (status: deferred + deferred_reason:), body never touched. --apply writes; default dry run."""
import os, re, sys, glob, json, collections
B = os.path.expanduser('~/workspace/section-zero/polish/plans/')
sys.path.insert(0, B + 'context')
from completeness import score_beat, REQS
APPLY = '--apply' in sys.argv
MED = {'W': 1.4, 'CODE': 1.8, 'L': 1.7, 'STYLE': 1.6, 'CPT': 2.4, 'H': 2.4, 'DOC': 2.5, 'C': 3.4,
       'CLK': 1.7, 'P': 3.4, 'AUD': 2.0, 'ASSET': 2.0, 'HAND': 2.0, 'REVIEW': 1.8, 'RES': 3.0,
       'CPT-MERGE': 2.4, 'TOOLS': 3.0}
# requirement -> families that fill it, fastest first
FILL = {'clock': ['CLK'], 'cut': ['C'], 'frames': ['P'], 'live': ['L'], 'chatgpt': ['W', 'CODE'],
        'hadi': ['H', 'DOC'], 'style': ['STYLE'], 'concepts': ['CPT', 'CPT-MERGE'], 'audio': ['AUD'],
        'assets': ['ASSET'], 'handoff': ['HAND']}
FAM2REQ = {f: r for r, fs in FILL.items() for f in fs}
LANE_KEEP = {'REVIEW': 'verify stage: reviews turn done-unreviewed into counted done',
             'TOOLS': 'tooling fix', 'STD': 'Learning lane (own lease) - untouched', 'STD-T': 'Learning lane (own lease) - untouched'}
SECTION_KW = {'audio': r'AUDIO', 'cut': r'EVENTS', 'clock': r'CLOCK', 'hadi': r'HADI', 'assets': r'ASSETS',
              'handoff': r'HANDOFF', 'concepts': r'CONCEPTS', 'chatgpt': r'PICTURE', 'live': r'STABLE'}

def fm_of(text):
    fm = {}
    if text.startswith('---'):
        for ln in text.split('---', 2)[1].splitlines():
            if ':' in ln and not ln.startswith(' '):
                k, v = ln.split(':', 1); fm[k.strip()] = v.strip().strip('"')
    return fm

def bkey(s):
    m = re.match(r'[Bb](\d{3})([a-z]?)', s)
    return (int(m.group(1)), m.group(2)) if m else None

# beats
beats = {}
for f in glob.glob(B + 'context/B*.md'):
    name = os.path.basename(f)[:-3]
    if '-ALT-' in name or not re.match(r'B\d{3}[a-z]?$', name): continue
    sc = score_beat(f); t = open(f, encoding='utf-8', errors='replace').read()
    m = re.search(r'\*\*arc\*\*:\s*ARC-(\d+)', t)
    beats[name] = {'rows': sc['rows'], 'score': sc['score'], 'arc': int(m.group(1)) if m else None,
                   'missing': [k for k, v in sc['rows'].items() if v is False]}
order = sorted(beats, key=bkey)

def expand(spec):
    """beat field -> list of beat names it covers."""
    spec = spec.strip()
    if spec.upper() == 'ALL': return list(order)
    out = []
    for part in re.split(r'[/+,]', spec):
        part = part.strip()
        m = re.match(r'[Bb](\d{3})([a-z]?)\s*(?:-|>)\s*[Bb]?(\d{3})([a-z]?)$', part)
        if m:
            lo, hi = (int(m.group(1)), m.group(2)), (int(m.group(3)), m.group(4) or 'z')
            if '>' in part:  # hand-off pair: exactly A and B
                out += [x for x in order if bkey(x) in (bkey('B' + m.group(1) + m.group(2)), bkey('B' + m.group(3) + m.group(4)))]
            else:
                out += [x for x in order if lo <= bkey(x) <= hi]
            continue
        m = re.match(r'[Bb](\d{3})-(\d{3})$', part)
        if m:
            out += [x for x in order if int(m.group(1)) <= bkey(x)[0] <= int(m.group(2))]; continue
        if part in beats: out.append(part)
        else:
            m = re.match(r'[Bb](\d{3})([a-z]?)', part)
            if m and ('B' + m.group(1) + m.group(2)) in beats: out.append('B' + m.group(1) + m.group(2))
    return list(dict.fromkeys(out))

jobs = []
for f in sorted(glob.glob(B + 'jobs/ctx/*.md')):
    t = open(f, encoding='utf-8', errors='replace').read()
    fm = fm_of(t)
    if not fm.get('id'): continue
    jobs.append((f, fm, t))

# in-flight / landed coverage per (beat, req) from non-pending jobs
inflight = collections.defaultdict(set)
for f, fm, t in jobs:
    st = fm.get('status'); fam = fm.get('family', '')
    if st in ('running', 'claimed', 'done-unreviewed') and fam in FAM2REQ:
        for b in expand(fm.get('beat', '')): inflight[(b, FAM2REQ[fam])].add(fm['id'])

need = {(b, r) for b in beats for r in beats[b]['missing'] if (b, r) not in inflight}
pending = [(f, fm, t) for f, fm, t in jobs if fm.get('status') == 'pending']
keep, defer, untouched = [], [], []
taken = {}  # (beat,req) -> job id
# pass 1: per-beat families, fastest first, so W beats CODE and H beats DOC
cands = []
for f, fm, t in pending:
    fam = fm.get('family', ''); own = fm.get('owner', '')
    if own == 'noema': untouched.append((f, fm, 'owner noema')); continue
    if fam in ('STD', 'STD-T'): untouched.append((f, fm, LANE_KEEP[fam])); continue
    if fam in ('REVIEW', 'TOOLS'): keep.append((f, fm, LANE_KEEP[fam], [])); continue
    if fam in FAM2REQ:
        r = FAM2REQ[fam]; bs = expand(fm.get('beat', ''))
        cands.append((FILL[r].index(fam), MED.get(fam, 3), fm.get('row', ''), f, fm, r, bs)); continue
    if fam == 'RES':
        body = t.split('---', 2)[2] if t.startswith('---') else t
        bs = expand(fm.get('beat', '')) or [b for b in order if re.search(r'\b' + b + r'\b', body)]
        hit = [(b, r) for r, kw in SECTION_KW.items() if re.search(r'paste|add', body, re.I) and re.search(kw, body)
               for b in bs if (b, r) in need]
        if hit: keep.append((f, fm, 'RES paste fills ' + ','.join(sorted({r for _, r in hit})), hit))
        else: defer.append((f, fm, 'RES: verify/cite only, fills no score_beat row'))
        continue
    reason = {'W2': 'second pass', 'H2': 'second pass', 'S2': 'second pass', 'A2': 'second pass', 'N2': 'second pass',
              'S': 'story pass: not a score_beat row (after plan-ready)', 'R': 'old 9-pass family: no score_beat row',
              'A': 'old 9-pass family: no score_beat row', 'N': 'old 9-pass family: no score_beat row'}.get(fam, 'pilot/other family: no score_beat row')
    defer.append((f, fm, reason))
cands.sort(key=lambda c: (c[0], c[1], c[2]))
for pri, med, row, f, fm, r, bs in cands:
    fills = [b for b in bs if (b, r) in need and (b, r) not in taken]
    if fills:
        for b in fills: taken[(b, r)] = fm['id']
        keep.append((f, fm, '%s for %s' % (r, ','.join(fills[:6]) + ('…' if len(fills) > 6 else '')), [(b, r) for b in fills]))
    else:
        why = 'duplicate: %s already met/in flight/taken' % r
        defer.append((f, fm, why))
# RES hits mark taken too (reporting only)
uncovered = sorted({(b, r) for (b, r) in need if (b, r) not in taken
                    and not any((b, r) in h for *_, h in keep)}, key=lambda x: (bkey(x[0]), x[1]))

if APPLY:
    for f, fm, why in defer:
        t = open(f, encoding='utf-8').read()
        head, body = t.split('---', 2)[1], t.split('---', 2)[2]
        assert re.search(r'^status: pending$', head, re.M), f
        head = re.sub(r'^status: pending$', 'status: deferred', head, count=1, flags=re.M)
        head = head.rstrip('\n') + '\ndeferred_reason: "TRIAGE-1815 %s"\n' % why.replace('"', "'")
        head = re.sub(r'^updated: .*$', 'updated: "2026-12-11 18:20"', head, count=1, flags=re.M)
        open(f, 'w', encoding='utf-8').write('---' + head + '---' + body)

out = {'beats': len(beats), 'pending': len(pending), 'keep': len(keep), 'defer': len(defer), 'untouched': len(untouched),
       'keep_files': [os.path.relpath(f, B) for f, *_ in keep], 'defer_files': [os.path.relpath(f, B) for f, *_ in defer],
       'keep_detail': [(fm['id'], fm.get('family'), why) for f, fm, why, _ in keep],
       'defer_reasons': collections.Counter(w.split(':')[0] for *_, w in defer),
       'untouched': collections.Counter(w for *_, w in untouched),
       'uncovered': uncovered, 'need': len(need), 'inflight': len(inflight)}
# per ARC
arc = collections.defaultdict(lambda: {'beats': 0, 'kept': 0, 'minutes': 0.0, 'missing': 0, 'uncovered': 0, 'ready_if_done': 0})
for b in order:
    a = beats[b]['arc']; arc[a]['beats'] += 1; arc[a]['missing'] += len(beats[b]['missing'])
for f, fm, why, hits in keep:
    bs = sorted({b for b, _ in hits}, key=bkey) if hits else expand(fm.get('beat', ''))
    a = beats[bs[0]]['arc'] if bs and bs[0] in beats else None
    arc[a]['kept'] += 1; arc[a]['minutes'] += MED.get(fm.get('family', ''), 3)
unc_beats = {b for b, _ in uncovered}
for b in order:
    a = beats[b]['arc']
    if b in unc_beats: arc[a]['uncovered'] += 1
    else: arc[a]['ready_if_done'] += 1
out['arc'] = {str(k): v for k, v in sorted(arc.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))}
out['beats_detail'] = {b: {'arc': beats[b]['arc'], 'score': beats[b]['score'], 'missing': beats[b]['missing']} for b in order}
json.dump(out, open(B + 'context/triage/TRIAGE_1815.json', 'w'), indent=1, default=list)
print(json.dumps({k: out[k] for k in ('beats', 'pending', 'keep', 'defer', 'untouched', 'defer_reasons', 'need', 'inflight')}, default=list))
print('uncovered', len(uncovered), collections.Counter(r for _, r in uncovered))
for k, v in out['arc'].items(): print('ARC', k, v)
