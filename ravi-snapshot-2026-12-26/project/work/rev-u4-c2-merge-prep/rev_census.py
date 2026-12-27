import json, os, copy, hashlib, collections, sys
import numpy as np
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
LIVE=f"{PROJ}/unit4-build/spec"; COPY=f"{PROJ}/work/u4-c2-merge-prep/spec-c2"
def J(p): return json.load(open(p))
live={f:J(f"{LIVE}/{f}") for f in os.listdir(LIVE) if f.endswith(".json")}
cp={f:J(f"{COPY}/{f}") for f in os.listdir(COPY) if f.endswith(".json")}
ne1=J(f"{PROJ}/unit4-build/spec-rows-NE1-fill.json"); ne4=J(f"{PROJ}/unit4-build/spec-rows-NE4-pulse-fill.json")
speed=J(f"{PROJ}/unit4-build/spec-rows-NE4-speed-fill.json"); c2=J(f"{PROJ}/unit4-build/spec-c2-fill.json")
F=np.arange(1,1963,dtype=float)
def ev(chan):
    # own evaluator: Newton on cubic Bezier x(t), CONSTANT extrapolation
    if chan is None: return np.full(1962,np.nan)
    ks=chan.get("keys") or []
    if not ks: return np.full(1962,float(chan["value"]))
    x=np.array([k["co"][0] for k in ks]); y=np.array([k["co"][1] for k in ks])
    out=np.interp(F,x,y)  # placeholder overwritten segmentwise; ends constant
    if len(ks)==1: return np.full(1962,y[0])
    seg=np.searchsorted(x,F,side="right")-1
    for i in range(len(ks)-1):
        m=(F>=x[i])&(F<=x[i+1])
        if not m.any(): continue
        f=F[m]; ipo=ks[i].get("ipo","BEZIER")
        if ipo=="CONSTANT" or x[i+1]==x[i]: out[m]=y[i]
        elif ipo=="LINEAR": out[m]=y[i]+(y[i+1]-y[i])*(f-x[i])/(x[i+1]-x[i])
        else:
            x0,x3,y0,y3=x[i],x[i+1],y[i],y[i+1]
            x1=min(max(ks[i].get("hr",ks[i]["co"])[0],x0),x3); y1=ks[i].get("hr",ks[i]["co"])[1]
            x2=min(max(ks[i+1].get("hl",ks[i+1]["co"])[0],x0),x3); y2=ks[i+1].get("hl",ks[i+1]["co"])[1]
            t=(f-x0)/(x3-x0)
            for _ in range(50):
                u=1-t; bx=u**3*x0+3*u*u*t*x1+3*u*t*t*x2+t**3*x3
                dx=3*u*u*(x1-x0)+6*u*t*(x2-x1)+3*t*t*(x3-x2)
                step=np.where(np.abs(dx)>1e-12,(bx-f)/np.where(np.abs(dx)>1e-12,dx,1),0)
                t=np.clip(t-step,0,1)
            u=1-t; out[m]=u**3*y0+3*u*u*t*y1+3*u*t*t*y2+t**3*y3
    out[F<x[0]]=y[0]; out[F>x[-1]]=y[-1]
    # exact key frames
    for k in ks:
        if float(k["co"][0]).is_integer() and 1<=k["co"][0]<=1962: out[int(k["co"][0])-1]=k["co"][1]
    return out
def cmap(lst):
    d={}
    for c in lst:
        k=(c["owner"],c["path"],c["index"]); assert k not in d,k; d[k]=c
    return d
# declared windows (stricter NE-1 end 1312)
win=collections.defaultdict(list)
for e in ne1["entries"]:
    if e["op"]=="replace_channel": s=e["select"]; win[("anim",(s["owner"],s["path"],s["index"]))].append(("NE-1",1,1312))
    if e["op"]=="replace_runs": win[("hide",e["match"]["object"])].append(("NE-1",1,1312))
for e in ne4["entries"]:
    s=e["select"]; lo,hi=ne4["values"]["pulses"][s["owner"]]["window"]
    win[("anim",(s["owner"],s["path"],s["index"]))].append(("NE-4",lo,hi))
