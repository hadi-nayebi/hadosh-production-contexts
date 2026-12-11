#!/usr/bin/env python3
"""Section Zero — CONTEXT SPACE as a network (read-only on beat files).

  ~/workspace/tools/venv-graph/bin/python ctxgraph.py [--json]
  -> ~/workspace/your_files/section-zero/context-network-<HHMM>.png   (phone portrait network)
  -> ~/workspace/your_files/section-zero/context-importance-<HHMM>.png (treemap: what matters most)
  -> plans/context/CTXGRAPH.json (metrics, leverage list, unknowns) — CONTEXT_SPACE.md is written from it by hand-free code

GRAPH (all from files at run time):
  nodes: group (G1-G6 from COMPLETENESS.json), beat (124 beat files), concept (C###-ids found in beat files /
         knowledge/concepts), source (src: values bucketed: intake folder, cut, live, script, hadi, memory-pointer,
         context-file, none), missing (one node per requirement row; edge beat->row when the row is NOT met).
  edges: beat-group, beat-concept (role teaches/relies/sets_up when the line says so, else mentions),
         beat-source (cites, weight = number of src lines), beat-beat (HANDOFF A>B and concept dependency),
         beat-missing.
  KNOWN = beat with score >= .5 ; KNOWN UNKNOWN = missing-row edges + open GAPS ; UNKNOWN-UNKNOWN candidates =
         beats with no concept and no source but narration, concepts never relied on later, intake folders with
         0 cites, beats with no source package, walkthrough steps whose beats have no evidence.
IMPORTANCE weight per (row, zone) = beats in zone missing the row x row dependency weight x zone closeness
  zone closeness: build front G3 (B034-B048) = 3, neighbours G2/G4 = 2, rest = 1.
  row dependency weight = how many other rows a PLAN needs it for (cut/clock 3: every timed row hangs on them;
  frames/live/handoff 2: parity + continuity; others 1).
"""
import os, re, sys, glob, json, datetime, collections
from zoneinfo import ZoneInfo
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import squarify

B = os.path.expanduser('~/workspace/section-zero/polish/plans/')
C = B + 'context/'
INTAKE = os.path.expanduser('~/workspace/section-zero/assets-intake/')
OUT = os.path.expanduser('~/workspace/your_files/section-zero/')
sys.path.insert(0, C)
from completeness import score_beat  # one scorer for everyone

now = datetime.datetime.now(ZoneInfo('America/New_York'))
HHMM = now.strftime('%H%M')
COMP = json.load(open(C + 'COMPLETENESS.json'))
REQ = COMP['req_keys']
GROUPS = COMP['groups']
FOLDERS = sorted(d for d in os.listdir(INTAKE) if os.path.isdir(INTAKE + d) and not d.startswith('_'))
ROWW = {'cut': 3, 'clock': 3, 'frames': 2, 'live': 2, 'handoff': 2}
LABEL = {'clock': 'Clock', 'cut': 'Cut events', 'frames': 'Our frames', 'live': 'Live sync', 'chatgpt': 'ChatGPT code',
         'hadi': "Hadi's words", 'style': 'Style', 'concepts': 'Concepts', 'audio': 'Audio', 'assets': 'Assets',
         'handoff': 'Hand-offs'}

def num(b):
    m = re.match(r'B(\d+)', b); return int(m.group(1)) if m else 0

def group_of(b):
    n = num(b)
    for g in GROUPS:
        if num(g['first']) <= n <= num(g['last']): return g['id']
    return GROUPS[-1]['id']

def zone(b):
    g = group_of(b); return 3 if g == 'G3' else 2 if g in ('G2', 'G4') else 1

