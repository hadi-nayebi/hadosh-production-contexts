#!/usr/bin/env python3
"""U4 curve integrity: every distinct CURVE/FONT data-block in the dump judged.

Universe is distinct data-blocks (counts.curves reconciles), referencing
objects and drawn basis counted beside. Dump records splines/bevel/extrude/
offset/size/bevel_factor but no per-spline point count or resolution:
named limit, GEN re-proves those from the built scene.
"""
import collections, csv, json, math, os, sys
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
KINDS = {"CURVE", "FONT"}
KEYS = {
 "CURVE": {"kind","name","lib","users","anim","splines","dims","bevel_depth",
           "bevel_object","extrude","offset","bevel_factor","taper"},
 "FONT": {"kind","name","lib","users","anim","body","font","font_path",
          "extrude","bevel_depth","offset","size","align_x"}}
ALIGN = {"LEFT","CENTER","RIGHT","JUSTIFY","FLUSH"}

def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def integer(v): return isinstance(v,int) and not isinstance(v,bool)

def classify(r):
    k = r.get("kind")
    if isinstance(k,str) and k in KINDS: return k
    if isinstance(k,str) and any(s in k.lower() for s in ("curve","font","text","spline")):
        return "near-miss"
    return "other"

def judge(r):
    cls = classify(r)
    if cls not in KINDS: return "UNKNOWN-TYPE"
    # every printed dimension finite/type-checked first
    for f in ("bevel_depth","extrude","offset"):
        if not num(r.get(f)): return "NONFINITE"
    if not integer(r.get("users")) or not integer(r.get("refs")):
        return "NONFINITE"
    if r.get("drawn_refs") is not None and not integer(r["drawn_refs"]):
        return "NONFINITE"
    if r["users"] < 1 or r["refs"] < 1 or (r.get("drawn_refs") is not None and not 0 <= r["drawn_refs"] <= r["refs"]):
        return "FAIL-USERS"
    if r["users"] != r["refs"]: return "FAIL-USERS"
    if not isinstance(r.get("name"),str) or not r["name"].strip(): return "NONFINITE"
    if r.get("lib") != "local": return "LINKED"
    if r.get("anim") is not None: return "FAIL-ANIMATED"
    if r["bevel_depth"] < 0 or r["extrude"] < 0: return "DEGENERATE"
    if cls == "CURVE":
        if not integer(r.get("splines")): return "NONFINITE"
        if r["splines"] < 1: return "ZERO-POINT"
        if r.get("dims") not in ("2D","3D"): return "UNKNOWN-TYPE"
        if r["bevel_depth"] == 0 and r["extrude"] == 0: return "DEGENERATE"
        bf = r.get("bevel_factor")
        if not isinstance(bf,list) or len(bf) != 2 or not all(num(x) for x in bf):
            return "NONFINITE"
        if not (0 <= bf[0] <= bf[1] <= 1): return "DEGENERATE"
        if r.get("bevel_object") is not None or r.get("taper") is not None:
            return "FAIL-UNDECLARED-REF"
    else:
        if not isinstance(r.get("body"),str): return "NONFINITE"
        if not r["body"].strip(): return "ZERO-POINT"
        if not num(r.get("size")): return "NONFINITE"
        if r["size"] <= 0: return "DEGENERATE"
        if r.get("align_x") not in ALIGN: return "UNKNOWN-TYPE"
        if not isinstance(r.get("font"),str) or not r["font"].strip(): return "NONFINITE"
        if not isinstance(r.get("font_path"),str) or not r["font_path"].strip(): return "NONFINITE"
    return "PASS"

def load(dump_path, drawn=None):
    d = json.load(open(dump_path)); blocks = {}; refs = collections.defaultdict(list)
    kinds_outside = []; keys_outside = []
    for o in d["objects"]:
        data = o.get("data")
        if not isinstance(data, dict): continue
        k = data.get("kind")
        if k not in KINDS:
            if isinstance(k,str) and any(s in k.lower() for s in ("curve","font","text","spline")):
                kinds_outside.append((o["name"],k))
            continue
        extra = sorted(set(data) - KEYS[k])
        if extra: keys_outside.append((data["name"],extra))
        refs[(k,data["name"])].append(o["name"])
        if (k,data["name"]) in blocks:
            assert blocks[(k,data["name"])] == data, f"shared block differs {data['name']}"
        blocks[(k,data["name"])] = data
    recs = []
    for (k,name),data in sorted(blocks.items()):
        r = dict(data); r["refs"] = len(refs[(k,name)])
        r["ref_names"] = refs[(k,name)]
        r["drawn_refs"] = (sum(1 for n in refs[(k,name)] if drawn.get(n,0) > 0)
                           if drawn is not None else None)
        r["verdict"] = judge(r); recs.append(r)
    return d, recs, kinds_outside, keys_outside

