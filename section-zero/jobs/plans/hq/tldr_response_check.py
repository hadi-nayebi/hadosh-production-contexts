#!/usr/bin/env python3
"""tldr_response_check.py: gate for Hadi 2026-12-16 14:12 (and 14:12 earlier ruling in ~/AGENTS.md
"Main is the glue"): every scheduled report delivered into the main chat must
  (a) be delivered with a `[TLDR` prefix (e.g. `[TLDR · SPRINT · STANDARD]`), and
  (b) carry a main response line `[RAVI → <JOB>] did: <actions>` in the same turn
      (`did: none, because <reason>` is valid; a summary without `did:` is a miss).

Usage (db tool has a 3 s statement limit, so a seq floor is required, like time_of_day.py):
  python3 hq/tldr_response_check.py anchor-sql --since 2026-12-16T08:00   -> run with db tool, take seq S
  python3 hq/tldr_response_check.py sql --since 2026-12-16T08:00 --seq S --page N
        -> run each with db tool, save JSON to $G/tldr_audit/pN.json until a page returns <PAGE rows
  python3 hq/tldr_response_check.py check $G/tldr_audit/p*.json   -> per-job table + misses; exit 1 on any miss
  python3 hq/tldr_response_check.py --selftest
A "delivery turn" = one developer item from scheduler.cron (job_id parsed) plus every assistant
message_text item after it until the next trigger (user message or another cron/subagent/background handoff).
"""
import sys, json, re, os
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
AGENT = "8b453bfa-0d92-41e4-b99d-d16f7f710d59"  # Ravi-main
PAGE = 200  # db tool max_rows
TRIGGER_SRC = ("scheduler.cron", "runtime.subagent_progress", "runtime.muse_mail_result",
               "runtime.muse_mail", "runtime.background_exec")


def utc(since):
    d = datetime.fromisoformat(since)
    if d.tzinfo is None:
        d = d.replace(tzinfo=TZ)
    return d.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M:%S+00")


def anchor_sql(since, floor=28000):
    return (f"SELECT seq, created_at FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {floor} "
            f"AND created_at >= '{utc(since)}' ORDER BY seq LIMIT 1")


def sql(since, seq, page):
    src = ",".join(f"'{s}'" for s in TRIGGER_SRC)
    return (
        "SELECT seq, to_char(timezone('America/New_York', created_at), 'YYYY-MM-DD HH24:MI:SS') AS at_est, "
        "role::text AS r, message_source AS src, "
        "substring(text_content from 'job_id: ([A-Za-z0-9_.-]+)') AS job, "
        "left(regexp_replace(coalesce(text_content,''), '\\s+', ' ', 'g'), 160) AS head, "
        "CASE WHEN strpos(coalesce(text_content,''), '[TLDR') > 0 THEN 1 ELSE 0 END AS has_tldr, "
        "CASE WHEN strpos(coalesce(text_content,''), '[RAVI →') > 0 THEN "
        "left(regexp_replace(substr(text_content, strpos(text_content, '[RAVI →')), '\\s+', ' ', 'g'), 200) "
        "ELSE '' END AS ravi_line "
        f"FROM agent.context_items WHERE agent_id='{AGENT}' AND seq >= {seq} AND created_at >= '{utc(since)}' "
        "AND item_kind::text='message_text' AND (role::text IN ('user','assistant') OR "
        f"(role::text='developer' AND message_source IN ({src}))) "
        f"ORDER BY seq LIMIT {PAGE} OFFSET {page * PAGE}")


RAVI_RE = re.compile(r"\[RAVI\s*→\s*([^\]]+)\]\s*did:\s*(\S.*)", re.S)


def rows_of(pages):
    out = []
    for p in pages:
        d = json.load(open(p))
        rows = d.get("result", d).get("rows", d.get("rows", [])) if isinstance(d, dict) else d
        out += rows
    seen, uniq = set(), []
    for r in sorted(out, key=lambda r: int(r["seq"])):
        if r["seq"] not in seen:
            seen.add(r["seq"]); uniq.append(r)
    return uniq


def turns(rows):
    cur, out = None, []
    for r in rows:
        trig = r["r"] == "user" or (r["r"] == "developer" and r.get("src") in TRIGGER_SRC)
        if trig:
            if cur:
                out.append(cur)
            cur = {"job": r.get("job") if r.get("src") == "scheduler.cron" else None,
                   "at": r.get("at_est"), "replies": []} if r.get("src") == "scheduler.cron" else None
            continue
        if cur is not None and r["r"] == "assistant":
            cur["replies"].append(r)
    if cur:
        out.append(cur)
    return [t for t in out if t["job"]]


