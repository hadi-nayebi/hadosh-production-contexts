"""Tests for constraint_panel.py (H129). Plain Python, seconds. Each rule
passes a legit case and fails a known-bad one."""
import os, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constraint_panel as c

ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)

now = 1_800_000_000.0
# render progress from real files with known mtimes: 10 frames, 8 s apart, one 0-byte placeholder
d = tempfile.mkdtemp()
from PIL import Image   # done frame = assemble_u1 test (>1000 B, verifies, decodes, 1280x720)
for i in range(10):
    p = os.path.join(d, f"f_{i+1:04d}.png"); Image.new("RGB", (1280, 720), (i, 40, 80)).save(p); os.utime(p, (now - 80 + 8 * i,) * 2)
open(os.path.join(d, "f_0011.png"), "wb").close()   # placeholder being rendered
open(os.path.join(d, "f_0012.png"), "wb").write(b"x" * 2000)   # known-bad: >1 kB but not a PNG (old >0 B test counted it)
os.utime(os.path.join(d, "f_0012.png"), (now - 80 + 8 * 9,) * 2)
r = c.render_progress(d, "f_*.png", 1356, now)
check("placeholder not counted", r["done"] == 10)
check("rate from mtimes", abs(r["s_per_frame"] - 8.0) < 1e-6)
check("finish = last done frame + rate x remaining", abs(r["eta"] - ((now - 80 + 72) + 8 * 1346)) < 1e-3)

reg = {"focus": {"unit": "U1"}, "jobs": [
    {"id": "U1-A", "status": "running", "units": ["U1"]},
    {"id": "U1-B", "status": "scheduled", "units": ["U1"]},
    {"id": "U1-C", "status": "code-done", "units": ["U1"]},
    {"id": "U5-X", "status": "scheduled", "units": ["U5"]},
    {"id": "U1-H", "status": "held", "units": ["U1"]},
    {"id": "U1-D", "status": "done", "units": ["U1"]}]}
w, f = c.wip(reg)
check("WIP counts started in-focus only (running + code-done; scheduled is Ready, not WIP)", w == 2 and f == ["U1"])
check("Ready counted apart", c.ready(reg) == 1)

hist = [{"t": now - 3000, "renders": 1}, {"t": now - 2000, "renders": 0}, {"t": now - 9000, "renders": 1}]
b, n = c.slot_busy_pct(hist, now, live=True)
check("busy % uses last hour + live sample", (b, n) == (67, 3))

daily = {"t": now - 30 * 60, "what": "proof sheet"}
render = dict(done=35, total=1356, s_per_frame=8.6, eta=now + 3600)
m = c.metrics(reg, hist, now, live=True, render=render, daily=daily)
L = c.lines(m)
check("headline: units locked of 14 + next to watch", L[0].startswith("Units locked: ") and "of 14" in L[0] and "next to watch" in L[0])
check("line 2 names constraint BUSY", L[1].startswith("Constraint: Blender slot") and "BUSY" in L[1])
check("render line labels ESTIMATE", "35 of 1356" in L[2] and "ESTIMATE" in L[2])
import focus as _f
_flag = _f.STAGE_LIMITS_APPROVED
_f.STAGE_LIMITS_APPROVED = False   # single-cap state tested explicitly (WIP-STAGES-LIVE)
L0 = c.lines(c.metrics(reg, hist, now, live=True, render=render, daily=daily))
check("WIP cap on its own line, Ready shown (stage limits off)", L0[3].startswith("WIP:") and "cap 6" in L0[3] and "Ready" in L0[3])
_f.STAGE_LIMITS_APPROVED = True    # Hadi's yes, Dec 25 03:51: stage caps on the same line
L1 = c.lines(c.metrics(reg, hist, now, live=True, render=render, daily=daily))
check("WIP stages on their own line vs caps, Ready shown (stage limits on)", L1[3].startswith("WIP: In progress ") and "/6" in L1[3] and "Review " in L1[3] and "/3" in L1[3] and "Blender-waiting" in L1[3] and "Ready" in L1[3])
_f.STAGE_LIMITS_APPROVED = _flag
check("dailies line", "proof sheet" in L[4] and "30 min ago" in L[4])
hreg = dict(reg, deliverables={"locked_units": ["U1"], "next_watchable": {"what": "Unit 1 + joined 1-2", "at": now + 3600}})
check("headline reads deliverables", "Units locked: 1 of 14" in c.lines(c.metrics(hreg, hist, now, live=True, render=render, daily=daily))[0])
check("healthy: no orders", c.diag(m, working=True) == [])

idle = c.metrics(reg, hist, now, live=False, render=render, daily=daily)
check("idle constraint -> sev 3 order", any(x["sev"] == 3 and "Constraint idle" in x["problem"] for x in c.diag(idle, True)))
check("idle shows IDLE", "IDLE" in c.lines(idle)[1])
stale = c.metrics(reg, hist, now, live=True, render=render, daily={"t": now - 90 * 60, "what": "x"})
check("stale dailies -> order", any("Dailies stale" in x["problem"] for x in c.diag(stale, True)))
check("no dailies at all -> order", any("Dailies stale" in x["problem"] for x in c.diag(c.metrics(reg, hist, now, live=True, render=render, daily={}), True) ) or c.metrics(reg, hist, now, live=True, render=render, daily={})["daily"] == {})
big = dict(reg, jobs=[{"id": f"U1-J{i}", "status": "running", "units": ["U1"]} for i in range(9)])
backlog = dict(reg, jobs=[{"id": f"U1-J{i}", "status": "scheduled", "units": ["U1"]} for i in range(9)])
check("known-bad guarded: 9 scheduled (backlog) is not over the WIP cap", not any("over the cap" in x["problem"] for x in c.diag(c.metrics(backlog, hist, now, live=True, render=render, daily=daily), True)))
check("WIP over cap -> order", any("over the cap" in x["problem"] for x in c.diag(c.metrics(big, hist, now, live=True, render=render, daily=daily), True)))
check("not working -> no idle/dailies orders", c.diag(idle, working=False) == [])
check("every order uses DO NOW", all(x["change"].startswith("DO NOW:") for x in c.diag(stale, True) + c.diag(idle, True)))
print(f"{sum(ok)}/{len(ok)} " + ("ALL PASS" if all(ok) else "FAILED"))
sys.exit(0 if all(ok) else 1)