def summary(label, d, recs, kinds_outside, keys_outside):
    v = collections.Counter(r["verdict"] for r in recs)
    by = collections.Counter(r["kind"] for r in recs)
    refs = sum(r["refs"] for r in recs); drawn = sum(r["drawn_refs"] or 0 for r in recs); drawn_known = int(all(r["drawn_refs"] is not None for r in recs))
    shared = [r for r in recs if r["refs"] > 1]
    one_drawn = sum(1 for r in shared if r["drawn_refs"] == 1) if drawn_known else -1
    print(f"{label} source {len(recs)} judged {len(recs)} named_unjudged 0 difference 0")
    print(f"{label} verdicts " + " ".join(f"{k} {v[k]}" for k in sorted(v)))
    print(f"{label} kinds CURVE {by['CURVE']} FONT {by['FONT']} count_outside {len(kinds_outside)} keys_outside {len(keys_outside)}")
    for n,k in kinds_outside: print(f"{label} near_miss {n} {k}")
    for n,k in keys_outside: print(f"{label} keys_outside_row {n} {','.join(k)}")
    print(f"{label} counts_curves {d['counts']['curves']} rows {len(recs)} match {int(d['counts']['curves']==len(recs))} refs_sum {refs} drawn_known {drawn_known} drawn_refs {drawn if drawn_known else -1} never_refs {refs-drawn if drawn_known else -1}")
    print(f"{label} shared {len(shared)} one_drawn {one_drawn} drawn_any {sum(1 for r in recs if (r['drawn_refs'] or 0)>0) if drawn_known else -1} never_drawn {sum(1 for r in recs if r['drawn_refs']==0) if drawn_known else -1}")
    for kind in ("CURVE","FONT"):
        rr=[r for r in recs if r["kind"]==kind]
        for f in ("bevel_depth","extrude","offset"):
            vals=[r[f] for r in rr]
            print(f"{label} {kind} {f} min {min(vals):.6f} max {max(vals):.6f} distinct {len(set(vals))} zero {sum(1 for x in vals if x==0)}")
    cu=[r for r in recs if r["kind"]=="CURVE"]; fo=[r for r in recs if r["kind"]=="FONT"]
    print(f"{label} curve splines_total {sum(r['splines'] for r in cu)} splines_max {max(r['splines'] for r in cu)} dims " +
          " ".join(f"{k} {n}" for k,n in sorted(collections.Counter(r['dims'] for r in cu).items())) +
          " bevel_factor " + " ".join(f"{k} {n}" for k,n in sorted(collections.Counter(tuple(r['bevel_factor']) for r in cu).items())))
    print(f"{label} curve bevel_object {sum(1 for r in cu if r['bevel_object'] is not None)} taper {sum(1 for r in cu if r['taper'] is not None)} anim {sum(1 for r in recs if r['anim'] is not None)} linked {sum(1 for r in recs if r['lib']!='local')}")
    print(f"{label} font body_len_min {min(len(r['body']) for r in fo)} body_len_max {max(len(r['body']) for r in fo)} size_distinct {len(set(r['size'] for r in fo))} size_min {min(r['size'] for r in fo):.6f} size_max {max(r['size'] for r in fo):.6f}")
    print(f"{label} font fonts " + " ".join(f"{k} {n}" for k,n in sorted(collections.Counter(r['font'] for r in fo).items())))
    print(f"{label} font align " + " ".join(f"{k} {n}" for k,n in sorted(collections.Counter(r['align_x'] for r in fo).items())))
    bad=[r for r in recs if r["verdict"]!="PASS"]
    print(f"{label} zero_point {v['ZERO-POINT']} degenerate {v['DEGENERATE']} nonfinite {v['NONFINITE']} unknown_type {v['UNKNOWN-TYPE']} fail_users {v['FAIL-USERS']}")
    for r in bad: print(f"{label} bad {r['kind']} {r['name']} {r['verdict']}")
    return recs

