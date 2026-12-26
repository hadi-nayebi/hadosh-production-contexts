"""REV-U2-STRIP probe: strip_old_dissolve on FIX1's REAL MixRGB socket order (Fac, Image, Image).
FIX1 dissolve.py: plate(live layer)->mix.inputs[1], clean(Under the prints)->mix.inputs[2], Fac keyed unlinked.
Cases: A real direct, B real + grade, C Fac LINKED from a Value node (kept image must still win).
Usage: python3 probe_real_sockets.py <path to fades.py>"""
import sys, types, importlib.util
spec = importlib.util.spec_from_file_location('fades_probe', sys.argv[1]); F = importlib.util.module_from_spec(spec)
sys.modules.setdefault('bpy', types.SimpleNamespace(data=types.SimpleNamespace(objects=types.SimpleNamespace(remove=lambda *a, **k: None))))
spec.loader.exec_module(F)

class Sock:
    def __init__(s, node, name): s.node = node; s.name = name; s.links = []
class Ins(dict):
    def __iter__(s): return iter(s.values())
class Node:
    def __init__(s, name, typ, layer=None):
        s.name = name; s.type = typ; s.layer = layer
        if typ == 'COMPOSITE': s.inputs = Ins({'Image': Sock(s, 'Image')})
        elif typ == 'MIX_RGB': s.inputs = Ins({0: Sock(s, 'Fac'), 1: Sock(s, 'Image'), 2: Sock(s, 'Image_001')})
        else: s.inputs = Ins({})
        s.outputs = {'Image': Sock(s, 'Image'), 'Value': Sock(s, 'Value')}
class Links(list):
    def new(s, a, b):
        l = types.SimpleNamespace(from_node=a.node, to_node=b.node, from_socket=a, to_socket=b); b.links.append(l); s.append(l); return l
class Nodes(list):
    def __init__(s, it, lk): super().__init__(it); s._l = lk
    def remove(s, n):
        list.remove(s, n)
        for l in [l for l in s._l if l.from_node is n or l.to_node is n]:
            s._l.remove(l); l.to_socket.links.remove(l) if l in l.to_socket.links else None
class VLs(list):
    def __getitem__(s, k): return list.__getitem__(s, k) if isinstance(k, int) else next(v for v in s if v.name == k)

def scene(case):
    lk = Links(); keep = Node('RL live', 'R_LAYERS', 'View Layer'); dead = Node('RL under', 'R_LAYERS', 'Under the prints')
    mix = Node('Dissolve', 'MIX_RGB'); comp = Node('Composite', 'COMPOSITE'); nodes = [keep, dead, mix, comp]
    if case == 'C':
        val = Node('Fac value', 'VALUE'); nodes.append(val); lk.new(val.outputs['Value'], mix.inputs[0])
    lk.new(keep.outputs['Image'], mix.inputs[1]); lk.new(dead.outputs['Image'], mix.inputs[2])
    if case == 'B':
        g = Node('Grade', 'MIX_RGB'); nodes.append(g); lk.new(mix.outputs['Image'], g.inputs[1]); lk.new(g.outputs['Image'], comp.inputs['Image'])
    else:
        lk.new(mix.outputs['Image'], comp.inputs['Image'])
    vls = VLs([types.SimpleNamespace(name='View Layer'), types.SimpleNamespace(name='Under the prints')])
    return types.SimpleNamespace(view_layers=vls, objects=[], use_nodes=True, node_tree=types.SimpleNamespace(nodes=Nodes(nodes, lk), links=lk)), keep, comp

def image_path_from(node, target, seen=()):
    """kept layer's IMAGE reaches target through image sockets only (Fac sockets do not carry the picture)."""
    if node is target: return True
    return any(image_path_from(l.from_node, target, seen + (node.name,)) for i in node.inputs for l in i.links
               if i.name != 'Fac' and l.from_node.name not in seen and l.from_socket.name == 'Image')
for case in 'ABC':
    sc, keep, comp = scene(case)
    F.strip_old_dissolve(sc)
    src = [(l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name) for l in sc.node_tree.links]
    print(case, 'kept image reaches Composite:', image_path_from(comp, keep), '| links:', src)
