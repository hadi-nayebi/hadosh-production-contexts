# fake-bpy test of gen_proof_dump.look_reader_auto (no Blender): discovers keyed+driven node-tree paths, reads evaluated values
import ast, types
src = open('unit1-build/gen_proof_dump.py').read()
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == 'look_reader_auto'][0]
class FC:
    def __init__(s, p, i=0): s.data_path, s.array_index = p, i
class AD:
    def __init__(s, keyed, driven): s.action = types.SimpleNamespace(fcurves=keyed) if keyed else None; s.drivers = driven
class NT:
    def __init__(s, ad, vals): s.animation_data, s.vals = ad, vals
    def path_resolve(s, p): return s.vals[p]
class ID:
    def __init__(s, name, nt): s.name, s.node_tree = name, nt
    def evaluated_get(s, dg): return ID(s.name, NT(s.node_tree.animation_data, {k: (tuple(x * 10 for x in v) if isinstance(v, tuple) else v * 10) for k, v in s.node_tree.vals.items()})) if dg == 'EVAL' else s
m1 = ID('Clear plate', NT(AD([FC('nodes["P"].inputs[21].default_value')], [FC('nodes["M"].inputs[0].default_value')]),
                        {'nodes["P"].inputs[21].default_value': 0.5, 'nodes["M"].inputs[0].default_value': 0.25}))
m2 = ID('Static', NT(None, {}))
col = ID('Col', NT(AD([FC('nodes["E"].inputs[0].default_value', 1)], []), {'nodes["E"].inputs[0].default_value': (0.1, 0.2, 0.3, 1)}))
bpy = types.SimpleNamespace(data=types.SimpleNamespace(materials=[m1, m2, col], node_groups=[], worlds=[]))
sc = types.SimpleNamespace(world=None, animation_data=None)
g = dict(bpy=bpy, sc=sc); exec(compile(ast.Module([fn], []), 'x', 'exec'), g)
out = g['look_reader_auto']()
names = [n for n, _ in out]; vals = {n: f('EVAL') for n, f in out}
print(names); print(vals)
assert len(out) == 3, 'keyed + driven + indexed'
assert vals['look|mat|Clear plate|nodes["P"].inputs[21].default_value|0'] == 5.0, 'reads evaluated ID'
assert abs(vals['look|mat|Col|nodes["E"].inputs[0].default_value|1'] - 2.0) < 1e-9, 'array index'
assert not any('Static' in n for n in names), 'unanimated skipped'
print('LOOK AUTO FAKE TEST PASS 4/4')
