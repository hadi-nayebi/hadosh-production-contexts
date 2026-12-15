#!/usr/bin/env python3
"""Claim gate (BRIEF rule 23, t-028/r-113): assert BEFORE any claim/mint.
prod==5 rev==8 refetch==0 planned gh<=4, minted rows > max existing and
absent from ctx rows + last-20 HQ bodies, canonical dup-hash prev!=this."""
import hashlib, os, re, sys
def _now_est():
    """CTXREV-1143: VM system TZ is UTC after restart; every deadline/stamp in
    the pile is America/New_York. Naive datetime.now() parsed EST deadlines
    ~5h past and refused valid commits (REV-1143-CTX). Pin EST here."""
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        return _dt.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    except Exception:
        return _dt.datetime.now()
def canon(body):
    return hashlib.sha256(re.sub(r'this [0-9a-f]{8}','this 00000000',body).encode()).hexdigest()[:8]
def gate(prod,rev,refetch,gh_planned,minted,maxrow,existing_rows,hq_bodies,prev_body,this_body):
    errs=[]
    if prod!=5: errs.append(f"prod {prod}!=5")
    if rev!=8: errs.append(f"rev {rev}!=8")
    if refetch!=0: errs.append(f"refetch {refetch}!=0")
    if gh_planned>4: errs.append(f"gh {gh_planned}>4")
    for r in minted:
        if r<=maxrow: errs.append(f"row {r}<=maxrow {maxrow}")
        if r in existing_rows: errs.append(f"row {r} exists in ctx")
        if any(re.search(rf'\b{r}\b',b) for b in hq_bodies): errs.append(f"row {r} in last20 HQ")
    if canon(prev_body)==canon(this_body): errs.append("dup-hash prev==this")
    return errs

ID_RE=re.compile(r'^[A-Z0-9][A-Z0-9-]*$')
def id_ok(job_id): return bool(ID_RE.match(job_id or ''))
def gate_yield(runway, claimed_order, runway_cause, minted_open_counts, claimed, landed, held):
    """Rule 24 (audit 28/29): ordered row first (or flip-with-cause), mint only on a
    counted OPEN line, claimed == landed + held. n-477..n-481 skipped 6111 again."""
    errs=[]
    if runway and (not claimed_order or claimed_order[0]!=runway[0]) and not runway_cause:
        errs.append(f"runway-first: {runway[0]} not claimed first, no cause")
    for row,cnt in minted_open_counts.items():
        if cnt<=0: errs.append(f"row {row} minted on counted OPEN={cnt}")
    if claimed!=landed+held: errs.append(f"claimed {claimed}!=landed {landed}+held {held}")
    return errs

import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))


def beat_ok(bid):
    """BEAT-IDS-2308: True for B035 / B094.10 / B019a / B036s1 and old aliases (resolved by beatids.canon)."""
    import re as _re
    try:
        import beatids
        bid = beatids.canon(bid)
    except ImportError:
        pass
    return bool(_re.match(r'^B\d{3}(?:\.\d+)?[a-z]?(?:\(?s\d\)?)?$', bid or ''))


def gate_mint(beat_texts):
    """Audit 30: gate_yield trusted the minter's supplied OPEN counts, so n-489 minted
    7107-7110 on B052-B055 (gaps_open=0, stamps already-CLOSED) while reporting
    gate_yield=PASS gaps0. The gate now reads the beat file itself: a GAPCLOSE mint
    is REFUSED unless completeness.open_gap_lines(beat file) >= 1."""
    import os, sys as _s
    _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from completeness import open_gap_lines
    errs=[]
    for beat, text in beat_texts.items():
        n=len(open_gap_lines(text or ""))
        if n<1: errs.append(f"mint-refused: {beat} counted OPEN={n} (no GAPCLOSE mint; claim a runway/JSON row)")
    return errs

def reserved_row(next_md):
    """Row id of NOEMA_NEXT's reserved JSON slot (table row 1 when the RESERVED SLOT line is present)."""
    if 'RESERVED SLOT' not in (next_md or ''): return None
    m=re.search(r'^\| 1 \| (\d+) \|',next_md,re.M)
    return int(m.group(1)) if m else None
def inbox_writes(row, inbox=None):
    """STAGE-INBOX (2026-12-12 15:25): an entry in plans/stage_inbox/<JOB>/ for the reserved row counts as a
    JSON write for the cycle, unless Ravi's side REJECTED that exact entry (same entry_hash). Files only."""
    import os, json, glob, hashlib
    inbox = inbox or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'stage_inbox')
    n = 0
    for d in glob.glob(os.path.join(inbox, '*')):
        b = os.path.basename(d)
        if not os.path.isdir(d) or b.startswith(('_', '.')): continue
        try: m = json.load(open(os.path.join(d, 'meta.json')))
        except Exception: continue
        if str(m.get('row')) != str(row): continue
        h = hashlib.sha1()
        for p in sorted(glob.glob(os.path.join(d, '*'))):
            if os.path.isfile(p): h.update(os.path.basename(p).encode() + b'\0' + open(p, 'rb').read() + b'\0')
        rj = os.path.join(inbox, '_rejected', b + '.md')
        if os.path.exists(rj) and h.hexdigest()[:12] in open(rj).read(): continue
        n += 1
    return n
def gate_json_slot(next_md, claimed_order, json_writes=0):
    """NOEMA-RESERVED-SLOT (r-129, 2026-12-12 15:09): when NOEMA_NEXT lists a reserved stage_writer/JSON
    row, a cycle that does not claim it (or land json_writes>=1) is REFUSED."""
    r=reserved_row(next_md)
    if r is not None and json_writes<1: json_writes+=inbox_writes(r)
    if r is None or json_writes>=1: return []
    if r not in (claimed_order or []):
        return [f"json-slot: reserved JSON row {r} not claimed this cycle (json_writes={json_writes})"]
    return []
def _status_future(sh,sm,now_hm=None):
    """Row 40811: STATUS at=10:28 written 05:28 EST (UTC VM clock) passed the
    format gate. Refuse a stamp >2m ahead of America/New_York now (wrap-aware:
    >12h 'ahead' is yesterday's stale stamp, gate_status_age's job)."""
    if now_hm:
        nh,nm=[int(x) for x in now_hm.split(':')]
    else:
        d=_now_est(); nh,nm=d.hour,d.minute
    ahead=(sh*60+sm)-(nh*60+nm)
    if 2<ahead<=720:
        return f"STATUS at={sh:02d}:{sm:02d} is {ahead}m ahead of America/New_York {nh:02d}:{nm:02d} (UTC stamp, row 40811; write via clock.py cycle)"
    return None

def gate_status_log(log_text, now_hm=None):
    """Audit40/row8774: STATUS prose rule failed 19 cycles (last key=value 18:13,
    cycles 19:45/20:12 wrote 'STATUS: resumed...' prose). Refuse unless the newest
    dispatcher cycle line is followed by 'STATUS slots=<n> busy=<n> at=<HH:MM>'.
    Row 40811: also refuse a future (UTC) at= stamp. Row 65275: also refuse
    at= != cycle time — 22:47 cycle stamped STATUS at=22:59 (the Check time,
    hand-typed, bypassing clock.py cycle); the future check alone passes once
    the clock catches up, so equality with the cycle prefix is the gate.
    clock.py cycle writes both from one timestamp; +-1m allows minute rollover."""
    lines=[l for l in (log_text or '').splitlines() if l.strip()]
    cyc=[i for i,l in enumerate(lines) if re.match(r'^-? ?\d\d:\d\d (dispatcher|watchdog[^|]*dispatcher)',l)]
    if not cyc: return ["status-log: no dispatcher cycle line"]
    tail=lines[cyc[-1]:]
    ms=[m for l in tail for m in [re.search(r'\bSTATUS slots=\d+ busy=\d+ at=(\d\d):(\d\d)\b',l)] if m]
    if not ms:
        return [f"status-log REFUSED: newest cycle '{tail[0][:40]}' has no STATUS slots=/busy=/at= line after it"]
    sh,sm=int(ms[-1].group(1)),int(ms[-1].group(2))
    fut=_status_future(sh,sm,now_hm)
    if fut: return [f"status-log REFUSED: {fut}"]
    cm=re.match(r'^-? ?(\d\d):(\d\d) ',tail[0])
    if cm:
        diff=(sh*60+sm)-(int(cm.group(1))*60+int(cm.group(2)))
        diff=(diff+720)%1440-720
        if abs(diff)>1:
            return [f"status-log REFUSED: STATUS at={sh:02d}:{sm:02d} != cycle time {cm.group(1)}:{cm.group(2)} ({diff:+d}m, check/deadline time stamped as at, row 65275; write via clock.py cycle, never hand-type STATUS)"]
    return []

