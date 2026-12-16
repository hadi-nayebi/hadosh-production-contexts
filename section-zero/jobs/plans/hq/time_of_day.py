#!/usr/bin/env python3
"""time_of_day.py: hourly TIME OF DAY section for the manifesto (Hadi 2026-12-14 19:39).

Step 0  python3 hq/time_of_day.py anchor-sql   -> prints a db-tool SELECT; run it, take its `seq` (S).
Step 1  python3 hq/time_of_day.py sql --seq S --page N   -> prints a db-tool SELECT (turns of Ravi-main since
        today 08:00 EST, 100 per page, page 0,1,2… until a page returns <100 rows).
        Run each with the db tool and save the JSON result to $G/time_audit/day_pN.json.
        VERIFY before report: python3 hq/time_of_day.py pages-status — each saved page's row
        count must equal that page's db row_count and its newest turn must advance page to page
        (last page <65 min old). Never copy the 'newest db output file' unverified: a small last
        page may not be saved to a file at all (2026-12-16 15:00: 73-row page1 under the output
        truncation threshold, page0 copied again, report refused stale at 13:17).
Step 2  python3 hq/time_of_day.py report [--pages $G/time_audit/day_p*.json]
        -> appends 'Last hour' + 'Day 08:00→now' blocks to hq/TIME_LEDGER.md (history, never
        overwritten) + TIME_LEDGER_HISTORY.jsonl, and prints the short manifesto section.
Step 5 of the manifesto cron MUST run steps 0-1 first (2026-12-16 fix: the cron
body said only "report", so pages froze 2026-12-15 19:01 and the stale guard
refused every hour for a day — a repeating warning is a bug, Hadi 12:50).
Classification = time_audit.py plan-first buckets (2026-12-15): CATALOG (types/reviews/fixes/gates/claims; prep sprint), SYSTEM (pusher/queue/cron/dashboard build), REPORTING (TLDR/manifesto/dashboard reports, notes, voice), FILM (live-film changes). Main-chat wall clock only; workers are parallel.
"""
import sys, os, glob, json, subprocess
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import time_audit as ta
TZ = ZoneInfo("America/New_York")
AGENT = "8b453bfa-0d92-41e4-b99d-d16f7f710d59"
G = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/time_audit")
SQL = open(os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/tldr/dash/time_turns.sql")).read()


def day_start():
    n = datetime.now(TZ); s = n.replace(hour=8, minute=0, second=0, microsecond=0)
    return s if n >= s else s - timedelta(days=1)


ANCHOR = os.path.join(G, "anchor_seq")


def window_start():
    # Cover the last hour even at the 08:00 day boundary (MANIFESTO-0800:
    # day_start alone made the 07:00 hour invisible and reported 0.0 active).
    return min(day_start(), datetime.now(TZ) - timedelta(minutes=65))


def utc_start():
    return window_start().astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M:%S+00")


def anchor_sql():
    last = int(open(ANCHOR).read().strip()) if os.path.exists(ANCHOR) else 18471
    return (f"SELECT seq, created_at FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {last} "
            f"AND created_at >= '{utc_start()}' ORDER BY seq LIMIT 1")


def sql(page, seq):
    # a seq floor is required: without it the db tool times out (3 s statement limit)
    os.makedirs(G, exist_ok=True); open(ANCHOR, "w").write(str(seq))
    q = SQL.replace("AND seq >= 18471 AND seq < 999999999 AND created_at >= '2026-12-14 13:00:00+00'",
                    f"AND seq >= {seq} AND seq < 999999999 AND created_at >= '{utc_start()}'")
    assert "AND seq >= 18471 AND seq < 999999999 AND created_at >= '2026-12-14 13:00:00+00'" in SQL, "time_turns.sql anchor changed"
    # MANIFESTO-1500 paging trap: at 120 chars a 73-row last page fit under
    # the db tool's output-truncation threshold, so its result was saved to
    # NO file; copying the 'newest db output file' silently duplicated
    # page0 and report refused stale (newest turn 13:17). Widen to 600 so
    # every realistic page truncates and is saved to a file the runner can
    # copy. Classifier-compatible: same columns, 600 is a superset prefix
    # of 120, classify() reads the whole string (keyword counts only grow)
    # and the job_id search is unaffected. The CTE cap below still guards
    # the 3s statement timeout.
    for a, b in (("'g'), 400) AS trigger_text", "'g'), 600) AS trigger_text"), ("), 400) AS reply_text", "), 600) AS reply_text"),
                 ("'g'), 500) AS trigger_body", "'g'), 600) AS trigger_body")):
        q = q.replace(a, b)
    # MANIFESTO-1400: untruncated text_content made the page query hit the
    # db tool's 3s statement timeout (900 items since 08:00, huge handoff
    # rows) even with a seq floor, so pages froze again. Truncate in the CTE.
    assert "text_content AS t" in q, "time_turns.sql text column changed"
    q = q.replace("text_content AS t", "left(text_content,3000) AS t")
    q = q.replace("LIMIT 200", "LIMIT 100")
    return q.replace("WHERE tu.turn_no BETWEEN 0 AND 100000", f"WHERE tu.turn_no BETWEEN {page*100} AND {page*100+99}")


def refresh_instructions():
    return ("refresh first: (0) python3 hq/time_of_day.py anchor-sql -> run with db tool, take seq S; "
            "(1) for N=0,1,... python3 hq/time_of_day.py sql --seq S --page N -> run with db tool, "
            f"save result JSON to {G}/day_pN.json until a page returns <100 rows; "
            "(1b) VERIFY each saved page before report: python3 hq/time_of_day.py pages-status — "
            "saved row count must equal that page's db row_count, newest turn must advance page "
            "to page, last page newest <65min old; a small last page may not be saved to any "
            "tool-output file, so never copy 'newest db file' unverified (that duplicated page0 "
            "2026-12-16 15:00) — mismatch means re-save that page, not report; "
            "(2) python3 hq/time_of_day.py report")


def pages_status(pages):
    out = []
    for pg in pages:
        try:
            d = json.load(open(pg))
            rows = d.get("result", d).get("rows", d.get("rows", [])) if isinstance(d, dict) else d
            newest = max((r.get("end_epoch", 0) for r in rows), default=0)
            out.append((pg, len(rows), datetime.fromtimestamp(newest, TZ).strftime("%Y-%m-%d %H:%M") if newest else "-"))
        except Exception as e:
            out.append((pg, 0, f"unreadable: {e}"))
    return out


def report(pages, tag="manifesto"):
    # MANIFESTO-1700: stale/duplicated pages (p1 saved as p2, turns
    # 200+ missing) silently zeroed the last hour. Refuse when the
    # newest turn in the pages is over 65 min old: paging failure.
    raw=[]
    for pg in pages:
        d=json.load(open(pg)); raw += d.get("result",d).get("rows",d.get("rows",[])) if isinstance(d,dict) else d
    if raw:
        newest=max(r.get("end_epoch",0) for r in raw)
        if newest < datetime.now(TZ).timestamp()-65*60:
            when = datetime.fromtimestamp(newest, TZ).strftime("%Y-%m-%d %H:%M")
            print(f"time_of_day: REFUSED stale day pages (newest turn {when} EST, >65min old); "
                  f"ledger untouched. {refresh_instructions()}", file=sys.stderr)
            sys.exit(2)
    rows = ta.load_rows(pages)
    if not rows:
        # MANIFESTO-1000: a wrong day_p file silently appended 0.0-active
        # ledger blocks. Zero rows is a paging failure, never a report.
        print("time_of_day: REFUSED 0 rows in day pages; ledger untouched", file=sys.stderr)
        sys.exit(2)
    now = datetime.now(TZ)
    now_s = now.strftime("%Y-%m-%d %H:%M"); hr_s = (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
    turns = ta.classify(rows, [])
    md = os.path.join(HERE, "TIME_LEDGER.md")
    out = {}
    for label, frm in (("Last hour", hr_s), ("Day", day_start().strftime("%Y-%m-%d %H:%M"))):
        today, hours = ta.ledger([dict(t) for t in turns], ta.parse_local(frm), ta.parse_local(now_s), [])
        ta.append_history(today, md, f"{label} ({tag} {now_s})", hours)
        out[label] = today
    h, d = out["Last hour"], out["Day"]
    cats = [c for c in ta.CATEGORIES if c != "IDLE"]
    L = ["⏱ TIME OF DAY (main chat, active minutes · % of active)",
         "| | " + " | ".join(cats) + " | active |", "|---|" + "---:|" * (len(cats) + 1)]
    for lab, t in (("last hour", h), ("day so far", d)):
        L.append(f"| {lab} | " + " | ".join(f"{t['minutes'][c]} · {t['pct_of_active'].get(c, 0)}%" for c in cats)
                 + f" | {t['active_min']} |")
    sp = list(h["spiral_by_thread_min"].items())[:1] or [("none", 0)]
    L.append(f"Biggest spiral last hour: {sp[0][0]} {sp[0][1]} min · biggest sink: "
             + (h["top3_sinks"][0]["sink"] + f" {h['top3_sinks'][0]['min']} min" if h["top3_sinks"] else "none"))
    L.append("Change I make because of it: <fill in: one concrete change this run>")
    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        import tempfile
        now = datetime.now(TZ).timestamp()
        with tempfile.TemporaryDirectory() as td:
            stale = os.path.join(td, "day_p0.json")
            json.dump({"rows": [{"turn_no": 1, "start_epoch": now - 90000, "end_epoch": now - 89900}]}, open(stale, "w"))
            st = pages_status([stale])
            assert st[0][1] == 1 and st[0][2] != "-", st
            # stale refusal must name the refresh steps, never a bare repeat
            assert "anchor-sql" in refresh_instructions() and "day_pN.json" in refresh_instructions()
            # MANIFESTO-1500: refresh steps must demand verifying the saved
            # page (row_count + newest turn) before report — the unverified
            # 'newest db file' copy is what duplicated page0.
            ri = refresh_instructions()
            assert "pages-status" in ri and "row_count" in ri and "newest turn must advance" in ri, ri
            try:
                report([stale]); raise AssertionError("stale pages accepted")
            except SystemExit as e:
                assert e.code == 2, e.code
            # sql() stamps the anchor file; restore it so selftest is side-effect free
            anchor_before = open(ANCHOR).read() if os.path.exists(ANCHOR) else None
            try:
                q = sql(0, 28848)
            finally:
                if anchor_before is not None:
                    open(ANCHOR, "w").write(anchor_before)
            # 600-wide text forces db output truncation/file-save even on a
            # small last page (120 let a 73-row page vanish, 2026-12-16 15:00)
            assert "600) AS trigger_text" in q and "600) AS reply_text" in q and "600) AS trigger_body" in q, q[-400:]
            assert "120) AS" not in q and "400) AS" not in q and "500) AS" not in q, q[-400:]
            assert "left(text_content,3000) AS t" in q and ", text_content AS t" not in q, q[:400]
        print("time_of_day selftest 7/7 PASS (stale refused with refresh steps, status, verify-saved-page instruction, 600-wide sql text, text truncated in CTE)")
    elif len(sys.argv) > 1 and sys.argv[1] == "pages-status":
        for pg, n, when in pages_status(sorted(glob.glob(os.path.join(G, "day_p*.json")))):
            print(f"{os.path.basename(pg)}: {n} rows, newest turn {when} EST")
        print(refresh_instructions())
    elif len(sys.argv) > 1 and sys.argv[1] == "sql":
        p = int(sys.argv[sys.argv.index("--page") + 1]) if "--page" in sys.argv else 0
        print(sql(p, int(sys.argv[sys.argv.index("--seq") + 1])))
    elif len(sys.argv) > 1 and sys.argv[1] == "anchor-sql":
        print(anchor_sql())
    elif len(sys.argv) > 1 and sys.argv[1] == "report":
        pages = sys.argv[sys.argv.index("--pages") + 1:] if "--pages" in sys.argv else sorted(glob.glob(os.path.join(G, "day_p*.json")))
        tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else "manifesto"
        if "--tag" in pages:
            pages = pages[:pages.index("--tag")]
        report(pages, tag)
    else:
        print(__doc__)