for e in c2["entries"]:
    s=e.get("select") or {}
    if e["op"] in ("replace_channel","add_static"): win[("anim",(s["owner"],s["path"],s["index"]))].append(("C2",681,1298))
    elif e["op"]=="replace_runs": win[("hide",s["object"])].append(("C2",681,1298))
    elif e["op"]=="splice_keys": win[("look",(s["owner"],s["path"],s["index"]))].append(("C2",681,1298))
problems=[]; stats=collections.Counter(); chunk_src={"C1":collections.Counter(),"C2":collections.Counter(),"C3":collections.Counter()}
chunk_id={"C1":set(),"C2":set(),"C3":set()}; cutter_c3=0; maxdiff=0
def judge(kind,ident,a,b):
    global cutter_c3,maxdiff
    stats["judged"]+=1
    if kind=="hide":
        va=np.zeros(1962,bool); vb=np.zeros(1962,bool)
        for lo,hi in (a or []): va[max(lo,1)-1:min(hi,1962)]=True
        for lo,hi in (b or []): vb[max(lo,1)-1:min(hi,1962)]=True
        diff=va!=vb
    else:
        for c in (a,b):
            if c is not None and c.get("extend")!="CONSTANT": problems.append(f"extend {kind} {ident} {c.get('extend')}")
        d=np.abs(ev(a)-ev(b)); diff=~(d<=1e-9)
        if diff.any() and np.isfinite(d[diff]).any(): maxdiff=max(maxdiff,float(np.nanmax(d[diff])))
    if not diff.any(): return
    stats["diff_identities"]+=1; stats["diff_frames"]+=int(diff.sum())
    decl=win.get((kind,ident),[])
    frames=F[diff].astype(int)
    for fr in frames:
        srcs=[s for s,lo,hi in decl if lo<=fr<=hi]
        if not srcs: problems.append(f"UNDECLARED {kind} {ident} f{fr} decl={decl}"); continue
        ch="C1" if fr<=680 else "C2" if fr<=1298 else "C3"
        chunk_id[ch].add((kind,ident))
        for s in srcs: chunk_src[ch][s]+=1
        if ch=="C1" and set(srcs)!={"NE-1"}: problems.append(f"C1 non-NE1 {ident} f{fr} {srcs}")
        if ch=="C3" and (set(srcs)!={"NE-1"} or fr>1312): problems.append(f"C3 beyond tail {ident} f{fr} {srcs}")
    if kind=="look" and str(ident[0]).startswith("Map | cutter"):
        cutter_c3+=int(diff[1298:].sum())
la=cmap(live["anim.json"]["channels"]); las=cmap(live["anim.json"]["static"])
ca=cmap(cp["anim.json"]["channels"]); cas=cmap(cp["anim.json"]["static"])
print("anim overlap live chan/static",len(set(la)&set(las)),"copy",len(set(ca)&set(cas)))
for ident in sorted(set(la)|set(las)|set(ca)|set(cas),key=str):
    judge("anim",ident,la.get(ident,las.get(ident)),ca.get(ident,cas.get(ident)))
ll,cl=cmap(live["look.json"]["params"]),cmap(cp["look.json"]["params"])
for ident in sorted(set(ll)|set(cl),key=str): judge("look",ident,ll.get(ident),cl.get(ident))
lo_,co=live["u4-hide-render.json"]["objects"],cp["u4-hide-render.json"]["objects"]
for n in sorted(set(lo_)|set(co)): judge("hide",n,(lo_.get(n) or {}).get("runs"),(co.get(n) or {}).get("runs"))
print("FRAME judged",stats["judged"],"diff_identities",stats["diff_identities"],"diff_identity_frames",stats["diff_frames"],"cutter_C3",cutter_c3,"maxdiff",maxdiff)
for ch in ("C1","C2","C3"): print(ch,"diff identities",len(chunk_id[ch]),"source-frame counts",dict(chunk_src[ch]))
print("frame problems",len(problems)); [print(" ",p) for p in problems[:20]]
# structural deep diff own
def diffs(a,b,path=()):
    if a==b: return []
    if path and path[-1] in ("channels","static","params") and isinstance(a,list) and isinstance(b,list):
        ma,mb=cmap(a),cmap(b); return [path+k for k in sorted(set(ma)|set(mb),key=str) if ma.get(k)!=mb.get(k)]
    if path and path[-1]=="differences" and isinstance(a,list) and isinstance(b,list):
        ma={x["id"]:x for x in a}; mb={x["id"]:x for x in b}
        out=[]
        for k in sorted(set(ma)|set(mb)): out+=diffs(ma.get(k),mb.get(k),path+(k,))
        return out
    if isinstance(a,dict) and isinstance(b,dict):
        out=[]
        for k in sorted(set(a)|set(b)): out+=diffs(a.get(k),b.get(k),path+(k,))
        return out
    return [path]
