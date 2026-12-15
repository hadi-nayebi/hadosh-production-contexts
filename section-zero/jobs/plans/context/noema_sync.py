#!/usr/bin/env python3
"""Noema sync check (Hadi 2026-12-11 21:09: "You must be supervising Noema, you are responsible for its bad
behaviour... communicate with it so that it starts to work in sync with you").

No GitHub calls. Reads:
  * owner: noema job files  plans/jobs/ctx/*.md   (claimed / running / done-unreviewed / done, `updated`)
  * her commits: pusher ledger (goal hidden_files/gitq/commits.jsonl) + jobgrowth cache (context/.jobgrowth_cache.json)
    author == noema  or  trailer `author-agent: noema`
  * her Drive HQ: hq/noema/HQ.json after `bash hq/noema/pull_hq.sh` (skip pull with --no-pull)

Usage:
  noema_sync.py            one status line
  noema_sync.py --json     machine-readable
  noema_sync.py --act      status line, then if she has 0 claims and 0 shared commits for 30+ min while
                           owner:noema rows are pending: prints NUDGE: <exact text> for the TLDR worker to post
                           (this script never posts).
"""
import datetime as dt, glob, json, os, re, subprocess, sys
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/New_York')
HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)
JOBS = os.path.join(PLANS, 'jobs', 'ctx')
HQDIR = os.path.join(os.path.dirname(PLANS), 'hq', 'noema')
G = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files')
LEDGER = os.path.join(G, 'gitq', 'commits.jsonl')
GCACHE = os.path.join(HERE, '.jobgrowth_cache.json')
STALE_MIN = 30
TIER_ORDER = {'T0': 0, 'T1': 1, 'T2': 2, 'T3': 3, 'T4': 4}


def fm(text):
    if not text.startswith('---'):
        return None
    end = text.find('\n---', 3)
    if end < 0:
        return None
    d = {}
    for line in text[3:end].splitlines():
        m = re.match(r'^([A-Za-z_]+):\s*(.*)$', line)
        if m:
            d[m.group(1)] = m.group(2).strip().strip('"')
    return d


def ptime(s):
    if not s:
        return None
    s = str(s).strip()
    for f in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%dT%H:%M:%S%z'):
        try:
            t = dt.datetime.strptime(s.replace(' EST', '').replace(' EDT', ''), f)
            if f.endswith('Z'):
                return t.replace(tzinfo=dt.timezone.utc).astimezone(TZ)
            return t.astimezone(TZ) if t.tzinfo else t.replace(tzinfo=TZ)
        except ValueError:
            pass
    return None


def is_noema(author, msg):
    return 'noema' in (author or '').lower() or re.search(r'author-agent:\s*noema', msg or '', re.I) is not None


def commits():
    seen = {}
    if os.path.exists(LEDGER):
        for line in open(LEDGER, encoding='utf-8', errors='replace'):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            seen[r.get('sha')] = (r.get('author'), r.get('msg'), r.get('date'))
    if os.path.exists(GCACHE):
        try:
            for sha, r in json.load(open(GCACHE)).items():
                seen.setdefault(sha, (r.get('author'), r.get('msg'), r.get('date')))
        except ValueError:
            pass
    out = []
    for sha, (a, m, d) in seen.items():
        if is_noema(a, m):
            out.append((ptime(d), sha, (m or '').splitlines()[0][:100]))
    return sorted([c for c in out if c[0]], key=lambda c: c[0])


def hq(pull=True):
    if pull:
        try:
            subprocess.run(['bash', os.path.join(HQDIR, 'pull_hq.sh')], capture_output=True, timeout=90)
        except Exception:
            pass
    for name in ('drive_fresh.json', 'HQ.json'):
        p = os.path.join(HQDIR, name)
        try:
            d = json.load(open(p))
            m = d.get('messages', d) if isinstance(d, dict) else d
            if m:
                return m, name
        except Exception:
            continue
    return [], None


