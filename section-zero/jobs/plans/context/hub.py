#!/usr/bin/env python3
"""hub.py — regenerate plans/CONTEXT_HUB.md, the ONE shared map of Section Zero context.

Hadi 2026-12-11 18:35: one converging TLDR so context is visible to every part of the
worker system (every lane, chat, branch and project), never isolated. Job HUB-1836.

  python3 hub.py            # rebuild CONTEXT_HUB.md from local files + cached GitHub data
  python3 hub.py --refresh  # first refresh GitHub data into context/hub_cache.json
                            # (only if core.remaining >= 800; stops on any 403; ~25 calls)

Local data is always live (beat files, job files, completeness.score_beat, DECISIONS.json).
GitHub data (branches, last commits, merge check) comes from the cache and shows its age.
"""
import os, re, sys, json, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beatids  # BEAT-IDS-2308: B###.N point ids, letters = versions, old aliases via BEAT_IDS.md
from zoneinfo import ZoneInfo

P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
CTX = P + 'context/'
OUT = P + 'CONTEXT_HUB.md'
CACHE = CTX + 'hub_cache.json'
REPO = 'hadi-nayebi/hadosh-production-contexts'
GH = f'https://github.com/{REPO}'
JB = 'muse/sz-jobs'
PRE = 'section-zero/jobs/plans/'
NY = ZoneInfo('America/New_York')
sys.path.insert(0, CTX)


def blob(path, branch=JB):
    return f'{GH}/blob/{branch}/{PRE}{path}'


# ---------------------------------------------------------------- branch registry
# (pattern, kind, what it holds, where its context belongs)
REGISTRY = [
    ('muse/section-zero-polish', 'LIVE', 'the film: player + scene JSON + assets, linked in the video description. Ravi fast-forwards it from sz-next after phone + ear check.', 'n/a (video, not context)'),
    ('muse/sz-next', 'STAGING', 'ALL video work in progress: parity, skeletons, atoms, assets, player. EXECUTE jobs write here, serialized.', 'n/a (video, not context)'),
    ('muse/sz-jobs', 'JOBS = HUB', 'ALL context: beat files, job files, playbooks, HQ, knowledge. Write context HERE only.', 'this is the hub'),
    ('muse/sz-dashboard', 'DASHBOARD', 'Dashboard Space code + collector. Reads sz-jobs.', 'reads hub; no context of its own'),
    ('muse/sz-noema-ctx', 'HELD', 'Noema shared job docs + patches (N-SHARE 19:29, n-099; grew to 8c45088 21:14).', 'OPEN: integrate jobs/noema-ravi-fix/ into sz-jobs via job 2662, then archive'),
    ('muse/sz-beat-B040', 'HELD', 'B040 build diverged from live.', 'OPEN: merge into sz-next, then archive'),
    ('muse/sz-beat-B036-parity', 'HELD', 'old B036 R2 snapshot, superseded by sz-next (B037+ landed there 2026-12-11 20:56).', 'archive tag exists; branch delete pending Ravi (condition already met, not same commit as sz-next)'),
    ('archive/', 'ARCHIVE TAG', 'retired branches kept as tags (BRANCHES-2025, 117 deleted).', 'read-only history'),
    ('section-zero/', 'CHATGPT ORIGINAL', "ChatGPT/Codex's original build. Never push.", 'source to read, never write'),
]


def kind_of(name):
    for pat, kind, holds, merge in REGISTRY:
        if name == pat or (pat.endswith(('-', '/')) and name.startswith(pat)):
            return kind, holds, merge
    return 'OTHER', '', ''


KEY_BRANCHES = ['muse/section-zero-polish', 'muse/sz-next', 'muse/sz-jobs', 'muse/sz-dashboard',
                'muse/sz-noema-ctx', 'muse/sz-beat-B040', 'muse/sz-beat-B036-parity', 'section-zero/opening-1d']
CONTEXT_BRANCHES = ['muse/sz-noema-ctx']
TEXT = ('.md', '.json', '.csv', '.txt', '.yaml', '.yml')


