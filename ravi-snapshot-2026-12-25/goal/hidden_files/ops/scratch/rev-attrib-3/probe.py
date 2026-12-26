import sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/roles")
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops/scratch/rev-attrib-2")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import probe as p2
rw=p2.rw; R=p2.RENDER
holes=[]
def chk(name,cur,want_dec=None,must=(),mustnot=(),lock_pids=()):
    iv,agg,dec,txt=p2.run(cur,lock_pids=lock_pids)
    order=txt.split("DO NOW: Ravi ")[-1]
    ok=(want_dec is None or dec==want_dec) and all(m in order for m in must) and not any(m in order for m in mustnot)
    print(("OK  " if ok else "HOLE"),name,"dec=",dec,"|",order[:260]); 
    if not ok: holes.append(name)
    return agg
# system identity
print("sys journald trunc:",rw._is_system_process("/usr/lib/systemd/systemd-journald","systemd-journal"))
print("sys hatch-execd path:",rw._is_system_process("/opt/hatch/bin/hatch-execd --x","hatch-execd"))
print("sys exec -a systemd python (comm python3):",rw._is_system_process("systemd heavy.py","python3"))
print("sys prctl rename python (comm systemd, argv0 python3):",rw._is_system_process("python3 heavy.py","systemd"))
print("sys quoted argv0 path:",rw._is_system_process("'/usr/lib/systemd/systemd' --user","systemd"))
print("sys comm hatch argv0 hatchling-burn:",rw._is_system_process("hatchling-burn x","hatch"))
print("sys empty cmd comm systemd:",rw._is_system_process("","systemd"))
print("sys empty cmd comm python3:",rw._is_system_process("","python3"))
print("sys legacy argv0 systemd mention in arg:",rw._is_system_process("python3 /usr/lib/systemd/x",""))
print("sys bash -c systemd-run text:",rw._is_system_process("bash -c systemd-run python3 x","bash"))
# comm 15-char truncation of a worker named like system prefix
print("sys comm 'systemd' argv0 'systemd-heavyburner' :",rw._is_system_process("systemd-heavyburner","systemd"))
# decisions
chk("tie unc=worker 100",[R,(203,1,"node","node s.js",100,2002),(204,1,"python3","python3 -",100,2003)],"offender",must=("node s.js","python3 -"),mustnot=("do not stop",))
chk("two unclassified 200+150 + worker 6",[R,(203,1,"node","node a.js",200,2002),(205,1,"node","node b.js",150,2004),(204,1,"python3","python3 -",6,2003)],"unclassified",must=("node a.js","node b.js","python3 -"),mustnot=("do not stop",))
chk("two workers 100+90 unlocked",[R,(204,1,"python3","python3 -",100,2003),(206,1,"python3","python3 -c x",90,2005)],"offender",must=("python3 - (pid 204)","python3 -c x"))
chk("lock-held worker 60 + unc 200",[R,(205,1,"flock","flock render-slot/cpu.lock python3 test_x.py",60,2004),(203,1,"node","node s.js",200,2002)],"unclassified",must=("node s.js","flock render-slot","already held"),mustnot=("do not stop",),lock_pids=(205,))
chk("unc 200 under hatch-execd mentioning nothing + systemd 300",[R,(50,1,"systemd","/usr/lib/systemd/systemd --user",300,500),(203,50,"node","node s.js",200,2002)],"unclassified",must=("node s.js",),mustnot=("do not stop",))
chk("journald 300 alone",[R,(60,1,"systemd-journal","/usr/lib/systemd/systemd-journald",300,500)],"no_worker",must=("do not stop",))
chk("python spoof argv0 systemd (exec -a) 200",[R,(207,1,"python3","systemd heavy.py",200,2006)],None,mustnot=("do not stop",))
chk("bash -c mentioning /usr/lib/systemd/ 200",[R,(208,1,"bash","bash -c cat /usr/lib/systemd/x; while :; do :; done",200,2007)],None,mustnot=("do not stop",))
chk("worker 200 + unc 6",[R,(204,1,"python3","python3 -",200,2003),(203,1,"node","node s.js",6,2002)],"offender",must=("python3 -","node s.js"),mustnot=("do not stop",))
print("HOLES:",holes)