def gate_status_age(log_text, now_hm=None, max_age=15):
    """Audit59/row9856 repeat: STATUS format gate passed while writer stalled
    22-30m (deadlines 23:05..05:45 all missed, watchdog unnamed). Refuse when
    newest 'STATUS slots= busy= at=HH:MM' is older than max_age minutes."""
    # Audit60 repeat: dispatcher wrote '- 06:09/06:18/06:19 STATUS slots=4 busy=4'
    # (no at=) while alive; at=-only parsing refused a fresh writer (false stall,
    # row 9856 class). Age from newest of at= OR the line's own '- HH:MM' prefix.
    ms=[(m.group(1) or m.group(3), m.group(2) or m.group(4)) for m in re.finditer(
        r'\bSTATUS slots=\d+ busy=\d+ at=(\d\d):(\d\d)\b|^- (\d\d):(\d\d) STATUS slots=\d+ busy=\d+\s*$',
        log_text or '', re.M)]  # document order: last = newest (23:56 yesterday < 06:19 today)
    if not ms: return ["status-age REFUSED: no STATUS slots=/busy=/at= line"]
    if now_hm:
        nh,nm=[int(x) for x in now_hm.split(':')]
    else:
        import datetime; d=_now_est(); nh,nm=d.hour,d.minute
    sh,sm=[int(x) for x in ms[-1]]
    fut=_status_future(sh,sm,now_hm)
    if fut: return [f"status-age REFUSED: {fut}"]
    age=(nh*60+nm)-(sh*60+sm)
    if age<0: age+=1440
    return [f"status-age REFUSED: newest STATUS at={sh:02d}:{sm:02d} age {age}m >{max_age} (writer stalled, row 9856)"] if age>max_age else []

def _waiting_proof(fm):
    """Audit61/L-488: done-unreviewed + effective:no with a SPECIFIC waiting_for
    naming outstanding proof (390px still, retime, ident render, re-review) is an
    alive handoff, not a dead one; forcing flip-done would lie. Generic
    waiting_for ('rows:clock,cut,...' plan-ready list, row 3255) is not proof."""
    m=re.search(r'^waiting_for:\s*"?([^"\n]+)',fm,re.M)
    return bool(m and len(m.group(1).strip())>12 and not m.group(1).strip().startswith('rows:'))


def gate_landed_pending(plans=None, scope_rows=None, scope_jobs=None):
    """Audit41/L-361 repeat: 3206 landed 19:53 left pending (audit40 flip), 3207
    landed 20:44 left done-unreviewed. A _landed entry whose shared row is not
    status done is a dead handoff; refuse until flipped with a verdict.
    Audit49/dash-gate-block-0040: unscoped in jobcommit, one lane's unflippable
    entry (row=null, or running with FAIL review naming rejected hash) blocked
    ALL lanes' commits. scope_rows/scope_jobs (the committing job + its files)
    refuse only entries that commit owns; standalone CLI stays unscoped so
    audits still see every dead handoff."""
    import os, json, glob
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errs=[]; _id2row={}
    def resolve(job):
        # Audit50: entry minted row=null (LAYER-B063-B065-1); row 10527 was
        # minted later under that id and flipped done, but gate read only
        # e.row, so the refusal could never clear. Resolve null row by id.
        if not _id2row:
            for jf2 in glob.glob(os.path.join(plans,'jobs','ctx','*.md')):
                m2=re.search(r'^id:\s*(\S+)',open(jf2,errors='ignore').read(2000),re.M)
                if m2: _id2row[m2.group(1).strip('"')]=os.path.basename(jf2)[:-3]
        return _id2row.get(job)
    for f in sorted(glob.glob(os.path.join(plans,'stage_inbox','_landed','*.json'))):
        try: e=json.load(open(f))
        except Exception: continue
        row=e.get('row') or resolve(e.get('job'))
        if scope_rows is not None and str(row) not in {str(r) for r in scope_rows} and e.get('job') not in (scope_jobs or set()): continue
        jf=os.path.join(plans,'jobs','ctx',f'{row}.md')
        if not os.path.exists(jf): errs.append(f"landed-pending REFUSED: {e.get('job')} row {row} has no job file"); continue
        _txt=open(jf,errors='ignore').read(3000); _fm=_txt.split('---')[1] if _txt.startswith('---') and _txt.count('---')>=2 else _txt[:2000]
        m=re.search(r'^status:\s*(\S+)',_fm,re.M)
        st=m.group(1) if m else '?'
        if st in ('done-unreviewed','review-failed') and _waiting_proof(_fm): continue
        if st!='done': errs.append(f"landed-pending REFUSED: {e.get('job')} row {row} _landed {e.get('entry_hash')} but status={st} (flip done with verdict same run, L-361)")
    return errs

def gate_verdict_pending(plans=None, scope_rows=None):
    """Audit42/row9678: verdict effective:no left status pending (9431, 21:04,
    redo 9511 already minted) = dead handoff another lane re-claims. Refuse any
    row whose front-matter verdict is NO but status is still open.
    Audit51 repeat: review-block effective:"no" (not verdict:) on
    done-unreviewed rows 10397 (00:58) + 10527 (rev0138) was invisible to this
    gate, so FAIL rows sat unflipped with no redo row while --verdict-pending
    PASSed. Read the review block too; done-unreviewed counts open (running is
    an active fix, excluded). scope_rows (audit49 lesson): jobcommit refuses
    only rows the committing job owns; standalone CLI stays unscoped."""
    import os, glob
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errs=[]
    for f in sorted(glob.glob(os.path.join(plans,'jobs','ctx','*.md'))):
        row=os.path.basename(f)[:-3]
        if scope_rows is not None and row not in {str(r) for r in scope_rows}: continue
        txt=open(f,errors='ignore').read(3000)
        parts=txt.split('---')
        fm='---'.join(parts[1:3]) if txt.startswith('---') and len(parts)>=3 else '---'.join(parts[:2])
        st=re.search(r'^status:\s*(\S+)',fm,re.M); v=re.search(r'^verdict:\s*(.+)',fm,re.M|re.I)
        no = bool(re.search(r'^\s+effective:\s*"?no\b',fm,re.M)) or bool(v and re.search(r'effective:\s*no|^\s*NO\b',v.group(1),re.I))
        if st and no and st.group(1) in ('pending','claimed','done-unreviewed'):
            if st.group(1)=='done-unreviewed' and _waiting_proof(fm): continue
            errs.append(f"verdict-pending REFUSED: row {row} verdict NO but status={st.group(1)} (flip done + redo/supersede cite, or done-unreviewed + specific waiting_for naming outstanding proof, L-488)")
    return errs


def gate_dup_review(plans=None):
    """Audit44 repeat of L-349/9159: DUP-REVIEW gate in jobcommit only fires
    when committing the duplicate row itself, so REVIEW rows minted before
    their target's verdict (9698->9688, 9738->9718 REV-2143; 9069/9089 since
    19:30) sat pending untouched. Scan every open REVIEW row; refuse while
    any target already carries an effective verdict."""
    import os, glob
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errs=[]
    for f in sorted(glob.glob(os.path.join(plans,'jobs','ctx','*.md'))):
        txt=open(f,errors='ignore').read(4000)
        fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else ''
        if not re.search(r'^family:\s*REVIEW\b',fm,re.M): continue
        st=re.search(r'^status:\s*(\S+)',fm,re.M)
        if not st or st.group(1) not in ('pending','claimed','running'): continue
        m=re.search(r'(?:Review [^\n]*?row|target row|reviews? row) (\d{4})\b',txt)
        if not m: continue
        tp=os.path.join(plans,'jobs','ctx',m.group(1)+'.md')
        if os.path.exists(tp) and re.search(r'^\s+effective:\s*"?\s*(yes|no)\b',open(tp,errors='ignore').read(4000),re.M):
            errs.append(f"dup-review REFUSED: row {os.path.basename(f)[:-3]} reviews row {m.group(1)} which already carries a verdict (close done naming it, never re-review)")
    return errs


def _check_tokens(txt):
    stop={'the','a','an','or','and','by','in','on','of','to','via','both','shows','show','named','cited','est'}
    return {t for t in re.findall(r'[a-z][a-z0-9]*', (txt or '').lower()) if t not in stop and len(t)>1}

