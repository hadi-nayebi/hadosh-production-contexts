import importlib.util, sys
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m); return m
OPS = "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops"
sys.path[:0] = [OPS, OPS + "/roles"]
old = load("rw_old", OPS + "/scratch/wrangler-cmdline-argv0/render_wrangler_old.py")
new = load("rw_new", OPS + "/roles/render_wrangler.py")
B = "Atelier-Ravi-GEN.blend"
cases = [  # (cmdline, is_render)
 ("grep blender unit1-final/Atelier-Ravi-GEN.blend", False),
 ("bash -c grep blender unit1-final/Atelier-Ravi-GEN.blend", False),
 ("sha256sum unit1-final/Atelier-Ravi-GEN.blend", False),
 ("bash -c timeout 10800 flock -w 60 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a", True),
 ("timeout 10800 flock -w 60 render-slot/blender.lock /home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a", True),
 ("flock -w 60 render-slot/blender.lock /home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a", True),
 ("/home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a", True),
 ("/x/blender -b other.blend -a", False),
]
bad = 0
for cmd, want in cases:
    o, n = old.is_render_cmdline(cmd, B), new.is_render_cmdline(cmd, B)
    print(f"old={o} new={n} want={want}  {cmd[:70]}")
    bad += (n != want)
print("NEW ALL CORRECT" if not bad else f"{bad} WRONG")
sys.exit(1 if bad else 0)