def src_bucket(s):
    s = s.strip().strip('`')
    low = s.lower()
    if low in ('none', '?', 'unmeasured', 'n/a', ''): return 'none'
    if re.fullmatch(r'[\d\-\s\.l\]\)]+|l\d+.*', low) or len(low) < 4: return None   # split fragments, not sources
    if 'memory' in low or 'agents.md' in low or "chatgpt's story" in low or 'cut is the floor' in low: return 'memory (pointer)'
    if low.startswith('hadi') or 'doc_comments' in low or 'walkthrough' in low or low.startswith('comment 20') \
            or low.startswith('doc 1r4') or 'muse.db' in low: return "Hadi"
    if low.startswith('cut') or 'cut-keys' in low or 'review-cut' in low or 'jobs/ctx-c-' in low: return 'cut frames'
    if low.startswith('live') or re.match(r'b\d{3}-\d{3}\.json', low) or 'fragment' in low or 'prims[' in low \
            or low in ('signals', 'cues'): return 'live JSON'
    if 'census' in low or 'audio_runs' in low: return 'census scripts'
    if re.search(r'\.(blend|png|ttf|wav|mp3|mp4)\b', low): return 'asset files'
    if 'knowledge/concepts' in low: return 'context files'
    if 'final_script' in low: return 'script'
    seg = s.split('/')[0]
    if seg in FOLDERS: return 'intake:' + seg
    for f in FOLDERS:
        if s.startswith('assets-intake/' + f) or ('/' + f + '/') in s: return 'intake:' + f
    if re.match(r'B\d{3}', s) or s.endswith('.md') or 'CLOCK' in s: return 'context files'
    if s.endswith('.py'): return 'census scripts'
    return 'other'

CONC = re.compile(r'\bC\d{3}(?:-\d{3})?-\d+\b')

beats, G = {}, nx.Graph()
for g in GROUPS: G.add_node(g['id'], kind='group', label=g['name'])
for r in REQ: G.add_node('miss:' + r, kind='missing', label=LABEL[r])
teach, relied = collections.defaultdict(set), collections.defaultdict(set)
for p in sorted(glob.glob(C + 'B*.md')):
    b = os.path.basename(p)[:-3]
    if not re.match(r'B\d{3}[a-z]?$', b): continue
    t = open(p).read()
    sc = score_beat(p)
    narr = re.search(r'\*\*narration\*\*: (.+?) — src', t)
    beats[b] = {'score': sc['score'], 'rows': sc['rows'], 'gaps': sc['gaps_open'], 'plan_ready': sc['plan_ready'],
                'srcs': collections.Counter(), 'concepts': set(), 'narr': narr.group(1) if narr else ''}
    G.add_node(b, kind='beat', score=sc['score'], gaps=sc['gaps_open'])
    G.add_edge(b, group_of(b), kind='in')
    for s in re.findall(r'src: ([^—;\n]+)', t):
        for part in re.split(r',\s*|\s+\+\s+', s):
            part = re.sub(r'[:#@].*', '', part.strip())
            if not part: continue
            k = src_bucket(part)
            if k: beats[b]['srcs'][k] += 1
    for k, v in beats[b]['srcs'].items():
        if k == 'none': continue
        G.add_node('src:' + k, kind='source', label=k)
        G.add_edge(b, 'src:' + k, kind='cites', w=v)
    for line in t.splitlines():
        ids = CONC.findall(line)
        if not ids: continue
        for c in ids:
            beats[b]['concepts'].add(c)
            G.add_node(c, kind='concept')
            role = 'teaches' if 'TEACHES' in line.split(c)[0][-80:] or line.lstrip('- *').startswith(c) else \
                   'relies' if 'RELIES' in line else 'mentions'
            G.add_edge(b, c, kind=role)
        if 'RELIES ON' in line:
            for c in CONC.findall(line.split('RELIES ON', 1)[1]): relied[c].add(b)
        if 'TEACHES' in line:
            for c in CONC.findall(line.split('TEACHES', 1)[1].split('RELIES')[0]): teach[c].add(b)
    for a, z in re.findall(r'HAND-(B\d{3})-(B\d{3})', t):
        G.add_edge(a, z, kind='handoff')
    for r, v in sc['rows'].items():
        if v is False: G.add_edge(b, 'miss:' + r, kind='missing')
# knowledge/concepts per-beat lines too
for p in glob.glob(B + 'knowledge/concepts/*.md'):
    for line in open(p).read().splitlines():
        m = re.match(r'- (B\d{3}[a-z]?)\b.*TEACHES(.*?)RELIES ON(.*?)(SETS UP|$)', line)
        if not m or m.group(1) not in beats: continue
        b = m.group(1)
        pref = re.search(r'C\d{3}(?:-\d{3})?', m.group(2) + line)
        for c in CONC.findall(m.group(2)): teach[c].add(b); G.add_node(c, kind='concept'); G.add_edge(b, c, kind='teaches'); beats[b]['concepts'].add(c)
        for c in CONC.findall(m.group(3)): relied[c].add(b); G.add_node(c, kind='concept'); G.add_edge(b, c, kind='relies')