def judge(t):
    prefixed = any(int(x.get("has_tldr") or 0) and "[TLDR" in (x.get("head") or "")[:40] for x in t["replies"]) \
        or any(int(x.get("has_tldr") or 0) for x in t["replies"])
    ravi = [x.get("ravi_line") or "" for x in t["replies"] if x.get("ravi_line")]
    did = any(RAVI_RE.search(l) for l in ravi)
    replied = bool(t["replies"])
    miss = []
    if not replied:
        miss.append("no reply (silent/nothing_to_do)")
    if not prefixed:
        miss.append("no [TLDR prefix")
    if not did:
        miss.append("no [RAVI → JOB] did: line" if not ravi else "RAVI line without did:")
    return prefixed, did, miss


def check(pages):
    ts = turns(rows_of(pages))
    stats, misses = {}, []
    for t in ts:
        s = stats.setdefault(t["job"], [0, 0, 0])
        p, d, m = judge(t)
        s[0] += 1; s[1] += p; s[2] += d
        if m:
            misses.append((t["at"], t["job"], "; ".join(m)))
    print(f"{'job':28} delivered prefixed responded(did)")
    for j, (n, p, d) in sorted(stats.items()):
        print(f"{j:28} {n:9} {p:8} {d:15}")
    tot = [sum(v[i] for v in stats.values()) for i in range(3)]
    print(f"{'TOTAL':28} {tot[0]:9} {tot[1]:8} {tot[2]:15}")
    print(f"misses: {len(misses)}")
    for m in misses:
        print(f"  {m[0]}  {m[1]}: {m[2]}")
    return 1 if misses else 0


def selftest():
    import tempfile
    def cron(seq, job): return {"seq": seq, "at_est": f"t{seq}", "r": "developer", "src": "scheduler.cron", "job": job, "head": "[BACKGROUND", "has_tldr": 0, "ravi_line": ""}
    def asst(seq, head, ravi=""): return {"seq": seq, "at_est": f"t{seq}", "r": "assistant", "src": None, "job": None, "head": head, "has_tldr": int("[TLDR" in head), "ravi_line": ravi}
    rows = [
        cron(1, "ok"), asst(2, "[TLDR · SPRINT · STANDARD] x", "[RAVI → SPRINT] did: minted R7 abc123"),
        cron(3, "noprefix"), asst(4, "🟢 [RAVI] Ravi → Hadi. x", "[RAVI → DASH] did: fixed counter"),
        cron(5, "noresp"), asst(6, "[TLDR · MANIFESTO] x"),
        cron(7, "nodid"), asst(8, "[TLDR · LIAISON] x", "[RAVI → LIAISON] verifying the counts"),
        cron(9, "none_ok"), asst(10, "[TLDR · SPEC] x", "[RAVI → SPEC] did: none, because nothing open"),
        cron(11, "silent"),
        {"seq": 12, "at_est": "t12", "r": "user", "src": None, "job": None, "head": "hi", "has_tldr": 0, "ravi_line": ""},
        asst(13, "[TLDR fake reply to user]", "[RAVI → X] did: y"),
    ]
    got = {t["job"]: judge(t)[2] for t in turns(rows)}
    assert got["ok"] == [] and got["none_ok"] == [], got
    assert got["noprefix"] == ["no [TLDR prefix"], got
    assert got["noresp"] == ["no [RAVI → JOB] did: line"], got
    assert got["nodid"] == ["RAVI line without did:"], got
    assert "no reply (silent/nothing_to_do)" in got["silent"], got
    assert len(got) == 6, got  # user turn not counted as delivery
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "p0.json"); json.dump({"rows": rows}, open(p, "w"))
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            assert check([p]) == 1
        p2 = os.path.join(td, "p1.json"); json.dump({"rows": rows[:2] + rows[8:10]}, open(p2, "w"))
        with contextlib.redirect_stdout(io.StringIO()):
            assert check([p2]) == 0
    q = sql("2026-12-16T08:00", 28848, 1)
    assert "OFFSET 200" in q and "2026-12-16 13:00:00+00" in q and "seq >= 28848" in q, q
    print("selftest 8/8 OK")


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    if not a or a[0] == "--selftest":
        selftest()
    elif a[0] == "anchor-sql":
        print(anchor_sql(opt("--since")))
    elif a[0] == "sql":
        print(sql(opt("--since"), int(opt("--seq")), int(opt("--page", "0"))))
    elif a[0] == "check":
        sys.exit(check(a[1:]))
