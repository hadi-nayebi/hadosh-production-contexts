import importlib.util, sys
OPS="/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops"
sys.path[:0]=[OPS,OPS+"/roles"]
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s)
    sys.modules[n]=m; s.loader.exec_module(m); return m
new=load("rw_new",OPS+"/roles/render_wrangler.py")
B="Atelier-Ravi-GEN.blend"; F="unit1-final/"+B
cases=[
 # masking (must be False)
 (f"grep blender {F}",False),(f"bash -c grep blender {F}",False),
 (f"python3 -c print('blender {B}')",False),
 (f"timeout 5 grep blender {F}",False),          # wrapper around a mention
 (f"flock render-slot/blender.lock grep blender {F}",False),
 (f"/x/blender -b other.blend -a",False),
 (f"/x/blenderx -b {F} -a",False),               # near-name binary
 (f"echo /x/blender -b {F}",False),
 # live forms (must be True)
 (f"/home/hatch/workspace/tools/blender-4.3.2/blender -b {F} -t 2 -a",True),
 (f"bash -c timeout 10800 flock -w 60 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b {F} -t 2 --python unit1-build/render_full_settings.py -a >> unit1-build/proof/render-full.log 2>&1",True),
 (f"timeout 10800 flock -w 60 render-slot/blender.lock /x/blender -b {F} -a",True),
 (f"flock -w 60 render-slot/blender.lock /x/blender -b {F} -a",True),
 (f"setsid nohup bash -c timeout 10800 flock -w 60 render-slot/blender.lock /x/blender -b {F} -a",True),
 (f"nice -n 15 /x/blender -b {F} -a",True),
 (f"env FOO=1 /x/blender -b {F} -a",True),
]
bad=0
for cmd,want in cases:
    got=new.is_render_cmdline(cmd,B); ok=got==want; bad+=not ok
    print(("OK " if ok else "WRONG ")+f"got={got} want={want}  {cmd[:80]}")
# live process table: the real render must be seen (read-only)
live=[c for c in new.proc_cmdlines() if new.is_render_cmdline(c,B)]
print(f"live render cmdlines matched: {len(live)}")
for c in live: print("  LIVE:",c[:110])
print("ALL CORRECT" if not bad and live else f"bad={bad} live={len(live)}")
sys.exit(1 if bad or not live else 0)