def main():
    now = dt.datetime.now(TZ)
    win = now - dt.timedelta(minutes=STALE_MIN)
    rows = []
    for p in glob.glob(os.path.join(JOBS, '*.md')):
        d = fm(open(p, encoding='utf-8', errors='replace').read(4000))
        if d and d.get('owner') == 'noema':
            d['_row'] = os.path.basename(p)[:-3]
            d['_t'] = ptime(d.get('updated'))
            rows.append(d)
    st = lambda s: [r for r in rows if r.get('status') == s]
    recent = lambda rs: [r for r in rs if r['_t'] and r['_t'] >= win]
    claimed, running = st('claimed'), st('running')
    done30 = recent(st('done-unreviewed') + st('done'))
    pending = st('pending')
    def prio(r):  # what moves the film for her lane first: rows closing plan-ready on her beats B041-B048
        m = re.match(r'B(\d+)', r.get('beat', '') or '')
        hers = m is not None and 41 <= int(m.group(1)) <= 48
        t = r.get('tier', 'T4')
        if t == 'T2' and hers: p = 0
        elif t == 'T2': p = 1
        elif r.get('family') == 'TX' and r.get('scope') == 'open': p = 2
        elif t in ('T0', 'T1', 'T3') and r.get('scope') != 'keep-only': p = 3
        elif t == 'T4': p = 5
        else: p = 4
        return (p, int(r['_row']) if r['_row'].isdigit() else 9e9)
    # M-26 (2026-12-14 17:38, n-1585): never name a row Noema cannot claim.
    # pending owner:noema rows include waiting/frozen/depends_on rows (3291/3585/2400);
    # the nudge must come from lane_queue claimable('noema') in the same run.
    try:
        sys.path.insert(0, HERE)
        import lane_queue as _lq
        nxt = [dict(r, _row=str(r.get('row') or '')) for r in _lq.claimable('noema')[:3]]
    except Exception:
        nxt = []  # no claimable proof -> name no rows rather than unclaimable ones

    cs = commits()
    last_c = cs[-1] if cs else None
    c30 = [c for c in cs if c[0] >= win]
    since_c = round((now - last_c[0]).total_seconds() / 60) if last_c else None

    msgs, src = hq('--no-pull' not in sys.argv)
    ids = [str(m.get('id', '')) for m in msgs]
    last_n = max([i for i, x in enumerate(ids) if x.startswith('n-')], default=-1)
    last_r = max([i for i, x in enumerate(ids) if x.startswith('r-')], default=-1)
    unanswered_r = [ids[i] for i in range(last_n + 1, len(ids)) if ids[i].startswith('r-')]   # ours she hasn't replied to
    owed_to_her = [ids[i] for i in range(last_r + 1, len(ids)) if ids[i].startswith('n-')]    # hers we haven't answered
    newest = msgs[-1] if msgs else {}

    res = {
        'at': now.strftime('%Y-%m-%d %H:%M'), 'window_min': STALE_MIN,
        'claimed': len(claimed), 'running': len(running), 'done_30m': len(done30),
        'pending': len(pending), 'next_rows': [f"{r['_row']} {r.get('id')}" + ('' if r.get('owner')=='noema' else f" (owner {r.get('owner')}, lane row, no flip credit)") for r in nxt],
        'commits_30m': len(c30), 'commits_total': len(cs),
        'last_commit': {'min_ago': since_c, 'sha': last_c[1][:7], 'msg': last_c[2]} if last_c else None,
        'hq_source': src, 'hq_messages': len(msgs), 'newest_msg': newest.get('id'),
        'newest_from': newest.get('from'), 'unanswered_r': unanswered_r, 'owed_to_noema': owed_to_her,
    }
    idle = (len(claimed) + len(running) + len(done30) == 0) and len(c30) == 0 and len(pending) > 0
    res['idle'] = idle

    if '--json' in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        lc = f"{since_c} min ago ({last_c[1][:7]})" if last_c else 'never'
        print(f"NOEMA {res['at']}: last {STALE_MIN} min claimed {len(claimed)} · running {len(running)} · done {len(done30)} · "
              f"commits {len(c30)} | last shared commit {lc} | pending {len(pending)} | HQ newest {res['newest_msg']} "
              f"({res['newest_from']}) · unanswered r: {', '.join(unanswered_r) or 'none'} · owed to her: {', '.join(owed_to_her) or 'none'}"
              f"{' | IDLE' if idle else ''}")

    if '--act' in sys.argv and idle:
        rl = '; '.join(f"row {r['_row']} {r.get('id')} ({r.get('tier') or '?'}, beat {r.get('beat')}" + ('' if r.get('owner')=='noema' else f", owner {r.get('owner')} lane row, no flip credit") + ')' for r in nxt)
        print('NUDGE: ' + (
            f"Noema — {STALE_MIN}+ min with no claim and no shared commit on muse/sz-jobs while you own {len(pending)} pending rows "
            f"(last shared commit: {lc}). Claim these now, in order: {rl}. Claim = set `status: claimed`, `owner: noema`, `updated:` "
            f"(from `date`) in the job front matter; one commit at the end, author noema, job id in the message. "
            f"If you cannot commit, reply with the EXACT error text and which step failed (claim / write / commit) — "
            f"I will fix it or take it to Hadi. Reply with the first row id you claimed. — Ravi"))
    return 0


if __name__ == '__main__':
    sys.exit(main())
