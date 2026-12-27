"""SYS-AUDITOR-WIP-UNDER-REVIEW probe: code-done builds with a RUNNING
review are under review, not awaiting review. Live shape Dec 25 20:48:
5 code-done, 4 covered by running reviews (one bundle of 3 + one single),
1 truly awaiting. Run from OPS: python3 <this file>"""
import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus, drift_check, constraint_panel

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {extra}"))
    if not cond:
        fails.append(name)

def J(i, **kw):
    j = {"id": i, "type": "build", "status": "code-done", "unit": "U3",
         "started_at": "2026-12-25T20:00:00-05:00"}
    j.update(kw); return j

def reg(jobs):
    return {"focus": {"unit": "U3", "allowed_units": ["U3"]}, "jobs": jobs}

# live shape: 5 code-done, bundle review covers 3, single covers 1
live = reg([J(f"B{i}") for i in range(5)] + [
    J("REV-BUNDLE", type="review", status="running", reviews=["B0", "B1", "B2"]),
    J("REV-B3", type="review", status="running", reviews=["B3"])])
st = focus.wip_stages(live)
check("live shape: awaiting == [B4] only", st["awaiting_review"] == ["B4"], str(st))
check("live shape: under_review == B0..B3", sorted(st.get("under_review", [])) == ["B0", "B1", "B2", "B3"], str(st))
check("awaiting_review_count == 1", focus.awaiting_review_count(live) == 1)
f = [x for x in drift_check.r_wip({"reg": live}) if x["rule"] == "WIP"]
check("no WIP awaiting finding at 1 awaiting + 4 under review", not f, str(f))
sg = constraint_panel.stages(live)
check("strip stages: review 1, under_review 4 shown separately",
      sg and sg["review"] == 1 and sg.get("under_review") == 4, str(sg))

# over cap only on truly awaiting; under-review named separately in finding
over = reg([J(f"C{i}") for i in range(6)] + [
    J("REV-C", type="review", status="running", reviews=["C4", "C5"])])
f = [x for x in drift_check.r_wip({"reg": over}) if x.get("subject") == "awaiting_review"]
check("4 awaiting + 2 under review fires once, names both counts",
      len(f) == 1 and "4 awaiting review" in f[0]["evidence"]
      and "under review" in f[0]["evidence"] and "C4" in f[0]["evidence"]
      and "C4" not in f[0]["order"], str(f))

# coverage shapes: comma string, review_of, REV- prefix with no field
for name, rev in [
    ("comma-string reviews", J("REV-D", type="review", status="running", reviews="D0, D1")),
    ("review_of string", J("REV-D", type="review", status="running", review_of="D0")),
    ("REV- prefix, no field", J("REV-D0", type="review", status="running")),
]:
    st = focus.wip_stages(reg([J("D0"), J("D1"), rev]))
    want_under = ["D0", "D1"] if "comma" in name else ["D0"]
    check(name + " covers", sorted(st.get("under_review", [])) == want_under
          and sorted(st["awaiting_review"]) == sorted(set(["D0", "D1"]) - set(want_under)), str(st))

# non-coverage: scheduled/done/code-done review, running build naming reviews,
# malformed reviews shapes, review of a different job
for name, rev in [
    ("scheduled review", J("REV-E0", type="review", status="scheduled", reviews=["E0"])),
    ("done review", J("REV-E0", type="review", status="done", reviews=["E0"])),
    ("code-done review", J("REV-E0", type="review", status="code-done", reviews=["E0"])),
    ("running build naming reviews", J("E9", status="running", reviews=["E0"])),
    ("reviews=42", J("REV-E0", type="review", status="running", reviews=42)),
    ("reviews=[42,None]", J("REV-E0", type="review", status="running", reviews=[42, None])),
    ("reviews={'E0':1}", J("REV-E0", type="review", status="running", reviews={"E0": 1})),
    ("review of other", J("REV-Z", type="review", status="running", reviews=["ZZ"])),
    ("type review, no target, no REV- id", J("CHECK-E", type="review", status="running")),
]:
    st = focus.wip_stages(reg([J("E0"), rev]))
    check(name + " does not cover", "E0" in st["awaiting_review"]
          and "E0" not in st.get("under_review", []), str(st))

# enumeration: awaiting x under-review counts around the cap; finding iff awaiting > cap
bad = []
for n_await in range(6):
    for n_under in range(6):
        jobs = [J(f"A{i}") for i in range(n_await)] + [J(f"U{i}") for i in range(n_under)]
        if n_under:
            jobs.append(J("REV-U", type="review", status="running",
                          reviews=[f"U{i}" for i in range(n_under)]))
        r = reg(jobs)
        st = focus.wip_stages(r)
        fired = any(x.get("subject") == "awaiting_review"
                    for x in drift_check.r_wip({"reg": r}) if x["rule"] == "WIP")
        if len(st["awaiting_review"]) != n_await or len(st.get("under_review", [])) != n_under \
                or fired != (n_await > focus.REVIEW_CAP) \
                or focus.awaiting_review_count(r) != n_await:
            bad.append((n_await, n_under, st, fired))
check("enumeration awaiting x under 0..5: counts exact, fires iff awaiting>cap", not bad, str(bad[:3]))

# hostile register shapes refuse by name, never count as empty stages
for name, bad_reg in [("reg None", None), ("reg list", []), ("jobs missing", {}),
                      ("jobs dict", {"jobs": {}}), ("entry 42", {"jobs": [42]}),
                      ("entry None", {"jobs": [None]})]:
    try:
        focus.wip_stages(bad_reg)
        check(f"hostile {name} refused by name", False, "no refusal")
    except ValueError as e:
        check(f"hostile {name} refused by name", "wip register" in str(e), str(e))

print("ALL PASS" if not fails else f"FAILURES {fails}")
sys.exit(1 if fails else 0)
