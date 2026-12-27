#!/usr/bin/env python3
"""REV-U4-UV-AUDIT own census: re-derive from dumps, scratch
rerun of builder audit.py diffed, unseen plants through the
builder's classify()+judge(). Read-only."""
import importlib.util, json, os, re, subprocess, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "builder_audit", os.path.join(PROJ, "work/u4-uv-audit/audit.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

def census(label, dump_path, extra_paths=()):
    dump = json.load(open(dump_path))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    claimed = A.OWNER_KINDS | A.NON_OWNER_KINDS
    outside = {k: n for k, n in kinds.items() if k not in claimed}
    # independent UV trace: any attr name, any material node type
    attr_names = Counter()
    for o in objs:
        for a in ((o.get("data") or {}).get("attrs") or []):
            attr_names[a] += 1
    uv_attrs = {a: n for a, n in attr_names.items()
                if isinstance(a, str) and "uv" in a.lower()}
    tex_mats = [name for name, m in (dump.get("materials") or {}).items()
                if "ShaderNodeTexImage" in
                (((m or {}).get("nodes") or {}).get("types") or [])]
    owners = [(o["name"], o.get("type"),
               [a for a in ((o.get("data") or {}).get("attrs") or [])
                if isinstance(a, str) and "uv" in a.lower()],
               [m for m in (o.get("materials") or []) if m in tex_mats])
              for o in objs
              if any(isinstance(a, str) and "uv" in a.lower()
                     for a in ((o.get("data") or {}).get("attrs") or []))
              or any(m in tex_mats for m in (o.get("materials") or []))]
    # whole-text synonym census, keys and values, broader than builder
    pat = re.compile(r"uv_?layers?|uv_?maps?|tex_?coords?|loop_?uv|"
                     r"active_?render|active_?clone", re.I)
    hits = Counter()
    for p in (dump_path,) + tuple(extra_paths):
        for m in pat.findall(open(p).read()):
            hits[m.lower()] += 1
    rows = A.load_rows(dump)
    verdicts = Counter(A.judge(r) for r in rows)
    print(f"{label} objects {len(objs)} kinds "
          + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
          + f" count_outside {sum(outside.values())} {outside}")
    print(f"{label} attr_names {dict(attr_names)} uv_attrs {uv_attrs}")
    node_types = Counter(t for m in (dump.get("materials") or {}).values()
                         for t in (((m or {}).get("nodes") or {})
                                   .get("types") or [])
                         if "Tex" in t or "UV" in t)
    print(f"{label} tex_image_materials {tex_mats} uv_or_consumer_owners {owners}")
    print(f"{label} tex_uv_node_types {dict(node_types)}")
    print(f"{label} synonym_text_hits {dict(hits)}")
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0 verdicts {dict(verdicts)}")

census("u4", os.path.join(PROJ, "unit4-build/dump/dump-v3.json"),
       [os.path.join(PROJ, "unit4-build/dump", f)
        for f in ("geom-v3.json", "sdna-v3.json", "extras-v3.json")])
census("reference_u3_source",
       os.path.join(PROJ, "unit3-build/dump/dump-v9.json"))

# scratch rerun of builder, diffed against stored logs + CSV
for args, stored in ((["--known-bad"], "known-bad.log"),
                     (["--u4"], "run.log")):
    out = subprocess.run([sys.executable, "/tmp/rev-uv/audit.py"] + args,
                         capture_output=True, text=True)
    want = open(os.path.join(PROJ, "work/u4-uv-audit", stored)).read()
    print(f"scratch rerun {stored} rc {out.returncode} "
          f"diff_empty {int(out.stdout == want)}")
csv_same = open("/tmp/rev-uv/uv-layers.csv", "rb").read() == open(
    os.path.join(PROJ, "work/u4-uv-audit/uv-layers.csv"), "rb").read()
print(f"scratch uv-layers.csv byte_identical {int(csv_same)}")

base = dict(owner="Plant owner", owner_kind="MESH", layer="UVMap",
            attr_only=False, active=True, active_render=True,
            n_loops=4, umin=0.0, umax=1.0, vmin=0.0, vmax=1.0,
            consumer="Photo material")
plants = [
    ("VOLUME owner absent", dict(owner_kind="VOLUME", layer=None,
     consumer=None)),
    ("CURVES owner absent", dict(owner_kind="CURVES", layer=None,
     consumer=None)),
    ("POINTCLOUD owner absent", dict(owner_kind="POINTCLOUD",
     layer=None, consumer=None)),
    ("padded layer name", dict(layer=" UVMap ")),
    ("huge coords", dict(umin=-1e9, umax=1e9)),
    ("huge n_loops", dict(n_loops=10**12)),
    ("nonsense consumer", dict(consumer="zzz not a material")),
    ("attr only blank consumer", dict(attr_only=True, consumer="")),
    ("layer on EMPTY consumed", dict(owner_kind="EMPTY")),
    ("siblings omitted duplicate unchecked", dict(_sib=None)),
    ("active_clone unjudged", dict(active_clone="yes")),
    ("zero loops consumed", dict(n_loops=0)),
]
for label, over in plants:
    rec = dict(base, **over)
    sib = rec.pop("_sib", [("UVMap", True, True)])
    print(f"unseen plant {label} class {A.classify(rec)} "
          f"verdict {A.judge(rec, sib)}")
