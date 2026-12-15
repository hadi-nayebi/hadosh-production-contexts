#!/usr/bin/env python3
"""comm_audit.py - find miscommunication between Section Zero teammates (Hadi 2026-12-13 17:00).

Reads the live mailboxes (plans/hq/HQ.json = Ravi's lanes; git plans/hq/team_ravi + inbox_ravi/inbox_noema = lead channel since 2026-12-14 17:18; Drive HQ is a legacy archive and is NOT loaded, GATE-COMM-GIT-CHANNEL-1813 row 56733)
and reports, from files only:
  1. OPEN ASKS: a question / proposal / flag / order / escalation addressed to someone, with no later
     message from another sender that cites its id. Age in minutes. Open > --max-age (30) = fault.
  2. CHANNEL MAP: each sender -> receiver pair, messages in last 3 h, minutes since last message.
     A lane silent > 90 min, or a pair where asks flow one way with no answers, is flagged.
  3. NOISE: share of broadcast ('all') lesson/report traffic vs addressed asks in last 3 h.
Exit 0 = no open ask older than --max-age; exit 3 = faults listed (the caller must close them).
Usage: comm_audit.py [--max-age 30] [--json] [--test] [--mint-acks] [--consume-mint-acks] [--check-card-claim TEXT]
"""
import json, re, sys, os, datetime as dt
from collections import defaultdict

P = os.path.expanduser('~/workspace/section-zero/polish')
OURS = os.path.join(P, 'plans/hq/HQ.json')
DRIVE = os.path.join(P, 'hq/noema/drive_fresh.json')
ASK_KINDS = {'flag', 'request', 'proposal', 'order', 'liaison-escalation', 'alarm', 'discussion',
             'question', 'manifesto-ask', 'strategy', 'act', 'order+collab', 'order+collaboration', 'collaboration'}
ASK_WORDS = re.compile(r'\?|\bACTION\b|\bdecide\b|\bdecision\b|\bplease\b|\bneed(s)? (a |an )?(row|answer|ruling|verdict)|\bproposal\b|\bwhich\b', re.I)


def lane(name):
    if isinstance(name, (list, tuple)):
        name = ' '.join(map(str, name)) if len(name) == 1 else 'all'
    s = str(name or '').lower()
    for k in ('noema', 'liaison', 'learning', 'reviews', 'context', 'dashboard', 'teamwork', 'dispatcher', 'storage', 'codex'):
        if k in s:
            return k
    if 'main' in s or s in ('hq', 'hq (main chat)', 'ravi', 'main'):
        return 'main'
    if s in ('all', 'all lanes', ''):
        return 'all'
    return s.split()[0] if s else '?'


