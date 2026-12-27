#!/usr/bin/env python3
"""Reviewer plants beyond builder probe. Run from OPS:
python3 /home/hatch/workspace/projects/section-zero-blender/work/rev-sys-fix-turn-legacy-verdict-2/plants.py"""
import sys, json, collections, math, os
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import throughput as T
ok=True
def chk(c,label):
    global ok; print(("PASS " if c else "FAIL ")+label); ok=ok and bool(c)
FT0=T.parse_t("2026-12-25T00:00:00-05:00"); FT1=T.parse_t("2026-12-28T00:00:00-05:00")
def cell(verdict, reviewer=None, rev_fin="2026-12-25T06:30:00-05:00"):
    jobs=[dict(id="FIX-X",type="build",kind="video",unit="U3",status="done",redo_of="OLD",
               method_verdict=verdict,reviewed_by="REV-OWN",
               started_at="2026-12-25T06:00:00-05:00",finished_at="2026-12-25T06:10:00-05:00"),
          reviewer or dict(id="REV-OWN",type="review",kind="video",unit="U3",status="done",finished_at=rev_fin)]
    return T.compute({"requests":[],"jobs":jobs},FT0,FT1)
# unseen spellings / shapes
for v,exp in [("  RIGHT WAY  ",1),("rightway",1),("rightly done",1),
              ("Shortcut - evidence right",0),("mixed right way only",0),
              ("wrong, right later",0),("notright way",0),("xright way",0),
              (float('nan'),0),(b"right way",0),({"right way":1},0),
              ([["right way"]],0),(0,0),(False,0)]:
    c=cell(v); chk(c["fix_n"]==exp and c["fix_turn_excluded"]==[],
                   f"plant verdict {v!r} fix_n={c['fix_n']} exp={exp} excl={c['fix_turn_excluded']}")
# interaction: right verdict still excluded+named for legacy reviewer / >24h lag (round-1)
leg=dict(id="REV-LEGACY-X",type="review",kind="video",unit="U3",status="done",finished_at="2026-12-25T06:30:00-05:00")
# reviewed_by must point at it: rebuild manually
jobs=[dict(id="FIX-X",type="build",kind="video",unit="U3",status="done",redo_of="OLD",method_verdict="right way",
           reviewed_by="REV-LEGACY-X",started_at="2026-12-25T06:00:00-05:00",finished_at="2026-12-25T06:10:00-05:00"),leg]
c=T.compute({"requests":[],"jobs":jobs},FT0,FT1)
chk(c["fix_n"]==0 and c["fix_turn_excluded"]==["FIX-X"],f"right+legacy excluded+named {c['fix_n']} {c['fix_turn_excluded']}")
c=cell("right way",rev_fin="2026-12-26T06:10:01-05:00")
chk(c["fix_n"]==0 and c["fix_turn_excluded"]==["FIX-X"],f"right+24h1s excluded+named {c['fix_n']} {c['fix_turn_excluded']}")
c=cell("right way",rev_fin="2026-12-26T06:10:00-05:00")
chk(c["fix_n"]==1,f"right+exactly24h counted n={c['fix_n']}")
# live census: shapes, starts-right+shortcut, None-class verdicts, prefix variants
d=json.load(open(os.path.join(OPS,"jobs.json")))
vs=[j.get("method_verdict") for j in d["jobs"] if j.get("method_verdict") is not None]
print("INFO method_verdict types",dict(collections.Counter(type(v).__name__ for v in vs)))
sr=[v for v in vs if isinstance(v,str) and v.strip().lower().startswith("right") and "shortcut" in v.lower()]
print("INFO starts-right+contains-shortcut",len(sr),sr[:3])
none=[(j["id"],j.get("method_verdict")) for j in d["jobs"] if j.get("method_verdict") is not None and T._verdict_class(j.get("method_verdict")) is None]
print("INFO class-None verdicts",none)
pref=collections.Counter(v.strip().lower().split()[0] if isinstance(v,str) and v.strip() else repr(v) for v in vs if isinstance(v,str) and v.strip().lower().startswith("right"))
print("INFO right-prefix first tokens",dict(pref))
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
