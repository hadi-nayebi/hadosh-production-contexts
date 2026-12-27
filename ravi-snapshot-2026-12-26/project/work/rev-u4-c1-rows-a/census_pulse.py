"""Census: pulse members = objects whose pre-merge hide runs equal a pulse ring's runs, or descendants of ring/edge.
Claimed set (build_rows_a OG-4): ring + edge per pulse."""
import json
pre=json.load(open('work/u4-spec-merge/spec-before/u4-hide-render.json'))['objects']
lay=json.load(open('unit4-build/spec/layout.json'))['objects']
claimed={'B037 | Radial light','B037 | Radial light edge','B037 | Radial light.001','B037 | Radial light edge.001'}
runs=[pre[o]['runs'] for o in claimed]
mem={o for o,v in pre.items() if isinstance(v,dict) and v.get('runs') in runs}
par={o:v.get('parent') for o,v in lay.items() if isinstance(v,dict)}
def anc(o):
    while par.get(o):
        o=par[o]; yield o
mem|={o for o in par if any(a in claimed for a in anc(o))}
out=sorted(mem-claimed)
print('members',len(mem),'outside claimed set',len(out),out)