# ---------------------------------------------------------------- GitHub refresh
def refresh():
    sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
    import gh
    try:
        import ghbudget; ghbudget.install('hub')   # FIX-2235: hub 6 calls/h of the 60/h reader budget
    except Exception: pass
    calls = [0]

    def get(path):
        calls[0] += 1
        st, body = gh.call('GET', path)
        if st == 403 or st == 429:
            raise SystemExit(f'GitHub {st} on {path} — stopping (no retry).')
        return st, body

    st, rl = get('/rate_limit')
    rem = rl.get('resources', {}).get('core', {}).get('remaining', 0)
    if rem < 800:
        print(f'core.remaining={rem} < 800 — not refreshing; hub uses cached data.')
        return False
    # GHBUDGET-1849: incremental. ONE matching-refs call gives every branch head; per-branch commit/tree
    # calls only for branches whose head moved since the cached refresh. sz-jobs commits come from the
    # pusher's local ledger (hidden_files/gitq/commits.jsonl), never from GitHub.
    try: old = json.load(open(CACHE))
    except Exception: old = {}
    cache = {'refreshed': datetime.datetime.now(NY).strftime('%Y-%m-%d %H:%M EST'), 'branches': [],
             'last': dict(old.get('last', {})), 'recent_jobs': old.get('recent_jobs', []),
             'merge': dict(old.get('merge', {})), 'heads': {}}
    st, refs = get(f'/repos/{REPO}/git/matching-refs/heads/')
    if st == 200:
        for r in refs:
            cache['heads'][r['ref'][11:]] = r['object']['sha']
        cache['branches'] = sorted(cache['heads'])
    else:
        cache['branches'] = old.get('branches', []); cache['heads'] = old.get('heads', {})
    oldheads = old.get('heads', {})
    moved = {b for b in cache['heads'] if cache['heads'][b] != oldheads.get(b)}
    ledger = []
    try:
        for l in open(os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/commits.jsonl')):
            try: ledger.append(json.loads(l))
            except Exception: pass
    except FileNotFoundError: pass
    if ledger:
        cache['recent_jobs'] = [{'sha': x['sha'][:7], 'date': x['date'], 'who': x['author'],
                                 'msg': x['msg'].splitlines()[0][:90]} for x in ledger[-20:][::-1]]
    for br in KEY_BRANCHES:
        if br == JB and ledger and cache['heads'].get(JB, '')[:7] == ledger[-1]['sha'][:7]:
            x = ledger[-1]; cache['last'][br] = {'sha': x['sha'][:7], 'date': x['date'], 'msg': x['msg'].splitlines()[0][:80]}
            continue
        if br not in moved and br in cache['last']:
            continue
        st, c = get(f'/repos/{REPO}/commits?sha={br}&per_page=1')
        if st == 200 and c:
            cm = c[0]['commit']
            cache['last'][br] = {'sha': c[0]['sha'][:7], 'date': cm['committer']['date'], 'msg': cm['message'].splitlines()[0][:80]}
    # merge check (text blobs on a context branch in neither the video tree nor the jobs tree):
    # only for context branches whose head moved; needs the two base trees only then.
    todo = [br for br in CONTEXT_BRANCHES if br in moved or br not in cache['merge']]
    if todo:
        trees = {}
        for br in ['muse/section-zero-polish', JB]:
            st, t = get(f'/repos/{REPO}/git/trees/{br}?recursive=1')
            trees[br] = {x['sha'] for x in t.get('tree', []) if x['type'] == 'blob'} if st == 200 else set()
            if st == 200 and br == JB:
                jobnames = {x['path'].rsplit('/', 1)[-1] for x in t.get('tree', []) if x['type'] == 'blob'}
        for br in todo:
            st, t = get(f'/repos/{REPO}/git/trees/{br}?recursive=1')
            if st != 200:
                continue
            miss, diff = [], []
            for x in t.get('tree', []):
                if x['type'] != 'blob' or not x['path'].endswith(TEXT):
                    continue
                if '/system/' in x['path'] or '/assets/' in x['path'] or x['path'].endswith('.final.json'):
                    continue  # video files: not context (context in them was migrated, MERGE-1830)
                if x['sha'] in trees['muse/section-zero-polish'] or x['sha'] in trees[JB]:
                    continue
                (diff if x['path'].rsplit('/', 1)[-1] in jobnames else miss).append(x['path'])
            cache['merge'][br] = {'only_here': len(miss), 'other_version': len(diff), 'examples': miss[:8], 'truncated': t.get('truncated', False)}
    cache['calls'] = calls[0]
    json.dump(cache, open(CACHE, 'w'), indent=1)
    print(f'refreshed with {calls[0]} GitHub calls')
    return True


# ---------------------------------------------------------------- local data
def fm(text):
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ':' in line and not line.startswith(' '):
                k, v = line.split(':', 1)
                out[k.strip()] = v.strip().strip('"')
    return out


def jobs():
    rows = []
    for f in glob.glob(P + 'jobs/ctx/*.md'):
        try:
            d = fm(open(f, errors='replace').read(3000))
        except Exception:
            continue
        if d.get('id'):
            d['row'] = os.path.basename(f)[:-3]
            rows.append(d)
    return rows


def ago(iso):
    try:
        t = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(NY)
        return t.strftime('%m-%d %H:%M')
    except Exception:
        return iso


def build():
    now = datetime.datetime.now(NY)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    from completeness import score_beat
    dec = json.load(open(CTX + 'DECISIONS.json'))
    arcs = dec['arc_steps']
    beat_arc = {beatids.canon(b['beat']): (b.get('arc') or [None])[0] for b in dec['per_beat']}
    beatfiles = sorted((f for f in glob.glob(CTX + 'B[0-9][0-9][0-9]*.md') if not beatids.is_old_alias(os.path.basename(f)[:-3])), key=beatids.sort_key)
    main_files = [f for f in beatfiles if '-ALT-' not in f]
    alt_files = [f for f in beatfiles if '-ALT-' in f]
    scores = {}
    for f in main_files:
        b = os.path.basename(f)[:-3]
        try:
            scores[b] = score_beat(f)
        except Exception:
            scores[b] = {'score': 0, 'plan_ready': False, 'gaps_open': 0}
    noema_beats = sum(1 for f in main_files if re.search(r'^## NOEMA', open(f, errors='replace').read(), re.M))
    J = jobs()
    from collections import Counter
    st = Counter(j.get('status', '?') for j in J)
    by_beat = {}
    for j in J:
        for b in [beatids.canon(x) for x in beatids.ID_RX.findall(j.get('beat', ''))]:
            if j.get('status') in ('done', 'done-unreviewed', 'running', 'claimed') and j.get('updated', '') > by_beat.get(b, ('', ''))[0]:
                by_beat[b] = (j.get('updated', ''), j['id'], j.get('status'))
    plan_ready = sum(1 for s in scores.values() if s['plan_ready'])
    avg = round(100 * sum(s['score'] for s in scores.values()) / max(1, len(scores)), 1)
    merge = cache.get('merge', {})
    not_merged = [b for b, m in merge.items() if m.get('only_here', 0) > 0 and b in CONTEXT_BRANCHES]

    L = []
    w = L.append
    w('# CONTEXT HUB — Section Zero (load this first)')
    w('')
    w(f'Updated {now:%Y-%m-%d %H:%M} EST by `context/hub.py` (job HUB-1836). GitHub part cached {cache.get("refreshed", "never")}.')
    w('')
    w('**One file system.** Every lane, chat, worker and Noema reads and writes context on ONE branch:')
    w(f'`{JB}`, folder `{PRE}` ([open]({GH}/tree/{JB}/{PRE.rstrip("/")})). Local copy: `~/workspace/section-zero/polish/plans/`.')
    w('')
    w(f'- Beat files: **{len(main_files)}** + {len(alt_files)} alternates — `context/<BEAT>.md`, one per beat, every job appends there')
    # CONVERGE-2235: list EVERY status so buckets sum to the total (was omitting
    # waiting-context/skipped/machine-checked/duplicate/waiting-hadi = 601 files).
    _labels = {'done': 'done', 'done-unreviewed': 'to review'}
    _parts = [f'{_labels.get(k, k)} {st[k]}' for k in
              ('done', 'done-unreviewed', 'running', 'claimed', 'pending', 'deferred')
              if st.get(k)]
    _parts += [f'{k} {st[k]}' for k in sorted(st)
               if k not in ('done', 'done-unreviewed', 'running', 'claimed', 'pending', 'deferred')]
    w(f'- Jobs: **{len(J)}** files — ' + ' · '.join(_parts))
    w(f'- Ready to plan: **{plan_ready} / {len(main_files)}** beats · average completeness {avg}%')
    w(f'- Noema findings folded in: {noema_beats} beat files have a `## NOEMA` section (raw, unreviewed)')
    noema_only = merge.get('muse/sz-noema-ctx', {}).get('only_here', '?')
    w(f'- Still open: Noema job docs shared on `muse/sz-noema-ctx` ({noema_only} text files only there, N-SHARE 19:29, head 8c45088 21:14) \u2014 OPEN: integrate into sz-jobs; B035 pulse change in tag `archive/muse-sz-noema-earlier-b031-035`' + (f'; text files only on {", ".join(not_merged)}' if not_merged else ''))
    w('- Video edits never happen here: EXECUTE jobs work on `muse/sz-next`; only Ravi fast-forwards `muse/section-zero-polish` (live).')
    w('')
    w('## Branch model')
    w('')
    w('BRANCHES-2025 (Hadi 2026-12-11 20:24: no random branches). Three long-lived Section Zero branches, nothing else:')
    w('')
    w('| Branch | Role | Who writes |')
    w('|---|---|---|')
    w('| `muse/section-zero-polish` | LIVE film (linked in the video description, feeds the Pages player) | Ravi only, fast-forward from `muse/sz-next` after phone + ear check |')
    w('| `muse/sz-next` | Staging for ALL video work: parity, skeletons, atoms, assets, player | EXECUTE jobs, one at a time per file, serialized commits |')
    w('| `muse/sz-jobs` | Context + job files (this hub) | every job, through the single pusher |')
    w('')
    w('Plus `muse/sz-dashboard` (Dashboard Space mirror, Dashboard chat only). Rules: never create a per-beat, per-fix or per-lane branch; old branches are kept as tags `archive/<branch-with-dashes>` and deleted. Held for now: `muse/sz-beat-B040` (merge into sz-next), `muse/sz-noema-ctx` (integration job 2662), `muse/sz-beat-B036-parity` (old B036 R2 snapshot superseded by sz-next; archive tag exists, delete pending Ravi).')
    w('')
    w('Jump: [Where everything lives](#where-everything-lives) · [Lanes](#lanes) · [Story spine](#story-spine) · [ARC steps](#per-arc-step) · [Recent](#recent) · [Cross-project](#cross-project)')
    w('')

    w('## Where everything lives')
    w('')
    w('### GitHub branches (repo hadosh-production-contexts)')
    w('')
    w('| branch | kind | holds | last commit | context merged into sz-jobs? |')
    w('|---|---|---|---|---|')
    last = cache.get('last', {})
    for br in KEY_BRANCHES:
        k, holds, mg = kind_of(br)
        lc = last.get(br)
        lcs = f'{ago(lc["date"])} `{lc["sha"]}`' if lc else '—'
        m = merge.get(br)
        if m:
            mg = mg + (f' · last check: {m["only_here"]} text files only here' + (f' (e.g. {", ".join(e.rsplit("/",1)[-1] for e in m["examples"][:3])})' if m['examples'] else '') + f', {m["other_version"]} older copies of files sz-jobs has' if m['only_here'] or m['other_version'] else ' · last check: nothing missing')
        w(f'| `{br}` | {k} | {holds} | {lcs} | {mg} |')
    allb = cache.get('branches', [])
    if allb:
        groups = Counter(kind_of(b)[0] for b in allb if b not in KEY_BRANCHES)
        w('')
        w('Other branches (' + str(len(allb) - len([b for b in KEY_BRANCHES if b in allb])) + '): ' + ' · '.join(f'{k} {n}' for k, n in groups.most_common()) + '. Build/tool branches hold video work, not context; what they mean for a beat is written in its beat file.')
    w('')
    w('### Google Drive (EarthOne account)')
    w('')
    w('- Hadosh Studio - Muse: `1Rmmhmf52K8arPaOz8aRWDGxQknj_nOzZ` — heavy files, renders, review clips')
    w('- Section Zero folder: `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa` — review-clips/, renders/, working/, hq/, Noema tarballs')
    w('- Noema HQ: Drive folder HQ-mailbox `1gxWo__E4zCYKfa-djfpjb_7plobOlHQx` — one create-only file per Ravi ↔ Noema message (ESC-HQ-MAILBOX-1255, L-806); legacy file `1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV` = read-only archive; read both via hq/noema/pull_hq.sh')
    w('- Hadi review Doc (comments): `1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0` · narration Doc `1AXMDLy1vIEFkwxaH6YuVs_pSWeLEkIO8HP22H6LO3IE`')
    w('')
    w('### This VM (Ravi)')
    w('')
    w('- Context = `~/workspace/section-zero/polish/plans/` (mirror of the hub branch)')
    w('- ChatGPT packages (primary sources) = `~/workspace/section-zero/assets-intake/` (27 folders) · cut = `review-cut-2e35928.mp4`')
    w('- Goal bookkeeping = `~/workspace/goals/section-zero-polish-through-language-space/hidden_files/`')
    w('')

    w('## Lanes')
    w('')
    w('Each lane writes ONLY to sz-jobs (via `context/jobcommit.py`), never to its own branch. Talk through `hq/HQ.json`.')
    w('')
    w('| lane | writes | must load |')
    w('|---|---|---|')
    w('| Main chat (HQ) | job numbers, HQ acks, dispatch | this hub, all sections |')
    w('| Context side chat + dispatcher | beat files, job files, reports | hub top + ARC steps + Story spine |')
    w('| Learning side chat | `knowledge/`, STD rows, `## STANDARDS`, TIMINGS | hub top + Lanes + ARC steps |')
    w('| Dashboard side chat | reads hub + job files; code on `muse/sz-dashboard` | hub top + Where everything lives |')
    w('| Reviews side chat | AGENTS.md files, instruction edits | hub top + Recent |')
    w('| Noema (second Muse) | her job docs → `muse/sz-jobs` (shared space, Hadi 19:27); findings land as `## NOEMA` in beat files | hub top + ARC steps + Story spine |')
    w('')

    w('## Story spine')
    w('')
    for name, f, what in [
        ('Hadi arc skeleton', 'context/HADI_ARC_20261211-1635.md', 'ARC steps + thirteen-arrow rule + ending expansion'),
        ('Hadi walkthrough', 'context/HADI_WALKTHROUGH_20261211-1352.md', 'B036 → house reveal, mandatory'),
        ('Hadi ending', 'context/HADI_ENDING_20261211-1729.md', 'attention, 2017 callback, Section One teaser'),
        ('Ending map (proposal)', 'context/ENDING_MAP_PROPOSAL.md', 'open: runtime 15:28 vs 13:18'),
        ('Source map', 'context/SOURCE_MAP.md', 'which ChatGPT package is the authority per beat'),
        ('Section One sources', 'context/SECTION_ONE_SOURCES.md', 'next episode material'),
        ('Resources register', 'context/RESOURCES.md', 'sources found by scouts'),
        ('Worker brief', 'context/WORKER_BRIEF.md', 'how a context job is done'),
        ('CTX playbook', 'playbooks/CTX.md', 'context job rules'),
    ]:
        w(f'- [{name}]({blob(f)}) — {what}')
    w('')

    w('## Per ARC step')
    w('')
    w('| ARC | name | beats | files | avg % | plan-ready | open gaps | latest job |')
    w('|---|---|---|---|---|---|---|---|')
    for a in arcs:
        bs = [b for b, n in beat_arc.items() if n == a['arc']]
        have = [b for b in bs if b in scores]
        av = round(100 * sum(scores[b]['score'] for b in have) / max(1, len(have)))
        pr = sum(1 for b in have if scores[b]['plan_ready'])
        gaps = sum(int(scores[b].get('gaps_open') or 0) for b in have)
        lj = max((by_beat[b] for b in bs if b in by_beat), default=None)
        ljs = f'{lj[1]} ({lj[0][11:16]})' if lj else '—'
        w(f'| {a["arc"]} | {a["name"]} | {a["first"]}–{a["last"]} | {len(have)}/{len(bs)} | {av} | {pr} | {gaps} | {ljs} |')
    w('')
    w('ARC v2 (22 steps, ending expanded) is a draft until Hadi answers the runtime question.')
    w('')

    w('## Recent')
    w('')
    rj = cache.get('recent_jobs', [])
    if rj:
        w(f'Last {len(rj)} commits on sz-jobs (cached {cache.get("refreshed")}):')
        w('')
        for c in rj:
            w(f'- {ago(c["date"])} `{c["sha"]}` {c["who"]}: {c["msg"]}')
    else:
        w('No cached commit list yet (run `hub.py --refresh`).')
    w('')
    w('Recently finished locally:')
    w('')
    done = sorted([j for j in J if j.get('status') in ('done', 'done-unreviewed')], key=lambda j: j.get('updated', ''), reverse=True)[:10]
    for j in done:
        w(f'- {j.get("updated", "")[11:16]} {j["id"]} ({j.get("beat", "")}, {j.get("status")})')
    w('')

    w('## Cross-project')
    w('')
    w('Context that lives outside this branch but feeds Section Zero:')
    w('')
    w(f'- Previous video "3.2 Quadrillion Tokens" transcript: [`quadrillions/m3-editorial-cut` film/authoring/m5/transcript.md]({GH}/blob/quadrillions/m3-editorial-cut/film/authoring/m5/transcript.md) — Unit 3 names the 2017 paper')
    w('- Workshop series outline (Section One = 2017 → ChatGPT): Drive `11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL` (DONE-Workshop-Outline-Plan.md)')
    w('- Section One run of show: repo `hadosh_videos`, main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md`')
    w("- ChatGPT's original Section Zero: branch `section-zero/opening-1d`, folder `section-zero/` (read only)")
    w('- Older explainer content: branch `handoff/explainer-content-2026-10-21` CONTENT.json')
    w('')
    w('_Generated file. Do not hand-edit; change `context/hub.py`._')
    open(OUT, 'w').write('\n'.join(L) + '\n')
    print(f'wrote {OUT} ({len(L)} lines)')


if __name__ == '__main__':
    if '--help' in sys.argv or '-h' in sys.argv:
        print('usage: hub.py [--refresh [--force]]  # regenerate plans/CONTEXT_HUB.md; --refresh first updates GitHub cache')
        sys.exit(0)
    if '--refresh' in sys.argv:
        # GHBUDGET-1849: ~25 calls per refresh -> at most one refresh per 10 min, whoever asks
        import time as _t
        fresh = os.path.exists(CACHE) and _t.time() - os.path.getmtime(CACHE) < 600 and '--force' not in sys.argv
        try:
            if fresh: print('hub_cache.json refreshed <10 min ago — reusing it (0 GitHub calls; --force to override)')
            else: refresh()
        except SystemExit as e:
            print(e)
    build()
