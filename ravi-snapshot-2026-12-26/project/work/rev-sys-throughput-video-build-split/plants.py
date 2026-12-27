"""Reviewer plants the builder did not contain + live type census."""
import collections, copy, json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus, throughput as T
from drift_check import parse_t
fails=[]
def chk(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: fails.append(m)
reg=json.load(open(os.path.join(OPS,"jobs.json")))
kind={j["id"]:focus.job_kind(j,reg) for j in reg["jobs"]}
vid=[j for j in reg["jobs"] if kind[j["id"]]=="video"]
claimed={"build","research","review"}
outside=[j for j in vid if j.get("type") not in claimed]
print("census video-kind",len(vid),"claimed",sorted(claimed))
for t,n in sorted(collections.Counter(repr(j.get("type")) for j in vid).items()): print("video type",t,n)
print("count_outside",len(outside),"distinct_outside",len({repr(j.get('type')) for j in outside}))
PREV=[dict(video_per_h=10.0,video_done=20,lead_med_min=6.8,vs_prev="flat_or_worse")]
def cur(bt,**kw):
    w=dict(video_per_h=26.98,video_done=sum(v for v in bt.values() if isinstance(v,(int,float)) and not isinstance(v,bool)),
           lead_med_min=6.2,first_round_n=0,bottleneck="x",video_done_by_type=dict(bt),
           video_build_done=bt.get("build",0),video_build_per_h=1.0)
    w.update(kw); return w
# unseen type spellings in compute: builds / build+review / other itself
def job(i,typ): return {"id":f"U3-P{i}","unit":"U3","kind":"video","type":typ,"status":"done",
  "started_at":"2026-12-26T10:00:00-05:00","finished_at":"2026-12-26T10:10:00-05:00"}
types=["builds","build+review","other","build\x00","research "]
r={"focus":{"allowed_units":["U3"]},"requests":[],"jobs":[job(i,t) for i,t in enumerate(types)]}
m=T.compute(r,parse_t("2026-12-26T09:39:00-05:00"),parse_t("2026-12-26T11:39:00-05:00"))
chk(m["video_done"]==5 and m["video_done_by_type"]=={"build":0,"research":0,"review":0,"other":5},
    f"unseen builds/build+review/other/NUL/padded-research all other: {m['video_done_by_type']}")
# hostile bt values builder did not plant
for tag,bt,kw in [("bt bool",{"build":True,"research":27,"review":26,"other":0},{}),
  ("bt float half",{"build":0.5,"research":27,"review":26,"other":0},{"video_build_done":0.5,"video_done":53.5}),
  ("bt negative",{"build":0,"research":60,"review":-6,"other":0},{"video_done":54}),
  ("build_done only, no bt",{"build":0,"research":27,"review":27,"other":0},{"video_done_by_type":None}),
  ("bt only, no build_done",{"build":0,"research":27,"review":27,"other":0},{"video_build_done":None})]:
    w=cur(bt,**kw)
    if tag=="build_done only, no bt": del w["video_done_by_type"]
    if tag=="bt only, no build_done": del w["video_build_done"]
    c=T.judge(w,copy.deepcopy(PREV))
    chk(c["verdict"]!="improving" and "video_build_done" in c["verdict_unmeasured"],
        f"hostile {tag} fails closed: {c['verdict']} {c['verdict_unmeasured']}")
# historical window, neither split field: readable, verdict logic as before
w=dict(video_per_h=26.98,video_done=54,lead_med_min=6.2,first_round_n=0,bottleneck="x")
c=T.judge(w,copy.deepcopy(PREV))
chk(c["verdict"]=="improving" and not any("audit" in x for x in c["verdict_reasons"]),
    f"historical no-split window unchanged: {c['verdict']} {c['verdict_reasons']}")
# per_h hostile beside a real build: observe (judge does not read per_h)
w=cur({"build":5,"research":27,"review":22,"other":0},video_build_per_h=float("nan"))
c=T.judge(w,copy.deepcopy(PREV))
print("OBSERVE per_h NaN build-bearing:",c["verdict"],c["verdict_unmeasured"])
# line() with malformed bt shapes: observe
base=dict(window_start=0,window_end=7200,video_done=54,video_per_h=26.98,lead_med_min=6.2,
  fix_turn_med_min=None,unit_focus_to_render_min={"U1":97.0},defects_pre_hadi=0,defects_by_hadi=0,
  defects_untagged=0,rework=0,awaiting_review=0,system_job_min=0.0,verdict="flat_or_worse",
  verdict_reasons=[],verdict_unmeasured=[],first_round_right=0,first_round_n=0,bottleneck="x")
for tag,bt in [("bt list",[0,27,27,0]),("bt str values",{"build":"5","research":27,"review":22,"other":0})]:
    try:
        ln=T.line(dict(base,video_done_by_type=bt,video_build_per_h=float("nan")))
        print("OBSERVE line",tag,"->",ln[:130])
    except Exception as e:
        print("OBSERVE line",tag,"raises",type(e).__name__,e)
print("plants","ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
