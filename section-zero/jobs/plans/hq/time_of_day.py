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
    # A-748 (2026-12-18 04:00): the old query carried left(text_content,3000)
    # for EVERY item in the ~20h window (4,885 items, seq 34519..40698)
    # through two window functions and a GROUP BY before the page filter,
    # so page 0 hit the db tool's 3s statement timeout twice and no day
    # pages could refresh. Page size was irrelevant: the scan was whole-day.
    # Fix: items CTE carries NO text; turn numbering/ranking/grouping run on
    # narrow columns only (verified live: 1,136 turns, well under timeout),
    # the page CTE cuts 100 turns, and text_content is fetched by scalar
    # subquery on seq only for that page's trigger/last-assistant rows
    # (a plain JOIN back timed out too: planner scanned the agent's rows;
    # scalar lookup verified live fast, LATERAL is refused by the db tool).
    # Same columns and same 3000-char truncation semantics as before.
    os.makedirs(G, exist_ok=True); open(ANCHOR, "w").write(str(seq))
    lo, hi = page * 100, page * 100 + 99
    return (
        "WITH hatch_cte_items AS (SELECT seq, created_at, item_kind::text AS k, role::text AS r, "
        "message_source AS src, tool_name AS tn, "
        "CASE WHEN item_kind::text='message_text' AND (role::text='user' OR "
        "(role::text='developer' AND message_source IN ('scheduler.cron','runtime.subagent_progress',"
        "'runtime.muse_mail_result','runtime.muse_mail','runtime.background_exec'))) THEN 1 ELSE 0 END AS trig "
        f"FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {seq} "
        f"AND created_at >= '{utc_start()}'), "
        "hatch_cte_num AS (SELECT i.*, sum(i.trig) OVER (ORDER BY i.seq) AS turn_no FROM hatch_cte_items i), "
        "hatch_cte_ranked AS (SELECT n.*, row_number() OVER (PARTITION BY n.turn_no ORDER BY n.seq) AS rn_first, "
        "row_number() OVER (PARTITION BY n.turn_no, (CASE WHEN n.r='assistant' AND n.k='message_text' "
        "THEN 1 ELSE 0 END) ORDER BY n.seq DESC) AS rn_last_asst FROM hatch_cte_num n), "
        "hatch_cte_turns AS (SELECT turn_no, min(created_at) AS t_start, max(created_at) AS t_end, "
        "count(*) AS n_items, sum(CASE WHEN k='tool_call' THEN 1 ELSE 0 END) AS n_tools, "
        "sum(CASE WHEN tn='subagent.spawn' THEN 1 ELSE 0 END) AS n_spawns, "
        "sum(CASE WHEN tn='nothing_to_do' THEN 1 ELSE 0 END) AS n_nothing "
        "FROM hatch_cte_ranked GROUP BY turn_no), "
        f"hatch_cte_page AS (SELECT * FROM hatch_cte_turns WHERE turn_no BETWEEN {lo} AND {hi}) "
        "SELECT turn_no, "
        "to_char(timezone('America/New_York', t_start), 'YYYY-MM-DD HH24:MI:SS') AS start_est, "
        "to_char(timezone('America/New_York', t_end), 'YYYY-MM-DD HH24:MI:SS') AS end_est, "
        "extract(epoch from t_start)::bigint AS start_epoch, "
        "extract(epoch from t_end)::bigint AS end_epoch, "
        "n_items, n_tools, n_spawns, n_nothing, trigger_src, trigger_role, "
        "left(regexp_replace(coalesce(ft_text,''), '\\s+', ' ', 'g'), 600) AS trigger_text, "
        "left(regexp_replace(regexp_replace(coalesce(at_text,''), '\\s+', ' ', 'g'), "
        "'^\\[Scene JSON\\].*?section-zero/\\)\\s*', ''), 600) AS reply_text, "
        "left(regexp_replace(CASE WHEN strpos(coalesce(ft_text,''),'<handoff>')>0 "
        "THEN substr(ft_text, strpos(ft_text,'<handoff>')+9) "
        "WHEN strpos(coalesce(ft_text,''),'<worker_message>')>0 "
        "THEN substr(ft_text, strpos(ft_text,'<worker_message>')+16) "
        "ELSE '' END, '\\s+', ' ', 'g'), 600) AS trigger_body "
        "FROM (SELECT tu.turn_no AS turn_no, tu.t_start AS t_start, tu.t_end AS t_end, "
        "tu.n_items AS n_items, tu.n_tools AS n_tools, tu.n_spawns AS n_spawns, "
        "tu.n_nothing AS n_nothing, f.src AS trigger_src, f.r AS trigger_role, "
        f"(SELECT left(text_content,3000) FROM agent.context_items WHERE agent_id='{AGENT}' AND seq=f.seq) AS ft_text, "
        f"(SELECT left(text_content,3000) FROM agent.context_items WHERE agent_id='{AGENT}' AND seq=a.seq) AS at_text "
        "FROM hatch_cte_page tu "
        "JOIN hatch_cte_ranked f ON f.turn_no=tu.turn_no AND f.rn_first=1 "
        "LEFT JOIN hatch_cte_ranked a ON a.turn_no=tu.turn_no AND a.r='assistant' "
        "AND a.k='message_text' AND a.rn_last_asst=1) s "
        "ORDER BY turn_no LIMIT 100")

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
            # A-748: text must not ride the whole-day scan; it is joined
            # back by seq only for the page's trigger/reply rows.
            items_cte = q.split("hatch_cte_num")[0]
            assert "text_content" not in items_cte, items_cte
            assert "hatch_cte_page AS" in q and "turn_no BETWEEN 0 AND 99" in q, q
            assert "seq=f.seq) AS ft_text" in q and "seq=a.seq) AS at_text" in q, q
            assert "JOIN agent.context_items" not in q, q
            try:
                q3 = sql(3, 28848)
            finally:
                if anchor_before is not None:
                    open(ANCHOR, "w").write(anchor_before)
            assert "turn_no BETWEEN 300 AND 399" in q3, q3
        print("time_of_day selftest 10/10 PASS (stale refused with refresh steps, status, verify-saved-page instruction, 600-wide sql text, A-748 no-text whole-day scan + page seq text join)")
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
