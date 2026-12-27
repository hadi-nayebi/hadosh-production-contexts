"""SYS-AUDITOR-DAILIES-RULE proof: the DAILIES rule accepts a scheduled
daily behind a live dependency chain (age = information, no repeated
binding order), and escalates only for: no daily job, a broken chain,
a chain/daily proven past 2x estimate, a met trigger, a held daily
with no structured trigger, a malformed trigger, or a ready daily
nobody launched. A missing trigger is named as missing, never
"prose-only hold ''".

Enumeration: preview status (scheduled/running/held/code-done/
waiting_blender_admission) x trigger (absent/malformed/unmet/met) x
chain (live/ready/stalled/broken: missing, superseded, held, cycle,
malformed depends_on) x estimate/start shapes (valid, NaN, inf, bool,
string, garbage start, future start) through drift r_dailies and the
constraint panel (one preview_state, panels agree).
Plain Python, seconds. Run: python3 test_auditor_dailies_rule.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constraint_panel as cp
import drift_check as D
import focus

ok = []
def check(name, cond, extra=""):
    ok.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {extra}"))

NOW = D.parse_t("2026-12-26T00:45")
WORK = {"id": "U3-WORK", "type": "build", "unit": "U3", "status": "running",
        "est_min": 60, "started_at": NOW - 10 * 60}

def daily(**kw):
    j = {"id": "DAILY-U3-C2", "type": "build", "unit": "U3",
         "status": "scheduled", "preview_delivery": True,
         "depends_on": ["GEN-C2"], "est_min": 15}
    j.update(kw)
    return j

def gen(**kw):
    j = {"id": "GEN-C2", "type": "build", "unit": "U3", "status": "running",
         "est_min": 20, "started_at": NOW - 10 * 60}
    j.update(kw)
    return j

def reg(*jobs):
    return {"focus": {"unit": "U3", "allowed_units": ["U3"]},
            "jobs": [dict(WORK)] + list(jobs)}

def dailies(r, age=459):
    return D.r_dailies({"reg": r, "dailies": {"items": [{"t": NOW - age * 60}]},
                        "now": NOW, "render": None})

# ---- claim_proof known-bads ----
f = dailies(reg())
check("no daily job at all: binding order fires",
      len(f) == 1 and f[0]["severity"] != "note"
      and "no live preview/daily job" in f[0]["evidence"]
      and f[0]["order"].startswith("DO NOW"), str(f))

f = dailies(reg(gen(), daily()))
check("scheduled daily behind live GEN path: note, age information, no order",
      len(f) == 1 and f[0]["severity"] == "note"
      and "459 min ago" in f[0]["evidence"]
      and "DAILY-U3-C2" in f[0]["evidence"] and "GEN-C2" in f[0]["evidence"]
      and "DO NOW" not in f[0]["order"], str(f))
check("missing trigger named as missing, never prose-only ''",
      "no structured trigger (trigger field missing)" in f[0]["evidence"]
      and "prose-only hold ''" not in f[0]["evidence"], str(f))

f = dailies(reg(gen(started_at=NOW - 41 * 60), daily()))
check("chain stalled past 2x estimate: binding order names the job",
      len(f) == 1 and f[0]["severity"] != "note"
      and "GEN-C2" in f[0]["evidence"] and "past 2x" in f[0]["evidence"]
      and f[0]["order"].startswith("DO NOW"), str(f))

f = dailies(reg(gen(started_at=NOW - 40 * 60), daily()))
check("chain at exactly 2x estimate: still a note (past, not at)",
      len(f) == 1 and f[0]["severity"] == "note", str(f))

# transitive live chain: daily -> scheduled -> running
mid = {"id": "MID", "type": "build", "unit": "U3", "status": "scheduled",
       "depends_on": ["GEN-C2"], "est_min": 10}
f = dailies(reg(gen(), mid, daily(depends_on=["MID"])))
check("transitive live chain accepted, both links named",
      len(f) == 1 and f[0]["severity"] == "note"
      and "MID" in f[0]["evidence"] and "GEN-C2" in f[0]["evidence"], str(f))

# ---- broken chains escalate, named ----
for name, jobs in (
    ("missing dependency", [daily(depends_on=["NOPE"])]),
    ("superseded dependency", [gen(status="superseded"), daily()]),
    ("held dependency", [gen(status="held", hold="later"), daily()]),
    ("unknown-status dependency", [gen(status="paused"), daily()]),
    ("dependency cycle", [gen(status="scheduled", depends_on=["DAILY-U3-C2"]),
                          daily()]),
    ("self dependency", [daily(depends_on=["DAILY-U3-C2"])]),
    ("depends_on not a list", [daily(depends_on="GEN-C2")]),
    ("dependency not an id", [daily(depends_on=[42])]),
):
    f = dailies(reg(*jobs))
    check(f"broken chain ({name}): binding order, named",
          len(f) == 1 and f[0]["severity"] != "note"
          and "broken" in f[0]["evidence"]
          and f[0]["order"].startswith("DO NOW"), str(f))

# ---- ready / held / malformed / met still escalate ----
f = dailies(reg(gen(status="done"), daily()))
check("scheduled, deps done, no trigger: ready order, missing trigger named",
      len(f) == 1 and f[0]["severity"] != "note"
      and "trigger field missing" in f[0]["evidence"]
      and "prose-only" not in f[0]["evidence"]
      and "launch DAILY-U3-C2" in f[0]["order"], str(f))

f = dailies(reg(daily(depends_on=[])))
check("scheduled, no dependencies, no trigger: ready order",
      len(f) == 1 and f[0]["severity"] != "note"
      and "launch DAILY-U3-C2" in f[0]["order"], str(f))

f = dailies(reg(gen(), daily(status="held", hold="after GEN")))
check("held daily, prose hold: still escalates (never releases itself)",
      len(f) == 1 and f[0]["severity"] != "note"
      and "prose-only hold 'after GEN'" in f[0]["evidence"], str(f))

f = dailies(reg(gen(), daily(status="held")))
check("held daily, no hold text: missing trigger named, no ''",
      len(f) == 1 and f[0]["severity"] != "note"
      and "trigger field missing" in f[0]["evidence"]
      and "''" not in f[0]["evidence"], str(f))

f = dailies(reg(gen(), daily(trigger={"job": "GEN-C2", "condition": "soon"})))
check("malformed trigger behind live chain: still escalates by name",
      len(f) == 1 and f[0]["severity"] != "note"
      and "unmachine-readable" in f[0]["evidence"], str(f))

trig = {"job": "GEN-C2", "condition": "job_code_done"}
f = dailies(reg(gen(), daily(trigger=dict(trig))))
check("trigger unmet behind live chain: note (unchanged)",
      len(f) == 1 and f[0]["severity"] == "note"
      and "unmet" in f[0]["evidence"], str(f))
f = dailies(reg(gen(status="code-done"), daily(trigger=dict(trig))))
check("trigger met: binding send order (unchanged)",
      len(f) == 1 and f[0]["severity"] != "note"
      and f[0]["order"].startswith("DO NOW: Ravi send"), str(f))
f = dailies(reg(gen(started_at=NOW - 90 * 60), daily(trigger=dict(trig))))
check("trigger unmet but chain stalled: escalates, stall named",
      len(f) == 1 and f[0]["severity"] != "note"
      and "past 2x" in f[0]["evidence"], str(f))

# ---- the daily itself ----
f = dailies(reg(daily(status="running", depends_on=[],
                      started_at=NOW - 10 * 60)))
check("daily running within estimate: note (unchanged)",
      len(f) == 1 and f[0]["severity"] == "note"
      and "is running" in f[0]["evidence"], str(f))
f = dailies(reg(daily(status="running", depends_on=[],
                      started_at=NOW - 31 * 60)))
check("daily running past 2x its estimate: escalates",
      len(f) == 1 and f[0]["severity"] != "note"
      and "DAILY-U3-C2" in f[0]["evidence"] and "past 2x" in f[0]["evidence"],
      str(f))
for status in ("code-done", "waiting_blender_admission"):
    f = dailies(reg(gen(), daily(status=status)))
    check(f"daily {status} behind live chain: note",
          len(f) == 1 and f[0]["severity"] == "note", str(f))

# ---- invalid estimate/start shapes: named unproven, never silent ----
for name, kw in (("est NaN", dict(est_min=math.nan)),
                 ("est inf", dict(est_min=math.inf)),
                 ("est bool", dict(est_min=True)),
                 ("est string", dict(est_min="20")),
                 ("est missing", dict(est_min=None)),
                 ("start garbage", dict(started_at="soon")),
                 ("start future", dict(started_at=NOW + 3600)),
                 ("start bool", dict(started_at=True))):
    f = dailies(reg(gen(**kw), daily()))
    check(f"running dep {name}: stall unproven named in evidence",
          len(f) == 1 and "stall unproven" in f[0]["evidence"]
          and "GEN-C2" in f[0]["evidence"], str(f))

# ISO start spelling (live register shape) judges the same as epoch
import datetime
iso = datetime.datetime.fromtimestamp(
    NOW - 41 * 60, datetime.timezone(datetime.timedelta(hours=-5))).isoformat()
f = dailies(reg(gen(started_at=iso), daily()))
check("ISO started_at past 2x: stalled, same as epoch",
      len(f) == 1 and f[0]["severity"] != "note"
      and "past 2x" in f[0]["evidence"], str(f))

# ---- constraint panel agrees (one preview_state) ----
r = reg(gen(), daily())
m = cp.metrics(r, [], NOW, live=True, render=None,
               daily={"t": NOW - 459 * 60, "what": "x"})
d = cp.diag(m, working=True)
check("constraint panel: waiting_deps is sev1, no DO NOW, job named",
      any(x["sev"] == 1 and "DAILY-U3-C2" in x["problem"]
          and not x["change"].startswith("DO NOW") for x in d), str(d))
r = reg(gen(started_at=NOW - 90 * 60), daily())
m = cp.metrics(r, [], NOW, live=True, render=None,
               daily={"t": NOW - 459 * 60, "what": "x"})
d = cp.diag(m, working=True)
check("constraint panel: stalled chain is sev2 with DO NOW",
      any(x["sev"] == 2 and "GEN-C2" in x["problem"]
          and x["change"].startswith("DO NOW") for x in d), str(d))

# unnameable marked candidate never crashes the finding (catalogue probe)
for bad_id in (None, "", [], {}, 42):
    j = daily()
    if bad_id is None:
        del j["id"]
    else:
        j["id"] = bad_id
    f = dailies(reg(gen(), j))
    check(f"marked job id {bad_id!r}: no crash, no live daily named",
          len(f) == 1 and "no live preview/daily job" in f[0]["evidence"],
          str(f))

# age under 60 stays silent whatever the chain
check("age under 60 silent even with broken chain",
      dailies(reg(daily(depends_on=["NOPE"])), age=30) == [])

# ---- OPS-AUDITOR-0108: live dailies t shapes (review escape) ----
# The 2026-12-26 00:54 item was appended with t as an ISO string beside
# seven epoch-float items; r_dailies max() crashed str-vs-float and
# constraint_panel.last_daily swallowed it as "nothing yet".
import json as _json, tempfile as _tf
mixed = {"items": [{"t": NOW - 459 * 60, "what": "old"},
                   {"t": "2026-12-26T00:54:00-05:00", "what": "C1"}]}
f = D.r_dailies({"reg": reg(gen(), daily()), "dailies": mixed,
                 "now": D.parse_t("2026-12-26T01:08"), "render": None})
check("ISO-string t beside epoch t: no crash, age from newest (14 min, silent)",
      f == [], str(f))
f = D.r_dailies({"reg": reg(), "dailies": mixed,
                 "now": D.parse_t("2026-12-26T03:00"), "render": None})
check("ISO-string t, stale: binding order still fires, age named",
      len(f) == 1 and "126 min ago" in f[0]["evidence"], str(f))
for bad_t in (True, float("nan"), 10 ** 400, "garbage", None, [], {}):
    f = D.r_dailies({"reg": reg(),
                     "dailies": {"items": [{"t": bad_t}, {"t": NOW - 30 * 60}]},
                     "now": NOW, "render": None})
    check(f"dailies t {type(bad_t).__name__}: no crash, good item judges",
          f == [], str(f))
with _tf.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
    _json.dump(mixed, fh)
    _path = fh.name
ld = cp.last_daily(_path)
check("constraint last_daily: ISO t normalised to epoch, newest wins",
      ld is not None and ld["what"] == "C1"
      and ld["t"] == D.parse_t("2026-12-26T00:54:00-05:00"), str(ld))
os.unlink(_path)

# ---- OPS-AUDITOR-0108: superseded promise is closed ----
# P-1827-U3-TONIGHT was superseded 00:18 Dec 26 with closed_reason, but
# r_promises skipped only done/closed, so PROMISE recurred x3.
for st in ("done", "closed", "superseded", "cancelled"):
    f = D.r_promises({"promises": {"items": [
        {"id": "P-X", "kind": "promise", "status": st, "what": "x",
         "t": "2026-12-25T18:27", "due": "2026-12-26T00:14"}]},
        "now": NOW + 3600})
    check(f"promise status {st}: no PROMISE finding", f == [], str(f))
f = D.r_promises({"promises": {"items": [
    {"id": "P-X", "kind": "promise", "status": "open", "what": "x",
     "t": "2026-12-25T18:27", "due": "2026-12-26T00:14"}]},
    "now": NOW + 3600})
check("promise status open past due: PROMISE still fires",
      len(f) == 1 and f[0]["rule"] == "PROMISE", str(f))

print(f"\n{sum(ok)}/{len(ok)} PASS")
sys.exit(0 if all(ok) else 1)