def gate_dup_terminal(plans=None, scope_rows=None):
    """GATE-DUP-TERMINAL-2113 (61981, audit138): 61223 DASH-TERM-2031 and
    61767 DASH-TERM-1927-R carried the same terminal check for 59073 eff-no;
    61223 beat B047 (frozen B041-B048) made it queue-invisible while STRATEGY
    listed it ESC-UNCLAIMED. Refuse: (a) two OPEN terminal rows (TERM in id,
    status pending/claimed/running; parked = merged, excluded) whose
    normalized check tokens overlap Jaccard>=0.55 (61223/61767 pair = 0.68;
    exact-normalized is the 1.0 case); (b) an open TERM row tagged with a
    frozen beat B041-B048 (GEN work, queue-invisible). Scoped to the commit's
    rows when scope_rows given, so unrelated pile dups never block a lane."""
    import os, glob
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows=[]
    for f in sorted(glob.glob(os.path.join(plans,'jobs','ctx','*.md'))):
        if not re.match(r'\d+\.md$', os.path.basename(f)): continue
        txt=open(f,errors='ignore').read(4000)
        fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else ''
        rid=int(os.path.basename(f)[:-3])
        def g(k):
            m=re.search(rf'^{k}:\s*"?([^"\n]+)',fm,re.M); return m.group(1).strip() if m else ''
        if 'TERM' not in g('id'): continue
        if g('status') not in ('pending','claimed','running'): continue
        rows.append(dict(row=rid,id=g('id'),beat=g('beat'),check=g('check'),target=g('target_file')))
    errs=[]
    for r in rows:
        if scope_rows is not None and r['row'] not in scope_rows: continue
        m=re.match(r'B0(4[1-8])\b', r['beat'] or '')
        if m:
            errs.append(f"dup-terminal REFUSED: row {r['row']} {r['id']} beat {r['beat']} is frozen B041-B048 (queue-invisible GEN/terminal work; retag beat GEN)")
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            if scope_rows is not None and a['row'] not in scope_rows and b['row'] not in scope_rows: continue
            ta,tb=_check_tokens(a['check']),_check_tokens(b['check'])
            if not ta or not tb: continue
            jac=len(ta&tb)/len(ta|tb)
            if jac>=0.55:
                errs.append(f"dup-terminal REFUSED: rows {a['row']} {a['id']} + {b['row']} {b['id']} same terminal check (token Jaccard {jac:.2f}>=0.55; park/merge one behind the other, one terminal row owns the check)")
    return errs

def gate_review_pick(rows, plans=None):
    """CTXREV-1313: proof-hold rows (L-488) stay done-unreviewed WITH a
    review effective block, so oldest-first review picking re-reviews the
    same 5 rows every cycle once the reviewing stamp ages past 30m
    (11236/3301/11021/11742/14443 reviewed 13:16, still oldest eligible).
    Refuse picking any row whose fm already carries review effective."""
    import os
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errs=[]
    for r in rows:
        tp=os.path.join(plans,'jobs','ctx',str(r)+'.md')
        if not os.path.exists(tp):
            errs.append(f"review-pick REFUSED: row {r} does not exist"); continue
        txt=open(tp,errors='ignore').read(6000)
        fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else ''
        if re.search(r'^\s+effective:\s*"?\s*(yes|no)\b',fm,re.M):
            errs.append(f"review-pick REFUSED: row {r} already carries a review verdict (proof-hold or reviewed; pick next oldest without one)")
    return errs


def gate_tombstone_target(plans=None):
    """Audit48 repeat of L-404/L-406 (beat-id rename): 13 open rows still
    target_file'd tombstone aliases (5033->B094a.md alias_of B094.1, 1823-1827,
    1830/1831, 1964-1969, 1975, 6981, 6986) although beat: fields were renamed.
    A worker writing there writes into a file tools skip. Scan open rows;
    refuse while any target_file part is a moved/alias_of tombstone."""
    import os, glob
    plans = plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errs=[]
    for f in sorted(glob.glob(os.path.join(plans,'jobs','ctx','*.md'))):
        txt=open(f,errors='ignore').read(3000)
        fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else ''
        st=re.search(r'^status:\s*(\S+)',fm,re.M)
        if not st or st.group(1) not in ('pending','claimed','running','done-unreviewed'): continue
        tf=re.search(r'^target_file:\s*"?([^"\n]+)',fm,re.M)
        if not tf: continue
        for part in tf.group(1).split('+'):
            part=part.strip().strip('"')
            path=os.path.join(os.path.dirname(plans),part) if part.startswith('plans/') else os.path.join(plans,part)
            if os.path.isfile(path):
                h=open(path,errors='ignore').read(300)
                m=re.search(r'^alias_of:\s*(\S+)',h,re.M)
                if m or 'moved: true' in h:
                    errs.append(f"tombstone-target REFUSED: row {os.path.basename(f)[:-3]} target {part} is a tombstone (alias_of {m.group(1) if m else '?'}; retarget target_file to the point-number file)")
    return errs


CLAIM_CAP=18
CLAIM_WINDOW_MIN=15
CLAIM_BLOCKED=('running','claimed','done')  # done* prefix: done/done-unreviewed/done-partial
def _fm(txt,key):
    fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else txt[:2000]
    m=re.search(rf'^{key}:\s*"?([^\s"\n]+)',fm,re.M)
    return m.group(1).strip() if m else ''
def _fm_updated(txt):
    fm=txt.split('---')[1] if txt.startswith('---') and txt.count('---')>=2 else txt[:2000]
    m=re.search(r'^updated:\s*"?(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})',fm,re.M)
    return f"{m.group(1)} {m.group(2)}" if m else ''
def gate_claim(rows,lane,plans=None,now=None,recent_claims=None,cap=CLAIM_CAP,window_min=CLAIM_WINDOW_MIN):
    """TOOLS-CLAIM-GUARD row5450 (CLAIM27 a1aa7b8/49adca0; 62 rows/7 commits
    005c2ae..567e911): refuse a claim batch BEFORE any row is flipped when any
    row is already running/claimed/done*, or when lane's claims in the last
    window_min (file-derived: owner==lane, status claimed/running/done*,
    updated inside window, requested rows excluded) + this batch exceeds cap.
    Check-only: writes nothing, so a refusal can never leave a partial claim;
    the caller must flip no row unless this returns []."""
    import os,glob,datetime
    plans=plans or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lane=(lane or '').strip().lower()
    rows=[str(r).strip() for r in (rows or []) if str(r).strip()]
    errs=[]
    if not lane: errs.append("claim REFUSED: no lane")
    if not rows: errs.append("claim REFUSED: no rows requested")
    dups=sorted({r for r in rows if rows.count(r)>1})
    if dups: errs.append(f"claim REFUSED: duplicate rows in batch {dups} (no partial claim)")
    for r in rows:
        p=os.path.join(plans,'jobs','ctx',f'{r}.md')
        if not os.path.isfile(p):
            errs.append(f"claim REFUSED: row {r} has no job file (no partial claim)"); continue
        st=_fm(open(p,errors='ignore').read(3000),'status').lower()
        if st in CLAIM_BLOCKED or st.startswith('done'):
            errs.append(f"claim REFUSED: row {r} already status={st} (no partial claim)")
        elif st!='pending':
            errs.append(f"claim REFUSED: row {r} status={st or '?'} not pending (no partial claim)")
    if recent_claims is None:
        if now is None:
            try:
                from zoneinfo import ZoneInfo
                now=datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
            except Exception:
                now=_now_est()
        elif isinstance(now,str):
            now=datetime.datetime.strptime(now,'%Y-%m-%d %H:%M')
        recent_claims=0
        for f in glob.glob(os.path.join(plans,'jobs','ctx','*.md')):
            if os.path.basename(f)[:-3] in rows: continue
            txt=open(f,errors='ignore').read(3000)
            if _fm(txt,'owner').lower()!=lane: continue
            st=_fm(txt,'status').lower()
            if st not in ('claimed','running') and not st.startswith('done'): continue
            up=_fm_updated(txt)
            if not up: continue
            age=(now-datetime.datetime.strptime(up,'%Y-%m-%d %H:%M')).total_seconds()/60
            if -window_min<age<window_min: recent_claims+=1
    total=recent_claims+len(rows)
    if total>cap:
        errs.append(f"claim-cap REFUSED: lane {lane} recent {recent_claims} + requested {len(rows)} = {total} >{cap}/{window_min}min (no partial claim)")
    return errs


