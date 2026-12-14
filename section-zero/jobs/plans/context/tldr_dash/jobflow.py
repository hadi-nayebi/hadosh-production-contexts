#!/usr/bin/env python3
"""jobflow.py — JOB-SYSTEM COMPOSITION collector (Hadi 2026-12-13 22:55: "show who runs
jobs every hour, how side chats keep their pace, who reviews, new / failed / recycled
jobs, which side chats are idle").  Writes hidden_files/tldr/jobflow.json, read by
trend_dash.py (composition section).  0 GitHub calls, all local, < 10 s.

SOURCES
  S1 plans/jobs/ledger/*.json        every jobcommit our pusher landed (job_id, status, what, enqueued_at)
  S2 plans/jobs/ctx/*.md             row front matter (owner, lane, claimed_by, status, updated,
                                     review.reviewer/effective/end, redo_of) + file BIRTH time (stat %W)
  S3 hidden_files/tldr/jobflow_db_spawns.json   agent DB: workers launched per hour per actor
                                                (query tldr/dash/jobflow_spawns.sql, saved by the TLDR)
  S4 hidden_files/tldr/jobflow_db_runs.json     agent DB: cron wake-ups per hour per lane
                                                (query tldr/dash/jobflow_runs.sql)
  S5 hidden_files/strategy/HISTORY.jsonl        strategy mode + backlog snapshots (since 22:29 12-13)
  S6 polish/hq/noema/drive_fresh.json           Noema messages (side chat named in body)

CLASSIFICATION RULES (documented here, printed into jobflow.json "rules")
  R1 job landed = S1 entry with status done / done-unreviewed / done-partial, distinct job_id per hour;
     pusher bookkeeping (SYNC-, SWEEP-, STAGE-LEDGER) excluded.
  R2 actor of a landed job, first match wins:
     a) run tag in job_id or 'what': TLDR-/REVIEW-TLDR -> tldr · CONVERGE- -> converge ·
        TEAMWORK-AUDIT / teamwork-audit -> teamwork · CTXREV -> context · rev####/REV- -> reviews ·
        learn####/LEARN- -> learning · MANIFESTO-/MAIN-/LANES-/PRIORITY-/STRATEGY-/ESC-FIRST/CHART-/
        UNIT##-APPROVED/LICENSE -> main  (these are the wake-up / chat ITSELF = 'own')
     b) row front matter claimed_by (dispatcher, noema-<side>, converge, main, learning,
        ravi-ctxrev->context, ravi-reviews->reviews, TLDR-*->tldr)    = 'workers'
     b2) the row id/number is named in a lane's own run log in the last 26 h:
        hidden_files/dispatcher/LOG.md -> dispatcher, ctx-review/LOG.md -> context,
        learning/RUNS.md -> learning, teamwork/STATE.md -> teamwork (first log wins, that order)
     c) row lane (dispatcher/context/learning/reviews/teamwork/main)  = 'workers'
     d) row owner (ravi-ctxrev->context, ravi-reviews->reviews, teamwork, dashboard, noema->noema_main)
     e) otherwise 'ravi_unrec' (Ravi row, lane not recorded) - shown grey, never guessed.
  R3 Noema jobs = rows owner noema / claimed_by noema-* with status done|done-unreviewed, bucketed by
     `updated` (last change; earlier transitions of her rows are not logged anywhere we can read),
     unless the same job_id already landed through S1 that hour. Side chat = claimed_by noema-<x>,
     else 'noema_main' ("main / not recorded").
  R4 review event = row with review.effective yes/no; time = review.end on the `updated` date
     (rolling.py rule). Reviewer type from review.reviewer / review.pass / reviewer_claim:
     REVIEW-<n> -> dispatcher review slot · REV-/rev/ravi-reviews -> reviews lane · CTXREV -> context ·
     learn -> learning · teamwork -> teamwork · sz-dash/dashboard -> dashboard · TLDR/main -> ravi main ·
     noema -> noema · fresh/different -> different fresh worker · else unrecorded.
     'same team' flag = reviewer actor group equals producer actor group (Noema reviewing Noema etc).
  R5 new rows = row files born in the hour.  recycled = born rows that are redo/fix rows
     (id ends -R / -R-R, FIXR-, or redo_of: set).  requeued = S1 entries with status pending
     (a claimed/done job sent back with a cause).  failed = S1 review-failed + rows review-failed by updated.
  R6 backlog = strategy.py definition: rows with status done-unreviewed NOW (exact); history rebuilt
     backwards from S1 transitions (approximate, Noema's own transitions missing) + S5 points (measured).
"""
import os, re, json, glob, time, subprocess, collections, datetime as dt
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
GOAL = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space")
HID = GOAL + "/hidden_files"
POL = os.path.expanduser("~/workspace/section-zero/polish")
JOBS = POL + "/plans/jobs/ctx"
LEDG = POL + "/plans/jobs/ledger"
OUT = HID + "/tldr/jobflow.json"
NOW = time.time()
NH = 24
H_END = (int(NOW) // 3600) * 3600 + 3600          # end of current (partial) hour
HOURS = [H_END - 3600 * (NH - i) for i in range(NH)]  # hour starts, last = current partial
H0 = HOURS[0]

ACTORS = ["main", "tldr", "dispatcher", "context", "learning", "reviews", "teamwork",
          "dashboard", "converge", "ravi_unrec",
          "noema_main", "noema_execute", "noema_forward", "noema_reviews", "noema_learning"]
LABEL = {"main": "Ravi main chat", "tldr": "Ravi TLDR", "dispatcher": "Dispatcher",
         "context": "Context", "learning": "Learning", "reviews": "Reviews", "teamwork": "Teamwork",
         "dashboard": "Dashboard", "converge": "Converge", "ravi_unrec": "Ravi (lane not recorded)",
         "noema_main": "Noema main", "noema_execute": "Noema Execute", "noema_forward": "Noema Forward",
         "noema_reviews": "Noema Reviews", "noema_learning": "Noema Learning"}
BOOKKEEP = ("SYNC-", "SWEEP-", "STAGE-LEDGER")
FIN = {"done", "done-unreviewed", "done-partial"}


def hidx(t):
    if t is None or t < H0 or t >= H_END:
        return None
    return int((t - H0) // 3600)


def fm(path):
    try:
        h = open(path, encoding="utf-8", errors="replace").read(5000)
    except OSError:
        return None
    if not h.startswith("---"):
        return {}
    e = h.find("\n---", 3)
    blk = h[3:e if e > 0 else len(h)]
    out, sub = {}, None
    for ln in blk.splitlines():
        m = re.match(r"^([a-z_]+):\s*(.*)$", ln)
        if m:
            k, v = m.group(1), m.group(2).strip().strip('"')
            sub = k if v == "" else None
            if k not in out:
                out[k] = v
            continue
        m = re.match(r"^  ([a-z_]+):\s*(.*)$", ln)
        if m and sub == "review":
            out.setdefault("review." + m.group(1), m.group(2).strip().strip('"'))
    return out


def ptime(s):
    m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d):(\d\d)", s or "")
    if not m:
        return None
    return dt.datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ).timestamp()


