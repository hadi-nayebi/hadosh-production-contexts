import json, os, random, sys, tempfile
mode = sys.argv[1]  # old | new
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); sys.path.insert(0, os.path.join(OPS, "roles"))
if mode == "old":
    sys.path.insert(0, os.path.join(OPS, "scratch/wrangler-dead-expect/old"))
    sys.path.insert(0, os.path.join(OPS, "scratch/wrangler-dead-expect/old/roles"))
import render_wrangler as w, renderstat
T0 = 1798180000.0
rp = {"done": 625, "total": 1356, "s_per_frame": 8.5, "last_frame_t": T0-20, "unit": "U1",
      "blend": "unit1-final/Atelier-Ravi-GEN.blend", "restart_cmd": "RESTART",
      "folder": "/proj/render-gen", "placeholders": 1, "job": "RENDER-S1"}
dreg = {"focus": {"allowed_units": ["U1"]}, "jobs": [
    {"id": "RENDER-S1", "unit": "U1", "status": "running", "type": "build", "worker": "ravi-slot"}]}
greg = {"focus": {"allowed_units": ["U1"]}, "jobs": [
    {"id": "U1-X", "unit": "U1", "status": "waiting_blender_admission", "type": "build", "worker": "w"}]}
out = {}
a,_ = w.evaluate(T0, False, rp, dreg, {}, {}, {"cmdlines": ["sha256sum unit1-final/Atelier-Ravi-GEN.blend"]})
out["flag1_sha256sum_masks_dead"] = "dead:U1" not in a
a,_ = w.evaluate(T0, False, dict(rp, done=0), dreg, {}, {}, {"cmdlines": []})
out["flag2_dead_at_0_frames_silent"] = a == {}
a,_ = w.evaluate(T0, False, rp, greg, {}, {}, {"cmdlines": []})
out["flag2_stale_target_orders_dead"] = "dead:U1" in a
a1,u1 = w.evaluate(T0, False, rp, dreg, {}, {}, {"cmdlines": []})
a2,u2 = w.evaluate(T0+3600, False, rp, dreg, {}, dict(u1, active=sorted(a1)), {"cmdlines": []})
out["flag3_no_rewake_after_1h"] = not u2.get("rewake")
from PIL import Image
with tempfile.TemporaryDirectory() as td:
    for name, size in (("f_0001.png",(64,64)), ("f_0004.png",(32,32))):
        im = Image.new("RGB", size); im.putdata([(random.randrange(256),)*3 for _ in range(size[0]*size[1])])
        im.save(os.path.join(td, name))
    open(os.path.join(td,"f_0002.png"),"wb").close()
    open(os.path.join(td,"f_0003.png"),"wb").write(b"\x89PNG"+b"x"*5000)
    pr = renderstat.progress(dict(folder=td, pattern="f_*.png", total=4, size=(64,64),
                                  unit="U1", blend="b.blend", restart_cmd="R", job="RENDER-S1"), cache_path=None)
    out["placeholders"] = pr["placeholders"]
print(mode, json.dumps(out))
