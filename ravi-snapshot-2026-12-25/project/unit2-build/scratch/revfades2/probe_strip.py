# REV-U2-FADES-2 probe: after strip_old_dissolve, does the kept layer's image still reach Composite?
import sys, types, os
sys.path.insert(0, "kit"); bpy=types.ModuleType("bpy"); bpy.data=types.SimpleNamespace(objects=types.SimpleNamespace(remove=lambda o, do_unlink=True: None)); sys.modules["bpy"]=bpy; import fades as F
class S:
    def __init__(s, n): s.node=n; s.links=[]
class N:
    def __init__(s, name, t, layer=None):
        s.name=name; s.type=t; s.layer=layer
        d={0:S(s),1:S(s)} if t!='COMPOSITE' else {'Image':S(s)}
        s.inputs=type('I',(dict,),{'__iter__':lambda d: iter(d.values())})(d); s.outputs={'Image':S(s)}
class L:
    def new(s,a,b): b.links.append(types.SimpleNamespace(from_node=a.node,to_node=b.node,from_socket=a)); a.links.append(b)
class Ns(list):
    def remove(s,n):
        list.remove(s,n)
        for m in s:           # Blender drops links touching a removed node
            for i in m.inputs: i.links=[l for l in i.links if l.from_node is not n]
class VLs(list):
    def __getitem__(s,k): return list.__getitem__(s,k) if isinstance(k,int) else next(v for v in s if v.name==k)
def reaches(node, target):
    if node is target: return True
    return any(reaches(l.from_node, target) for i in node.inputs for l in i.links)
for topo in ('FIX1 direct: mix->composite', 'mix->grade->composite (selftest fixture)'):
    keep=N('RL keep','R_LAYERS','View Layer'); dead=N('RL under','R_LAYERS','Under'); mix=N('Dissolve mix','MIX_RGB'); comp=N('Composite','COMPOSITE')
    nodes=[keep,dead,mix,comp]; lk=L()
    lk.new(keep.outputs['Image'],mix.inputs[0]); lk.new(dead.outputs['Image'],mix.inputs[1])
    if 'grade' in topo:
        g=N('Grade mix','MIX_RGB'); nodes.insert(3,g); lk.new(mix.outputs['Image'],g.inputs[0]); lk.new(g.outputs['Image'],comp.inputs['Image'])
    else:
        lk.new(mix.outputs['Image'],comp.inputs['Image'])
    nt=types.SimpleNamespace(nodes=Ns(nodes),links=lk)
    sc=types.SimpleNamespace(view_layers=VLs([types.SimpleNamespace(name='View Layer'),types.SimpleNamespace(name='Under')]),objects=[],use_nodes=True,node_tree=nt)
    F.strip_old_dissolve(sc)
    print('%-45s kept layer reaches Composite: %s; nodes left %s' % (topo, reaches(comp, keep), [n.name for n in nt.nodes]))