# concept dependency beat->beat
for c, rs in relied.items():
    for tb in teach.get(c, ()):
        for rb in rs:
            if tb != rb: G.add_edge(tb, rb, kind='concept-dep')

# ---- metrics
evid = G.copy(); evid.remove_nodes_from([n for n in G if str(n).startswith('miss:')] + [g['id'] for g in GROUPS])
comps = sorted(nx.connected_components(evid), key=len, reverse=True)
deg = {b: evid.degree(b) for b in beats}
btw = nx.betweenness_centrality(evid, k=min(200, len(evid)), seed=1)
bridges = [e for e in nx.bridges(evid) if any(x in beats for x in e)] if nx.number_of_nodes(evid) else []
src_cites = collections.Counter()
for b in beats.values():
    for k, v in b['srcs'].items(): src_cites[k] += v
unused = [f for f in FOLDERS if src_cites.get('intake:' + f, 0) == 0]
no_concept = [b for b in beats if not beats[b]['concepts']]
orphans = [b for b in beats if deg[b] == 0]
never_paid = sorted(c for c in teach if not relied.get(c))
known = [b for b in beats if beats[b]['score'] >= .5]
memory_only = [b for b in beats if set(k for k in beats[b]['srcs'] if k not in ('none', 'other')) <= {'memory (pointer)'}]
miss_edges = sum(1 for b in beats for v in beats[b]['rows'].values() if v is False)
gaps_total = sum(beats[b]['gaps'] for b in beats)
pointer_share = round(src_cites['memory (pointer)'] / max(1, sum(v for k, v in src_cites.items() if k != 'none')), 2)

# ---- importance (row x zone)
imp = collections.Counter()
for b, d in beats.items():
    for r, v in d['rows'].items():
        if v is False: imp[(r, zone(b))] += ROWW.get(r, 1) * zone(b)
ZN = {3: 'build front', 2: 'next to it', 1: 'later / early'}
lever = collections.Counter()
for (r, z), w in imp.items(): lever[r] += w
reports_unpasted = []
for p in sorted(glob.glob(C + 'reports/CTX-*.md')):
    rid = os.path.basename(p)[:-3]
    m = re.search(r'CTX-(AUD|P|CPT|CODE|ASSET|HAND|C|L|S|DOC|H)-(B\d{3})', rid)
    if not m or m.group(2) not in beats: continue
    bt = open(C + m.group(2) + '.md').read()
    if rid not in bt: reports_unpasted.append(rid)

res = {'generated': now.strftime('%Y-%m-%d %H:%M EST'), 'nodes': G.number_of_nodes(), 'edges': G.number_of_edges(),
       'beats': len(beats), 'concepts': sum(1 for n, d in G.nodes(data=True) if d.get('kind') == 'concept'),
       'sources': sum(1 for n, d in G.nodes(data=True) if d.get('kind') == 'source'),
       'components': len(comps), 'largest_component': len(comps[0]) if comps else 0,
       'known_beats': len(known), 'missing_row_edges': miss_edges, 'gaps_open': gaps_total,
       'orphan_beats': orphans, 'memory_only_beats': memory_only, 'no_concept_beats': len(no_concept), 'never_paid_concepts': never_paid,
       'unused_intake_folders': unused, 'memory_pointer_share': pointer_share,
       'source_cites': dict(src_cites.most_common()),
       'top_central_beats': sorted(((round(btw[b], 3), b) for b in beats), reverse=True)[:8],
       'bridges': [list(e) for e in bridges[:20]],
       'leverage_rows': [(r, w, sum(1 for b in beats if beats[b]['rows'][r] is False)) for r, w in lever.most_common()],
       'importance': [(r, ZN[z], w) for (r, z), w in imp.most_common()],
       'reports_unpasted': reports_unpasted}
json.dump(res, open(C + 'CTXGRAPH.json', 'w'), indent=1)