def gate_xchk_age(log_text, now_hm=None):
    """Audit45 repeat (flags 2044-2, 2145-2, row 9967): Noema xchk went
    stale 103m because writing it was manual prose. Refuse when the last
    'noema xchk' line in dispatcher LOG is >45m old or sample n<5, so any
    lane running the gate hourly while takeover is on must refresh it."""
    import datetime as _dt
    lines=[l for l in log_text.splitlines() if 'noema xchk' in l]
    if not lines: return ["xchk-age REFUSED: no 'noema xchk' line in dispatcher LOG"]
    last=lines[-1]; m=re.match(r'^-?\s*(\d{2}):(\d{2})',last)  # audit47: LOG lines are '- HH:MM ...'; ^HH:MM never parsed them
    n=re.search(r'noema xchk:?\s*(\d+)',last)
    if not m: return [f"xchk-age REFUSED: unparseable xchk line {last[:80]}"]
    if not n or int(n.group(1))<5: return [f"xchk-age REFUSED: xchk sample n={n.group(1) if n else '?'} <5"]
    now=_now_est() if not now_hm else _dt.datetime.strptime(now_hm,'%H:%M')
    then=now.replace(hour=int(m.group(1)),minute=int(m.group(2)),second=0,microsecond=0)
    age=(now-then).total_seconds()/60
    if age<0: age+=1440
    return [f"xchk-age REFUSED: last xchk {m.group(0)} age {age:.0f}m >45 (refresh sample n>=5, row 9967)"] if age>45 else []


def gate_future_stamps(text, now_str=None):
    """Audit62 repeat (BRIEF clock prose since 12-12, still UNITS.md:15 future
    11:33 at 07:13, dash-flag-0713-1): refuse YYYY-MM-DD HH:MM >5m ahead of
    now; exemption is per-timestamp dl-form-only (r-380 Topic127/L-646):
    a timestamp governed by an immediately preceding dl/deadline/due/by token
    is a deadline, but waiting_for/claim_path alone never exempts a bare
    future stamp, and a dl elsewhere on the line exempts nothing else."""
    import datetime as _dt
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    errs=[]
    for i,line in enumerate((text or "").splitlines(),1):
        for m in re.finditer(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})",line):
            if re.search(r"(?:\bdl|deadline|due|claim-by|check(?:ed)?(?: claimed/done)? by|by)[\s:(]*$",line[:m.start()],re.I): continue
            try: ts=_dt.datetime.strptime(m.group(1)+" "+m.group(2),"%Y-%m-%d %H:%M")
            except ValueError: continue
            if (ts-now).total_seconds()>300:
                errs.append(f"future-stamp REFUSED: line {i} {m.group(0)} is {(ts-now).total_seconds()/60:.0f}m ahead of {now:%Y-%m-%d %H:%M}")
    return errs


def gate_revived_pending(plans=None, scope_rows=None, now_str=None, max_age_min=45):
    """Audit64 repeat L-525: reviving needs-target->pending without a named
    claim_path strands rows (7 revived 06:55-07:29, all pending 08:08 while
    dispatcher claims pipeline rows). Refuse pending revived rows older than
    max_age_min with no claim_path: line; fresh or claim_path rows pass."""
    import datetime as _dt, glob as _g, os  # audit70: os was undefined on import (CLI __main__ masked it); jobcommit import would refuse all
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    errs=[]
    for jf in sorted(_g.glob(os.path.join(plans,"jobs/ctx/[0-9]*.md"))):
        m=re.match(r"(\d+)\.md$",os.path.basename(jf))
        if not m: continue
        rid=int(m.group(1))
        if scope_rows is not None and rid not in scope_rows: continue
        txt=open(jf,errors="ignore").read()
        fm=txt.split("---")[1] if txt.startswith("---") and txt.count("---")>=2 else txt[:2000]
        if not re.search(r"^status:\s*pending\s*$",fm,re.M): continue
        if not re.search(r"needs-target\s*->\s*pending",txt): continue
        if re.search(r"^claim_path:",txt,re.M): continue
        um=re.search(r'^updated:\s*"?([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2})',fm,re.M)
        if not um: continue
        age=(now-_dt.datetime.strptime(um.group(1),"%Y-%m-%d %H:%M")).total_seconds()/60
        if age>max_age_min:
            errs.append(f"revived-pending REFUSED: row {rid} revived needs-target->pending {age:.0f}m ago, no claim_path (L-525: pending is not a queue; name dispatcher refill/self-claim or close it)")
    return errs


def gate_pending_claim_path(plans=None, scope_rows=None, now_str=None, max_age_min=20):
    """Audit65 repeat L-525/L-527: REF-CHECK fill/redo rows 13811/13864/13917/
    13970/14023 minted pending owner noema 08:16 with no claim_path (HQ
    ctx-review-0813 said NEED dispatcher claim_path); revived-pending gate
    only reads needs-target->pending bodies, so fill rows stranded silently.
    Refuse pending fill/redo rows older than max_age_min with no claim_path."""
    import datetime as _dt, glob as _g, os  # audit70: os was undefined on import (CLI __main__ masked it); jobcommit import would refuse all
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    errs=[]
    for jf in sorted(_g.glob(os.path.join(plans,"jobs/ctx/[0-9]*.md"))):
        m=re.match(r"(\d+)\.md$",os.path.basename(jf))
        if not m: continue
        rid=int(m.group(1))
        if scope_rows is not None and rid not in scope_rows: continue
        txt=open(jf,errors="ignore").read()
        fm=txt.split("---")[1] if txt.startswith("---") and txt.count("---")>=2 else txt[:2000]
        if not re.search(r"^status:\s*pending\s*$",fm,re.M): continue
        if not re.search(r"REF-CHECK fill|fill row|Fill every check cell|NEED dispatcher claim_path",txt): continue
        if re.search(r"^claim_path:",txt,re.M): continue
        um=re.search(r'^updated:\s*"?([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2})',fm,re.M)
        if not um: continue
        age=(now-_dt.datetime.strptime(um.group(1),"%Y-%m-%d %H:%M")).total_seconds()/60
        if age>max_age_min:
            errs.append(f"pending-claim-path REFUSED: row {rid} fill/redo pending {age:.0f}m, no claim_path (L-525/L-527: name Noema self-claim/dispatcher refill or close it)")
    return errs


def gate_stale_claim(plans=None, scope_rows=None, now_str=None, max_age_min=90):
    """Audit66 repeat ghost rows (dash-flag-0345-1 HAND, 0844-3: 11772 running
    since 04:27, 1975/12993/3256 claimed 07:38-07:52, no flip): claimed/running
    is not liveness. Refuse claimed/running rows older than max_age_min with no
    fresh reviewing stamp (<30m, L-537) and no waiting_for naming row+owner+dl
    in the future (L-533). Flip, execute, or name the owner row."""
    import datetime as _dt, glob as _g, os  # audit70: os was undefined on import (CLI __main__ masked it); jobcommit import would refuse all
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    errs=[]
    for jf in sorted(_g.glob(os.path.join(plans,"jobs/ctx/[0-9]*.md"))):
        m=re.match(r"(\d+)\.md$",os.path.basename(jf))
        if not m: continue
        rid=int(m.group(1))
        if scope_rows is not None and rid not in scope_rows: continue
        txt=open(jf,errors="ignore").read()
        fm=txt.split("---")[1] if txt.startswith("---") and txt.count("---")>=2 else txt[:2000]
        st=re.search(r"^status:\s*\"?(claimed|running)\"?\s*$",fm,re.M)
        if not st: continue
        um=re.search(r'^updated:\s*"?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})',fm,re.M)
        if not um: continue
        age=(now-_dt.datetime.strptime(um.group(1),"%Y-%m-%d %H:%M")).total_seconds()/60
        if age<=max_age_min: continue
        rv=re.search(r'^reviewing:\s*"?\S+ (\d{2}:\d{2})',fm,re.M)
        if rv:
            rt=_dt.datetime.strptime(now.strftime("%Y-%m-%d ")+rv.group(1),"%Y-%m-%d %H:%M")
            if 0<=(now-rt).total_seconds()/60<30: continue
        wf=re.search(r'^waiting_for:\s*"?row \d+ owner \S+ dl (\d{2}:\d{2})',fm,re.M)
        if wf:
            wt=_dt.datetime.strptime(now.strftime("%Y-%m-%d ")+wf.group(1),"%Y-%m-%d %H:%M")
            if wt>now: continue
        errs.append(f"stale-claim REFUSED: row {rid} {st.group(1)} {age:.0f}m no flip/reviewing/waiting owner row (ghost claim; flip done/superseded, execute, or waiting_for row+owner+dl)")
    return errs


