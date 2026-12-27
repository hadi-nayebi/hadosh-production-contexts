"""Census: every type spelling on video-kind jobs + the 09:39-11:39 done set."""
import collections, json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus, throughput as T  # noqa: E402
reg = json.load(open(os.path.join(OPS, "jobs.json")))
kind = {j["id"]: focus.job_kind(j, reg) for j in reg["jobs"]}
vid = [j for j in reg["jobs"] if kind[j["id"]] == "video"]
print("source jobs", len(reg["jobs"]), "video-kind", len(vid))
for t, n in sorted(collections.Counter(repr(j.get("type")) for j in vid).items()):
    print("video type", t, n)
hist = T.read_series()
last = [w for w in hist if w.get("video_done") == 54 and w.get("video_per_h") == 26.98][-1]
vfin = [j for j in vid if j.get("status") == "done" and T.t_finish(j)
        and last["window_start"] < T.t_finish(j) <= last["window_end"]]
print("window video_done", len(vfin))
for t, n in sorted(collections.Counter(repr(j.get("type")) for j in vfin).items()):
    print("window type", t, n)
cur = T.compute(reg, last["window_start"], last["window_end"])
print("replay video_done", cur["video_done"], "video_per_h", cur["video_per_h"],
      "by_type", cur.get("video_done_by_type"), "build_done", cur.get("video_build_done"),
      "build_per_h", cur.get("video_build_per_h"))
j = T.judge(dict(cur), hist[:hist.index(last)])
print("replay verdict", j["verdict"], "reasons", j["verdict_reasons"])
