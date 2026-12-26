import sys, os
OPS=os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0,OPS)
import throughput as T, drift_check as D
# throughput cut order: judge knows past windows, not current running counts
cur=dict(video_per_h=1.0, lead_med_min=10.0, system_job_min=50.0, bottleneck="review",
         awaiting_review=3)
hist=[dict(video_per_h=2.0, lead_med_min=5.0, vs_prev="flat_or_worse", system_job_min=40.0)]
out=T.judge(dict(cur), hist)
print("THROUGHPUT verdict", out.get("verdict"))
print("THROUGHPUT order", out.get("order"))
# wrapper: recurring finding embeds instance order only
res={"findings":[dict(rule="MIN3", evidence="x", severity="drift",
      order="DO NOW: Ravi launch reviews for the code-done jobs (A) before any new build. Done when awaiting review is at or under 3.")]}
ctx={"state":{"findings":{},"last_run_t":100},"now":200}
# first run registers, second consecutive wraps
D.track(res,ctx); ctx["state"]={"findings":ctx["_next"]["findings"],"last_run_t":200}; ctx["now"]=300; ctx.pop("_next",None)
res2={"findings":[dict(rule="MIN3", evidence="x", severity="drift",
      order="DO NOW: Ravi launch reviews for the code-done jobs (A) before any new build. Done when awaiting review is at or under 3.")]}
D.track(res2,ctx)
print("WRAPPER order", res2["findings"][0]["order"])