# ---- drawing helpers
BG, INK, MUTED = '#101418', '#F2EFE6', '#8C939B'
def col(s):
    return '#D9483B' if s < .2 else '#E8A33D' if s < .5 else '#4CB782'
plt.rcParams['font.family'] = 'DejaVu Sans'

# ---- NETWORK PNG: concepts | beats spine | sources ; missing rows at bottom
fig = plt.figure(figsize=(10.8, 19.2), dpi=100, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1080); ax.set_ylim(1920, 0); ax.axis('off')
ax.text(40, 70, 'CONTEXT SPACE', color=INK, fontsize=40, weight='bold')
ax.text(40, 118, f'{len(beats)} beats · {res["concepts"]} concepts · {res["sources"]} source kinds · {miss_edges} missing pieces',
        color=MUTED, fontsize=15)
order = sorted(beats, key=lambda b: (num(b), b))
top, bot = 190, 1500
pos = {}
for i, b in enumerate(order):
    pos[b] = (540, top + (bot - top) * i / max(1, len(order) - 1))
cy = collections.defaultdict(list)
for c in [n for n, d in G.nodes(data=True) if d.get('kind') == 'concept']:
    ys = [pos[b][1] for b in G.neighbors(c) if b in pos]
    if ys: cy[c] = sum(ys) / len(ys)
for c, y in cy.items(): pos[c] = (200 + 60 * (hash(c) % 3), y)
srcs = sorted([n for n, d in G.nodes(data=True) if d.get('kind') == 'source'], key=lambda s: -src_cites[s[4:]])[:18]
for i, s in enumerate(srcs):
    ys = [pos[b][1] for b in G.neighbors(s) if b in pos]
    pos[s] = (880, top + (bot - top) * i / max(1, len(srcs) - 1))
for u, v, d in G.edges(data=True):
    if u in pos and v in pos and d['kind'] in ('cites', 'teaches', 'relies', 'mentions'):
        a = .10 if d['kind'] == 'cites' else .25
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color='#5B8DEF' if d['kind'] == 'cites' else '#B48CF2', lw=.6, alpha=a, zorder=1)
    if d['kind'] in ('handoff', 'concept-dep') and u in beats and v in beats:
        ax.annotate('', xy=(pos[v][0] + 18, pos[v][1]), xytext=(pos[u][0] + 18, pos[u][1]),
                    arrowprops=dict(arrowstyle='-', color='#E8E2C9', lw=.8, alpha=.35, connectionstyle='arc3,rad=-.5'))
for b in order:
    x, y = pos[b]; d = beats[b]
    ax.scatter([x], [y], s=40 + 20 * min(d['gaps'], 20), c=col(d['score']), edgecolors='none', zorder=3)
    if b in memory_only: ax.scatter([x], [y], s=150, facecolors='none', edgecolors='#FFFFFF', linewidths=1.2, zorder=4)
for c in cy: ax.scatter([pos[c][0]], [pos[c][1]], s=26, c='#B48CF2', zorder=3)
for s in srcs:
    k = s[4:]; ax.scatter([pos[s][0]], [pos[s][1]], s=40 + 3 * src_cites[k], c='#5B8DEF' if k != 'memory (pointer)' else '#6B6F75', zorder=3)
    ax.text(pos[s][0] + 22, pos[s][1] + 5, k.replace('intake:', ''), color=INK, fontsize=12)
for g in GROUPS:
    ys = [pos[b][1] for b in order if group_of(b) == g['id']]
    if not ys: continue
    ax.plot([620, 620], [min(ys), max(ys)], color=INK, lw=3, alpha=.6)
    ax.text(632, (min(ys) + max(ys)) / 2, f"{g['id']} {round(g['score_pct'])}%", color=INK, fontsize=15, weight='bold', va='center')