def parse_at(s):
    if not s:
        return None
    m = re.match(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', str(s))
    return dt.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M') if m else None


def load(path, src):
    try:
        d = json.load(open(path))
    except Exception as e:
        print(f'WARN cannot read {path}: {e}', file=sys.stderr)
        return []
    msgs = d if isinstance(d, list) else d.get('messages', [])
    out = []
    for i, m in enumerate(msgs):
        out.append(dict(src=src, i=i, id=m.get('id') or f'{src}#{i}', frm=lane(m.get('from')), to=lane(m.get('to')),
                        kind=(m.get('kind') or ''), re=(' '.join(map(str,m['re'])) if isinstance(m.get('re'),list) else str(m.get('re') or '')), body=str(m.get('body') or ''), status=str(m.get('status') or ''),
                        at=parse_at(m.get('at'))))
    return out


GIT_DIRS = [os.path.join(P, 'plans/hq/team_ravi'), os.path.join(P, 'plans/hq/inbox_ravi'),
            os.path.join(P, 'plans/hq/inbox_noema')]

def check_loaders(sources=None):
    """GATE-CHANNEL-LOADER-1827 (row 57890, audit133): channel-switch checklist.
    Live sources must cover HQ.json + git team_ravi/inbox_ravi/inbox_noema;
    legacy Drive HQ must NOT be a source. Planted old-source-only list refused."""
    src = sources if sources is not None else [OURS] + list(GIT_DIRS)
    joined = ' '.join(src)
    missing = [k for k in ('HQ.json', 'team_ravi', 'inbox_ravi', 'inbox_noema') if k not in joined]
    legacy = [s for s in src if 'drive' in s.lower()]
    if missing or legacy:
        return f"REFUSED channel loaders missing={missing} legacy={legacy} sources={src}"
    return ''


def load_git(dirs=None):
    """GATE-COMM-GIT-CHANNEL-1813 (row 56733, audit132): the live lead channel
    is git inbox_ravi/inbox_noema and Ravi-team traffic is team_ravi, but the
    audit loaded only HQ.json + legacy Drive HQ, so git answers never closed
    asks and dead Drive asks (r-636/637/638, drive#2322) faulted forever."""
    out = []
    for d in (dirs if dirs is not None else GIT_DIRS):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.md') or fn == 'README.md':
                continue
            try:
                text = open(os.path.join(d, fn), encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            mid = fn[:-3]
            frm = to = kind = re_ = ''
            at = None
            if text.startswith('---'):  # team_ravi frontmatter
                fm = text.split('---', 2)[1] if text.count('---') >= 2 else ''
                for line in fm.splitlines():
                    if ':' in line:
                        k, v = line.split(':', 1)
                        k, v = k.strip(), v.strip().strip('"')
                        if k == 'id': mid = v or mid
                        elif k == 'from': frm = v
                        elif k == 'to': to = v
                        elif k == 'kind': kind = v
                        elif k == 're': re_ = v
                        elif k == 'at': at = parse_at(v)
            else:  # lead git message: '# r-644 from Ravi to Noema at 2026-12-14 18:10 EST'
                head = text[:600]
                m = re.search(r'at\s+(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', head)
                at = parse_at(m.group(1) + ' ' + m.group(2)) if m else None
                km = re.search(r'^kind:\s*(.+)$', head, re.M)
                kline = km.group(1) if km else ''
                rm = re.search(r'\bre:\s*([^\n·]+)', head)
                re_ = rm.group(1).strip() if rm else ''
                hm = re.search(r'from\s+(\w+)\s+to\s+(\w+)', head, re.I)
                if hm and hm.group(1).lower() in ('noema', 'ravi', 'main', 'teamwork'):
                    frm = 'noema' if hm.group(1).lower() == 'noema' else 'main'
                    to = 'noema' if hm.group(2).lower() == 'noema' else 'main'
                elif mid.startswith('n-'):
                    frm, to = 'noema', 'main'
                elif mid.startswith('r-') or mid.startswith('main'):
                    frm, to = 'main', 'noema'
                else:
                    frm, to = 'main', 'noema'
                if 'no action needed' in head.lower():
                    kind = 'report'
                elif frm == 'noema' and re_:
                    kind = 'answer'
                elif 'order' in kline:
                    kind = 'order'
                else:
                    kind = 'discussion'
            if not at:
                continue
            out.append(dict(src='git', i=len(out), id=mid, frm=lane(frm), to=lane(to),
                            kind=kind, re=re_, body=text, status='open', at=at))
    return out


def merge_msgs(*lists):
    """One chronological stream across mailboxes (an answer in git closes an
    HQ ask), deduped by id keeping the longest body (mirrors)."""
    by_id = {}
    for lst in lists:
        for m in lst:
            old = by_id.get(m['id'])
            if old is None or len(m.get('body') or '') > len(old.get('body') or ''):
                by_id[m['id']] = m
    msgs = sorted(by_id.values(), key=lambda m: (m['at'] or dt.datetime.min, m['id']))
    for i, m in enumerate(msgs):
        m = dict(m, src='all', i=i)
        msgs[i] = m
    return msgs


def is_ask(m):
    if m['kind'] in ('lesson', 'report', 'ack', 'answer', 'flag-close', 'return', 'manifesto',
                     'strategy-adoption', 'strategy-ack', 'end-of-run'):
        # audit102: an adoption IS the answer to recs/orch-audits; counting it as an
        # open ask (tldr-0212-adoption fault 56m) manufactures a fault nobody can close.
        return False
    # GATE-COMM-REC-ASK-0014 (M-08): a strategy-rec/orch-audit to main is an ask until main
    # adopts/rejects it citing its id; adoption silence must count as an open ask, not nowhere.
    if m['kind'] in ('strategy-rec', 'orch-audit'):
        return m['to'] == 'main'
    return m['kind'] in ASK_KINDS or bool(ASK_WORDS.search(m['body'][:600]))


RANGE = re.compile(r'\b([nrt])-(\d+)\s*(?:\.\.|–|-|to)\s*(?:[nrt]-)?(\d+)\b')


def cited_text(m):
    # expand ranges like 'n-909..n-913' so a batched answer cites every id in it
    t = m['re'] + ' ' + m['body']
    extra = []
    for p, a, b in RANGE.findall(t):
        a, b = int(a), int(b)
        if 0 < b - a <= 40:
            extra += [f'{p}-{k}' for k in range(a, b + 1)]
    return t + ' ' + ' '.join(extra)


COLLAB_KINDS = {'collaboration', 'order+collaboration', 'order+collab'}
CLOSE_WORDS = re.compile(r'supersed\w*|sender-clos\w*|\bclosed\b|no answer owed|\bwithdrawn\b|'
                         r'\bobsolete\b|replaced by|\bcredit(?:ed|s)?\b', re.I)
CLOSE_NEGATED = re.compile(r'remain\w*\s+open|still\s+open|not\s+superseded|not\s+closed|'
                           r'stays?\s+open', re.I)
CREDIT_WORDS = {'credit', 'credited', 'credits'}
STOPWORDS = {'this', 'that', 'with', 'from', 'your', 'yours', 'have', 'will', 'then', 'than',
             'into', 'over', 'under', 'about', 'there', 'their', 'them', 'they', 'what',
             'which', 'when', 'where', 'first', 'next', 'same', 'only', 'also', 'been'}


def _tokens(text):
    return re.findall(r'[a-z][a-z0-9]+', text.lower())


def sender_supersede_close(m, later):
    """GATE-COMM-SUPERSEDE-CLOSE-1414 (52607, L-819): a later message from the
    SAME sender to the SAME addressee supersede-closes an earlier unanswered
    ask when it (a) cites the earlier id (exact or in a range) with close
    language near the citation (superseded/closed/credited/no answer owed)
    and no negation near it ('r-607..r-610 remain open, not superseded'
    r-613 must NOT close them; 'SUPERSEDES r-608' r-615 must), or
    (b) substance-credit without a cite: earlier and later are both
    collaboration, and the later message puts a credit word next to a
    distinctive content bigram from the earlier body (t-119 'mailbox switch'
    ask -> t-120 'mailbox switch credited'). A later same-sender message
    with neither cite+close nor substance-credit closes nothing."""
    if later['frm'] != m['frm'] or later['to'] != m['to'] or later['to'] in ('all', '?', ''):
        return False
    text = later['re'] + ' ' + later['body']
    # (a) cite + close language, negation-guarded, proximity-bounded
    positions = [x.start() for x in
                 re.finditer(r'(?<![\w-])' + re.escape(m['id']) + r'(?![\w])', text)]
    for x in RANGE.finditer(text):  # range citation covering the id, e.g. r-607..r-610
        p, a, b = x.group(1), int(x.group(2)), int(x.group(3))
        mm = re.fullmatch(r'([nrt])-(\d+)', m['id'])
        if mm and mm.group(1) == p and a <= int(mm.group(2)) <= b:
            positions.append(x.start())
    for pos in positions:
        near = text[max(0, pos - 120):pos + 160]
        if CLOSE_WORDS.search(near) and not CLOSE_NEGATED.search(near):
            return True
    # (b) substance-credit: collaboration -> collaboration, credit word beside
    # a shared content bigram (both words >=4 chars, not stopwords)
    if m['kind'] in COLLAB_KINDS and later['kind'] in COLLAB_KINDS:
        early = _tokens(m['body'])
        early_bigrams = {(early[i], early[i + 1]) for i in range(len(early) - 1)
                         if len(early[i]) >= 4 and len(early[i + 1]) >= 4
                         and early[i] not in STOPWORDS and early[i + 1] not in STOPWORDS}
        late = _tokens(text)
        for i, w in enumerate(late):
            if w not in CREDIT_WORDS:
                continue
            for j in range(max(0, i - 8), min(len(late) - 1, i + 8)):
                if (late[j], late[j + 1]) in early_bigrams:
                    return True
    return False


_TOKEN = re.compile(r'[A-Za-z0-9][\w#.-]*')


def _cited_id_set(text, cache=None):
    """Ids cited in text, as a set: exactly the ids X for which the boundary
    regex (?<![\\w-])X(?![\\w]) matches text, for X over [\\w#.-] starting
    alphanumeric. A maximal token contributes itself (trailing ./- stripped)
    plus every prefix ending before a '.', '-' or '#' (r-587.2 and r-587-foo
    cite r-587; x-r-587 does not, '-' before it blocks the boundary).
    GATE-CHANNEL-PROOF-1610 (54903): per-(ask,later) regex search over the
    full cited text made a dense 5000-msg corpus run >86 s; set lookup is O(1)."""
    out = set()
    for tok in _TOKEN.findall(text):
        contrib = cache.get(tok) if cache is not None else None
        if contrib is None:
            t = tok.rstrip('.-')
            contrib = {t} if t else set()
            for i, ch in enumerate(t):
                if ch in '.-#' and i:
                    contrib.add(t[:i].rstrip('.-'))
            contrib = frozenset(contrib)
            if cache is not None:
                cache[tok] = contrib
        out.update(contrib)
    return out


OWED_NEAR = re.compile(r'\bowed\b|not closed|unanswered|still open|adopt/reject', re.I)
DONE_NEAR = re.compile(r'already-done|already done|answered|adopted|rejected|closed|done\b', re.I)
def citation_only_owed(text, mid):
    """GATE-COMM-OWED-CITE-1917 (57937 audit134, M-13): citing an ask id in an
    'addressee ack owed / not closed' list is a routing note, not an answer.
    True only when every occurrence sits near owed language and none near
    done/answered language (teamwork-ack-1917 closed reviews-orch-1747 +
    reviews-1818 by listing them as owed)."""
    pos=[x.start() for x in re.finditer(r'(?<![\w-])'+re.escape(mid)+r'(?![\w])', text)]
    if not pos: return False
    for x in pos:
        near=text[max(0,x-80):x+len(mid)+160]
        if DONE_NEAR.search(near) and not OWED_NEAR.search(near):
            return False
        if not OWED_NEAR.search(near):
            return False
    return True


def audit(msgs, now, max_age, window_h=6):
    by_src = defaultdict(list)
    for m in msgs:
        by_src[m['src']].append(m)
    open_asks = []
    for src, ms in by_src.items():
        # audit127: cited_text/body-lower precomputed once per message, and asks
        # older than the reporting window skipped (they can never enter
        # recent_open/faults). Before: cited_text(later) recomputed for every
        # (ask, later) pair over 4495 msgs / 4.5M body chars -> >110 s timeout,
        # so the channel audit itself went silent. Output semantics unchanged.
        cited = [cited_text(m) for m in ms]
        _tok_cache = {}
        cited_ids = [_cited_id_set(t, _tok_cache) for t in cited]
        frms = [m['frm'] for m in ms]
        tos = [m['to'] for m in ms]
        kinds = [m['kind'] for m in ms]
        body_lower = [m['body'].lower() for m in ms]
        # supersede-close can only fire with close/credit language present;
        # precompute once instead of regex-scanning per same-pair (54903).
        closeish = [bool(CLOSE_WORDS.search(m['re'] + ' ' + m['body']))
                    or bool(re.search(r'\bcredits?\b|\bcredited\b', body_lower[j]))
                    for j, m in enumerate(ms)]
        for k, m in enumerate(ms):
            if not is_ask(m) or not m['at']:
                continue
            if (now - m['at']).total_seconds() > window_h * 3600:
                continue
            if m.get('status') in ('acked', 'closed', 'done'):
                continue  # audit87: receiver ack via status flip is a real ack; citation-only counting kept acked alarms open 300m
            # token-set lookup covers ordinary ids; exotic ids keep the regex
            idpat = None if re.fullmatch(r'[A-Za-z0-9][\w#.-]*', m['id']) else \
                re.compile(r'(?<![\w-])' + re.escape(m['id']) + r'(?![\w])')
            answered = None
            m_frm, m_to, m_id = m['frm'], m['to'], m['id']
            for j in range(k + 1, len(ms)):
                if closeish[j] and frms[j] == m_frm and tos[j] == m_to \
                        and sender_supersede_close(m, ms[j]):  # 52607/L-819, see helper
                    answered = ms[j]['id']
                    break
                # audit119: sender terminal close in prose ('sender-closing my own drive#2135')
                # counts like flag-close; t-115 discussion citing drive#2135 was skipped, fault repeated.
                if frms[j] == m_frm and kinds[j] not in ('flag-close', 'flag-terminal',
                                                         'strategy-adoption') \
                        and 'sender-clos' not in body_lower[j] and m_frm != m_to:
                    continue  # sender's own terminal close of its alarm counts (dash-terminal-0017)
                    # GATE-COMM-SELFACK-0652 (M-13/M-16 audit109): a self-addressed escalation
                    # (liaison main->main) acked by its owner in an adoption re-list IS answered;
                    # sender==addressee or adoption citation closes it. Sender citing its own
                    # order to another lane still does not (no self-close loophole).
                if (m['kind'] == 'alarm' and m_to not in ('all', '?') and frms[j] != m_to
                        and kinds[j] not in ('flag-close', 'flag-terminal')):
                    # GATE-ALARM-ADDRESSEE-0250 (M-13/L-721): an alarm is answered only by
                    # its addressee lane; a bystander ack citing the id (teamwork acking a
                    # dashboard->dispatcher alarm) must not hide the addressee's silence.
                    continue
                if (m_id in cited_ids[j]) if idpat is None else idpat.search(cited[j]):
                    if citation_only_owed(cited[j], m_id):
                        continue  # GATE-COMM-OWED-CITE-1917: owed-list cite != answer
                    answered = ms[j]['id']
                    break
            if not answered:
                age = int((now - m['at']).total_seconds() // 60)
                open_asks.append(dict(id=m['id'], src=src, frm=m['frm'], to=m['to'], kind=m['kind'], age=age,
                                      gist=re.sub(r'\s+', ' ', m['body'])[:140]))
    # channel map, last 3 h
    since = now - dt.timedelta(hours=3)
    pairs = defaultdict(lambda: dict(n=0, last=None, asks=0))
    last_by = {}
    bcast = addressed = 0
    for m in msgs:
        if not m['at']:
            continue
        last_by[m['frm']] = max(last_by.get(m['frm'], m['at']), m['at'])
        if m['at'] < since:
            continue
        p = pairs[(m['frm'], m['to'])]
        p['n'] += 1
        p['last'] = max(p['last'] or m['at'], m['at'])
        p['asks'] += is_ask(m)
        if m['to'] == 'all' and m['kind'] in ('lesson', 'report'):
            bcast += 1
        elif is_ask(m):
            addressed += 1
    silent = {k: int((now - v).total_seconds() // 60) for k, v in last_by.items() if (now - v) > dt.timedelta(minutes=90)}
    one_way = [f'{a}->{b}' for (a, b), v in pairs.items() if v['asks'] >= 3 and b not in ('all', '?')
               and pairs.get((b, a), {}).get('n', 0) == 0]
    # one ask repeated (same sender->receiver, same opening words) counts once, newest kept
    seen, dedup = set(), []
    for o in sorted(open_asks, key=lambda o: o['age']):
        key = (o['frm'], o['to'], re.sub(r'[^a-z ]', '', o['gist'].lower())[:40])
        if key in seen:
            continue
        seen.add(key)
        dedup.append(o)
    recent_open = [o for o in dedup if o['age'] <= window_h * 60]
    faults = [o for o in recent_open if o['age'] > max_age]
    return dict(now=now.strftime('%Y-%m-%d %H:%M'), open=recent_open, faults=faults,
                escalations=alarm_escalations(faults), silent=silent, one_way=one_way,
                pairs={f'{a}->{b}': dict(n=v['n'], asks=v['asks'], min_since=int((now - v['last']).total_seconds() // 60))
                       for (a, b), v in sorted(pairs.items(), key=lambda x: -x[1]['n'])},
                noise=dict(broadcast_lesson_report=bcast, addressed_asks=addressed))


def validate_alarm_esc_row(row):
    """GATE-ESCACK-GHOST-2043 (61492, supersedes GATE-COMM-ALARM-AUTOCLAIM-0744
    claimed-at-mint): an ack row is ack DEBT, not a worker claim. Mint shape is
    status pending + ack_owner=addressee lane + claimed_by empty, so it is
    lane-queue claimable (ESC leads, M-13 visibility) and never a ghost
    (jobstats ghost = claimed/running idle>10m; 22 mint-stamped claimed rows
    inflated ghost23 with no agent). Refused: ack_owner != lane, any
    claimed_by stamp at mint, or claimed/running status. Returns refusal or ''."""
    lane_ = str(row.get('lane') or '').strip()
    ack_owner = str(row.get('ack_owner') or '').strip()
    claimed = str(row.get('claimed_by') or '').strip()
    status = str(row.get('status') or 'pending').strip()
    if not lane_ or ack_owner != lane_ or claimed or status != 'pending':
        return (f"ESC ack row {row.get('id', '?')} refused: ack_owner={ack_owner or 'empty'} "
                f"lane={lane_ or '?'} claimed_by={claimed or 'empty'} status={status} "
                f"(mint pending + ack_owner=lane + claimed_by empty; claimed-no-agent = ghost)")
    return ''


def alarm_escalations(faults, age_min=30):
    """GATE-ALARM-AGE-0520 + GATE-COMM-ALARM-AUTOCLAIM-0744 + GATE-COMM-AUTOMINT-0915
    (47738, M-13 recurrence): ANY fault unanswered >30m to a named lane
    auto-mints a laned ESC row spec for the ADDRESSEE, stamped
    ack_owner=addressee lane + status pending + claimed_by empty at mint (61492; broadcast faults emit
    none; acked alarms never reach faults,
    so they mint nothing). Caller mints via rowmint from this spec; audit stays
    read-only. Every spec passes validate_alarm_esc_row or it is not emitted."""
    out = []
    for o in faults:
        thresh = age_min  # 47738: any named-lane fault >30m, not alarm-only
        if o['age'] > thresh and o['to'] not in ('all', '?', ''):
            slug = re.sub(r'[^A-Za-z0-9]+', '-', o['id']).strip('-').upper()
            spec = dict(id=f'ESC-ALARM-{slug}', family='ESC', lane=o['to'], owner=o['to'],
                        ack_owner=o['to'], claimed_by='', status='pending', age=o['age'],
                        src_id=o['id'], frm=o['frm'],
                        check=f"addressee {o['to']} acks/answers {o['id']} citing its id, or closes it terminal with cause")
            if not validate_alarm_esc_row(spec):
                out.append(spec)
    return out


def esc_claimed_past_dl(rows, msgs, now):
    """GATE-ESC-CLAIMED-PASTDL-1115 (49140) + 61492: an ESC row status
    claimed/running/pending (ack-debt rows mint pending) past its deadline
    with no exact-id ack in HQ and no flip is a fault, and
    the consumer itself emits the auto-escalation spec (ack_owner=lane) --
    claimed != acked (48766 sat claimed past dl11:10, invisible). Acked =
    a later HQ message from the row's lane/claimer (or an ack/answer/
    adoption) citing the row id exactly. Before-dl and acked pass."""
    faults = []
    for row in rows:
        if str(row.get('family') or '') != 'ESC':
            continue
        if str(row.get('status') or '') not in ('claimed', 'running', 'pending'):
            continue
        dl = parse_at(row.get('deadline'))
        if not dl or now <= dl:
            continue
        rid = str(row.get('id') or '')
        if not rid or rid.startswith('ESC-CLAIMED-PASTDL-') or rid.startswith('ESC-ALARM-'):
            continue  # TLDR-2157 + TLDR-2227: an escalation of an escalation recurses (21:58 x22; 22:28 row64731 about ESC-ALARM-REVIEWS-REC-1543); the ESC-ALARM row itself is the ack debt, reown consumer (62028) re-dates it
        idpat = re.compile(r'(?<![\w-])' + re.escape(rid) + r'(?![\w])')
        lane_ = str(row.get('lane') or row.get('claimed_by') or '')
        acked = any(idpat.search(cited_text(m)) and
                    (m['frm'] == lane_ or m['kind'] in ('ack', 'answer', 'strategy-adoption'))
                    for m in msgs)
        if acked:
            continue
        slug = re.sub(r'[^A-Za-z0-9]+', '-', rid).strip('-').upper()
        faults.append(dict(id=rid, row=row.get('row'), lane=lane_,
                           mins_past=int((now - dl).total_seconds() // 60),
                           escalation=dict(id=f'ESC-CLAIMED-PASTDL-{slug}', family='ESC',
                                           lane=lane_, owner=lane_, ack_owner=lane_,
                                           claimed_by='', status='pending', src_id=rid,
                                           check=f"{lane_} acks {rid} citing its id or flips it; claimed past dl is a fault")))
    return faults


def mint_ack_rows(specs, ctx_dir=None, now=None):
    """GATE-COMM-ACK-1653 (55651, M-13): actually mint/assign the exact-id ack
    row for every fault spec (alarm_escalations / esc_claimed_past_dl), not
    just print ESCALATE. Addressee lane owns it, ack_owner=lane + pending +
    claimed_by empty at mint (61492, never a ghost claim),
    deadline now+30m. Dedupe by exact id: an existing row is assigned as-is
    (minted=False), never duplicated. Answered asks produce no spec, so they
    mint nothing. Caller opts in with --mint-acks; plain audit stays read-only."""
    ctx_dir = ctx_dir or os.path.join(P, 'plans/jobs/ctx')
    now = now or dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).replace(tzinfo=None)
    dl = (now + dt.timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M EST')
    existing = {}
    for n in os.listdir(ctx_dir):
        if n.endswith('.md'):
            try:
                head = open(os.path.join(ctx_dir, n), errors='ignore').read(600)
            except OSError:
                continue
            m = re.search(r'^id:\s*(\S+)\s*$', head, re.M)
            if m:
                existing[m.group(1)] = n[:-3]
    out = []
    for spec in specs:
        if validate_alarm_esc_row(spec):
            continue
        if spec['id'] in existing:
            out.append(dict(id=spec['id'], row=existing[spec['id']], lane=spec['lane'],
                            deadline=dl, minted=False))
            continue
        import rowmint
        n = rowmint.mint(spec['id'], 'ESC', 'ALL', spec['lane'], 'pending',
                         d=ctx_dir, target='plans/hq/HQ.json')
        path = os.path.join(ctx_dir, f'{n}.md')
        s = open(path).read()
        extra = (f"lane: {spec['lane']}\nack_owner: {spec['lane']}\nclaimed_by: \"\"\n"
                 f"deadline: \"{dl}\"\nsrc_id: \"{spec.get('src_id', '')}\"\n"
                 f"check: \"{spec['check']}\"\n"
                 f"waiting_for: \"row {n} owner {spec['lane']} dl {dl}: ack {spec.get('src_id', '')} citing its exact id\"\n")
        s = s.replace('---\n# ', extra + '---\n# ', 1)
        s += (f"\nMinted by comm_audit --mint-acks (GATE-COMM-ACK-1653): fault "
              f"{spec.get('src_id', '')} unanswered >30m; {spec['lane']} acks citing "
              f"that exact id, or closes terminal with cause, by {dl}.\n")
        open(path, 'w').write(s)
        existing[spec['id']] = str(n)
        out.append(dict(id=spec['id'], row=str(n), lane=spec['lane'],
                        deadline=dl, minted=True))
    return out


def reown_expired_esc(ctx_dir=None, now=None, grace_min=15, extend_min=30, max_reowns=3):
    """GATE-ESC-ALARM-REOWN-2112 (62028): expired ESC ack rows sat past dl with
    ghost claimed_by / lane!=ack_owner and pusher expired-handoff REFUSED x14
    with no consumer that could clear them. The scheduled consumer now re-owns
    each expired ESC row to its ack_owner (lane=ack_owner=owner, claimed_by
    cleared, status pending), extends dl by extend_min, stamps reown_count and
    a cause line. Cap max_reowns: past it the row is left untouched and named
    refused (needs main, not another silent extension). Future-dl and non-ESC
    rows are byte-untouched."""
    ctx_dir = ctx_dir or os.path.join(P, 'plans/jobs/ctx')
    now = now or dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).replace(tzinfo=None)
    new_dl = (now + dt.timedelta(minutes=extend_min)).strftime('%Y-%m-%d %H:%M EST')
    stamp = now.strftime('%Y-%m-%d %H:%M EST')
    reowned, refused = [], []
    try:
        names = sorted(os.listdir(ctx_dir))
    except OSError:
        return dict(reowned=[], refused=[])
    for n in names:
        if not re.match(r'^\d+\.md$', n):
            continue
        path = os.path.join(ctx_dir, n)
        try:
            txt = open(path, errors='ignore').read()
        except OSError:
            continue
        if not txt.startswith('---') or txt.count('---') < 2:
            continue
        fm = txt.split('---')[1]
        g = lambda k: (re.search(r'^' + k + r':\s*"?([^"\n]*)"?\s*$', fm, re.M) or [None, ''])[1].strip()
        if g('family') != 'ESC' or not g('id').startswith('ESC-'):
            continue
        if g('status') not in ('pending', 'claimed', 'running'):
            continue
        dl = parse_at(g('deadline'))
        expired = bool(dl) and (now - dl).total_seconds() / 60 > grace_min
        shape_bad = bool(g('ack_owner')) and (g('lane') != g('ack_owner') or
                                              (g('status') == 'pending' and g('claimed_by')))
        if not expired and not shape_bad:
            continue  # good row untouched
        if not expired:
            new_dl = g('deadline')  # shape fix only: keep the live deadline
        owner = g('ack_owner') or g('lane')
        if expired:
            new_dl = (now + dt.timedelta(minutes=extend_min)).strftime('%Y-%m-%d %H:%M EST')
        try:
            count = int(g('reown_count') or 0)
        except ValueError:
            count = 0
        if not owner or (expired and count >= max_reowns):
            refused.append(dict(row=n[:-3], id=g('id'), lane=g('lane'),
                                why=f'no ack_owner/lane' if not owner else f'reown cap {max_reowns} reached, needs main'))
            continue
        wait = g('waiting_for')
        wait = re.sub(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} EST', new_dl, wait) if wait else \
            f"row {n[:-3]} owner {owner} dl {new_dl}: ack {g('src_id') or g('id')} citing its exact id"
        wait = re.sub(r'owner \S+ dl', f'owner {owner} dl', wait)
        managed = dict(lane=owner, ack_owner=owner, owner=owner, status='pending',
                       claimed_by='""', deadline=f'"{new_dl}"', updated=f'"{stamp}"',
                       reown_count=str(count + 1 if expired else count), waiting_for=f'"{wait}"')
        lines, seen = [], set()
        for line in fm.strip('\n').splitlines():
            k = line.split(':', 1)[0].strip() if ':' in line else ''
            if k in managed:
                if k in seen:
                    continue
                seen.add(k); lines.append(f'{k}: {managed[k]}')
            else:
                lines.append(line)
        for k, v in managed.items():
            if k not in seen:
                lines.append(f'{k}: {v}')
        body = txt.split('---', 2)[2]
        cause = (f"\n- Reowned {stamp} GATE-ESC-ALARM-REOWN-2112: dl {g('deadline')} expired "
                 f"unacked (lane {g('lane') or '?'} ack_owner {g('ack_owner') or '?'} "
                 f"claimed_by {g('claimed_by') or 'empty'}); re-owned to {owner}, "
                 f"claimed_by cleared, dl {'extended to' if expired else 'kept at'} {new_dl} "
                 f"(reown {count + 1 if expired else count}/{max_reowns}).\n")
        open(path, 'w').write('---\n' + '\n'.join(lines) + '\n---' + body.rstrip('\n') + '\n' + cause)
        reowned.append(dict(row=n[:-3], id=g('id'), lane=owner, deadline=new_dl, reown_count=count + 1 if expired else count))
    return dict(reowned=reowned, refused=refused)


CONSUME_STAMP = os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/comm/mintacks.stamp')


def consume_mint_acks(specs=None, ctx_dir=None, stamp_path=None, throttle_s=1500,
                      now=None, enqueue=True):
    """GATE-COMM-MINTACKS-CONSUMER-1917 (58786): the scheduled consumer for
    --mint-acks. pusher_supervise.sh (run on every lane wake) calls
    --consume-mint-acks; a stamp+flock throttle (25 min) makes repeat wakes
    cheap and single-writer. Minted ack rows are enqueued via jobcommit so
    they land on muse/sz-jobs, not only on this disk. Answered asks produce
    no spec, so they mint nothing (mint_ack_rows dedupe by exact id)."""
    import fcntl, subprocess, time
    stamp_path = stamp_path or CONSUME_STAMP
    os.makedirs(os.path.dirname(stamp_path), exist_ok=True)
    lock = open(stamp_path + '.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return dict(ran=False, why='locked', minted=[])
    try:
        age = time.time() - os.path.getmtime(stamp_path)
    except OSError:
        age = None
    if age is not None and age < throttle_s:
        return dict(ran=False, why=f'throttled age={int(age)}s<{throttle_s}s', minted=[])
    now = now or dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).replace(tzinfo=None)
    faults = None
    if specs is None:
        msgs = merge_msgs(load(OURS, 'hq'), load_git())
        r = audit(msgs, now, 30)
        faults = len(r['faults'])
        specs = r['escalations'] + [f['escalation']
                                    for f in esc_claimed_past_dl(load_esc_rows(), msgs, now)]
    rows = mint_ack_rows(specs, ctx_dir=ctx_dir, now=now)
    reown = reown_expired_esc(ctx_dir=ctx_dir, now=now)  # 62028: expired ESC handoffs re-owned, not REFUSED forever
    enqueued = []
    if enqueue:
        for m in rows:
            if not m['minted']:
                continue
            cp = subprocess.run(
                [sys.executable, os.path.join(P, 'plans/context/jobcommit.py'), m['id'],
                 f"mint-acks consumer: ack row for unanswered fault, lane {m['lane']} dl {m['deadline']}",
                 '--author', 'ravi', '--files', f"plans/jobs/ctx/{m['row']}.md"],
                capture_output=True, text=True, timeout=120)
            enqueued.append(dict(row=m['row'], id=m['id'], exit=cp.returncode))
    with open(stamp_path, 'w') as f:
        f.write(now.strftime('%Y-%m-%d %H:%M:%S EST') + '\n')
    if enqueue:
        for m in reown['reowned']:
            cp = subprocess.run(
                [sys.executable, os.path.join(P, 'plans/context/jobcommit.py'), m['id'],
                 f"reown expired ESC ack row to {m['lane']} dl {m['deadline']} (62028)",
                 '--author', 'ravi', '--files', f"plans/jobs/ctx/{m['row']}.md"],
                capture_output=True, text=True, timeout=120)
            enqueued.append(dict(row=m['row'], id=m['id'], exit=cp.returncode))
    return dict(ran=True, faults=faults, minted=[m for m in rows if m['minted']],
                existing=[m for m in rows if not m['minted']], enqueued=enqueued,
                reowned=reown['reowned'], reown_refused=reown['refused'])


CARD_CLAIM = re.compile(r'card[- ]free|no (approval )?card|without (a|an|any) (approval )?card', re.I)
CARD_CONTEXT = re.compile(r'noema|e-?mail|send|sent|lead', re.I)


def card_proof_refusal(text):
    """GATE-CARD-PROOF-1719 (56225, M-24): a lead-email card-free/no-card claim
    is refused unless it cites a permissions_history check AFTER the send
    (sender-side proof lied 17:06/17:08; history 17:13 showed cards).
    Returns '' when the text makes no such claim or cites post-send history
    showing no card; otherwise the refusal reason."""
    t = str(text or '')
    if not CARD_CLAIM.search(t) or not CARD_CONTEXT.search(t):
        return ''
    _send_times = [int(h) * 60 + int(mi) for h, mi in
                   re.findall(r'\b(?:send|sent|sending)\b[^\n]{0,40}?\b(\d{1,2}):(\d{2})\b', t, re.I)] + \
                  [int(h) * 60 + int(mi) for h, mi in
                   re.findall(r'\b(\d{1,2}):(\d{2})\b[^\n]{0,40}?\b(?:send|sent|sending)\b', t, re.I)]
    hist = re.search(r'permissions_history[^\n]{0,80}?\b(\d{1,2}):(\d{2})\b', t, re.I)
    if not hist:
        return 'REFUSED card-free claim: no permissions_history cite (check history after the send, cite its time + no-card result)'
    if _send_times:
        st = min(_send_times)
        ht = int(hist.group(1)) * 60 + int(hist.group(2))
        if ht <= st:
            return f'REFUSED card-free claim: permissions_history cite {hist.group(1)}:{hist.group(2)} is not after the send'
    if re.search(r'permissions_history[^\n]{0,120}?\b(card(ed)? (raised|shown|appeared)|approval card (raised|shown))\b', t, re.I):
        return 'REFUSED card-free claim: cited permissions_history shows a card'
    return ''


def load_esc_rows():
    d = os.path.join(P, 'plans/jobs/ctx')
    rows = []
    try:
        names = os.listdir(d)
    except OSError:
        return rows
    for n in names:
        if not n.endswith('.md'):
            continue
        try:
            with open(os.path.join(d, n)) as f:
                head = f.read(2048)
        except OSError:
            continue
        if 'family: ESC' not in head and 'family: "ESC"' not in head:
            continue
        row = {}
        for line in head.splitlines():
            m = re.match(r'^(\w+):\s*"?([^"\n]*)"?\s*$', line)
            if m:
                row.setdefault(m.group(1), m.group(2).strip())
        if row:
            rows.append(row)
    return rows


def selftest():
    t0 = dt.datetime(2026, 12, 13, 12, 0)
    msgs = [dict(src='x', i=0, id='n-1', frm='noema', to='main', kind='discussion', re='', body='Which unit first?', at=t0),
            dict(src='x', i=1, id='n-2', frm='noema', to='main', kind='discussion', re='', body='Proposal: merge PDFs?', at=t0),
            dict(src='x', i=2, id='r-1', frm='main', to='noema', kind='order', re='n-1', body='Unit 2 first.', at=t0),
            dict(src='x', i=3, id='dash-1', frm='dashboard', to='context', kind='alarm', re='', body='stale?', at=t0, status='acked'),
            dict(src='x', i=4, id='dash-2', frm='dashboard', to='context', kind='alarm', re='', body='stale2?', at=t0, status='open'),
            dict(src='x', i=5, id='rec-1', frm='teamwork', to='main', kind='strategy-rec', re='', body='keep SURGE backlog101', at=t0, status='open'),
            dict(src='x', i=6, id='orch-1', frm='reviews', to='main', kind='orch-audit', re='', body='2 findings gates owed', at=t0, status='open'),
            dict(src='x', i=7, id='ack-1', frm='main', to='all', kind='ack', re='orch-1', body='adopted orch-1', at=t0),
            # GATE-ALARM-ADDRESSEE-0250 planted: wrong-lane ack must NOT close, addressee ack must
            dict(src='x', i=8, id='dash-3', frm='dashboard', to='dispatcher', kind='alarm', re='', body='idle?', at=t0, status='open'),
            dict(src='x', i=9, id='ack-2', frm='teamwork', to='main', kind='ack', re='dash-3', body='acked dash-3', at=t0),
            dict(src='x', i=10, id='dash-4', frm='dashboard', to='dispatcher', kind='alarm', re='', body='idle2?', at=t0, status='open'),
            dict(src='x', i=11, id='ack-3', frm='dispatcher', to='dashboard', kind='ack', re='dash-4', body='on it dash-4', at=t0),
            dict(src='x', i=12, id='adopt-1', frm='main', to='all', kind='strategy-adoption', re='', body='ADOPT decide ELEVATED', at=t0),
            dict(src='x', i=13, id='dash-5', frm='dashboard', to='dispatcher', kind='alarm', re='', body='idle3?', at=t0, status='open'),
            dict(src='x', i=15, id='teamwork-rec-20261214-0317', frm='teamwork', to='main', kind='strategy-rec', re='', body='keep ELEVATED', at=t0, status='open'),
            dict(src='x', i=16, id='adopt-2', frm='main', to='all', kind='strategy-adoption', re='teamwork-rec-20261214-0317', body='adopted', at=t0),
            dict(src='x', i=14, id='term-1', frm='dashboard', to='all', kind='flag-terminal', re='dash-5', body='dash-5 closed terminal', at=t0),
            # GATE-COMM-SELFACK-0652 planted: self-addressed liaison acked in adoption re closes;
            # sender citing own order to another lane does NOT close it
            dict(src='x', i=17, id='lia-1', frm='main', to='main', kind='liaison-escalation', re='', body='push overdue?', at=t0, status='open'),
            dict(src='x', i=18, id='adopt-3', frm='main', to='all', kind='strategy-adoption', re='lia-1', body='acked lia-1 row done', at=t0),
            dict(src='x', i=19, id='self-1', frm='main', to='noema', kind='order', re='', body='do it?', at=t0, status='open'),
            dict(src='x', i=20, id='ack-4', frm='main', to='all', kind='ack', re='self-1', body='self-1 handled', at=t0),
            dict(src='x', i=21, id='self-2', frm='teamwork', to='noema', kind='discussion', re='', body='please ack?', at=t0),
            dict(src='x', i=22, id='t-9', frm='teamwork', to='noema', kind='discussion', re='self-2', body='sender-closing my own self-2, answered in n-9', at=t0)]
    r = audit(msgs, t0 + dt.timedelta(minutes=45), 30)
    ids = [f['id'] for f in r['faults']]
    ok = ('n-2' in ids and 'n-1' not in ids and 'dash-1' not in ids and 'dash-2' in ids and 'rec-1' in ids
          and 'orch-1' not in ids and 'dash-3' in ids and 'dash-4' not in ids and 'adopt-1' not in ids
          and 'dash-5' not in ids and 'teamwork-rec-20261214-0317' not in ids
          and 'lia-1' not in ids and 'self-1' in ids and 'self-2' not in ids)
    # GATE-COMM-AUTOMINT-0915 (47738) planted: 31m named-lane fault (any kind)
    # mints ack_owner=addressee pending, 29m passes, broadcast never mints; acked
    # alarm below mints nothing (never reaches faults).
    esc = alarm_escalations([dict(id='dash-9', frm='dashboard', to='dispatcher', age=31, kind='flag'),
                             dict(id='dash-10', frm='dashboard', to='dispatcher', age=29, kind='flag'),
                             dict(id='dash-11', frm='dashboard', to='all', age=200, kind='flag')])
    ok = ok and [e['id'] for e in esc] == ['ESC-ALARM-DASH-9'] and esc[0]['lane'] == 'dispatcher'
    # GATE-ESCACK-GHOST-2043 (61492) planted: alarm >30m auto-mints ESC pending
    # ack_owner=dispatcher claimed_by empty; acked alarm mints nothing; the old
    # claimed-no-agent shape and ack_owner mismatch are refused.
    auto = audit([dict(src='x', i=0, id='dash-auto', frm='dashboard', to='dispatcher', kind='alarm',
                       re='', body='idle?', at=t0, status='open'),
                  dict(src='x', i=1, id='dash-acked', frm='dashboard', to='dispatcher', kind='alarm',
                       re='', body='idle?', at=t0, status='acked')],
                 t0 + dt.timedelta(minutes=45), 30)['escalations']
    ok = ok and [(e['id'], e['lane'], e['ack_owner'], e['claimed_by'], e['status']) for e in auto] == \
        [('ESC-ALARM-DASH-AUTO', 'dispatcher', 'dispatcher', '', 'pending')]
    ok = ok and bool(validate_alarm_esc_row(dict(id='ESC-ALARM-OLD-GHOST', lane='main',
                                                 claimed_by='main', status='claimed')))
    ok = ok and bool(validate_alarm_esc_row(dict(id='ESC-ALARM-WRONG-OWNER', lane='main',
                                                 ack_owner='context', claimed_by='', status='pending')))
    ok = ok and not validate_alarm_esc_row(auto[0])
    # AUDIT-ACKDEBT-CONSUMERS-2242 (65228, L-878) planted cross-consumer:
    # good ack shape (pending, lane=ack_owner, claimed_by empty, future dl)
    # is untouched by reown_expired_esc and passes validate; stamped
    # claimed_by=ack_owner is shape-bad and repaired (claimed_by cleared,
    # dl kept). lane_queue reown agrees (ack branch claimed_by='' dl+30,
    # shape-bad repair immediate); claim_gate expired-handoff is dl-only
    # (named disagreement: it does not repair shape, it REFUSES past
    # waiting_for dl+grace -- the backstop if both repair consumers miss).
    import tempfile as _tf, os as _os
    with _tf.TemporaryDirectory() as _td:
        _good = "---\nid: ESC-ALARM-GOOD\nrow: 1\nfamily: ESC\nlane: main\nack_owner: main\nowner: main\nstatus: pending\nclaimed_by: \"\"\ndeadline: \"2026-12-13 13:00 EST\"\nwaiting_for: \"row 1 owner main dl 2026-12-13 13:00 EST: ack x\"\n---\nbody\n"
        _bad = _good.replace("ESC-ALARM-GOOD", "ESC-ALARM-STAMPED").replace("row: 1", "row: 2").replace('claimed_by: ""', "claimed_by: main")
        open(_os.path.join(_td, "1.md"), "w").write(_good)
        open(_os.path.join(_td, "2.md"), "w").write(_bad)
        _r = reown_expired_esc(ctx_dir=_td, now=t0)
        _g2 = open(_os.path.join(_td, "1.md")).read(); _b2 = open(_os.path.join(_td, "2.md")).read()
        ok = ok and _g2 == _good and [x['row'] for x in _r['reowned']] == ['2'] \
            and 'claimed_by: ""' in _b2 and '2026-12-13 13:00' in _b2
        print("GATE-ACKDEBT-CONSUMERS-2242", "PASS" if ok else "FAIL", _r)
    # GATE-ESC-CLAIMED-PASTDL-1115 (49140) planted: claimed past dl no ack ->
    # fault + auto-escalation spec; claimed before dl passes; acked past dl
    # passes; done past dl passes (flipped).
    _rows = [dict(id='ESC-A', row=1, family='ESC', status='claimed', lane='main',
                  claimed_by='main', deadline='2026-12-13 11:10 EST'),
             dict(id='ESC-B', row=2, family='ESC', status='claimed', lane='main',
                  claimed_by='main', deadline='2026-12-13 13:00 EST'),
             dict(id='ESC-C', row=3, family='ESC', status='claimed', lane='reviews',
                  claimed_by='reviews', deadline='2026-12-13 11:10 EST'),
             dict(id='ESC-D', row=4, family='ESC', status='done', lane='main',
                  claimed_by='main', deadline='2026-12-13 11:10 EST'),
             dict(id='ESC-CLAIMED-PASTDL-ESC-A', row=5, family='ESC', status='pending', lane='main',
                  claimed_by='', deadline='2026-12-13 11:10 EST'),
             dict(id='ESC-ALARM-OLD-1', row=6, family='ESC', status='pending', lane='main',
                  claimed_by='', deadline='2026-12-13 11:10 EST')]
    _msgs = [dict(src='x', i=0, id='ack-9', frm='reviews', to='main', kind='ack',
                  re='ESC-C', body='on ESC-C', at=t0)]
    _f = esc_claimed_past_dl(_rows, _msgs, t0)
    ok = ok and [x['id'] for x in _f] == ['ESC-A'] and _f[0]['mins_past'] == 50 \
        and _f[0]['escalation']['ack_owner'] == 'main' and _f[0]['escalation']['claimed_by'] == '' \
        and not validate_alarm_esc_row(_f[0]['escalation'])
    # GATE-COMM-SUPERSEDE-CLOSE-1414 (52607, L-819) planted t-119/t-120 pattern:
    # earlier collaboration alone faults 1; later same-sender collaboration to
    # same addressee crediting its substance ('mailbox switch credited', no
    # cite of t-119) closes it 1->0; later message with no cite/credit stays
    # fault; cite+supersedes closes; cite+'remain open, not superseded' stays.
    _t119 = dict(src='x', i=0, id='t-119', frm='teamwork', to='noema', kind='collaboration',
                 re='r-593', body='read r-593 mailbox switch first, switch due now. Which panel lands weakest?',
                 at=t0, status='open')
    _now = t0 + dt.timedelta(minutes=45)
    _alone = [f['id'] for f in audit([_t119], _now, 30)['faults']]
    _t120 = dict(src='x', i=1, id='t-120', frm='teamwork', to='noema', kind='collaboration',
                 re='n-1572', body='mailbox switch credited (union tail at pull). Which beat lands weakest?',
                 at=t0 + dt.timedelta(minutes=31), status='open')
    _good = [f['id'] for f in audit([_t119, _t120], _now, 30)['faults']]
    _bad120 = dict(_t120, body='new question: which beat lands weakest visually, and what change helps?')
    _bad = [f['id'] for f in audit([_t119, _bad120], _now, 30)['faults']]
    _sup1 = dict(src='x', i=0, id='sup-1', frm='main', to='noema', kind='order', re='',
                 body='upgrade the visual file to v2 by 14:15?', at=t0, status='open')
    _sup2 = dict(src='x', i=1, id='sup-2', frm='main', to='noema', kind='order', re='sup-1 (superseded)',
                 body='ONE order, SUPERSEDES sup-1. Build compartments instead?', at=t0 + dt.timedelta(minutes=31),
                 status='open')
    _cite_good = [f['id'] for f in audit([_sup1, _sup2], _now, 30)['faults']]
    _neg2 = dict(_sup2, re='sup-1', body='sup-1 remain open orders, not superseded. Claim the next row?')
    _cite_bad = [f['id'] for f in audit([_sup1, _neg2], _now, 30)['faults']]
    _sup_ok = (_alone == ['t-119'] and _good == [] and _bad == ['t-119']
               and _cite_good == [] and _cite_bad == ['sup-1'])
    ok = ok and _sup_ok
    # GATE-CHANNEL-PROOF-1610 (54903) planted boundary equivalence for the
    # cited-id index: r-587.2 / r-587-foo cite r-587, x-r-587 does not.
    _bnd = []
    for _cite in ('renumbered r-587.2 ok', 'see r-587-foo', 'see x-r-587', 'see r-587a'):
        _pair = [dict(src='x', i=0, id='r-587', frm='main', to='noema', kind='order', re='',
                      body='do it?', at=t0, status='open'),
                 dict(src='x', i=1, id='n-9', frm='noema', to='main', kind='ack', re='',
                      body=_cite, at=t0, status='open')]
        _bnd.append('r-587' not in [f['id'] for f in audit(_pair, _now, 30)['faults']])
    _bnd_ok = _bnd == [True, True, False, False]
    ok = ok and _bnd_ok
    # GATE-COMM-OWED-CITE-1917 planted: owed-list citation stays fault; answered cite closes
    _owed=[dict(src='x',i=0,id='orch-9',frm='reviews',to='main',kind='orch-audit',re='',body='findings?',at=t0,status='open'),
           dict(src='x',i=1,id='ack-owed',frm='teamwork',to='main',kind='ack',re='',body='orch-9 main adopt/reject citing id owed, not closed',at=t0,status='open')]
    _ans=[_owed[0],dict(_owed[1],id='ack-ans',body='orch-9 adopted, gate row minted')]
    ok = ok and 'orch-9' in [f['id'] for f in audit(_owed,_now,30)['faults']] and 'orch-9' not in [f['id'] for f in audit(_ans,_now,30)['faults']]
    # GATE-COMM-ACK-1653 (55651) planted: dash-promo fault gets a real ack row
    # (lane=ack_owner=addressee, pending, claimed_by empty, dl=now+30m); re-mint same
    # row (no duplicate); answered ask mints nothing.
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _td:
        _spec = alarm_escalations([dict(id='dash-promo-20261214-1544', frm='dashboard',
                                        to='main', age=118, kind='alarm')])
        _m1 = mint_ack_rows(_spec, ctx_dir=_td, now=t0)
        _rowfile = open(os.path.join(_td, _m1[0]['row'] + '.md')).read() if _m1 else ''
        _m2 = mint_ack_rows(_spec, ctx_dir=_td, now=t0)
        _answered = audit([dict(src='x', i=0, id='ask-1', frm='dashboard', to='main',
                                kind='alarm', re='', body='idle?', at=t0, status='open'),
                           dict(src='x', i=1, id='ack-x', frm='main', to='dashboard',
                                kind='ack', re='ask-1', body='on ask-1', at=t0)],
                          t0 + dt.timedelta(minutes=45), 30)['escalations']
        _ack_ok = (len(_m1) == 1 and _m1[0]['minted'] and _m1[0]['lane'] == 'main'
                   and _m1[0]['deadline'] == '2026-12-13 12:30 EST'
                   and 'ack_owner: main' in _rowfile and 'claimed_by: ""' in _rowfile
                   and 'status: pending' in _rowfile and 'dash-promo-20261214-1544' in _rowfile
                   and len(_m2) == 1 and not _m2[0]['minted'] and _m2[0]['row'] == _m1[0]['row']
                   and len(os.listdir(_td)) == 1 and _answered == []
                   and mint_ack_rows(_answered, ctx_dir=_td, now=t0) == [])
    ok = ok and _ack_ok
    print('GATE-COMM-ACK-1653', 'PASS' if _ack_ok else 'FAIL', _m1, _m2)
    # GATE-CARD-PROOF-1719 (56225) planted: 17:06/17:08 card-free claims with no
    # history cite refused; history cite before send refused; history showing a
    # card refused; plain send + post-send history no-card cite passes; no claim passes.
    _card = [bool(card_proof_refusal('17:06 fresh send to Noema was card-free')),
             bool(card_proof_refusal('email to Noema sent 17:08, no approval card')),
             bool(card_proof_refusal('send 17:08 to Noema card-free, permissions_history checked 17:05 no card')),
             bool(card_proof_refusal('send 17:06 to Noema card-free, permissions_history 17:13 approval card raised')),
             card_proof_refusal('plain send 17:08 to Noema card-free, permissions_history checked 17:13, no card for that send') == '',
             card_proof_refusal('Unit 6 PDF assembling, no blockers') == '']
    _card_ok = _card == [True, True, True, True, True, True]
    ok = ok and _card_ok
    print('GATE-CARD-PROOF-1719', 'PASS' if _card_ok else 'FAIL', _card)
    print('CITED-ID-BOUNDARY-1610', 'PASS' if _bnd_ok else 'FAIL', _bnd)
    # GATE-CHANNEL-PROOF-1610 runtime budget: planted 5000-msg corpus, all
    # inside the 6 h window (dense worst case, ~900-char bodies, 1000 asks),
    # must audit in <30 s. Before the cited-id index this ran >86 s.
    import time as _time
    _lanes = ['main', 'noema', 'learning', 'reviews', 'context', 'dashboard', 'teamwork', 'dispatcher']
    _corpus = []
    for _i in range(5000):
        _kind = 'order' if _i % 5 == 0 else 'report'
        _body = (f'msg {_i} status update on beats and rows, numbers measured from files, '
                 f'next step named. ' * 12)[:900]
        _corpus.append(dict(src='x', i=_i, id=f'm-{_i}', frm=_lanes[_i % 8],
                            to=_lanes[(_i // 8) % 8], kind=_kind, re='',
                            body=('please decide? ' + _body) if _kind == 'order' else _body,
                            at=t0 + dt.timedelta(minutes=_i % 300), status='open'))
    _s = _time.time()
    _r = audit(_corpus, t0 + dt.timedelta(minutes=360), 30)
    _elapsed = _time.time() - _s
    _rt_ok = _elapsed < 30 and len(_r['faults']) > 0
    ok = ok and _rt_ok
    print('RUNTIME-BUDGET-1610', 'PASS' if _rt_ok else 'FAIL',
          f'5000 msgs dense-window audit {_elapsed:.2f}s <30s faults={len(_r["faults"])}')
    print('SUPERSEDE-CLOSE-1414', 'PASS' if _sup_ok else 'FAIL',
          'alone=', _alone, 'substance-credit=', _good, 'no-credit=', _bad,
          'cite+supersedes=', _cite_good, 'cite+remain-open=', _cite_bad)
    print('ESC-CLAIMED-PASTDL-1115', 'PASS' if [x['id'] for x in _f] == ['ESC-A'] else 'FAIL', _f)

    # GATE-COMM-MINTACKS-CONSUMER-1917 (58786) planted: fresh stamp throttles
    # (no mint), stale stamp runs and mints the planted fault's ack row once,
    # answered spec list mints none.
    import tempfile as _tf2, time as _time
    with _tf2.TemporaryDirectory() as _td2:
        _stamp = os.path.join(_td2, 'mintacks.stamp')
        open(_stamp, 'w').write('x')
        _spec2 = alarm_escalations([dict(id='dash-consumer-9', frm='dashboard',
                                         to='context', age=90, kind='alarm')])
        _throttled = consume_mint_acks(_spec2, ctx_dir=_td2, stamp_path=_stamp,
                                       now=t0, enqueue=False)
        os.utime(_stamp, (_time.time() - 2000, _time.time() - 2000))
        _ran = consume_mint_acks(_spec2, ctx_dir=_td2, stamp_path=_stamp,
                                 now=t0, enqueue=False)
        _none = consume_mint_acks([], ctx_dir=_td2, stamp_path=_stamp + '2',
                                  now=t0, enqueue=False)
        _cons_ok = (not _throttled['ran'] and _ran['ran'] and len(_ran['minted']) == 1
                    and _ran['minted'][0]['lane'] == 'context'
                    and _none['ran'] and _none['minted'] == [])
    ok = ok and _cons_ok
    print('GATE-COMM-MINTACKS-CONSUMER-1917', 'PASS' if _cons_ok else 'FAIL',
          _throttled.get('why'), [m['id'] for m in _ran['minted']])
    # GATE-COMM-GIT-CHANNEL-1813 (56733) planted: git answer closes HQ ask;
    # legacy drive ask never loaded; team_ravi frontmatter + lead header parse.
    with _tf.TemporaryDirectory() as _gd:
        _team = os.path.join(_gd, 'team_ravi'); _in = os.path.join(_gd, 'inbox_noema')
        os.makedirs(_team); os.makedirs(_in)
        open(os.path.join(_team, 'x-1__teamwork__1200.md'), 'w').write(
            '---\nid: x-1\nfrom: teamwork\nto: main\nkind: escalation\nre: -\n'
            'at: 2026-12-13 12:00:00 EST\n---\nplease decide?\n')
        open(os.path.join(_in, 'n-900.md'), 'w').write(
            '# n-900 from Noema to Ravi at 2026-12-13 12:20 EST\nkind: answer · re: x-1\n\n'
            'x-1 done, file changed.\n')
        _git = load_git([_team, _in])
        _merged = merge_msgs([dict(src='hq', i=0, id='hq-ask-1', frm='dashboard', to='noema',
                                   kind='alarm', re='', body='idle?', at=t0, status='open')], _git)
        _gfaults = [f['id'] for f in audit(_merged, t0 + dt.timedelta(minutes=45), 30)['faults']]
        _git_ok = (len(_git) == 2 and _git[1]['frm'] == 'noema' and _git[1]['kind'] == 'answer'
                   and 'x-1' not in _gfaults and 'hq-ask-1' in _gfaults)
    ok = ok and _git_ok
    print('GATE-COMM-GIT-CHANNEL-1813', 'PASS' if _git_ok else 'FAIL', _gfaults)
    _load_ok = (check_loaders() == '' and 'REFUSED' in check_loaders([DRIVE])
                and 'REFUSED' in check_loaders([OURS]))
    ok = ok and _load_ok
    print('GATE-CHANNEL-LOADER-1827', 'PASS' if _load_ok else 'FAIL', check_loaders([DRIVE])[:80])
    # GATE-ESC-ALARM-REOWN-2112 (62028) planted: expired ghost ESC row re-owned
    # to ack_owner + dl extended + claimed cleared; future good row byte-untouched;
    # capped row refused untouched.
    with _tf.TemporaryDirectory() as _rd:
        _bad = ('---\nid: ESC-ALARM-OLD\nrow: 1\nfamily: ESC\nstatus: claimed\n'
                'lane: dispatcher\nack_owner: main\nclaimed_by: dispatcher-auto\n'
                'deadline: "2026-12-13 11:00 EST"\nwaiting_for: "row 1 owner main dl 2026-12-13 11:00 EST: ack x-1"\n---\n# ESC-ALARM-OLD\n')
        _good = ('---\nid: ESC-ALARM-GOOD\nrow: 2\nfamily: ESC\nstatus: pending\n'
                 'lane: main\nack_owner: main\nclaimed_by: ""\ndeadline: "2026-12-13 13:00 EST"\n---\n# ESC-ALARM-GOOD\n')
        _cap = _bad.replace('ESC-ALARM-OLD', 'ESC-ALARM-CAP').replace('row: 1', 'row: 3') + ''
        _cap = _cap.replace('---\n# ESC-ALARM-CAP', 'reown_count: 3\n---\n# ESC-ALARM-CAP')
        open(os.path.join(_rd, '1.md'), 'w').write(_bad)
        open(os.path.join(_rd, '2.md'), 'w').write(_good)
        open(os.path.join(_rd, '3.md'), 'w').write(_cap)
        _rw = reown_expired_esc(ctx_dir=_rd, now=t0)
        _after = open(os.path.join(_rd, '1.md')).read()
        _reown_ok = ([m['id'] for m in _rw['reowned']] == ['ESC-ALARM-OLD']
                     and [m['id'] for m in _rw['refused']] == ['ESC-ALARM-CAP']
                     and 'lane: main' in _after and 'status: pending' in _after
                     and 'claimed_by: ""' in _after and '2026-12-13 12:30 EST' in _after
                     and 'reown_count: 1' in _after and 'Reowned' in _after
                     and open(os.path.join(_rd, '2.md')).read() == _good
                     and open(os.path.join(_rd, '3.md')).read() == _cap)
    ok = ok and _reown_ok
    print('GATE-ESC-ALARM-REOWN-2112', 'PASS' if _reown_ok else 'FAIL', _rw)
    print('SELFTEST', 'PASS' if ok else 'FAIL', 'unanswered=', ids, 'escalations=', [e['id'] for e in esc],
          'ack-owner=', [(e['id'], e['ack_owner']) for e in auto])
    return 0 if ok else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--test' in a:
        sys.exit(selftest())
    if '--check-loaders' in a:
        _r = check_loaders()
        print(_r or 'PASS loaders cover HQ.json+team_ravi+inbox_ravi+inbox_noema, no legacy Drive')
        sys.exit(4 if _r else 0)
    if '--reown-expired-esc' in a:
        print(json.dumps(reown_expired_esc(), default=str))
        sys.exit(0)
    if '--consume-mint-acks' in a:
        print(json.dumps(consume_mint_acks(), default=str))
        sys.exit(0)
    if '--check-card-claim' in a:
        _ref = card_proof_refusal(a[a.index('--check-card-claim') + 1])
        print(_ref or 'PASS card claim cites post-send permissions_history (or makes no card-free claim)')
        sys.exit(4 if _ref else 0)
    max_age = int(a[a.index('--max-age') + 1]) if '--max-age' in a else 30
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).replace(tzinfo=None)
    msgs = merge_msgs(load(OURS, 'hq'), load_git())  # Drive HQ legacy archive: not loaded (56733)
    r = audit(msgs, now, max_age)
    r['esc_claimed_past_dl'] = esc_claimed_past_dl(load_esc_rows(), msgs, now)
    if '--mint-acks' in a:
        r['ack_rows'] = mint_ack_rows(
            r['escalations'] + [f['escalation'] for f in r['esc_claimed_past_dl']], now=now)
    if '--json' in a:
        print(json.dumps(r, indent=1, default=str))
    else:
        print(f"COMM AUDIT {r['now']} EST · open asks (6h, deduped) {len(r['open'])} · faults >{max_age}m {len(r['faults'])}")
        for o in sorted(r['faults'], key=lambda o: -o['age'])[:25]:
            print(f"  OPEN {o['age']:>4}m {o['src']}:{o['id']} {o['frm']}->{o['to']} [{o['kind']}] {o['gist']}")
        for e in r['escalations']:
            print(f"  ESCALATE {e['age']:>4}m mint {e['id']} lane:{e['lane']} ack_owner:{e['ack_owner']} for {e['src_id']} ({e['frm']}->{e['lane']})")
        for m in r.get('ack_rows', []):
            print(f"  ACK-ROW {'MINTED' if m['minted'] else 'EXISTS'} row{m['row']} {m['id']} lane:{m['lane']} dl {m['deadline']}")
        for f in r['esc_claimed_past_dl']:
            print(f"  ESC-PASTDL {f['mins_past']:>4}m {f['id']} lane:{f['lane']} mint {f['escalation']['id']} ack_owner:{f['escalation']['ack_owner']}")
        print('  silent >90m:', r['silent'] or 'none')
        print('  one-way channels (asks, no reply traffic):', r['one_way'] or 'none')
        print('  noise last 3h:', r['noise'])
        print('  channels last 3h:', ', '.join(f"{k} {v['n']}({v['asks']}a,{v['min_since']}m)" for k, v in list(r['pairs'].items())[:14]))
    sys.exit(3 if (r['faults'] or r['esc_claimed_past_dl']) else 0)