def run_tag_actor(s):
    s = s or ""
    u = s.upper()
    if u.startswith("TLDR-") or u.startswith("REVIEW-TLDR") or re.match(r"TLDR-\d", s):
        return "tldr"
    if u.startswith("CONVERGE-"):
        return "converge"
    if "TEAMWORK-AUDIT" in u:
        return "teamwork"
    if u.startswith("CTXREV") or u.startswith("REVIEW-CTXREV"):
        return "context"
    if re.match(r"^(rev\d{4}|REV-\d)", s):
        return "reviews"
    if re.match(r"^(learn\d{4}|LEARN-(REV|VERIFY|UNIT))", s):
        return "learning"
    if re.match(r"^(MANIFESTO|MAIN-|LANES-|PRIORITY-|STRATEGY-|ESC-FIRST|CHART-|UNIT\d\d-APPROVED|LICENSE|R-[A-Z])", u):
        return "main"
    if re.match(r"^(DASH|DASHBOARD)", u):
        return "dashboard"
    return None


def claimed_actor(v):
    v = (v or "").strip()
    if not v:
        return None
    lv = v.lower()
    for side in ("execute", "forward", "reviews", "learning", "main"):
        if lv.startswith("noema-" + side):
            return "noema_" + side
    if lv.startswith("noema"):
        return "noema_main"
    if lv.startswith("dispatcher"):
        return "dispatcher"
    if lv.startswith("converge"):
        return "converge"
    if lv.startswith("main"):
        return "main"
    if lv.startswith("learning") or lv.startswith("learn"):
        return "learning"
    if lv.startswith("ravi-ctxrev") or lv.startswith("ctxrev"):
        return "context"
    if lv.startswith("ravi-reviews") or lv.startswith("rev"):
        return "reviews"
    if lv.startswith("tldr"):
        return "tldr"
    if lv.startswith("teamwork"):
        return "teamwork"
    return None