ax.text(150, 165, 'CONCEPTS', color='#B48CF2', fontsize=16, weight='bold')
ax.text(470, 165, 'BEATS', color=INK, fontsize=16, weight='bold')
ax.text(840, 165, 'SOURCES', color='#5B8DEF', fontsize=16, weight='bold')
# missing row bars
y0 = 1560
ax.text(40, y0, 'MISSING  (beats without it)', color='#D9483B', fontsize=18, weight='bold')
rc = [(r, sum(1 for b in beats if beats[b]['rows'][r] is False)) for r in REQ]
rc.sort(key=lambda x: -x[1])
for i, (r, n) in enumerate(rc):
    xx = 40 + (i % 2) * 520; yy = y0 + 40 + (i // 2) * 52
    ax.add_patch(plt.Rectangle((xx, yy - 15), 260 * n / len(beats), 26, color='#D9483B', alpha=.9))
    ax.text(xx + 275, yy, f'{LABEL[r]}  {n}', color=INK, fontsize=15, va='center')
mo = [b for b in order if b in memory_only]
if mo:
    ys = [pos[b][1] for b in mo]
    ax.text(300, (min(ys) + max(ys)) / 2, f'{len(mo)} beats\nhang on\nmemory\nnotes only', color=INK, fontsize=17, weight='bold', ha='center', va='center')
ax.text(40, 1900, f'green ≥50% · amber 20–49% · red <20% · bigger dot = more open gaps · white ring = only memory notes, no real source · {res["generated"]} · src context/ctxgraph.py',
        color=MUTED, fontsize=10)
os.makedirs(OUT, exist_ok=True)
NET = OUT + f'context-network-{HHMM}.png'
fig.savefig(NET, facecolor=BG); plt.close(fig)

# ---- IMPORTANCE treemap
front = collections.Counter(); 
for (r, z), w in imp.items():
    if z == 3: front[r] += w
items = [(w, r) for r, w in lever.most_common()]
fig = plt.figure(figsize=(10.8, 19.2), dpi=100, facecolor=BG)
ax = fig.add_axes([0.03, 0.06, 0.94, 0.80]); ax.axis('off')
fig.text(.04, .955, 'WHAT MATTERS MOST', color=INK, fontsize=40, weight='bold')
fig.text(.04, .93, 'bigger block = fills more plan-ready gaps', color=MUTED, fontsize=17)
fig.text(.04, .905, 'size = beats missing it × how much a plan leans on it × closeness to B034–B048', color=MUTED, fontsize=12)
rects = squarify.squarify(squarify.normalize_sizes([i[0] for i in items], 100, 100), 0, 0, 100, 100)
for rct, (w, r) in zip(rects, items):
    hot = front[r] / max(1, w)
    fc = '#D9483B' if hot >= .12 else '#E8A33D' if hot > 0 else '#5B6470'
    ax.add_patch(plt.Rectangle((rct['x'], rct['y']), rct['dx'], rct['dy'], facecolor=fc, edgecolor=BG, lw=5))
    lab = LABEL[r]; nb = sum(1 for b in beats if beats[b]['rows'][r] is False)
    if rct['dx'] < 22 and ' ' in lab: lab = lab.replace(' ', '\n', 1)
    longest = max(len(x) for x in lab.split('\n'))
    fs = max(9, min(34, rct['dx'] * 10.15 / (longest * .80 * 1.39), rct['dy'] * 15.4 / 5))
    ax.text(rct['x'] + 1.5, rct['y'] + rct['dy'] - 1.5, lab, color=INK, fontsize=fs, weight='bold', va='top')
    ax.text(rct['x'] + 1.5, rct['y'] + 1.5, f'{nb} beats', color=INK, fontsize=max(9, fs * .5), va='bottom', alpha=.9)
ax.set_xlim(0, 100); ax.set_ylim(0, 100)
fig.text(.04, .035, 'red = also missing at the build front B034–B048 · amber = a little · grey = not there', color=INK, fontsize=14)
fig.text(.04, .015, f'{res["generated"]} · src context/ctxgraph.py + completeness.py', color=MUTED, fontsize=10)
IMP = OUT + f'context-importance-{HHMM}.png'
fig.savefig(IMP, facecolor=BG); plt.close(fig)
res['png'] = [NET, IMP]
json.dump(res, open(C + 'CTXGRAPH.json', 'w'), indent=1)
print(json.dumps(res if '--json' in sys.argv else {k: res[k] for k in ('generated', 'nodes', 'edges', 'components', 'known_beats', 'missing_row_edges', 'gaps_open', 'png')}, indent=1, default=str))
