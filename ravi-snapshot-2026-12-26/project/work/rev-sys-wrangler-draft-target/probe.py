import json, os, sys, tempfile, time
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops/roles"))
import render_wrangler as rw

def chunk(root, unit, cid, start=1, end=7, step=3, frames=None, size=5000, checks="PASS", mt=None):
    d = os.path.join(root, unit, cid); os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "manifest.json")
    json.dump({"unit": unit, "chunk": cid, "start": start, "end": end, "step": step}, open(mp, "w"))
    grid = rw._draft_grid(start, end, step)
    for f in (grid if frames is None else frames):
        open(os.path.join(d, f"f_{f:04d}.png"), "wb").write(b"x" * size)
    if checks is not None:
        json.dump({"checks": {k: {"verdict": checks} for k in
                   ("draft-frames", "every-frame-compare", "unit-gate")}},
                  open(os.path.join(d, "film-checks.json"), "w"))
    if mt: os.utime(mp, (mt, mt))
    return d

now = time.time(); R = []
def case(name, fn, expect):
    with tempfile.TemporaryDirectory() as root:
        fn(root)
        a = rw.draft_activity(root)
        cond, summ = rw._draft_conditions(now, False, a)
        got = (a.get("state"), sorted(k.split(":")[0] for k in cond), summ.get("state"))
        ok = got == expect
        R.append(ok); print(("PASS" if ok else "FAIL"), name, "got", got, "want", expect)

# placeholder frames: full grid of 0-byte and 1000-byte files is NOT complete
case("0-byte grid", lambda r: chunk(r, "u3", "c01", size=0), ("drawing", ["draft_unfinished_idle"], "drawing_idle"))
case("1000-byte grid", lambda r: chunk(r, "u3", "c01", size=1000), ("drawing", ["draft_unfinished_idle"], "drawing_idle"))
case("1001-byte grid", lambda r: chunk(r, "u3", "c01", size=1001), ("complete", ["draft_finished"], "finished"))
# stale checks: manifest rewritten (redraw prep) but old frames+checks still on disk
def stale(r):
    d = chunk(r, "u3", "c03", mt=now - 10)
    old = now - 3600
    for f in os.listdir(d):
        if f != "manifest.json": os.utime(os.path.join(d, f), (old, old))
case("stale checks+frames, new manifest", stale, ("complete", ["draft_finished"], "finished"))  # named limit
# partial checks: only draft-frames recorded PASS, compare/gate absent
def partial(r):
    d = chunk(r, "u3", "c01", checks=None)
    json.dump({"checks": {"draft-frames": {"verdict": "PASS"}}}, open(os.path.join(d, "film-checks.json"), "w"))
case("partial checks dict", partial, ("complete", ["draft_finished"], "finished"))  # probe: reads finished
# older unfinished behind newer finished: only newest judged (named limit)
def older(r):
    chunk(r, "u3", "c01", frames=[1], checks=None, mt=now - 7200)
    chunk(r, "u3", "c02", mt=now - 60)
case("older unfinished behind newer", older, ("complete", ["draft_finished"], "finished"))
# hostile shapes
def hostile(name, manifest_text, checks_obj=None):
    def fn(r):
        d = os.path.join(r, "u3", "c01"); os.makedirs(d)
        open(os.path.join(d, "manifest.json"), "w").write(manifest_text)
        if checks_obj is not None:
            json.dump(checks_obj, open(os.path.join(d, "film-checks.json"), "w"))
    case(name, fn, ("unreadable", ["draft_unreadable"], "unreadable"))
hostile("manifest NaN start", '{"unit":"u3","chunk":"c01","start":NaN,"end":7,"step":3}')
hostile("manifest bool start", '{"unit":"u3","chunk":"c01","start":true,"end":7,"step":3}')
hostile("manifest list start", '{"unit":"u3","chunk":"c01","start":[1],"end":7,"step":3}')
hostile("manifest huge end", '{"unit":"u3","chunk":"c01","start":1,"end":999999999,"step":1}')
hostile("manifest end<start", '{"unit":"u3","chunk":"c01","start":7,"end":1,"step":3}')
def badchecks(r):
    d = chunk(r, "u3", "c01", checks=None)
    json.dump({"checks": {"draft-frames": {"verdict": ["PASS"]}, "unit-gate": "PASS"}},
              open(os.path.join(d, "film-checks.json"), "w"))
case("unhashable verdict", badchecks, ("complete", ["draft_checks_failed"], "checks_failed"))
def listchecks(r):
    d = chunk(r, "u3", "c01", checks=None)
    json.dump([{"verdict": "PASS"}], open(os.path.join(d, "film-checks.json"), "w"))
case("checks is list", listchecks, ("complete", ["draft_checks_failed"], "checks_failed"))
print(f"{sum(R)}/{len(R)} as expected")