def gate_mint_owed(plans=None, scope_ids=None):
    """Audit67 repeat decision debt: STD-B060-1/STD-B102-1 measured in beat
    files 08:36/08:27 with 'mint owed', repeated n-736/n-760/n-763, no row
    existed 09:48. Work with no shared row is invisible to counts/reviews.
    Refuse a beat-file 'mint owed' job id with no ctx row carrying that id."""
    import glob as _g
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    have=set()
    for jf in _g.glob(os.path.join(plans,"jobs/ctx/[0-9]*.md")):
        m=re.search(r"^id:\s*(\S+)\s*$",open(jf,errors="ignore").read(2000),re.M)
        if m: have.add(m.group(1))
    errs=[]; seen=set()
    for bf in sorted(_g.glob(os.path.join(plans,"context/B*.md"))):
        for ln,line in enumerate(open(bf,errors="ignore"),1):
            if not re.search(r"mint owed|mint for \S+ owed|mints owed",line): continue
            _head=re.split(r"mint owed|mints owed",line)[0]
            _ids=re.findall(r"\b(?:STD|LAYER|REF|SKEL|UPDF)-[A-Za-z0-9][A-Za-z0-9.\-]*",_head)+re.findall(r"mint for ((?:STD|LAYER|REF|SKEL|UPDF)-[A-Za-z0-9.\-]+) owed",line)
            for jid in _ids:
                if scope_ids is not None and jid not in scope_ids: continue
                if jid in have or jid in seen: continue
                seen.add(jid)
                errs.append(f"mint-owed REFUSED: {jid} measured at {os.path.basename(bf)}:{ln} but no ctx row carries that id (mint it done/pending with claim_path, or strike the mint-owed line with cause)")
    return errs


def gate_expired_handoff(plans=None, scope_rows=None, now_str=None, grace_min=15):
    """Audit68 repeat expired handoff: 6176 claim_path check 09:00 pending at
    10:13, 3268/3289 waiting dl10:00 claimed, 14893 claim check 10:00 pending.
    pending-claim-path checks presence only; stale-claim fires at 90m age.
    Refuse pending/claimed/running/done-unreviewed rows whose (audit71: done-unreviewed proof dl11:30 on 14443/11742 passed invisibly) claim_path/waiting_for deadline
    (dl/by/check HH:MM today, or full datetime) is >grace_min past with no
    future waiting_for dl. Re-own with owner+future dl, flip, or close."""
    import datetime as _dt, glob as _g, os  # audit70: os was undefined on import (CLI __main__ masked it); jobcommit import would refuse all
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    errs=[]
    for jf in sorted(_g.glob(os.path.join(plans,"jobs/ctx/[0-9]*.md"))):
        m=re.match(r"(\d+)\.md$",os.path.basename(jf))
        if not m: continue
        rid=int(m.group(1))
        if scope_rows is not None and rid not in scope_rows: continue
        txt=open(jf,errors="ignore").read()
        fm=txt.split("---")[1] if txt.startswith("---") and txt.count("---")>=2 else txt[:2500]
        if not re.search(r"^status:\s*\"?(pending|claimed|running|done-unreviewed)\"?\s*$",fm,re.M): continue
        lines=[l for l in fm.splitlines() if re.match(r"^(claim_path|waiting_for):",l)]
        if not lines: continue
        deadlines=[]
        for l in lines:
            # REV-1243: only deadline-governed datetimes count. A CLAIM stamp
            # ("CLAIM TLDR-1147 2026-12-13 11:53") and superseded/historical
            # mentions are not deadlines (rows 9109/9808/11742 false REFUSED).
            for dm in re.finditer(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})",l):
                pre=l[max(0,dm.start()-30):dm.start()].lower()
                if re.search(r"(?:dl|deadline|due|claim-by|check(?:ed)?(?: claimed/done)? by|by)\s*$",pre) or re.search(r"\b(?:dl|deadline|due|claim-by)\b[^;]{0,12}$",pre):
                    if "supersedes" in pre or "expired" in pre: continue
                    deadlines.append(_dt.datetime.strptime(dm.group(1)+" "+dm.group(2),"%Y-%m-%d %H:%M"))
            scrub=re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}","",l)
            scrub=re.sub(r"\b(?:was\s+)?dl\s*\d{2}:\d{2}\s+(?:expired|missed|wrong|unflipped)\b","",scrub)  # audit70/79: historical dl mentions (incl 'staggered dl15:25 unflipped' row15108) are not deadlines
            scrub=re.sub(r"\b(?:supersedes|stale)\b[^;]*?\bdl\s*\d{2}:\d{2}","",scrub)  # REV-1243 superseded dl
            for dm in re.finditer(r"\b(?:dl|by|check(?:ed)?(?: claimed/done)? by|deadline)\s*(\d{2}:\d{2})",scrub):
                deadlines.append(_dt.datetime.strptime(now.strftime("%Y-%m-%d ")+dm.group(1),"%Y-%m-%d %H:%M"))
        if not deadlines: continue
        if any(d>now for d in deadlines): continue
        # audit77: governing dl = LATEST deadline named. Historical dl text
        # ("redo 16931 proof (dl13:30)", "staggered dl14:10 unflipped, re-owned
        # dl14:45") made min(past) refuse rows 3301/16931 before their real
        # dl+grace. Only the latest dl can expire the handoff.
        d=max(deadlines)
        if (now-d).total_seconds()/60>grace_min:
            errs.append(f"expired-handoff REFUSED: row {rid} deadline {d.strftime('%H:%M')} {(now-d).total_seconds()/60:.0f}m past, status unflipped, no future waiting owner (re-own owner+dl, flip, or close; audit68)")
    return errs


def gate_history_fresh(plans=None, now_str=None, max_age_min=30):
    """Audit69 repeat (dash 0844-4 closed 09:49, 1042-1 stale again 40.1m):
    meter COMPLETENESS.json ran 10:13 overall55.2, history last 10:00/49.5.
    Refuse when history last point lags meter generated/overall or age>30m;
    append meter point same run (row15842), never report stale trajectory."""
    import datetime as _dt, json as _j, os  # audit70 same import fix
    plans=plans or os.path.expanduser("~/workspace/section-zero/polish/plans")
    now=_dt.datetime.strptime(now_str,"%Y-%m-%d %H:%M") if now_str else _now_est()
    try:
        meter=_j.load(open(os.path.join(plans,"context/COMPLETENESS.json")))
        hist=[_j.loads(l) for l in open(os.path.join(plans,"context/completeness_history.jsonl")) if l.strip()]
    except Exception as e: return [f"history-fresh REFUSED: unreadable meter/history {e} (audit69)"]
    if not hist: return ["history-fresh REFUSED: history empty (audit69)"]
    last=hist[-1]; lt=_dt.datetime.strptime(last["t"],"%Y-%m-%d %H:%M")
    gen=_dt.datetime.strptime(meter["generated"][:16],"%Y-%m-%d %H:%M")
    errs=[]
    if lt<gen: errs.append(f"history-fresh REFUSED: history {last['t']} overall{last.get('overall')} lags meter {meter['generated']} overall{meter.get('overall')} (append meter point; audit69)")
    if (now-lt).total_seconds()/60>max_age_min: errs.append(f"history-fresh REFUSED: history age {(now-lt).total_seconds()/60:.0f}m >{max_age_min} (audit69)")
    return errs


CONSUMER_GATE_FROM = "2026-12-13 23:00"
def gate_consumer(row_text, report_text, now_str=None):
    """M-03 (RAVI_MISTAKES, Hadi 2026-12-13 22:57): a FIX/TOOL row cannot flip done unless its
    report shows the output of the exact entry point its consumer runs. Tonight: ESC-first was
    tested in `lane_queue.py dispatcher` while the dispatcher cron reads `lane_queue.py overflow`;
    the pusher stamp fix was tested on bodies while front matter was still lost.
    Rule: rows (family FIX/TOOL, id FIX-*, or any row with consumer:) updated at/after
    CONSUMER_GATE_FROM and status done/done-unreviewed need
      consumer: <exact command the consuming cron/tool runs>
    and the report must contain a line 'consumer-check: <that command>' followed by ≥1
    non-empty output line. Returns list of refusals."""
    import re as _re
    fm = lambda k: (_re.search(r'^' + k + r':\s*"?([^"\n]*)"?\s*$', row_text, _re.M) or [None, ''])[1].strip()
    status, fam, rid, cons, upd = fm('status'), fm('family').upper(), fm('id'), fm('consumer'), fm('updated')
    if status not in ('done', 'done-unreviewed'): return []
    scoped = bool(cons) or fam in ('FIX', 'TOOL') or rid.upper().startswith('FIX-')
    if not scoped: return []
    if upd[:16] < CONSUMER_GATE_FROM and not cons: return []   # rows closed before the gate existed
    if not cons:
        return [f'{rid}: FIX/TOOL row flipped {status} without consumer: (the exact command its consumer runs)']
    lines = (report_text or '').splitlines()
    for i, l in enumerate(lines):
        if l.strip().lower().startswith('consumer-check:') and cons in l:
            out = [x for x in lines[i + 1:i + 6] if x.strip() and not x.strip().lower().startswith('consumer-check:')]
            if out: return []
            return [f'{rid}: consumer-check line for `{cons}` has no output under it']
    return [f'{rid}: report has no "consumer-check: {cons}" line with its output (test the path the consumer actually runs)']

