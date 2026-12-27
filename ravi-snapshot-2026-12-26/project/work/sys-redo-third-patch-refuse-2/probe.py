"""Known-bad probe for SYS-REDO-THIRD-PATCH-REFUSE-2 (drift closure).

Reviewer plants P1-P3 (REV-SYS-REDO-THIRD-PATCH-REFUSE) are closed or
decided history and must NOT cap for drift; P4 and the true chains must
still cap. Closure must never licence a new patch: registering/launching
a further entry into any 2-shortcut chain without its own decision is
still refused. Hostile closure shapes fail closed (still capped).
Run from PROJ: python3 work/sys-redo-third-patch-refuse-2/probe.py
"""
import os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import redo_chain as R
import drift_check as D

ok = True
def chk(c, msg):
    global ok
    print(("PASS " if c else "FAIL ") + msg)
    ok &= bool(c)

def J(i, **kw):
    d = {"id": i, "status": "superseded", "type": "build"}
    d.update(kw)
    return d

NOTE = "two rejected rounds; redesign removes the named cause entirely"
def capped(reg):
    return sorted(R.capped_chains(reg))
def drift_subjects(reg):
    return [f.get("subject") for f in D.r_redo_chain({"reg": {"jobs": reg}})]

# P1: same-family -REDESIGN suffix, done right way (SYS-CI shape)
p1 = [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", superseded_by="X-REDESIGN"),
      J("X-REDESIGN", status="done", method_verdict="right way")]
chk(capped(p1) == [] and drift_subjects(p1) == [],
    f"P1 redesign-suffix closed right way: not capped {capped(p1)}")
# P2: new-base redesign, redesign_of back-pointer, done right (KIT shape)
p2 = [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", superseded_by="Y"),
      J("Y", status="done", method_verdict="right way",
        redesign_of="X (2 rejected rounds; change 4)")]
chk(capped(p2) == [] and drift_subjects(p2) == [],
    f"P2 new-base redesign closed right way: not capped {capped(p2)}")
# P3: decision on round 2 naming round 3, round 3 superseded (DASH shape)
p3 = [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", rescope_decision=NOTE),
      J("X-3", superseded_by="Y"),
      J("Y", status="done", method_verdict="shortcut")]
chk(capped(p3) == [] and drift_subjects(p3) == [],
    f"P3 decision-on-older + latest superseded: not capped {capped(p3)}")
# plain supersession by a done right-way successor, no redesign marker
plain = [J("X", method_verdict="shortcut"),
         J("X-2", method_verdict="shortcut", superseded_by="Y"),
         J("Y", status="done", method_verdict="right way")]
chk(capped(plain) == [], f"plain done right-way successor: not capped {capped(plain)}")
# decision + superseded, successor still running (redesign in flight)
inflight = [J("X", method_verdict="shortcut"),
            J("X-2", method_verdict="shortcut", redesign_decision=NOTE),
            J("X-3", superseded_by="Y"), J("Y", status="running")]
chk(capped(inflight) == [],
    f"decision + superseded, successor running: not capped {capped(inflight)}")

# P4: true unresolved, held round 3, no decision (CHUNK-MAP shape)
p4 = [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut"),
      J("X-3", status="held")]
chk(capped(p4) == ["X"] and drift_subjects(p4) == ["X"],
    f"P4 held round3 no decision: capped {capped(p4)}")
chk(bool(R.launch_problems(p4, [dict(j, status="running") if j["id"] == "X-3"
                                else j for j in p4])),
    "P4 launch refused")
# true chain end: done shortcut, no decision/closure (SKILL-CHECKS shape)
skill = [J("X", method_verdict="shortcut"),
         J("X-2", status="done", method_verdict="shortcut")]
chk(capped(skill) == ["X"], f"done shortcut chain end: capped {capped(skill)}")

# closure never licences a new patch (guard unchanged on P1/P2/P3 bases)
for name, reg, entry in [
        ("P1", p1, J("X-3", status="scheduled")),
        ("P2", p2, J("X-3", status="scheduled")),
        ("P3", p3, J("X-4", status="scheduled"))]:
    chk(bool(R.new_redo_problems(reg, reg + [entry])),
        f"{name} closure does not licence registering {entry['id']} without decision")
    chk(not R.new_redo_problems(
        reg, reg + [dict(entry, rescope_decision=NOTE)]),
        f"{name} entry carrying its own decision: allowed")
launch_reg = p1 + [J("X-3", status="held")]
chk(bool(R.launch_problems(launch_reg, [dict(j, status="running")
                                        if j["id"] == "X-3" else j
                                        for j in launch_reg])),
    "P1 closure does not licence launching held X-3 without decision")

# hostile closure shapes: fail closed, still capped
hostile = [
    ("successor dangling", [J("X", method_verdict="shortcut"),
     J("X-2", method_verdict="shortcut", superseded_by="NOPE")]),
    ("successor not done", [J("X", method_verdict="shortcut"),
     J("X-2", method_verdict="shortcut", superseded_by="Y"),
     J("Y", status="running", method_verdict="right way")]),
    ("successor done shortcut, no decision",
     [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", superseded_by="Y"),
      J("Y", status="done", method_verdict="shortcut")]),
    ("successor done mixed", [J("X", method_verdict="shortcut"),
     J("X-2", method_verdict="shortcut", superseded_by="Y"),
     J("Y", status="done", method_verdict="mixed: 1 right way, 1 shortcut")]),
    ("superseded_by list", [J("X", method_verdict="shortcut"),
     J("X-2", method_verdict="shortcut", superseded_by=["Y"]),
     J("Y", status="done", method_verdict="right way")]),
    ("latest held, superseded_by set", [J("X", method_verdict="shortcut"),
     J("X-2", status="held", method_verdict="shortcut", superseded_by="Y"),
     J("Y", status="done", method_verdict="right way")]),
    ("successor same numeric base", [J("X", status="done",
     method_verdict="right way"),
     J("X-2", method_verdict="shortcut"), J("X-3", method_verdict="shortcut",
     superseded_by="X")]),
    ("successor is review-of-other", [J("X", method_verdict="shortcut"),
     J("X-2", method_verdict="shortcut", superseded_by="REV-X-2"),
     J("REV-X-2", status="done", type="review", method_verdict="right way",
       reviews=["X-2"])]),
    ("decision older, superseded_by dangling",
     [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", rescope_decision=NOTE),
      J("X-3", superseded_by="NOPE")]),
    ("decision older, latest done not superseded",
     [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", rescope_decision=NOTE),
      J("X-3", status="done", method_verdict="shortcut",
        superseded_by="Y"), J("Y", status="done", method_verdict="shortcut")]),
    ("redesign_of alone, no superseded_by",
     [J("X", method_verdict="shortcut"), J("X-2", method_verdict="shortcut"),
      J("Y", status="done", method_verdict="right way", redesign_of="X")]),
    ("decision older, latest superseded, no successor named",
     [J("X", method_verdict="shortcut"),
      J("X-2", method_verdict="shortcut", rescope_decision=NOTE),
      J("X-3")]),
]
for label, reg in hostile:
    chk(capped(reg) == ["X"], f"hostile {label}: still capped {capped(reg)}")

print("ALL PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
