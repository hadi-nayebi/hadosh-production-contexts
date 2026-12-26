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

for p in (p1, p2, p3): os.unlink(p)
print(f"{sum(R)}/{len(R)} PASS" if all(R) else f"FAIL {R.count(False)} of {len(R)}")
sys.exit(0 if all(R) else 1)
