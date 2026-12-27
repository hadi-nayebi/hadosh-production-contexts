import sys
sys.path.insert(0, "/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops")
import focus as F
fails=[]
def chk(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ")+name, extra)
    if not cond: fails.append(name)

# reference Dec25 shape
jobs=[dict(id="AUDIT-U3-METHOD-2",status="scheduled"),
      dict(id="U3-CHUNKS-JSON",status="scheduled",depends_on=[]),
      dict(id="DAILY-U3-C1",status="scheduled",preview_delivery=True,depends_on=["U3-CHUNKS-JSON"])]
ready=[jobs[0],jobs[1]]
chk("reference chain first", [j["id"] for j in F.constraint_first(ready,jobs)]==["U3-CHUNKS-JSON","AUDIT-U3-METHOD-2"])

# seed identity variants
for name,j,exp in [
 ("daily lowercase id",dict(id="daily-u3-c9",status="scheduled"),True),
 ("draft final_queue",dict(id="DRAFT-U3-C9",status="scheduled",render_kind="final_queue"),False),
 ("draft final",dict(id="DRAFT-U3-C9",status="scheduled",render_kind="final"),False),
 ("daily render_kind garbage",dict(id="DAILY-U3-C9",status="scheduled",render_kind="banana"),False),
 ("preview 1",dict(id="X",status="scheduled",preview_delivery=1),False),
 ("preview 'true'",dict(id="X",status="scheduled",preview_delivery="true"),False),
 ("render_kind Draft caps",dict(id="X",status="scheduled",render_kind="Draft"),False),
 ("render final_queue seeds render chain",dict(id="RENDER-U3",status="held",render_kind="final_queue"),False),
 ("render running seeds",dict(id="RENDER-U3",status="running"),True),
 ("daily code-done seeds",dict(id="DAILY-U3-C9",status="code-done"),True),
 ("daily waiting seeds",dict(id="DAILY-U3-C9",status="waiting_blender_admission"),True),
 ("daily scheduled+hold no seed",dict(id="DAILY-U3-C9",status="scheduled",hold="wait"),False),
 ("id unhashable",dict(id=["DAILY-X"],status="scheduled"),False),
 ("id int",dict(id=42,status="scheduled",preview_delivery=True),False),
 ("status None preview",dict(id="X",preview_delivery=True),False),
]:
    r=F.feeds_constraint([j]); chk(name, (isinstance(j.get("id"),str) and j["id"] in r)==exp, str(r))

# dep shapes / traversal
base=lambda dep,deps=None: [dict(id="DAILY-U3-C1",status="scheduled",preview_delivery=True,depends_on=["A"]),
  dict(id="A",status=dep,depends_on=deps or ["B"]), dict(id="B",status="scheduled")]
for st,exp in [("scheduled",{"DAILY-U3-C1","A","B"}),("waiting_blender_admission",{"DAILY-U3-C1","A","B"}),
 ("running",{"DAILY-U3-C1"}),("code-done",{"DAILY-U3-C1"}),("done",{"DAILY-U3-C1"}),
 ("held",{"DAILY-U3-C1"}),("superseded",{"DAILY-U3-C1"}),("banana",{"DAILY-U3-C1"})]:
    chk(f"dep {st}", F.feeds_constraint(base(st))==exp, str(F.feeds_constraint(base(st))))
# scheduled dep with hold text (held() true, status scheduled): member?
j=base("scheduled"); j[1]["hold"]="parked"
print("INFO scheduled+hold dep member:", F.feeds_constraint(j))
# malformed depends_on on seed and member
for name,deps in [("dict",{"A":1}),("int",42),("list nonstr",["A",42]),("list unhashable",[["A"]]),("tuple",("A",)),("comma str","A, B")]:
    jj=[dict(id="DAILY-U3-C1",status="scheduled",preview_delivery=True,depends_on=deps),
        dict(id="A",status="scheduled"),dict(id="B",status="scheduled")]
    try: r=F.feeds_constraint(jj); print("INFO seed deps",name,sorted(r))
    except Exception as e: chk(f"seed deps {name} no crash",False,repr(e))
# hostile containers / entries
for name,jobs in [("None",None),("str","DAILY-X"),("dict",{"id":"DAILY-X"}),("int",3),
                  ("entries",[None,42,"x",[],dict(id="DAILY-X",status="scheduled")])]:
    try: print("INFO container",name,F.feeds_constraint(jobs))
    except Exception as e: chk(f"container {name} no crash",False,repr(e))
# cycle + self
jj=[dict(id="DAILY-X",status="scheduled",depends_on=["A","DAILY-X"]),dict(id="A",status="scheduled",depends_on=["DAILY-X","A"])]
chk("cycle terminates", F.feeds_constraint(jj)=={"DAILY-X","A"})
# duplicate id: seed entry + done entry same id; dep entry scheduled + done
jj=[dict(id="DAILY-X",status="done",depends_on=["A"]),dict(id="DAILY-X",status="scheduled",depends_on=["A"]),
    dict(id="A",status="scheduled")]
print("INFO dup seed done+scheduled:",F.feeds_constraint(jj))
jj=[dict(id="DAILY-X",status="scheduled",depends_on=["A"]),dict(id="A",status="scheduled",depends_on=["B"]),
    dict(id="A",status="done"),dict(id="B",status="scheduled")]
print("INFO dup dep scheduled+done(last wins):",F.feeds_constraint(jj))
# constraint_first stability + non-dict ready entries
jj=[dict(id="DAILY-X",status="scheduled",depends_on=["B"]),dict(id="B",status="scheduled")]
ready=[dict(id="Z"),dict(id="B"),dict(id="Y")]
chk("constraint_first stable",[j["id"] for j in F.constraint_first(ready,jj)]==["B","Z","Y"])
try: print("INFO constraint_first non-dict",F.constraint_first([None,dict(id="B")],jj))
except Exception as e: chk("constraint_first non-dict no crash",False,repr(e))
# launch_plan derives feeding from reg when empty; explicit feeding respected
reg={"focus":{"unit":"U3"},"jobs":jj+[dict(id="Z",status="scheduled",unit="U3"),dict(id="B",status="scheduled",unit="U3")]}
# B dup in reg jobs fine for probe
plan,_=F.launch_plan([dict(id="Z",unit="U3",type="build"),dict(id="B",unit="U3",type="build")],0,0,reg=reg)
print("INFO launch_plan derived order",[j["id"] for j in plan])
chk("launch_plan chain first", plan and plan[0]["id"]=="B")
# ready_first with reg: chain inside rank; non-dict item?
try:
    print("INFO ready_first non-dict",F.ready_first([None],{"U3"},reg))
except Exception as e: print("INFO ready_first non-dict raises",type(e).__name__,e)
print("FAILURES",fails if fails else "none")
sys.exit(1 if fails else 0)
