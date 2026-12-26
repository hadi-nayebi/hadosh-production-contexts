import json, os, re, glob
ROOT='/home/hatch/workspace/projects/section-zero-blender'
SPEC=os.path.join(ROOT,'unit3-build/spec')

# 1. independent marker enumeration
def walk(node, path, out, fname):
    if isinstance(node, dict):
        for k,v in node.items(): walk(v, f"{path}.{k}" if path else k, out, fname)
    elif isinstance(node, list):
        for i,v in enumerate(node): walk(v, f"{path}[{i}]", out, fname)
    elif isinstance(node, str) and 'TODO_DUMP' in node:
        out.append((fname, path, node))

markers=[]; status_prose=[]
for f in sorted(glob.glob(SPEC+'/*.json')):
    name=os.path.basename(f)
    if name in ('catalogue-allow.json','CONSUMED-PINS.json'): continue
    d=json.load(open(f)); out=[]; walk(d,'',out,name)
    for fn,p,v in out:
        (status_prose if p=='_status' or p.endswith('._status') else markers).append((fn,p))
print(f"my markers={len(markers)} status_prose={len(status_prose)}")
for fn,p in status_prose: print("  prose:",fn,p)

mp=json.load(open(os.path.join(ROOT,'unit3-build/spec-fill-map.json')))
print("map json type:", type(mp).__name__, "keys:", list(mp)[:8] if isinstance(mp,dict) else len(mp))
rows = mp['rows'] if isinstance(mp,dict) and 'rows' in mp else mp
print("map rows:", len(rows))
print("row keys:", sorted(rows[0].keys()))
map_paths=[r.get('spec_path') or r.get('path') for r in rows]
my_paths=[f"{fn}.{p}" if not p.startswith('[') else f"{fn}{p}" for fn,p in markers]
# normalise: map uses file.path ; mine file.path too
ms, ys = set(map_paths), set(my_paths)
print("in map not mine:", sorted(ms-ys)[:20])
print("in mine not map:", sorted(ys-ms)[:20])
print("dup map paths:", len(map_paths)-len(ms))

tsv=[l.rstrip('\n').split('\t') for l in open(SPEC+'/TODO-FILL.tsv') if l.strip()]
print("tsv rows:", len(tsv), "cols:", [len(r) for r in tsv[:3]], "first:", tsv[0])

# 2. distinct sources cited
srcs={}
for r in rows:
    s=r.get('source','')
    for tok in re.findall(r'dump/[\w.\-{}]+|read_keys\.py|extract_spec\.py|blend_census|DERIVED|DECISION|LATER|GEOMETRY GAP|SOURCE GAP|EXPAND|strips\.json|transcript|SPEC_KEYS|check_skeleton|dryrun|roundtrip', s):
        srcs[tok]=srcs.get(tok,0)+1
print("source tokens:", dict(sorted(srcs.items(), key=lambda x:-x[1])))

# rows with empty source/transform/proof
for r in rows:
    if not r.get('source') or not r.get('transform') or not r.get('proof'):
        print("EMPTY FIELD:", r)
