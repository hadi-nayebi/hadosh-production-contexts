"""Probe: audit/review-only window never improving; build window unchanged;
unseen type counted in other; hostile split shapes fail closed by name."""
import copy, json, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import throughput as T  # noqa: E402
fails = []
def chk(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c: fails.append(msg)
PREV = [dict(video_per_h=10.0, video_done=20, lead_med_min=6.8, vs_prev="flat_or_worse")]
def cur(by_type, per_h=26.98, lead=6.2):
    done = sum(by_type.values())
    return dict(video_per_h=per_h, video_done=done, lead_med_min=lead,
                first_round_n=0, bottleneck="video lead time",
                video_done_by_type=dict(by_type),
                video_build_done=by_type.get("build", 0),
                video_build_per_h=round(by_type.get("build", 0) / 2, 2))
# known-bad shape: 27 research + 27 review, 0 builds
c = T.judge(cur({"build": 0, "research": 27, "review": 27, "other": 0}), copy.deepcopy(PREV))
chk(c["verdict"] != "improving" and any("audit/review-only" in r for r in c["verdict_reasons"]),
    f"audit/review-only named, not improving: {c['verdict']} {c['verdict_reasons']}")
# reference: same rates with builds -> improving, no reasons
c = T.judge(cur({"build": 20, "research": 17, "review": 17, "other": 0}), copy.deepcopy(PREV))
chk(c["verdict"] == "improving" and c["verdict_reasons"] == [],
    f"build-bearing window improving unchanged: {c['verdict']} {c['verdict_reasons']}")
# one build is enough (boundary)
c = T.judge(cur({"build": 1, "research": 27, "review": 26, "other": 0}), copy.deepcopy(PREV))
chk(c["verdict"] == "improving", f"1 build boundary improving: {c['verdict']} {c['verdict_reasons']}")
# empty window: not audit-only
c = T.judge(cur({"build": 0, "research": 0, "review": 0, "other": 0}, per_h=0.0), copy.deepcopy(PREV))
chk(not any("audit/review-only" in r for r in c["verdict_reasons"]),
    f"empty window not audit-only: {c['verdict_reasons']}")
# other-only (publish): no builds, named with counts, not improving
c = T.judge(cur({"build": 0, "research": 0, "review": 0, "other": 54}), copy.deepcopy(PREV))
chk(c["verdict"] != "improving" and any("0 video builds" in r for r in c["verdict_reasons"]),
    f"other-only no-build named: {c['verdict']} {c['verdict_reasons']}")
# hostile split shapes fail closed, named unmeasured
for tag, mut in [("build str", {"video_build_done": "0"}), ("build bool", {"video_build_done": True}),
                 ("build NaN", {"video_build_done": float("nan")}),
                 ("build>done", {"video_build_done": 99}),
                 ("split sum!=done", {"video_done_by_type": {"build": 5, "research": 27, "review": 27, "other": 0}}),
                 ("split not dict", {"video_done_by_type": [0, 27, 27, 0]}),
                 ("split missing key", {"video_done_by_type": {"build": 0, "research": 27, "review": 27}}),
                 ("split extra key", {"video_done_by_type": {"build": 0, "research": 27, "review": 27, "other": 0, "ops": 0}}),
                 ("build huge", {"video_build_done": 10 ** 400})]:
    w = cur({"build": 0, "research": 27, "review": 27, "other": 0}); w.update(mut)
    c = T.judge(w, copy.deepcopy(PREV))
    chk(c["verdict"] != "improving" and "video_build_done" in c["verdict_unmeasured"],
        f"hostile {tag} fails closed: {c['verdict']} {c['verdict_unmeasured']}")
# compute(): unseen/padded/case type spellings land in other, never dropped
def job(i, typ):
    return {"id": f"U3-J{i}", "unit": "U3", "kind": "video", "type": typ, "status": "done",
            "started_at": "2026-12-26T10:00:00-05:00", "finished_at": "2026-12-26T10:10:00-05:00"}
types = ["build", "research", "review", "ops", "publish", "research+build", "Build", " build", None, 7, ["build"], {"t": "build"}]
reg = {"focus": {"allowed_units": ["U3"]}, "requests": [], "jobs": [job(i, t) for i, t in enumerate(types)]}
from drift_check import parse_t
m = T.compute(reg, parse_t("2026-12-26T09:39:00-05:00"), parse_t("2026-12-26T11:39:00-05:00"))
chk(m["video_done"] == 12 and m["video_done_by_type"] == {"build": 1, "research": 1, "review": 1, "other": 9}
    and m["video_build_done"] == 1 and m["video_build_per_h"] == 0.5,
    f"compute split sums, unseen in other: {m['video_done']} {m.get('video_done_by_type')} {m.get('video_build_per_h')}")
# line() carries the split
w = cur({"build": 0, "research": 27, "review": 27, "other": 0})
w.update(window_start=0, window_end=7200, fix_turn_med_min=None, unit_focus_to_render_min={"U1": 97.0},
         defects_pre_hadi=0, defects_by_hadi=0, rework=0, system_job_min=0.0, verdict="flat_or_worse",
         verdict_reasons=["audit/review-only"], verdict_unmeasured=[])
ln = T.line(w)
chk("build 0" in ln and "research 27" in ln and "review 27" in ln, f"line carries split: {ln[:160]}")
print("probe", "ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