decl=set()
for e in ne1["entries"]:
    if e["op"]=="set_grid_axes": decl.add(("sets.json",("grid","instance","axes")))
    elif e["op"]=="replace_channel": s=e["select"]; decl.add(("anim.json",("channels",s["owner"],s["path"],s["index"])))
    elif e["op"]=="replace_runs": decl.add(("u4-hide-render.json",("objects",e["match"]["object"],"runs")))
    elif e["op"]=="set_replaced_by": decl.add(("intended-differences.json",("replaced_by",e["match"]["v3"])))
    elif e["op"]=="set_difference_objects": decl.add(("intended-differences.json",("differences",e["match"]["id"],"objects")))
decl.add(("intended-differences.json",("differences","axes-kept-past-f93","what")))
decl.add(("intended-differences.json",("differences","axes-kept-past-f93","proof")))
for e in ne4["entries"]: s=e["select"]; decl.add(("anim.json",("channels",s["owner"],s["path"],s["index"])))
for e in c2["entries"]:
    s=e.get("select") or {}; t=e.get("target")
    if e["op"]=="replace_channel": decl.add((t,("channels",s["owner"],s["path"],s["index"])))
    elif e["op"]=="add_static": decl.add((t,("static",s["owner"],s["path"],s["index"])))
    elif e["op"]=="replace_runs": decl.add((t,("objects",s["object"],"runs")))
    elif e["op"]=="set": decl.add((t,tuple(s["path"])))
    elif e["op"]=="splice_keys": decl.add((t,("params",s["owner"],s["path"],s["index"])))
    elif e["op"]=="add_difference": decl.add((t,("differences",e["value"]["id"])))
decl.add(("INDEX.json",("counts","anim_channels")))
changed=[]; undecl=[]
for fn in sorted(set(live)|set(cp)):
    for p in diffs(live.get(fn),cp.get(fn)): 
        changed.append((fn,p))
        if (fn,p) not in decl: undecl.append((fn,p))
print("STRUCT changed paths",len(changed),"undeclared(exact, no always_hidden/INDEX-static-look allowance)",undecl)
print("always_hidden equal",live["u4-hide-render.json"]["always_hidden"]==cp["u4-hide-render.json"]["always_hidden"],
      "INDEX counts copy",cp["INDEX.json"]["counts"]["anim_channels"],len(cp["anim.json"]["channels"]),
      cp["INDEX.json"]["counts"]["static"],len(cp["anim.json"]["static"]),
      cp["INDEX.json"]["counts"]["look"],len(cp["look.json"]["params"]))
nonjson=[f for f in os.listdir(LIVE) if os.path.isfile(f"{LIVE}/{f}")]
print("file sets equal",sorted(nonjson)==sorted(f for f in os.listdir(COPY) if os.path.isfile(f"{COPY}/{f}")),
      "non-json byte equal",all(open(f"{LIVE}/{f}","rb").read()==open(f"{COPY}/{f}","rb").read() for f in nonjson if not f.endswith(".json")))
# fill presence
def walk(d,path):
    for p in path: d=d[p]
    return d
bad=[]; counts=collections.Counter()
ne4map={(e["select"]["owner"],e["select"]["path"],e["select"]["index"]):e for e in ne4["entries"]}
for e in ne1["entries"]:
    counts["ne1"]+=1; op=e["op"]
    if op=="set_grid_axes": got=cp["sets.json"]["grid"]["instance"].get("axes")
    elif op=="replace_channel":
        s=e["select"]; ident=(s["owner"],s["path"],s["index"])
        if ident in ne4map:
            # full NE-1 key dicts must survive in NE4 channel, not only co
            nk=ne4map[ident]["value"]["keys"]
            missing=[k for k in e["value"]["keys"] if k not in nk]
            if missing: bad.append(f"NE1 full keys dropped by NE4 {ident} {missing}")
            if ca.get(ident)!=ne4map[ident]["value"]: bad.append(f"NE4 superseding value mismatch {ident}")
            counts["ne1_superseded"]+=1; continue
        got=ca.get(ident)
    elif op=="replace_runs": got=co[e["match"]["object"]]["runs"]
    elif op=="set_replaced_by": got=cp["intended-differences.json"]["replaced_by"].get(e["match"]["v3"])
    elif op=="set_difference_objects": got=[x for x in cp["intended-differences.json"]["differences"] if x["id"]==e["match"]["id"]][0]["objects"]
    if got!=e["value"]: bad.append(f"NE1 {op} {e.get('select') or e.get('match')}")