LOGMAP = {}  # file name -> lane, from lane logs (R2b)


def row_actor(r):
    a = claimed_actor(r.get("claimed_by"))
    if a:
        return a
    if r.get("_f") in LOGMAP:
        return LOGMAP[r["_f"]]
    lane = (r.get("lane") or "").strip()
    if lane in ("dispatcher", "context", "learning", "reviews", "teamwork", "main"):
        return lane
    if lane == "noema":
        return "noema_main"
    own = (r.get("owner") or "").strip()
    return {"ravi-ctxrev": "context", "ravi-reviews": "reviews", "teamwork": "teamwork",
            "dashboard": "dashboard", "ravi-dashboard": "dashboard", "noema": "noema_main",
            "context": "context", "dispatcher": "dispatcher", "main": "main"}.get(own, "ravi_unrec")


def reviewer_type(r):
    s = " ".join(r.get(k, "") for k in ("review.reviewer", "review.pass", "reviewer_claim", "reviewer", "reviewed_by", "review.by"))
    ls = s.lower()
    if "noema" in ls:
        return "noema"
    if "sz-dash" in ls or "dashboard" in ls or re.search(r"\bdash-\d", ls):
        return "dashboard"
    if "teamwork" in ls:
        return "teamwork"
    if "ctxrev" in ls or "ctx-rev" in ls:
        return "context"
    if re.search(r"\blearn", ls):
        return "learning"
    if re.search(r"\brev-\d|\brev\d{4}|ravi-reviews", ls):
        return "reviews"
    if re.search(r"\breview-", ls):
        return "dispatcher"
    if "dispatcher" in ls:
        return "dispatcher"
    if "tldr" in ls or re.search(r"\bmain\b|manifesto", ls):
        return "ravi_main"
    if "fresh" in ls or "different" in ls:
        return "fresh_worker"
    return "unrecorded"


GROUP_OF = {"noema": "noema", "dashboard": "dashboard", "teamwork": "teamwork", "context": "context",
            "learning": "learning", "reviews": "reviews", "dispatcher": "dispatcher", "ravi_main": "main"}


def birth(path):
    try:
        b = float(subprocess.check_output(["stat", "-c", "%W", path]).strip())
        return b if b > 0 else None
    except Exception:
        return None


