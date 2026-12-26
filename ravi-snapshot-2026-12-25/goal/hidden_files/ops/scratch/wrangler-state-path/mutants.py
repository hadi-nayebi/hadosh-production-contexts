import subprocess,shutil,os,sys
R=os.getcwd(); src=open('render_wrangler.py').read()
M={'no-blank':('    if rstate != "running":\n        for k in STALE_FIELDS:\n            out[k] = None\n','    pass\n'),
 'running-from-any-blender':('def render_status(rp, reg, render_proc, finished, dead):','def render_status(rp, reg, render_proc, finished, dead, _x=None):\n    render_proc = True'),
 'ops-local-default':('    base = d if d else os.path.join(os.path.expanduser("~"), "hooks", "state")','    base = d if d else os.path.join(ROLES, "state")'),
 'health-from-state-file':('    hook_fresh = poll_age is not None and -60 <= poll_age <= limit','    hook_fresh = st_age is not None and st_age <= limit'),
 'dry-counts':('if isinstance(e, dict) and not e.get("dry_run") and','if isinstance(e, dict) and'),
 'slot-by-mention':('if i is None or i >= len(toks) or os.path.basename(toks[i]) != "blender":','if not any("blender" in t for t in toks):'),
 'no-queue-detect':('render_policy.is_final_queued(j, reg):','False:')}
for n,(a,b) in M.items():
    assert a in src,n
    open('render_wrangler.py','w').write(src.replace(a,b,1))
    r=subprocess.run([sys.executable,'test_roles.py'],capture_output=True,text=True)
    print(n,'KILLED' if r.returncode else 'SURVIVED', r.stdout.strip().splitlines()[-1])
open('render_wrangler.py','w').write(src)