for e in ne4["entries"]:
    counts["ne4"]+=1; s=e["select"]
    if ca.get((s["owner"],s["path"],s["index"]))!=e["value"]: bad.append(f"NE4 {s}")
print("speed entries",speed["entries"])
for e in c2["entries"]:
    counts["c2_"+e["op"]]+=1; op,t,s=e["op"],e.get("target"),e.get("select") or {}
    if op=="requirement": continue
    if op=="replace_channel": got=cmap(cp[t]["channels"]).get((s["owner"],s["path"],s["index"]))
    elif op=="add_static": got=cmap(cp[t]["static"]).get((s["owner"],s["path"],s["index"]))
    elif op=="replace_runs": got=cp[t]["objects"][s["object"]]["runs"]
    elif op in ("set","assert"): got=walk(cp[t],s["path"])
    elif op=="add_difference": got=[x for x in cp[t]["differences"] if x["id"]==e["value"]["id"]]; 
    elif op=="splice_keys":
        hit=cmap(cp[t]["params"]).get((s["owner"],s["path"],s["index"])); lo,hi=e["window"]
        want=sorted([k for k in cmap(live[t]["params"])[(s["owner"],s["path"],s["index"])]["keys"] if not lo<=k["co"][0]<=hi]+e["value"],key=lambda k:k["co"][0])
        if hit is None or hit["keys"]!=want: bad.append(f"C2 splice {e['row']} {s}")
        xs=[k["co"][0] for k in (hit or {}).get("keys",[])]
        if xs!=sorted(xs) or len(xs)!=len(set(xs)): bad.append(f"C2 splice dup/unsorted {e['row']} {s} {xs}")
        continue
    want=[e["value"]] if op=="add_difference" else e["value"]
    if got!=want: bad.append(f"C2 {op} {e['row']} {s}")
print("FILL counts",dict(counts),"bad",bad)
# peaks
for tag,ne1peak,ne4peak in [("Tag | SIZE",490,1104),("Tag | EARLIER",503,1118),("Tag | RECENT",503,1118)]:
    for i in range(3):
        v=ev(ca[(tag,"scale",i)])
        print("TAG",tag,i,"f490/503 area peak",int(np.argmax(v[475:520])+476),round(float(v[475:520].max()),6),
              "NE4 window peak",int(np.argmax(v[1089:1133])+1090),round(float(v[1089:1133].max()),6),
              "at ne4peak",v[ne4peak-1],"at ne1peak",v[ne1peak-1])
for owner in ("Map | houseboat | line | glow C6","Map | cutter | line | glow C6"):
    for i in range(3):
        ident=(owner,'nodes["Bounce"].inputs[0].default_value',i)
        v=ev(cl[ident])[1058:1073]; lv=ev(ll[ident])[1058:1073]
        print("GLOW",owner,i,"copy peak",round(float(v.max()),6),"at f",int(np.argmax(v)+1059),"live peak",round(float(lv.max()),6))
d=speed["values"]["speed_glow_existing"]; ch=d["channel"]
for i in ch["indices"]:
    ident=(ch["owner"],ch["path"],i); v=ev(cl[ident]); lo,hi=d["window"]
    plateau=[f for f in range(lo,hi+1) if abs(v[f-1]-d["peak_rgb"][i])<=1e-6]
    print("SPEED",i,"plateau",plateau,"base f1135",v[1134],d["base_rgb"][i],"copy==live channel",cl[ident]==ll[ident])
print("speed member runs",co[d["member"]]["runs"],"word",d["word_frame"])
print("requirements",[(e["row"],e["value"]["owner"]) for e in c2["entries"] if e["op"]=="requirement"])
# ops census for spelling evidence
ops=collections.Counter(e["op"] for f in (ne1,ne4,speed,c2) for e in f["entries"])
print("OPS census total",sum(ops.values()),dict(ops))