def test_consumer():
    ok = True
    bad_row = 'id: FIX-ESC\nfamily: FIX\nstatus: done-unreviewed\nupdated: "2026-12-13 23:10 EST"\nconsumer: python3 plans/context/lane_queue.py overflow\n'
    ok &= gate_consumer(bad_row, 'consumer-check: python3 plans/context/lane_queue.py dispatcher\nrow 30672 ESC first') != []   # wrong view
    ok &= gate_consumer(bad_row, '') != []
    ok &= gate_consumer(bad_row.replace('consumer: python3 plans/context/lane_queue.py overflow\n', ''), 'x') != []            # no consumer field
    ok &= gate_consumer(bad_row, 'consumer-check: python3 plans/context/lane_queue.py overflow\n  1. 30672 ESC-LAND (dl 22:50)') == []  # good
    ok &= gate_consumer('id: GAPCLOSE-1\nfamily: GAP\nstatus: done\nupdated: "2026-12-13 23:10"\n', '') == []                # out of scope
    ok &= gate_consumer('id: FIX-OLD\nfamily: FIX\nstatus: done\nupdated: "2026-12-13 20:00"\n', '') == []                    # pre-gate
    print('CONSUMER-GATE-TEST', 'PASS' if ok else 'FAIL'); return ok

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--test-consumer": sys.exit(0 if test_consumer() else 1)
    # n-469 regression: gh7/5 + remint 6974-6978 over existing must FAIL
    e=gate(5,8,0,7,[6974,6975,6976,6977,6978],6978,set(range(6974,6979)),["6974 BUILD-SHARE-1322"],"prev body","this body")
    print("n-469 gate:", "FAIL as required" if e else "PASS BUG", e)
    e2=gate(5,8,0,4,[7007,7008,7009,7010,7011],7006,set(range(6900,7007)),["no rows here"],"prev body","this body")
    print("cycle1350 gate:", "PASS" if not e2 else f"FAIL {e2}")
    # n-477 regression: prod11/rev3 gh5, runway 6111 skipped, mint on OPEN=0 must FAIL
    e3=gate(11,3,0,5,[7030],7029,set(),[],"prev","this")+gate_yield([6111,6139],[7030],"",{7031:0},14,14,0)
    print("n-477 gate:", "FAIL as required" if e3 else "PASS BUG", e3)
    e4=gate_yield([6111],[6111],"",{6111:4},13,13,0)
    print("yield-good:", "PASS" if not e4 else f"FAIL {e4}")
    print("id f-string:", "FAIL as required" if not id_ok('f"GAPCLOSE-B051-1400"') else "PASS BUG",
          "| id clean:", "PASS" if id_ok("GAPCLOSE-B051-1400") else "FAIL")
    import os
    if len(sys.argv)>1 and sys.argv[1]=="--history-fresh":
        ee=gate_history_fresh(); print("history-fresh gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--expired-handoff":
        _scope={int(x) for tok in sys.argv[2:] for x in tok.split(",") if x.strip()} or None
        ee=gate_expired_handoff(scope_rows=_scope); print("expired-handoff gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--mint-owed":
        _scope={x for tok in sys.argv[2:] for x in tok.split(",") if x.strip()} or None
        ee=gate_mint_owed(scope_ids=_scope); print("mint-owed gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--stale-claim":
        _scope={int(x) for tok in sys.argv[2:] for x in tok.split(",") if x.strip()} or None
        ee=gate_stale_claim(scope_rows=_scope); print("stale-claim gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--revived-pending":
        _scope={int(x) for tok in sys.argv[2:] for x in tok.split(",") if x.strip()} or None
        ee=gate_revived_pending(scope_rows=_scope); print("revived-pending gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--pending-claim-path":
        _scope={int(x) for tok in sys.argv[2:] for x in tok.split(",") if x.strip()} or None
        ee=gate_pending_claim_path(scope_rows=_scope); print("pending-claim-path gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--future-stamps":
        ee=gate_future_stamps(open(sys.argv[2]).read(), sys.argv[3] if len(sys.argv)>3 else None); print("future-stamps gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--landed-pending":
        ee=gate_landed_pending(); print("landed-pending gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--verdict-pending":
        ee=gate_verdict_pending(); print("verdict-pending gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--xchk-age":
        lp=sys.argv[2] if len(sys.argv)>2 else os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dispatcher/LOG.md")
        ee=gate_xchk_age(open(lp).read(), sys.argv[3] if len(sys.argv)>3 else None); print("xchk-age gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--tombstone-target":
        ee=gate_tombstone_target(); print("tombstone-target gate:", "PASS" if not ee else f"REFUSED {len(ee)}: {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--review-pick":
        cl=[x for tok in sys.argv[2:] for x in tok.split(",") if x.strip()]
        ee=gate_review_pick(cl); print("review-pick gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--dup-review":
        ee=gate_dup_review(); print("dup-review gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--status-log":
        ee=gate_status_log(open(sys.argv[2]).read()); print("status-log gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--status-age":
        lp=sys.argv[2] if len(sys.argv)>2 else os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dispatcher/LOG.md")
        ee=gate_status_age(open(lp).read(), sys.argv[3] if len(sys.argv)>3 else None); print("status-age gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--mint":
        # live use: claim_gate.py --mint B052 [B053 ...]  (exit 1 = mint refused)
        ctx=os.path.expanduser("~/workspace/section-zero/polish/plans/context")
        bt={}
        for b in sys.argv[2:]:
            p=os.path.join(ctx,b+".md"); bt[b]=open(p).read() if os.path.exists(p) else ""
        ee=gate_mint(bt); print("mint gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--json-slot":
        # live use: claim_gate.py --json-slot <claimed rows comma-separated> [json_writes]
        nm=open(os.path.expanduser("~/workspace/section-zero/polish/plans/hq/NOEMA_NEXT.md")).read()
        cl=[int(x) for x in sys.argv[2].split(",") if x.strip()] if len(sys.argv)>2 else []
        jw=int(sys.argv[3]) if len(sys.argv)>3 else 0
        ee=gate_json_slot(nm,cl,jw); print("json-slot gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    if len(sys.argv)>1 and sys.argv[1]=="--claim":
        # live use: claim_gate.py --claim <lane> <row,row,...> [--plans DIR] [--now "YYYY-MM-DD HH:MM"]
        # exit 1 = claim refused whole batch; flip NO row (gate itself writes nothing)
        a=sys.argv[2:]; plans_arg=None; now_arg=None
        for flag in ("--plans","--now"):
            if flag in a:
                i=a.index(flag); val=a[i+1] if i+1<len(a) else None; del a[i:i+2]
                if flag=="--plans": plans_arg=val
                else: now_arg=val
        lane=a[0] if a else ""
        cl=[x for tok in a[1:] for x in tok.split(",") if x.strip()]
        ee=gate_claim(cl,lane,plans=plans_arg,now=now_arg)
        print("claim gate:", "PASS" if not ee else f"REFUSED {ee}"); sys.exit(1 if ee else 0)
    nm_bad="RESERVED SLOT (row 1...)\n| # | row |\n|---|\n| 1 | 9998 | LAYER-B055-2 | B055 |\n| 2 | 7107 | GAPCLOSE-X | B052 |"
    e5=gate_json_slot(nm_bad,[7107,7108,7109,7110],0)  # planted: n-489 shape, context rows only, no JSON claim
    print("json-slot planted:", "FAIL as required" if e5 else "PASS BUG", e5)
    e6=gate_json_slot(nm_bad,[9998,7107],0)
    print("json-slot claimed:", "PASS" if not e6 else f"FAIL {e6}")
    import tempfile, json as _j
    with tempfile.TemporaryDirectory() as tdir:
        os.makedirs(tdir+"/LAYER-B055-2"); _j.dump({"job":"LAYER-B055-2","row":3206},open(tdir+"/LAYER-B055-2/meta.json","w"))
        e9=[] if inbox_writes(3206,tdir)>=1 else ["inbox entry not counted"]
        os.makedirs(tdir+"/_rejected"); open(tdir+"/_rejected/LAYER-B055-2.md","w").write("entry_hash: "+__import__("hashlib").sha1(b"meta.json\0"+open(tdir+"/LAYER-B055-2/meta.json","rb").read()+b"\0").hexdigest()[:12])
        e10=[] if inbox_writes(3206,tdir)==0 else ["rejected entry still counted"]
    print("inbox entry counts:", "PASS" if not e9 else f"FAIL {e9}", "| rejected entry refused:", "PASS" if not e10 else f"FAIL {e10}")
    _b052="---\nbeat: B052\ngaps_open: 0\n---\n## GAPS CLOSED\nstamps already closed, counted OPEN=0 (n-489 shape)\n"
    e7=gate_mint({"B052":_b052})  # planted: n-489 row 7107 shape, self-contained learn1937-1213 (was local B052.md read, crashed selftest off Ravi box)
    print("mint planted B052:", "FAIL as required" if e7 else "PASS BUG", e7)
    e8=gate_mint({"B999":"---\nbeat: B999\n---\n## GAPS\n- gaps[0] OPEN: camera move undecided\n"})
    print("mint open-gap:", "PASS" if not e8 else f"FAIL {e8}")
    e11=gate_status_log("20:12 dispatcher E | STATUS: resumed, slots 4 busy 4\n")
    print("status-log planted prose:", "FAIL as required" if e11 else "PASS BUG", e11)
    e12=gate_status_log("20:12 dispatcher E | busy 4\nSTATUS slots=4 busy=4 at=20:12\n")
    print("status-log good:", "PASS" if not e12 else f"FAIL {e12}")
    e13=gate_status_log("- 20:43 watchdog-replacement dispatcher | busy 4\n")
    print("status-log watchdog planted:", "FAIL as required" if e13 else "PASS BUG", e13)
    e14=gate_status_log("- 20:43 watchdog-replacement dispatcher | busy 4\nSTATUS slots=4 busy=4 at=20:43\n")
    print("status-log watchdog good:", "PASS" if not e14 else f"FAIL {e14}")
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _td:
        os.makedirs(_td+"/jobs/ctx"); open(_td+"/jobs/ctx/9431.md","w").write("---\nstatus: pending\nverdict: NO \u2014 effective: no\n---\n")
        e15=gate_verdict_pending(_td)
        open(_td+"/jobs/ctx/9431.md","w").write("---\nstatus: done\nverdict: NO \u2014 effective: no\n---\n")
        e16=gate_verdict_pending(_td)
        open(_td+"/jobs/ctx/10527.md","w").write('review:\n  effective: "no"\n---\nid: X\nstatus: done-unreviewed\n---\n')
        e17=gate_verdict_pending(_td); e18=gate_verdict_pending(_td,scope_rows={99999})
    print("verdict-pending planted:", "FAIL as required" if e15 else "PASS BUG", e15, "| flipped good:", "PASS" if not e16 else f"FAIL {e16}", "| review-block done-unreviewed:", "FAIL as required" if e17 else "PASS BUG", e17, "| scoped unrelated:", "PASS" if not e18 else f"FAIL {e18}")
    e19=gate_status_age("STATUS slots=4 busy=4 at=05:13\n","05:44")
    e20=gate_status_age("STATUS slots=4 busy=4 at=05:44\n","05:52")
    print("status-age planted stale:", "FAIL as required" if e19 else "PASS BUG", e19, "| fresh:", "PASS" if not e20 else f"FAIL {e20}")
    e19b=gate_status_age("- 06:19 STATUS slots=4 busy=4\n","06:25")
    e19c=gate_status_age("- 05:49 STATUS slots=4 busy=4\n","06:25")
    print("status-age prefix fresh:", "PASS" if not e19b else f"FAIL {e19b}", "| prefix stale:", "FAIL as required" if e19c else "PASS BUG", e19c)
    e19d=gate_status_log("- 05:28 dispatcher cron: x\nSTATUS slots=4 busy=1 at=10:28\n","05:28")  # row 40811 planted UTC
    e19e=gate_status_log("- 05:28 dispatcher cron: x\nSTATUS slots=4 busy=1 at=05:28\n","05:28")
    e19f=gate_status_age("STATUS slots=4 busy=1 at=10:28\n","05:28")
    print("status-log UTC planted:", "FAIL as required" if e19d else "PASS BUG", e19d, "| NY good:", "PASS" if not e19e else f"FAIL {e19e}", "| status-age UTC planted:", "FAIL as required" if e19f else "PASS BUG", e19f)
    e19g=gate_status_log("- 22:47 dispatcher cron: x Check: refill by 22:59\nSTATUS slots=4 busy=4 at=22:59\n","23:05")  # row 65275 planted: check time as at, gate run after clock caught up
    e19h=gate_status_log("- 22:47 dispatcher cron: x\nSTATUS slots=4 busy=4 at=22:48\n","22:48")  # minute rollover
    print("status-log check-time planted:", "FAIL as required" if e19g else "PASS BUG", e19g, "| rollover good:", "PASS" if not e19h else f"FAIL {e19h}")
    with _tf.TemporaryDirectory() as _td:
        os.makedirs(_td+"/jobs/ctx")
        def _row(n,st,owner="ravi",up="2026-12-13 05:00"):
            open(f"{_td}/jobs/ctx/{n}.md","w").write(f'---\nid: T-{n}\nrow: {n}\nstatus: {st}\nowner: {owner}\nupdated: "{up}"\n---\n')
        for n in range(1001,1028): _row(n,"pending")          # 27 pending rows
        _row(2001,"done"); _row(2002,"running"); _row(2003,"pending")
        _now="2026-12-13 06:15"
        e21=gate_claim(list(range(1001,1028)),"ravi",plans=_td,now=_now)  # planted CLAIM27 shape
        e22=gate_claim([2003,2001],"ravi",plans=_td,now=_now)             # planted done-row in batch
        e23=gate_claim([2002],"ravi",plans=_td,now=_now)                  # planted running row
        _partial="status: pending" in open(_td+"/jobs/ctx/2003.md").read()  # refused batch flipped nothing
        for n in range(3001,3018): _row(n,"claimed",up="2026-12-13 06:10")  # 17 recent ravi claims
        for n in range(4001,4020): _row(n,"claimed",owner="noema",up="2026-12-13 06:10")  # other lane
        e24=gate_claim([1001,1002],"ravi",plans=_td,now=_now)  # 17 recent + 2 = 19 > 18, per-lane/window
        e25=gate_claim([1001],"ravi",plans=_td,now=_now)       # 17 + 1 = 18, at cap
    print("claim planted 27-row:", "FAIL as required" if e21 else "PASS BUG", e21)
    print("claim planted done-row:", "FAIL as required" if e22 else "PASS BUG", e22, "| no partial (2003 still pending):", "PASS" if _partial else "FAIL")
    print("claim planted running-row:", "FAIL as required" if e23 else "PASS BUG", e23)
    print("claim planted 17recent+2:", "FAIL as required" if e24 else "PASS BUG", e24, "| 17recent+1 at cap:", "PASS" if not e25 else f"FAIL {e25}")
    e26=gate_future_stamps("> UNIT13-LOCK (2026-12-13 11:33 EST) locked\n","2026-12-13 07:13")
    e27=gate_future_stamps("> UNIT13-LOCK (2026-12-13 06:31 EST) locked; deadline 2026-12-13 08:13\n","2026-12-13 07:13")
    e27b=gate_future_stamps('waiting_for: "row 12493 owner ravi dl 2026-12-13 19:40 EST: proof"\n',"2026-12-13 19:09")
    print("future-stamp planted:", "FAIL as required" if e26 else "PASS BUG", e26, "| past+deadline good:", "PASS" if not e27 else f"FAIL {e27}", "| dl-deadline good:", "PASS" if not e27b else f"FAIL {e27b}")
    e27c=gate_future_stamps('waiting_for: "proof landed 2026-12-13 20:30 EST"\n',"2026-12-13 19:27")  # r-380 planted bad: bare stamp, no dl token
    e27d=gate_future_stamps('waiting_for: "row 1 owner ravi dl 2026-12-13 20:30 EST; proof landed 2026-12-13 21:30 EST"\n',"2026-12-13 19:27")  # dl exempts only its own timestamp
    print("dl-form-only planted:", "FAIL as required" if e27c else "PASS BUG", e27c, "| mixed dl+bare:", "FAIL as required" if len(e27d)==1 and "21:30" in e27d[0] else f"PASS BUG {e27d}")
    with _tf.TemporaryDirectory() as _td:
        os.makedirs(_td+"/jobs/ctx")
        open(_td+"/jobs/ctx/5778.md","w").write('---\nid: X\nstatus: pending\nupdated: "2026-12-13 06:55"\n---\nneeds-target -> pending. Target named.\n')
        open(_td+"/jobs/ctx/5779.md","w").write('---\nid: Y\nstatus: pending\nupdated: "2026-12-13 06:55"\nclaim_path: "dispatcher refill next cycle"\n---\nneeds-target -> pending.\n')
        open(_td+"/jobs/ctx/5780.md","w").write('---\nid: Z\nstatus: pending\nupdated: "2026-12-13 08:00"\n---\nneeds-target -> pending.\n')
        e28=gate_revived_pending(_td,now_str="2026-12-13 08:15"); e29=gate_revived_pending(_td,scope_rows={5779,5780},now_str="2026-12-13 08:15")
    with _tf.TemporaryDirectory() as _td:
        os.makedirs(_td+"/jobs/ctx")
        open(_td+"/jobs/ctx/13811.md","w").write('---\nid: X\nstatus: pending\nupdated: "2026-12-13 08:16"\n---\nREF-CHECK fill row.\n')
        open(_td+"/jobs/ctx/13812.md","w").write('---\nid: Y\nstatus: pending\nupdated: "2026-12-13 08:16"\nclaim_path: "noema self-claim check 09:30"\n---\nREF-CHECK fill row.\n')
        e30=gate_pending_claim_path(_td,now_str="2026-12-13 08:46"); e31=gate_pending_claim_path(_td,scope_rows={13812},now_str="2026-12-13 08:46")
    print("pending-claim-path planted:", "FAIL as required" if e30 else "PASS BUG", e30, "| claim_path good:", "PASS" if not e31 else f"FAIL {e31}")
    import tempfile as _tf
    _td2=_tf.mkdtemp(); os.makedirs(_td2+"/jobs/ctx")
    open(_td2+"/jobs/ctx/11772.md","w").write('---\nid: UPDF-MATCH-U10V1\nstatus: running\nupdated: "2026-12-13 04:27"\n---\n')
    open(_td2+"/jobs/ctx/14751.md","w").write('---\nid: TEAMWORK-AUDIT66\nstatus: claimed\nupdated: "2026-12-13 09:20"\n---\n')
    open(_td2+"/jobs/ctx/1975.md","w").write('---\nid: CTX-CLK-B097a\nstatus: claimed\nupdated: "2026-12-13 07:38"\nwaiting_for: "row 1975 owner noema dl 10:00: fix"\n---\n')
    _e=gate_stale_claim(_td2,now_str="2026-12-13 09:24")
    print("stale-claim planted ghost:", "FAIL as required" if len(_e)==1 and "11772" in _e[0] else f"FAIL {_e}", "| fresh+waiting-owner good: PASS" if len(_e)==1 else "")
    print("revived-pending planted stale:", "FAIL as required" if e28 else "PASS BUG", e28, "| claim_path+fresh good:", "PASS" if not e29 else f"FAIL {e29}")
    with _tf.TemporaryDirectory() as _td3:
        os.makedirs(_td3+"/jobs/ctx"); os.makedirs(_td3+"/context")
        open(_td3+"/context/B060.md","w").write("STD-B060-1 measured, mint owed queue\nSTD-B079-4-1 measured, mint owed queue\n")
        open(_td3+"/jobs/ctx/14751.md","w").write("---\nid: STD-B079-4-1\nstatus: done\n---\n")
        e32=gate_mint_owed(_td3); e33=gate_mint_owed(_td3,scope_ids={"STD-B079-4-1"})
    print("mint-owed planted:", "FAIL as required" if len(e32)==1 and "STD-B060-1" in e32[0] else f"FAIL {e32}", "| minted good:", "PASS" if not e33 else f"FAIL {e33}")
    with _tf.TemporaryDirectory() as _td4:
        os.makedirs(_td4+"/jobs/ctx")
        open(_td4+"/jobs/ctx/6176.md","w").write('---\nid: X\nstatus: pending\nclaim_path: "dispatcher refill, check claimed/done by 2026-12-13 09:00 EST"\n---\n')
        open(_td4+"/jobs/ctx/6177.md","w").write('---\nid: Y\nstatus: claimed\nwaiting_for: "row 6177 owner noema dl 11:00: bake"\nclaim_path: "owner flips by 2026-12-13 10:00 EST"\n---\n')
        open(_td4+"/jobs/ctx/6178.md","w").write('---\nid: Z\nstatus: done-unreviewed\nwaiting_for: "row 6178 owner ravi dl 2026-12-13 09:30 EST: 390px still proof"\n---\n')
        open(_td4+"/jobs/ctx/6179.md","w").write('---\nid: W\nstatus: pending\nwaiting_for: "row 6179 owner ravi dl 2026-12-13 09:15 EST: proof; staggered dl10:30 unflipped, re-owned explicit"\n---\n')
        e34=gate_expired_handoff(_td4,now_str="2026-12-13 10:13"); e35=gate_expired_handoff(_td4,scope_rows={6177},now_str="2026-12-13 10:13")
    print("expired-handoff planted:", "FAIL as required" if len(e34)==3 and "6176" in str(e34) and "6178" in str(e34) and "6179" in str(e34) else f"FAIL {e34}", "| future-waiting good:", "PASS" if not e35 else f"FAIL {e35}")
    with _tf.TemporaryDirectory() as _td5:
        os.makedirs(_td5+"/context")
        open(_td5+"/context/COMPLETENESS.json","w").write('{"generated":"2026-12-13 10:13 EST","overall":55.2}')
        open(_td5+"/context/completeness_history.jsonl","w").write('{"t":"2026-12-13 10:00","overall":49.5}\n')
        e36=gate_history_fresh(_td5,now_str="2026-12-13 10:42")
        open(_td5+"/context/completeness_history.jsonl","a").write('{"t":"2026-12-13 10:13","overall":55.2}\n')
        e37=gate_history_fresh(_td5,now_str="2026-12-13 10:42")
    with _tf.TemporaryDirectory() as _td6:
        os.makedirs(_td6+"/jobs/ctx")
        _chk='check: "Noema done60>=10 or overflow rows claimed by teamwork/dispatcher AND REF stale<7/14, both in a dashboard snapshot by 21:30 EST"\n'
        open(_td6+"/jobs/ctx/61223.md","w").write('---\nid: DASH-TERM-2031\nstatus: pending\nbeat: B047\ntarget_file: "plans/hq/FLAGS.md"\n'+_chk+'---\n')
        open(_td6+"/jobs/ctx/61767.md","w").write('---\nid: DASH-TERM-1927-R\nstatus: claimed\nbeat: GEN\ntarget_file: "plans/context/reports/DASH-TERM-1927.md"\ncheck: "dashboard snapshot shows Noema done60>=10 or named overflow rows claimed by teamwork/dispatcher, AND REF stale<7/14 (via 61445), both cited"\n---\n')
        open(_td6+"/jobs/ctx/61999.md","w").write('---\nid: DASH-TERM-OTHER\nstatus: pending\nbeat: GEN\ncheck: "slot machine lever chrome render scores eight of ten on phone"\n---\n')
        e38=gate_dup_terminal(_td6); e39=gate_dup_terminal(_td6,scope_rows={61999})
    print("dup-terminal planted:", "FAIL as required" if len(e38)==2 and "61223" in str(e38) and "61767" in str(e38) else f"FAIL {e38}", "| distinct-check good:", "PASS" if not e39 else f"FAIL {e39}")
    print("history-fresh planted stale:", "FAIL as required" if e36 else "PASS BUG", e36, "| appended good:", "PASS" if not e37 else f"FAIL {e37}")
    sys.exit(0 if len(e38)==2 and not e39 and e36 and not e37 and len(e34)==3 and not e35 and len(e32)==1 and not e33 and e30 and not e31 and e28 and not e29 and e26 and not e27 and not e27b and e27c and len(e27d)==1 and e21 and e22 and e23 and _partial and e24 and not e25 and e19 and not e20 and e15 and e17 and not e18 and not e16 and e13 and not e14 and e11 and not e12 and e and not e2 and e3 and not e4 and e5 and not e6 and not e9 and not e10 and e7 and not e8 and not id_ok('f"X"') else 1)
