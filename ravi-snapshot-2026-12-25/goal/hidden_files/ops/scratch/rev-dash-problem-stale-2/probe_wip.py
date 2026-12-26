import os, sys, json
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import focus, constraint_panel
print("flag", focus.STAGE_LIMITS_APPROVED)
rdy = [dict(id="B1", type="build"), dict(id="REV-X", type="review")]
for n in (2, 3, 4):
    lp, _ = focus.launch_plan(rdy, 0, 2, n_awaiting_review=n)
    print("awaiting review", n, "-> launch", [j["id"] for j in lp])
r = json.load(open("jobs.json"))
m = constraint_panel.metrics(reg=r)
print(constraint_panel.lines(m)[2:4] if len(constraint_panel.lines(m))>3 else constraint_panel.lines(m))
st = focus.wip_stages(r); print({k: v for k, v in st.items()})
