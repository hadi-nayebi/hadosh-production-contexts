"""HEADLINE-WATCHABLE (Dec 25 2026): the constraint-strip headline 'next to
watch' shows only things Hadi can watch. Known-good / known-bad, plain Python.
Known-bad: the pre-fix logic (earliest open promise, any kind) picks the
internal promise; the new headline() must skip it."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constraint_panel as c
import drift_check

R = []
def check(name, cond):
    R.append(bool(cond)); print(("PASS" if cond else "FAIL"), name)

def write(items):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump({"items": items}, f); f.close(); return f.name

INTERNAL = {"id": "P-int", "kind": "promise", "what": "dashboard interval set from measured run time",
            "due": "2026-12-25T02:40", "status": "open"}
PREVIEW = {"id": "P-prev", "kind": "promise", "what": "next Unit 1 preview", "due": "2026-12-25T03:15",
           "watch_at": "2026-12-25T03:00:00-05:00", "status": "open", "watchable": True}
FILM = {"id": "P-film", "kind": "promise", "what": "Unit 1 + joined Units 1-2", "due": "2026-12-25T05:35",
        "watch_at": "2026-12-25T05:25:00-05:00", "status": "open", "watchable": True}

def old_logic(path):  # the reviewed pre-fix behaviour, verbatim in effect
    pr = json.load(open(path))["items"]
    op = [(drift_check.parse_t(p.get("due")), p) for p in pr
          if p.get("kind") == "promise" and p.get("status") not in ("done", "closed") and p.get("due")]
    op = [x for x in op if x[0]]
    return min(op, key=lambda x: x[0])[1]["what"] if op else None

p1 = write([INTERNAL, PREVIEW, FILM])
check("known-bad: old logic shows the internal promise", old_logic(p1) == INTERNAL["what"])
h = c.headline({}, promises_path=p1)
check("new: internal promise skipped, earliest watchable shown", h["next"] and h["next"]["what"] == PREVIEW["what"])
check("new: time is watch_at (told time), not due+slack",
      h["next"]["at"] == drift_check.parse_t(PREVIEW["watch_at"]))

p2 = write([INTERNAL, dict(PREVIEW, status="done"), FILM])
check("done watchable skipped, next watchable shown", c.headline({}, promises_path=p2)["next"]["what"] == FILM["what"])

p3 = write([INTERNAL, dict(FILM, watchable=False)])
h3 = c.headline({}, promises_path=p3)
check("only internal/unflagged promises -> none", h3["next"] is None)
check("strip line reads 'none scheduled'",
      "next to watch: none scheduled" in c.lines(dict(render={"done": 0, "total": 0}, live=False, constraint="Blender slot",
                                                       busy_pct=0, headline=h3, wip=0, wip_cap=6, ready=[], daily=None,
                                                       daily_age_min=None, focus=None, samples=0))[0]
      if True else False)

reg = {"deliverables": {"locked_units": ["U1"], "next_watchable": {"what": "Unit 1 GEN", "at": 1}}}
h4 = c.headline(reg, promises_path=p1)
check("deliverables.next_watchable wins", h4["next"]["what"] == "Unit 1 GEN" and h4["locked"] == 1)

live = c.headline({})
check("live promises.json: headline is watchable or none",
      live["next"] is None or "interval" not in (live["next"]["what"] or ""))
print("live headline next:", live["next"])

# ---- SYS-CONSTRAINT-STRIP-STR: malformed shapes named, strip always draws ----
# Known-bad (14:29 dashboard): deliverables.next_watchable as a plain string
# crashed lines() ('str' object has no attribute 'get'), strip missing.
pempty = write([])
def H(reg): return c.headline(reg, promises_path=pempty)
def strip0(reg):
    return c.lines(dict(render={"done": 0, "total": 0}, live=False, constraint="Blender slot",
                        busy_pct=0, headline=H(reg), wip=0, wip_cap=6, ready=[], daily=None,
                        daily_age_min=None, focus=None, samples=0))[0]

live_str = {"deliverables": {"locked_units": [{"unit": 1}],
             "next_watchable": "Unit 2 preview + joined Units 1-2 ~4:15 PM (ESTIMATE)"}}
check("str next_watchable (live shape) draws, no fault",
      strip0(live_str) == "Units locked: 1 of 14 · next to watch: "
                          "Unit 2 preview + joined Units 1-2 ~4:15 PM (ESTIMATE)")

# enumeration: (reg, locked, next_what_or_None, problem_expected)
AT = 1766700000
CASES = [
    ({}, 0, None, False), (None, 0, None, False), ("x", 0, None, True),
    ({"deliverables": None}, 0, None, False), ({"deliverables": {}}, 0, None, False),
    ({"deliverables": "x"}, 0, None, True), ({"deliverables": []}, 0, None, True),
    ({"deliverables": 42}, 0, None, True), ({"deliverables": True}, 0, None, True),
    ({"deliverables": {"locked_units": None}}, 0, None, False),
    ({"deliverables": {"locked_units": []}}, 0, None, False),
    ({"deliverables": {"locked_units": ["U1", {"unit": 2}]}}, 2, None, False),
    ({"deliverables": {"locked_units": "U1"}}, 0, None, True),
    ({"deliverables": {"locked_units": 1}}, 0, None, True),
    ({"deliverables": {"locked_units": {}}}, 0, None, True),
    ({"deliverables": {"locked_units": True}}, 0, None, True),
]
for raw, want_what, want_problem in [
        (None, None, False), ("", None, False), ({}, None, False),
        ("Unit 2 preview", "Unit 2 preview", False),
        ([], None, True), (42, None, True), (True, None, True), (1.5, None, True),
        ({"what": "Unit 2 preview"}, "Unit 2 preview", False),
        ({"what": "Unit 2 preview", "at": None}, "Unit 2 preview", False),
        ({"what": "Unit 2 preview", "at": AT}, "Unit 2 preview", False),
        ({"what": "Unit 2 preview", "at": "2026-12-25T16:15:00-05:00"}, "Unit 2 preview", False),
        ({"at": AT}, None, True), ({"what": ""}, None, True),
        ({"what": "  "}, None, True), ({"what": 42}, None, True),
        ({"what": None}, None, True)]:
    CASES.append(({"deliverables": {"next_watchable": raw}}, 0, want_what, want_problem))
for bad_at in [True, float("inf"), float("-inf"), float("nan"), 10**400, -(10**400),
               -5, 0, [], {}, "soon", ""]:
    CASES.append(({"deliverables": {"next_watchable": {"what": "Unit 2 preview", "at": bad_at}}},
                  0, "Unit 2 preview", True))
for i, (reg, want_locked, want_what, want_problem) in enumerate(CASES):
    h = H(reg)
    got_what = h["next"]["what"] if h["next"] else None
    check(f"shape {i}: locked={want_locked} what={want_what!r} problem={want_problem}",
          h["locked"] == want_locked and got_what == want_what
          and bool(h["problem"]) == want_problem
          and ("FAULT:" in strip0(reg)) == want_problem)

check("dict at epoch kept", H({"deliverables": {"next_watchable": {"what": "x", "at": AT}}})["next"]["at"] == float(AT))
check("dict at ISO parsed", H({"deliverables": {"next_watchable":
      {"what": "x", "at": "2026-12-25T16:15:00-05:00"}}})["next"]["at"]
      == drift_check.parse_t("2026-12-25T16:15:00-05:00"))

# promises fallback shapes: malformed named, never crash, internal never shown
for name, items, want_what, want_problem in [
        ("items not list", "x", None, True),
        ("entry not dict", ["x", FILM], FILM["what"], True),
        ("watchable what missing", [dict(FILM, what=None)], None, True),
        ("watchable time huge int", [dict(FILM, watch_at=10**400, due=None)], None, True),
        ("watchable time garbage", [dict(FILM, watch_at="soon", due=None)], None, True)]:
    pp = write(items) if isinstance(items, list) else None
    if pp is None:
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump({"items": items}, f); f.close(); pp = f.name
    h = c.headline({}, promises_path=pp)
    check(f"promises {name}", (h["next"]["what"] if h["next"] else None) == want_what
          and bool(h["problem"]) == want_problem)
    os.unlink(pp)
h = c.headline({}, promises_path="/nonexistent/promises.json")
check("promises file missing named", h["next"] is None and "unreadable" in h["problem"])

# lines() itself defensive: headline/next in wrong shapes still draws
for name, headline_in, frag in [
        ("headline str", "x", "FAULT:"),
        ("next str", {"locked": 1, "next": "Unit 2 preview"}, "next to watch: Unit 2 preview"),
        ("next list", {"locked": 1, "next": []}, "FAULT:"),
        ("next at str", {"locked": 1, "next": {"what": "x", "at": "soon"}}, "FAULT:"),
        ("locked str", {"locked": "1", "next": None}, "Units locked: 0 of 14")]:
    line = c.lines(dict(render={"done": 0, "total": 0}, live=False, constraint="Blender slot",
                        busy_pct=0, headline=headline_in, wip=0, wip_cap=6, ready=[], daily=None,
                        daily_age_min=None, focus=None, samples=0))[0]
    check(f"lines {name} draws", frag in line)

# ---- SYS-CONSTRAINT-STRIP-STR-2: fallback reads watchable+status, not kind ----
# Known-bad: live P-1328-U2-PREVIEW/FULL are kind=estimate, watchable, open;
# the kind=promise filter skipped both silently (next None, problem None).
MISSING = object()
def item(kind="estimate", status="open", watchable=True, **kw):
    p = {"id": "P-x", "what": "Unit 2 preview", "watch_at": "2026-12-25T16:15:00-05:00"}
    for k, v in (("kind", kind), ("status", status), ("watchable", watchable)):
        if v is not MISSING:
            p[k] = v
    p.update(kw); return p
def fb(items):
    pp = write(items)
    try: return c.headline({}, promises_path=pp)
    finally: os.unlink(pp)
# (kind, status, watchable, shown, problem) -- every field the filter reads,
# in live spellings (promise/estimate, open/done) plus variants
for kind, status, watchable, shown, problem in [
        ("estimate", "open", True, True, False),      # live shape
        ("promise", "open", True, True, False),
        ("estimate", "done", True, False, False),
        ("estimate", "closed", True, False, False),
        ("estimate", "superseded", True, False, False),   # SYS-HEADLINE-FAULT live shape
        ("promise", "cancelled", True, False, False),
        ("estimate", " Superseded ", True, False, False),
        ("estimate", "superseded", False, False, False),
        ("estimate", "superseded", 1, False, False),      # closed closes before flag shape
        ("estimate", "done", False, False, False),
        ("promise", "Done", True, False, False),
        ("estimate", " open ", True, True, False),
        ("estimate", "Open", True, True, False),
        ("estimate", None, True, False, True),
        ("estimate", MISSING, True, False, True),
        ("estimate", "banana", True, False, True),
        ("estimate", 42, True, False, True),
        ("estimate", "open", False, False, False),
        ("estimate", "open", None, False, False),
        ("estimate", "open", MISSING, False, False),
        ("estimate", "open", 1, False, True),
        ("estimate", "open", "true", False, True),
        ("estimate", "open", 0, False, False),
        ("estimate", "done", 1, False, False),
        (MISSING, "open", True, True, False),
        (None, "open", True, True, False),
        (42, "open", True, True, False),
        ("banana", "open", True, True, False),
        (" Estimate ", "open", True, True, False)]:
    h = fb([item(kind, status, watchable)])
    check(f"fallback kind={kind!r} status={status!r} watchable={watchable!r}",
          (h["next"] is not None) == shown and bool(h["problem"]) == problem)
# kind invariance: no kind value changes the outcome, open or done
for status, shown in (("open", True), ("done", False)):
    outs = {json.dumps(fb([item(kind=k, status=status)]), sort_keys=True)
            for k in ("promise", "estimate", "Promise", None, 42, "banana", MISSING)}
    check(f"kind never changes outcome (status={status})", len(outs) == 1
          and (json.loads(outs.pop())["next"] is not None) == shown)
# earliest open watchable wins across kinds (live: preview 16:15 before full 18:00)
h = fb([item(what="full", watch_at="2026-12-25T18:00:00-05:00"),
        item(what="preview"), dict(INTERNAL)])
check("earliest watchable across kinds, internal skipped",
      h["next"]["what"] == "preview" and not h["problem"])
# time fields: watch_at > due > told_finish; present-but-unusable named, falls through
T1615 = drift_check.parse_t("2026-12-25T16:15:00-05:00")
for name, kw, want_t, problem in [
        ("watch_at beats due", {"due": "2026-12-25T15:00:00-05:00"}, T1615, False),
        ("due when no watch_at", {"watch_at": None, "due": "2026-12-25T16:30:00-05:00"},
         drift_check.parse_t("2026-12-25T16:30:00-05:00"), False),
        ("told_finish estimate shape", {"watch_at": None, "due": None,
         "told_finish": "2026-12-25T16:15:00-05:00"}, T1615, False),
        ("garbage watch_at falls to due, named", {"watch_at": "soon",
         "due": "2026-12-25T16:30:00-05:00"},
         drift_check.parse_t("2026-12-25T16:30:00-05:00"), True),
        ("all times garbage", {"watch_at": "soon", "due": [], "told_finish": {}}, None, True)]:
    h = fb([item(**kw)])
    check(f"time {name}", (h["next"]["at"] if h["next"] else None) == want_t
          and bool(h["problem"]) == problem)
# huge ints in problem text: named by size/type, never ValueError (digit limit)
for name, fn in [
        ("next_watchable at 10**5000", lambda: H({"deliverables":
            {"next_watchable": {"what": "x", "at": 10**5000}}})),
        ("next_watchable at -(10**5000)", lambda: H({"deliverables":
            {"next_watchable": {"what": "x", "at": -(10**5000)}}})),
        ]:
    try:
        h = fn()
        check(f"huge-int {name} named, no crash", bool(h["problem"]))
    except Exception as e:
        check(f"huge-int {name} named, no crash (raised {type(e).__name__})", False)
# id/watch_at huge ints cannot arrive through promises.json (json int parsing
# hits the same digit limit): the label helper is proven directly, and a raw
# file carrying a 5000-digit number reads as named-unreadable, never a crash
check("_safe_label huge int by size", c._safe_label(10**5000).startswith("int(")
      and c._safe_label(-(10**5000)).startswith("int(")
      and c._safe_label("x" * 500) == repr("x" * 500)[:40])
_f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
_f.write('{"items": [{"id": 1' + "0" * 5000 + ', "watchable": true, "status": "open",'
         ' "what": "x", "watch_at": "2026-12-25T16:15:00-05:00"}]}')
_f.close()
h = c.headline({}, promises_path=_f.name)
check("promises file 5000-digit number named unreadable",
      h["next"] is None and "unreadable" in h["problem"])
os.unlink(_f.name)
# ---- SYS-HEADLINE-FAULT: closed watchable promise closes silently ----
# Known-bad (17:08 dashboard): superseded P-1328-U2-FULL printed
# "FAULT: watchable item ... status 'superseded' is not open, skipped"
# beside a correct "none scheduled". A closed item is history, not a
# fault; FAULT stays for an open watchable item with broken shape, and
# an open (even overdue) watchable item is shown, never hidden.
def strip_of(h):
    return c.lines(dict(render={"done": 0, "total": 0}, live=False,
                        constraint="Blender slot", busy_pct=0, headline=h,
                        wip=0, wip_cap=6, ready=[], daily=None,
                        daily_age_min=None, focus=None, samples=0))[0]
_closed = item(id="P-1328-U2-FULL", status="superseded",
               what="Unit 2 full-quality version around 6:00 PM",
               watch_at="2026-12-25T18:00:00-05:00")
h = fb([_closed])
check("superseded watchable alone: none scheduled, no FAULT",
      h["next"] is None and not h["problem"]
      and "next to watch: none scheduled" in strip_of(h)
      and "FAULT" not in strip_of(h))
for st in ("done", "closed", "superseded", "cancelled"):
    h = fb([item(status=st, what=None, watch_at="soon")])  # broken shape, but closed
    check(f"closed status={st} with broken what/time still silent",
          h["next"] is None and not h["problem"])
h = fb([_closed, item(what="Unit 3 chunk 1 draft")])
check("superseded beside open: open shown, no FAULT",
      h["next"] and h["next"]["what"] == "Unit 3 chunk 1 draft"
      and not h["problem"] and "FAULT" not in strip_of(h))
h = fb([item(what="Late preview", watch_at="2026-12-25T16:15:00-05:00")])
check("open overdue watchable shown, not hidden, no FAULT",
      h["next"] and h["next"]["what"] == "Late preview" and not h["problem"])
for name, kw in (("what missing", {"what": None}),
                 ("time garbage", {"watch_at": "soon"}),
                 ("status missing", {"status": MISSING})):
    p = item(**{k: v for k, v in kw.items() if k != "status"})
    if kw.get("status") is MISSING:
        p.pop("status", None)
    h = fb([p])
    check(f"open watchable broken shape ({name}) still FAULT",
          h["next"] is None and bool(h["problem"]) and "FAULT:" in strip_of(h))

# live proof: register minus next_watchable falls back to the earliest open
# watchable item in live promises.json, whatever its kind
live_reg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs.json")))
live_reg.get("deliverables", {}).pop("next_watchable", None)
live_items = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "promises.json")))["items"]
want_live = min(((drift_check.parse_t(p.get("watch_at") or p.get("due")
                                       or p.get("told_finish")), p["what"])
                 for p in live_items if p.get("watchable") is True
                 and str(p.get("status", "")).strip().lower() == "open"), default=None)
h = c.headline(live_reg)
check("live fallback names earliest open watchable (kind ignored)",
      (h["next"] is None and want_live is None)
      or (want_live and h["next"]["what"] == want_live[1] and h["next"]["at"] == want_live[0]))
print("live fallback next:", h["next"], "problem:", h["problem"])

# known-bad catalogue: exact-output check on the headline consumption
from known_bad_shapes import assert_all_fail
BASE = {"deliverables": {"locked_units": ["U1"],
        "next_watchable": {"what": "Unit 2 preview", "at": AT}}}
WANT = {"locked": 1, "of": 14, "next": {"what": "Unit 2 preview", "at": float(AT)}, "problem": None}
_eq = "headline counts locked entries; entry content is drift_check._locked_units' domain"
_xk = "unknown extra keys are not consumed by the headline"
try:
    rep = assert_all_fail(lambda reg: c.headline(reg, promises_path=pempty) == WANT, BASE,
        allow_surviving={
            ("proof_not_content_bound", "deliverables.locked_units.0 data mutated, proof untouched"): _eq,
            ("enum_and_spelling", "deliverables.locked_units.0 string -> 'FOO'"): _eq,
            ("enum_and_spelling", "deliverables.locked_units.0 string -> ' U1 '"): _eq,
            ("enum_and_spelling", "deliverables.locked_units.0 string -> 'U1+x'"): _eq,
            ("enum_and_spelling", "deliverables.locked_units.0 non-ASCII digit suffix"): _eq,
            ("identity_swap_count_preserving", "deliverables.locked_units reference 0 -> NOPE"): _eq,
            ("malformed_mixed_entries", "deliverables.locked_units padded string entry 0"): _eq,
            ("set_equality_both_ways", "<root> extra entry invented"): _xk,
            ("set_equality_both_ways", "deliverables extra entry invented"): _xk,
            ("set_equality_both_ways", "deliverables.next_watchable extra entry invented"): _xk},
        # not-applicable reasons: no evidence field / name map / paired sides /
        # span / matrix / geometry in headline input; ISO times + containers
        # enumerated in the table above
        allow_not_applicable=["declared_evidence_skipped", "duplicate_keep_last",
            "one_side_only", "boundary_and_span", "timestamp_value",
            "matrix_improper", "wrong_container", "extent_vs_origin"])
    _mut = sum(v["mutants"] for v in rep.values())
    check(f"known-bad catalogue assert_all_fail ({_mut} mutants)", True)
except AssertionError as e:
    check(f"known-bad catalogue assert_all_fail: {e}", False)
# known-bad catalogue on the fallback itself: exact headline from a mutated
# promises container holding only the fields the fallback consumes (kind/id
# are not read -- kind invariance enumerated above)
FB_BASE = {"items": [{"what": "Unit 2 preview",
                      "watch_at": "2026-12-25T16:15:00-05:00",
                      "status": "open", "watchable": True}]}
FB_WANT = {"locked": 0, "of": 14,
           "next": {"what": "Unit 2 preview", "at": T1615}, "problem": None}
_fb_path = write([])
def _fb_check(container):
    with open(_fb_path, "w") as f:
        json.dump(container, f)
    return c.headline({}, promises_path=_fb_path) == FB_WANT
_norm = "status/time spellings normalised by design (drift_check _norm_word/parse_t)"
try:
    rep = assert_all_fail(_fb_check, FB_BASE,
        allow_surviving={
            ("enum_and_spelling", "items.0.watch_at string -> ' 2026-12-25T16:15:00-05:00 '"): _norm,
            ("enum_and_spelling", "items.0.status string -> 'OPEN'"): _norm,
            ("enum_and_spelling", "items.0.status string -> ' open '"): _norm,
            ("set_equality_both_ways", "<root> extra entry invented"): _xk,
            ("set_equality_both_ways", "items extra entry invented"): _xk,
            ("set_equality_both_ways", "items.0 extra entry invented"): _xk},
        # not-applicable: single item, no numeric/matrix/geometry/span fields
        allow_not_applicable=["duplicate_keep_last", "bool_fraction_as_int",
            "nonfinite_value", "one_side_only", "identity_swap_count_preserving",
            "boundary_and_span", "matrix_improper", "tolerance_perturbation",
            "wrong_container", "extent_vs_origin"])
    _mut = sum(v["mutants"] for v in rep.values())
    check(f"known-bad catalogue fallback assert_all_fail ({_mut} mutants)", True)
except AssertionError as e:
    check(f"known-bad catalogue fallback assert_all_fail: {e}", False)
os.unlink(_fb_path)
os.unlink(pempty)

for p in (p1, p2, p3): os.unlink(p)
print(f"{sum(R)}/{len(R)} PASS" if all(R) else f"FAIL {R.count(False)} of {len(R)}")
sys.exit(0 if all(R) else 1)