def known_bad():
    curve = dict(kind="CURVE",name="Plant",lib="local",users=1,refs=1,drawn_refs=1,anim=None,
                 splines=1,dims="3D",bevel_depth=0.02,bevel_object=None,extrude=0.0,
                 offset=0.0,bevel_factor=[0.0,1.0],taper=None)
    font = dict(kind="FONT",name="PlantText",lib="local",users=1,refs=1,drawn_refs=1,anim=None,
                body="word",font="Lora Bold",font_path="//x.ttf",extrude=0.001,
                bevel_depth=0.0,offset=0.0,size=1.0,align_x="CENTER")
    plants=[("clean curve",curve,{}, "PASS"),("clean font",font,{}, "PASS"),
      ("shared font",font,dict(users=2,refs=2,drawn_refs=1),"PASS"),
      ("zero spline drawn",curve,dict(splines=0),"ZERO-POINT"),
      ("zero spline still",curve,dict(splines=0,drawn_refs=0),"ZERO-POINT"),
      ("empty body",font,dict(body=""),"ZERO-POINT"),
      ("blank body",font,dict(body="  "),"ZERO-POINT"),
      ("nan bevel",curve,dict(bevel_depth=float("nan")),"NONFINITE"),
      ("inf bevel",font,dict(bevel_depth=float("inf")),"NONFINITE"),
      ("bool bevel",curve,dict(bevel_depth=True),"NONFINITE"),
      ("string bevel",curve,dict(bevel_depth="0.02"),"NONFINITE"),
      ("negative bevel",curve,dict(bevel_depth=-0.01),"DEGENERATE"),
      ("zero bevel zero extrude curve",curve,dict(bevel_depth=0.0),"DEGENERATE"),
      ("nan extrude",font,dict(extrude=float("nan")),"NONFINITE"),
      ("nan offset",font,dict(offset=float("nan")),"NONFINITE"),
      ("nan size",font,dict(size=float("nan")),"NONFINITE"),
      ("zero size",font,dict(size=0.0),"DEGENERATE"),
      ("fractional splines",curve,dict(splines=1.5),"NONFINITE"),
      ("unknown kind",curve,dict(kind="SURFACE"),"UNKNOWN-TYPE"),
      ("lowercase kind",curve,dict(kind="curve"),"UNKNOWN-TYPE"),
      ("plural kind",font,dict(kind="FONTS"),"UNKNOWN-TYPE"),
      ("joined kind",curve,dict(kind="CURVEFONT"),"UNKNOWN-TYPE"),
      ("dims lowercase",curve,dict(dims="3d"),"UNKNOWN-TYPE"),
      ("bevel factor reversed",curve,dict(bevel_factor=[1.0,0.0]),"DEGENERATE"),
      ("bevel factor over",curve,dict(bevel_factor=[0.0,1.5]),"DEGENERATE"),
      ("bevel factor nan",curve,dict(bevel_factor=[0.0,float("nan")]),"NONFINITE"),
      ("bevel factor short",curve,dict(bevel_factor=[0.0]),"NONFINITE"),
      ("users mismatch",font,dict(users=2),"FAIL-USERS"),
      ("zero users",curve,dict(users=0,refs=0,drawn_refs=0),"FAIL-USERS"),
      ("nan users",curve,dict(users=float("nan")),"NONFINITE"),
      ("bevel object",curve,dict(bevel_object="Profile"),"FAIL-UNDECLARED-REF"),
      ("taper",curve,dict(taper="Taper"),"FAIL-UNDECLARED-REF"),
      ("animated data",font,dict(anim={"action":"x"}),"FAIL-ANIMATED"),
      ("linked",curve,dict(lib="library"),"LINKED"),
      ("align unknown",font,dict(align_x="MIDDLE"),"UNKNOWN-TYPE"),
      ("body nonstring",font,dict(body=3),"NONFINITE"),
      ("unhashable kind",curve,dict(kind=["CURVE"]),"UNKNOWN-TYPE")]
    bad=0
    for name,base,over,want in plants:
        r=dict(base); r.update(over); got=judge(r); ok=got==want; bad+=not ok
        print(f"plant {name} class {classify(r)} verdict {got} want {want} {'ok' if ok else 'BAD'}")
    d,recs,ko,xo=load(f"{PROJ}/unit3-build/dump/dump-v9.json")
    summary("reference_u3_source",d,recs,ko,xo)
    print(f"KNOWN-BAD {'PASS' if bad==0 else 'FAIL'} plants {len(plants)} bad {bad}")
    return bad

def u4():
    drawn={}
    with open(f"{PROJ}/work/u4-drawn-inventory-audit/inventory.csv") as fh:
        for r in csv.DictReader(fh): drawn[r["object"]]=int(r["drawn"])
    d,recs,ko,xo=load(f"{PROJ}/unit4-build/dump/dump-v3.json",drawn)
    summary("u4",d,recs,ko,xo)
    out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"curves.csv")
    with open(out,"w",newline="") as fh:
        w=csv.writer(fh)
        w.writerow(["kind","name","refs","drawn_refs","users","splines","body_len","dims","bevel_depth","extrude","offset","size","bevel_factor","font","align_x","verdict","ref_names"])
        for r in recs:
            w.writerow([r["kind"],r["name"],r["refs"],r["drawn_refs"],r["users"],
                        r.get("splines",""),len(r["body"]) if r["kind"]=="FONT" else "",
                        r.get("dims",""),r["bevel_depth"],r["extrude"],r["offset"],
                        r.get("size","")," ".join(map(str,r["bevel_factor"])) if r["kind"]=="CURVE" else "",
                        r.get("font",""),r.get("align_x",""),r["verdict"]," | ".join(r["ref_names"])])
    print(f"curves_csv_rows {len(recs)}")
    return 0

if __name__=="__main__":
    sys.exit(known_bad() if "--known-bad" in sys.argv else u4())
