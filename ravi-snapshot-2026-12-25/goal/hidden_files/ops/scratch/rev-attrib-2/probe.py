import sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/roles")
import render_wrangler as rw

CLK=100; T0=1798230000.0
def sample(t, procs, lock_pids=(), lock_known=True):
    # procs: list of (pid,ppid,comm,cmd,cpu_s,start_ticks)
    return {"t":t,"boot_t":T0-100000,"clk_tck":CLK,"lock_pids":list(lock_pids),
            "lock_known":lock_known,
            "procs":{f"{p[0]}:{p[5]}":{"pid":p[0],"ppid":p[1],"comm":p[2],"cmd":p[3],
                     "cpu_ticks":int(p[4]*CLK),"start_ticks":p[5]} for p in procs}}
RENDER=(100,1,"blender","blender -b Picture-02-GEN.blend -a",500,1000)
def run(cur_procs, prev_cpu=None, lock_pids=()):
    prev=[(p[0],p[1],p[2],p[3],(prev_cpu or {}).get(p[0],0),p[5]) for p in cur_procs]
    iv=rw.interval_consumers(sample(T0,prev),sample(T0+300,cur_procs,lock_pids),"Picture-02-GEN.blend")
    agg=rw.aggregate_cpu_attribution({"intervals":[iv]},T0+300,300)
    return iv,agg,rw.attribution_decision(agg),rw.contention_text("U2",9.0,6.0,2,55,agg)
def show(name,cur,**kw):
    iv,agg,dec,txt=run(cur,**kw)
    print(f"\n== {name}: decision={dec}")
    for c in agg["consumers"]: print("  ",c["pid"],c["cpu_s"],"worker",c["worker"],"system",c["system"],"lock",c["lock_held"],c["cmd"][:70])
    print("  ORDER:",txt.split("DO NOW: Ravi ")[-1][:220])

# A round-1 shapes
show("A heredoc 200 + -c 150",[RENDER,(201,1,"python3","python3 -",200,2000),(202,1,"python3","python3 -c import time",150,2001)])
# B node under hatch-execd
show("B node 200 under hatch-execd",[RENDER,(50,1,"hatch-execd","/opt/hatch/bin/hatch-execd",10,500),(203,50,"node","node server.js",200,2002)])
# C daemon only
show("C daemon only",[RENDER,(50,1,"systemd","/usr/lib/systemd/systemd --user",50,500)])
# D huge unclassified + small material worker
show("D node 200 + python 6",[RENDER,(203,1,"node","node server.js",200,2002),(204,1,"python3","python3 -",6,2003)])
# E lock-held worker + huge unlocked unclassified (lock holder pid 205)
show("E lock-held python 60 + node 200 unlocked",[RENDER,(205,1,"flock","flock render-slot/cpu.lock python3 test_x.py",60,2004),(203,1,"node","node server.js",200,2002)],lock_pids=(205,))
# F python cmd mentioning hatch-execd / systemd path as text
show("F python -c mentioning hatch-execd",[RENDER,(206,1,"python3","python3 -c print('hatch-execd') # burn",200,2005)])
show("F2 bash grep hatch-execd",[RENDER,(207,1,"bash","bash -c grep -r hatch-execd /var/log",200,2006)])
# G wrappers under hatch-execd
for nm,cmd in [("nice","nice -n 15 python3 -"),("timeout","timeout 600 python3 -c x"),("setsid","setsid python3 -"),("env","env FOO=1 python3 -")]:
    show(f"G {nm}-wrapped python 200",[RENDER,(50,1,"hatch-execd","/opt/hatch/bin/hatch-execd",10,500),(208,50,nm,cmd,200,2007)])
# H wrapper inheritance
show("H node child of bash -c python wrapper",[RENDER,(210,1,"bash","bash -c python3 run.py | tee log",5,2008),(211,210,"node","node worker.js",200,2009)])
show("H2 node child of flock wrapper",[RENDER,(212,1,"flock","flock /tmp/x.lock node worker.js",5,2010),(213,212,"node","node worker.js",200,2011)])
show("H3 spinning bash -c loop",[RENDER,(214,1,"bash","bash -c while true; do :; done",200,2012)])
# I legacy record: no system field, worker False (round-1 wrote heredoc non-worker)
iv={"t0":T0,"t1":T0+300,"consumers":[{"key":"201:2000","pid":201,"cmd":"python3 -","cpu_s":200,"lock_held":False,"worker":False}],
    "total_nonrender_cpu_s":200,"total_worker_cpu_s":0}
agg=rw.aggregate_cpu_attribution({"intervals":[iv]},T0+300,300)
print("\n== I legacy heredoc record: decision=",rw.attribution_decision(agg),agg["consumers"])
# J forged system flag on python record
iv2={"t0":T0,"t1":T0+300,"consumers":[{"key":"201:2000","pid":201,"cmd":"python3 -","cpu_s":200,"lock_held":False,"worker":False,"system":True}],
    "total_nonrender_cpu_s":200,"total_worker_cpu_s":0}
agg=rw.aggregate_cpu_attribution({"intervals":[iv2]},T0+300,300)
print("== J forged system=True python: decision=",rw.attribution_decision(agg))
# K threshold boundary (covered 300 -> thr 6.0)
show("K node exactly 6.0",[RENDER,(203,1,"node","node s.js",6,2002)])
show("K2 node 5.9",[RENDER,(203,1,"node","node s.js",5.9,2002)])
# L second blender / ffmpeg
show("L second blender 200",[RENDER,(220,1,"blender","blender -b Other.blend -a",200,2013)])
show("L2 ffmpeg 200",[RENDER,(221,1,"ffmpeg","ffmpeg -i x.mp4 y.mp4",200,2014)])
# M python path forms
show("M /usr/bin/python3.11 -",[RENDER,(222,1,"python3.11","/usr/bin/python3.11 -",200,2015)])
# N child of hatch (not execd) python
show("N python child of hatch daemon",[RENDER,(50,1,"hatch","/opt/hatch/bin/hatch serve",10,500),(223,50,"python3","python3 -",200,2016)])
# O aggregate mixed intervals: same key system in one, worker in other
ivA={"t0":T0,"t1":T0+150,"consumers":[{"key":"201:2000","pid":201,"cmd":"python3 -","cpu_s":100,"lock_held":False,"worker":False,"system":True}],"total_nonrender_cpu_s":100,"total_worker_cpu_s":0}
ivB={"t0":T0+150,"t1":T0+300,"consumers":[{"key":"201:2000","pid":201,"cmd":"python3 -","cpu_s":100,"lock_held":False,"worker":True,"system":False}],"total_nonrender_cpu_s":100,"total_worker_cpu_s":100}
agg=rw.aggregate_cpu_attribution({"intervals":[ivA,ivB]},T0+300,300)
print("== O mixed intervals same key: decision=",rw.attribution_decision(agg),agg["consumers"])