def main():
    t_start = time.time()
    rows = {}
    id2f = {}
    names = [e.name for e in os.scandir(JOBS) if e.name.endswith(".md")]
    # batch stat for birth times (one process)
    births = {}
    try:
        outp = subprocess.check_output(["stat", "-c", "%W %n"] + [JOBS + "/" + n for n in names], text=True)
        for ln in outp.splitlines():
            b, p = ln.split(" ", 1)
            births[os.path.basename(p)] = float(b)
    except Exception:
        pass
    for n in names:
        r = fm(JOBS + "/" + n) or {}
        r["_b"] = births.get(n)
        r["_f"] = n
        rows[n] = r
        if r.get("id"):
            id2f.setdefault(r["id"], n)
        if r.get("row"):
            id2f.setdefault(r["row"], n)

    for lane, lp in (("dispatcher", "/dispatcher/LOG.md"), ("context", "/ctx-review/LOG.md"),
                     ("learning", "/learning/RUNS.md"), ("teamwork", "/teamwork/STATE.md")):
        try:
            txt = open(HID + lp, encoding="utf-8", errors="replace").read()[-1500000:]
        except OSError:
            continue
        for tok in set(re.findall(r"\b(?:[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+|\d{4,5}(?:-R)*)\b", txt)):
            f = id2f.get(tok)
            if f and f not in LOGMAP:
                LOGMAP[f] = lane
    z = lambda: [0] * NH
    own = {a: z() for a in ACTORS}
    wrk = {a: z() for a in ACTORS}
    requeued, failed = z(), z()
    seen = set()
    ledger_jobs_hour = set()
    ev = []
    for p in glob.glob(LEDG + "/*.json"):
        try:
            d = json.load(open(p))
        except Exception:
            continue
        if not isinstance(d, list):
            continue
        for e in d:
            t = e.get("enqueued_at")
            j = e.get("job_id", "") or ""
            s = e.get("status", "")
            if t:
                ev.append((t, j, s))
            i = hidx(t)
            if i is None or j.startswith(BOOKKEEP):
                continue
            if s == "pending":
                requeued[i] += 1
                continue
            if s == "review-failed":
                failed[i] += 1
                continue
            if s not in FIN or (j, i) in seen:
                continue
            seen.add((j, i))
            ledger_jobs_hour.add((j, i))
            a = run_tag_actor(j) or run_tag_actor((e.get("what") or "").strip())
            if a:
                own[a][i] += 1
                continue
            r = rows.get(id2f.get(j, ""), {})
            wrk[row_actor(r) if r else "ravi_unrec"][i] += 1

    # R3 Noema rows (+ review events, new/recycled rows, failed rows)
    rev = collections.defaultdict(lambda: z())
    rev_same = z()
    acc, rej = z(), z()
    new_rows, recyc = z(), z()
    for n, r in rows.items():
        st = r.get("status", "")
        up = ptime(r.get("updated"))
        a = row_actor(r)
        if a.startswith("noema") and st in ("done", "done-unreviewed"):
            i = hidx(up)
            if i is not None and (r.get("id"), i) not in ledger_jobs_hour:
                wrk[a][i] += 1
        if st == "review-failed":
            i = hidx(up)
            if i is not None:
                failed[i] += 1
        b = r.get("_b")
        i = hidx(b)
        if i is not None:
            rid = r.get("id", "") or n
            if re.search(r"-R(-R)*$", rid) or rid.upper().startswith("FIXR") or r.get("redo_of"):
                recyc[i] += 1
            else:
                new_rows[i] += 1
        eff = (r.get("review.effective") or r.get("effective") or "").lower().strip()
        if eff.startswith("yes") or eff.startswith("no"):
            t = up
            mend = re.match(r"(\d{1,2}):(\d\d)", r.get("review.end", ""))
            if t and mend:
                d0 = dt.datetime.fromtimestamp(t, TZ)
                te = d0.replace(hour=int(mend.group(1)), minute=int(mend.group(2)))
                if te > d0 + dt.timedelta(minutes=5):
                    te -= dt.timedelta(days=1)
                t = te.timestamp()
            i = hidx(t)
            if i is not None:
                rt = reviewer_type(r)
                rev[rt][i] += 1
                (acc if eff.startswith("yes") else rej)[i] += 1
                pa = a
                pg = "noema" if pa.startswith("noema") else pa
                if GROUP_OF.get(rt) == pg:
                    rev_same[i] += 1

    # backlog (R6)
    du_now = [r for r in rows.values() if r.get("status") == "done-unreviewed"]
    per = collections.defaultdict(list)
    for t, j, s in sorted(ev):
        f = id2f.get(j)
        if f:
            per[f].append((t, s))
    backlog = z()
    for n, r in rows.items():
        cur = r.get("status")
        evs = per.get(n, [])
        b = r.get("_b") or 0
        segs = [(b, "pending")] + [(t, s) for t, s in evs]
        # the row's move into its CURRENT status is often committed under another job id
        # (a reviewer's commit, Noema's own commit) -> use `updated` as that time
        up = ptime(r.get("updated"))
        last_t = evs[-1][0] if evs else b
        if up and up > last_t and (not evs or evs[-1][1] != cur):
            segs.append((up, cur))
        elif not evs and cur == "done-unreviewed":
            segs.append((up or b, cur))
        segs.sort(key=lambda x: x[0])
        for k, h in enumerate(HOURS):
            te = min(h + 3600, NOW)
            state = None
            for st_, s in segs:
                if st_ <= te:
                    state = s
                else:
                    break
            if k == NH - 1:
                state = cur
            if state == "done-unreviewed":
                backlog[k] += 1
    pile = collections.Counter()
    for r in du_now:
        a = row_actor(r)
        pile["noema" if a.startswith("noema") else a] += 1

    hist = []
    try:
        for ln in open(HID + "/strategy/HISTORY.jsonl"):
            try:
                d = json.loads(ln)
                hist.append({"t": ptime(d["t"]), "mode": d.get("review_mode"), "backlog": d.get("backlog")})
            except Exception:
                pass
    except OSError:
        pass

    def dbtab(name, keys):
        out = {k: z() for k in keys}
        meta = {}
        try:
            d = json.load(open(HID + f"/tldr/jobflow_db_{name}.json"))
            meta["saved_at"] = d.get("saved_at")
            for row in d.get("rows", []):
                i = hidx(row.get("h"))
                if i is None:
                    continue
                for k in keys:
                    out[k][i] += int(row.get(k) or 0)
        except Exception as ex:
            meta["error"] = str(ex)
        return out, meta

    spawns, sp_meta = dbtab("spawns", ["main", "tldr", "dispatcher", "context", "learning", "reviews",
                                       "teamwork", "dashboard", "converge", "othercron", "unknown"])
    wakes, wk_meta = dbtab("runs", ["context", "learning", "reviews", "teamwork", "converge", "dispatcher",
                                    "tldr", "liaison", "manifesto", "dashboard", "bad"])

    # Noema side-chat reports per hour (self-reported, for the heatmap note only)
    nrep = collections.defaultdict(lambda: z())
    try:
        msgs = json.load(open(POL + "/hq/noema/drive_fresh.json"))
        for m in msgs:
            if m.get("from") != "noema":
                continue
            i = hidx(ptime(m.get("at")))
            if i is None:
                continue
            b = m.get("body", "")
            x = re.match(r"Noema here\.\s*Ravi,\s*(\w+)", b)
            side = (x.group(1).lower() if x else "main")
            side = side if side in ("execute", "forward", "reviews", "learning") else "main"
            nrep["noema_" + side][i] += 1
    except Exception:
        pass

    out = {
        "built": NOW, "built_local": dt.datetime.fromtimestamp(NOW, TZ).strftime("%Y-%m-%d %H:%M"),
        "hours": HOURS, "actors": ACTORS, "labels": LABEL,
        "landed_own": own, "landed_workers": wrk,
        "spawns": spawns, "spawns_meta": sp_meta, "wakes": wakes, "wakes_meta": wk_meta,
        "noema_msgs": dict(nrep),
        "flow": {"new": new_rows, "recycled": recyc, "requeued": requeued, "failed": failed,
                 "accepted": acc, "rejected": rej,
                 "finished": [sum(own[a][i] + wrk[a][i] for a in ACTORS) for i in range(NH)]},
        "reviews_by": dict(rev), "reviews_same_team": rev_same,
        "backlog": backlog, "backlog_now": len(du_now), "pile_by_producer": dict(pile),
        "strategy_hist": hist,
        "rules": __doc__.split("CLASSIFICATION RULES")[1].strip(),
        "unmeasurable": [
            "Noema jobs: only each row's LAST change (updated) is visible; her earlier transitions and her own git commits are not in our ledger",
            "Noema side chat for rows without claimed_by noema-<x> -> counted as 'Noema main'",
            "Dashboard lane output is the Space + reviews; Space edits are not jobs, only its review verdicts and ledger entries count",
            "Workers launched by Noema: not in our agent DB (her agents run on her account)",
            "Strategy mode before 2026-12-13 22:29: not recorded",
            "Backlog before now: rebuilt from our ledger (approximate); exact only at 'now' and at strategy points",
            "Same-worker self-review: not recorded per row; 'same team' = reviewer lane equals producer lane",
        ],
        "build_s": round(time.time() - t_start, 2),
    }
    json.dump(out, open(OUT, "w"))
    tot = lambda d: {a: sum(v) for a, v in d.items()}
    print(f"jobflow.json built {out['built_local']} in {out['build_s']} s; backlog_now {len(du_now)}")
    print("landed own", tot(own)); print("landed workers", tot(wrk))
    print("flow", {k: sum(v) for k, v in out["flow"].items()})
    print("reviews_by", tot(rev), "same-team", sum(rev_same)); print("pile", dict(pile))
    print("backlog last 6h", backlog[-6:])


if __name__ == "__main__":
    main()
