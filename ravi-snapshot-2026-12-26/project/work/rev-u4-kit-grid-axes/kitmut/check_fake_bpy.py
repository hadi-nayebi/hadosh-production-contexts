#!/usr/bin/env python3
"""Fake-bpy node/socket fidelity check (SYS-FAKE-BPY-FIDELITY, Dec 25 2026).

Revealed problem: plain-Python fakes modelled Blender nodes Blender does not
have -- dryrun/selftest Combine Color had 4 inputs, Blender 4.3 has 3
(Red/Green/Blue, no Alpha) -- so wiring passed every plain-Python check and
died only inside the admitted Blender session (U2-BUILDER-L5-ALPHA). A fake
that is more permissive than Blender proves nothing about the real build.

Method: golden-file / contract testing against the real API surface. The
contract is kit/node_sockets.json, dumped from real Blender 4.3.2 by
kit/dump_node_sockets.py in ONE Ravi-admitted session (never hand-typed).
This checker, in plain Python:
  1. enumerates every node type kit code creates (AST literal scan of kit/
     non-test sources; a dynamic creation call is a named problem, so
     enumeration cannot silently miss a type). Creation shapes recognised,
     finite list from live kit: x.nodes.new(...), aliased collections
     (N/n/nodes or any name bound to a .nodes collection, incl. self.n.new),
     the wrapper g.node(...)/self.node(...), and a bare new(...)/node(...)
     bound method. The wrapper DEFINITION (def node(self, kind):
     self.n.new(kind)) is exempt -- its call sites are the creation calls
     and are checked. Link creation (L.new(a, b)) and bpy.data/fcurve/
     element .new(...) are not node creation and are never flagged;
  2. enumerates every fake-bpy socket model in kit selftests + dryrun_build
     (Node.SPEC dicts, the compositor _Node socket dicts in BOTH directions
     -- branch ins dicts, the else-branch ins dict for instantiated types
     with no branch (R_LAYERS/VALUE), and the generic outputs dict modelled
     for every type -- and dryrun FakeNode's explicit FakeSockets models);
  3. asserts the table's rows are exactly created-union-fake-modelled types,
     both ways -- a new node type or fake without a table row fails;
  4. asserts each fake model matches the table exactly (names/order/count,
     per direction modelled; a fake socket may use the socket's identifier
     where Blender's display name repeats, e.g. Math Value_001). An extra
     fake socket fails naming node type and socket index; a truncated fake
     fails naming the first missing index.

Boundary, stated: sockets are compared at each node type's DEFAULT state as
dumped. Node types whose sockets change with a property (ShaderNodeMix
data_type, VectorMath/Math operation, StoreNamedAttribute data_type/domain,
TrimCurve mode, NodeGroupInput/Output interface) are dumped at default; a
fake modelling a non-default variant must say so and will fail here until the
table grows a variant row -- fail closed, never silently pass. Out of scope:
Blender evaluation/render output, linked-library contents, non-node bpy APIs
(spec keys are SYS-BUILDER-DRYRUN's).

Usage:
  python3 kit/check_fake_bpy.py            live check (needs the dumped table)
  python3 kit/check_fake_bpy.py --selftest fixture proof, no table needed
  python3 kit/check_fake_bpy.py --list     print the enumerated sets as JSON
Exit 1 on any problem; a missing table is a named failure, never a pass.
"""
import ast
import json
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(KIT, 'node_sockets.json')
NODE_PREFIXES = ('ShaderNode', 'GeometryNode', 'CompositorNode', 'FunctionNode',
                 'NodeGroupInput', 'NodeGroupOutput')
# Compositor fake type strings (node.type) -> bl_idname. 'MIX' is deliberately
# unmapped: kit/fades.py reads type 'MIX' but no kit code creates it and its
# 4.3 bl_idname is unverified; the dump session probes candidates and the
# mapping is added from that evidence, not guessed here.
COMPOSITOR_TYPE_MAP = {'MIX_RGB': 'CompositorNodeMixRGB',
                       'ALPHAOVER': 'CompositorNodeAlphaOver',
                       'COMPOSITE': 'CompositorNodeComposite',
                       'R_LAYERS': 'CompositorNodeRLayers',
                       'VALUE': 'CompositorNodeValue'}


def _is_node_type(s):
    return isinstance(s, str) and s.startswith(NODE_PREFIXES)


def _kit_sources():
    return sorted(f for f in os.listdir(KIT) if f.endswith('.py'))


def _receiver_is_nodes(recv, names, attrs):
    """Receiver is a node collection: x.nodes, an alias bound to one
    (N, L = nt.nodes, nt.links), self.n, or the kit conventions N/n/nodes."""
    if isinstance(recv, ast.Name):
        return recv.id in names or recv.id in ('N', 'n', 'nodes')
    if isinstance(recv, ast.Attribute):
        return recv.attr == 'nodes' or recv.attr in attrs \
            or recv.attr in ('n', 'N')
    return False


def _aliases(tree):
    """Names/attrs bound to a .nodes collection, and names bound to its
    bound .new method (mk = nt.nodes.new), by assignment in this file."""
    names, attrs, bound = set(), set(), set()
    assigns = [n for n in ast.walk(tree)
               if isinstance(n, (ast.Assign, ast.AnnAssign))]
    for _ in range(len(assigns) + 1):
        grew = False
        for node in assigns:
            targets = node.targets if isinstance(node, ast.Assign) \
                else [node.target]
            pairs = []
            for tgt in targets:
                if isinstance(tgt, (ast.Tuple, ast.List)) and \
                        isinstance(node.value, (ast.Tuple, ast.List)) and \
                        len(tgt.elts) == len(node.value.elts):
                    pairs += list(zip(tgt.elts, node.value.elts))
                else:
                    pairs.append((tgt, node.value))
            for tgt, val in pairs:
                is_nodes = (isinstance(val, ast.Attribute)
                            and (val.attr == 'nodes' or val.attr in attrs)) \
                    or (isinstance(val, ast.Name) and val.id in names)
                is_bound = (isinstance(val, ast.Attribute)
                            and val.attr == 'new'
                            and _receiver_is_nodes(val.value, names, attrs)) \
                    or (isinstance(val, ast.Name) and val.id in bound)
                for bag, key in ((names, tgt.id if isinstance(tgt, ast.Name)
                                  else None),
                                 (attrs, tgt.attr if isinstance(tgt, ast.Attribute)
                                  else None)):
                    if is_nodes and key and key not in bag:
                        bag.add(key); grew = True
                if is_bound and isinstance(tgt, ast.Name) \
                        and tgt.id not in bound:
                    bound.add(tgt.id); grew = True
        if not grew:
            break
    return names, attrs, bound


def _creation_shape(call, names, attrs, bound):
    """Spelling of a node-creation call, or None. Finite live shapes:
    x.nodes.new / N.new / n.new / self.n.new / alias.new, the wrapper
    g.node / self.node, bare new(...) / node(...) bound methods. Link
    creation (L.new(a, b)) and bpy.data/fcurve/element .new are not
    node creation: their receivers are none of the above."""
    func = call.func
    if isinstance(func, ast.Attribute):
        if func.attr == 'new' and _receiver_is_nodes(func.value, names, attrs):
            return ast.unparse(func)
        if func.attr == 'node':
            return ast.unparse(func)
    if isinstance(func, ast.Name) and (func.id in bound
                                       or func.id in ('new', 'node')):
        return func.id
    return None


def created_node_types(sources=None):
    """Node types kit (non-test) code creates or compares bl_idname against.

    Returns (types:set, problems:list). A creation call (any shape in
    _creation_shape) with a non-literal argument is a problem: enumeration
    must never silently miss a type. Sole exemption: the wrapper
    definition itself (def node(self, kind): self.n.new(kind)) -- its
    .node(...) call sites are creation calls and are checked there.
    sources: {filename: text} for selftest probes; default live kit."""
    if sources is None:
        sources = {fn: open(os.path.join(KIT, fn)).read()
                   for fn in _kit_sources()
                   if not fn.startswith(('selftest', 'test_',
                                         'check_fake_bpy',
                                         'dump_node_sockets'))}
    types, problems = set(), []
    for fn in sorted(sources):
        tree = ast.parse(sources[fn], fn)
        names, attrs, bound = _aliases(tree)

        def visit(node, wrapper_param=None):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = node.args.args
                wrapper_param = None
                if node.name == 'node' and len(args) >= 2:
                    wrapper_param = args[1].arg
            if isinstance(node, ast.Call):
                for arg in node.args[:1]:
                    if isinstance(arg, ast.Constant) and _is_node_type(arg.value):
                        types.add(arg.value)
                shape = _creation_shape(node, names, attrs, bound)
                if shape is not None:
                    arg = node.args[0] if node.args else next(
                        (kw.value for kw in node.keywords if kw.arg == 'type'),
                        None)
                    if arg is None:
                        problems.append(
                            '%s:%d %s() with no node-type argument: not '
                            'enumerable' % (fn, node.lineno, shape))
                    elif isinstance(arg, ast.Constant):
                        if not _is_node_type(arg.value):
                            problems.append(
                                '%s:%d %s(%r): not a known node type, not '
                                'enumerable' % (fn, node.lineno, shape,
                                                arg.value))
                    elif wrapper_param and isinstance(arg, ast.Name) \
                            and arg.id == wrapper_param \
                            and shape.endswith('.new'):
                        pass  # wrapper definition; call sites checked
                    else:
                        problems.append(
                            '%s:%d dynamic %s(%s): node type not enumerable'
                            % (fn, node.lineno, shape, ast.unparse(arg)))
            if isinstance(node, ast.Compare):
                for sub in [node.left] + node.comparators:
                    if isinstance(sub, ast.Constant) and _is_node_type(sub.value):
                        types.add(sub.value)
            for child in ast.iter_child_nodes(node):
                visit(child, wrapper_param)

        visit(tree)
    return types, problems


def _str_list(node):
    if isinstance(node, (ast.List, ast.Tuple)) and all(
            isinstance(e, ast.Constant) and isinstance(e.value, str)
            for e in node.elts):
        return [e.value for e in node.elts]
    return None


def fake_models(sources=None):
    """Every fake-bpy socket model in kit selftests + dryrun_build.py.

    Returns (models, problems); a model is dict(source, node_type, inputs,
    outputs) with inputs/outputs a name list or None when that direction is
    not modelled. Shapes recognised, mechanically:
      * SPEC dicts: {'ShaderNodeX': ('TYPE', [inputs], [outputs]), ...}
      * compositor _Node: ins = {0: _Sock(self, 'Fac', ...), ...} under
        `if type_ == 'MIX_RGB'` / `elif type_ in (...)` branches, the
        else-branch ins dict for instantiated types with no branch, and
        the generic self.outputs = {...} dict modelled for every type
        (see _compositor_models)
      * dryrun FakeNode: `if bl_idname == 'X': self.inputs = FakeSockets((...))`
    A SPEC-shaped dict whose value does not parse is a named problem.
    sources: {filename: text} for selftest probes; default live kit."""
    if sources is None:
        sources = {fn: open(os.path.join(KIT, fn)).read()
                   for fn in _kit_sources()
                   if fn.startswith('selftest') or fn == 'dryrun_build.py'}
    models, problems = [], []
    for fn in sorted(sources):
        tree = ast.parse(sources[fn], fn)
        for node in ast.walk(tree):
            # SPEC dicts
            if isinstance(node, ast.Dict) and node.keys and all(
                    isinstance(k, ast.Constant) and _is_node_type(k.value)
                    for k in node.keys):
                for k, v in zip(node.keys, node.values):
                    ins = outs = None
                    if isinstance(v, ast.Tuple) and len(v.elts) == 3:
                        ins, outs = _str_list(v.elts[1]), _str_list(v.elts[2])
                    if ins is None or outs is None:
                        problems.append('%s:%d fake SPEC for %s does not parse as '
                                        '(type, [inputs], [outputs])'
                                        % (fn, v.lineno, k.value))
                    else:
                        models.append(dict(source=fn, node_type=k.value,
                                           inputs=ins, outputs=outs))
            # dryrun FakeNode explicit socket models
            if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                    and isinstance(node.test.left, ast.Name)
                    and node.test.left.id == 'bl_idname'
                    and len(node.test.comparators) == 1
                    and isinstance(node.test.comparators[0], ast.Constant)
                    and _is_node_type(node.test.comparators[0].value)):
                ntype = node.test.comparators[0].value
                for stmt in node.body:
                    if (isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                            and isinstance(stmt.value.func, ast.Name)
                            and stmt.value.func.id == 'FakeSockets'
                            and stmt.value.args):
                        names = _str_list(stmt.value.args[0])
                        direction = stmt.targets[0].attr  # inputs / outputs
                        if names is None:
                            problems.append('%s:%d dryrun fake %s %s does not parse'
                                            % (fn, stmt.lineno, ntype, direction))
                        else:
                            m = dict(source=fn, node_type=ntype,
                                     inputs=None, outputs=None)
                            m[direction] = names
                            models.append(m)
    models += _compositor_models(problems, sources)
    return models, problems


def _sock_dict_names(d, fn, what, problems):
    """Ordered socket names from a {key: _Sock(self, 'Name', ...)} dict,
    or None with a named problem. Empty dict -> [] (a modelled direction
    with no sockets, compared like any other, never dropped)."""
    pairs = list(zip(d.keys, d.values))
    if pairs and all(isinstance(k, ast.Constant)
                     and isinstance(k.value, int) for k, _ in pairs):
        pairs.sort(key=lambda kv: kv[0].value)
    names = []
    for k, v in pairs:
        if not (isinstance(k, ast.Constant)
                and isinstance(k.value, (int, str))
                and isinstance(v, ast.Call) and len(v.args) >= 2
                and isinstance(v.args[1], ast.Constant)
                and isinstance(v.args[1].value, str)):
            problems.append('%s:%d compositor fake %s socket dict does not '
                            'parse as {key: _Sock(self, name)}'
                            % (fn, getattr(v, 'lineno', d.lineno), what))
            return None
        names.append(v.args[1].value)
    return names


def _branch_types(test):
    if not (isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name)
            and test.left.id == 'type_'):
        return None
    types = []
    for comp in test.comparators:
        if isinstance(comp, ast.Constant) and isinstance(comp.value, str):
            types.append(comp.value)
        elif isinstance(comp, ast.Tuple):
            types += [e.value for e in comp.elts
                      if isinstance(e, ast.Constant)
                      and isinstance(e.value, str)]
    return types


def _compositor_models(problems, sources):
    """Compositor _Node fakes, every modelled direction.

    Branch ins dicts map to their branch type_ strings; the else-branch
    ins dict (live: {} ) is the inputs model for every instantiated
    _Node type with no branch (live: R_LAYERS, VALUE); the generic
    self.outputs dict (live: Image/Value for every type) is the outputs
    model for every type, so it is compared once the table lands instead
    of passing uncompared. An instantiated type with no branch and no
    else, a dynamic _Node type, or an unparseable socket dict is a named
    problem. Unmapped type strings (MIX) stay named problems, no model."""
    out = []
    for fn in sorted(sources):
        tree = ast.parse(sources[fn], fn)
        instantiated = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                    and node.func.id == '_Node' and len(node.args) >= 2:
                t = node.args[1]
                if isinstance(t, ast.Constant) and isinstance(t.value, str):
                    if t.value not in instantiated:
                        instantiated.append(t.value)
                else:
                    problems.append(
                        '%s:%d dynamic _Node(%s): compositor fake type not '
                        'enumerable' % (fn, node.lineno, ast.unparse(t)))
        # if/elif/else chains on type_: process heads only, walk the chain
        nested = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.If) and _branch_types(node.test) is not None:
                for stmt in node.orelse:
                    if isinstance(stmt, ast.If):
                        nested.add(id(stmt))
        branch, else_inputs, else_seen = {}, None, False
        for node in ast.walk(tree):
            if not isinstance(node, ast.If) or id(node) in nested \
                    or _branch_types(node.test) is None:
                continue
            cur = node
            while isinstance(cur, ast.If) \
                    and _branch_types(cur.test) is not None:
                for stmt in cur.body:
                    if isinstance(stmt, ast.Assign) and stmt.targets \
                            and isinstance(stmt.targets[0], ast.Name) \
                            and stmt.targets[0].id == 'ins' \
                            and isinstance(stmt.value, ast.Dict):
                        names = _sock_dict_names(
                            stmt.value, fn, 'inputs', problems)
                        for t in _branch_types(cur.test):
                            branch[t] = (names, stmt.lineno)
                if len(cur.orelse) == 1 and isinstance(cur.orelse[0], ast.If):
                    cur = cur.orelse[0]
                else:
                    for stmt in cur.orelse:
                        if isinstance(stmt, ast.Assign) and stmt.targets \
                                and isinstance(stmt.targets[0], ast.Name) \
                                and stmt.targets[0].id == 'ins' \
                                and isinstance(stmt.value, ast.Dict):
                            else_seen = True
                            else_inputs = _sock_dict_names(
                                stmt.value, fn, 'else inputs', problems)
                    cur = None
        # Generic outputs dict: only inside the function holding the
        # type_ branch chain (the compositor _Node.__init__), never the
        # SPEC/dryrun fakes' self.outputs = Socks(...) assignments.
        outputs, outputs_seen = None, False
        branch_funcs = [n for n in ast.walk(tree)
                        if isinstance(n, (ast.FunctionDef,
                                          ast.AsyncFunctionDef))
                        and any(isinstance(c, ast.If)
                                and _branch_types(c.test) is not None
                                for c in ast.walk(n))]
        for node in [c for f in branch_funcs for c in ast.walk(f)]:
            if isinstance(node, ast.Assign) and node.targets \
                    and isinstance(node.targets[0], ast.Attribute) \
                    and node.targets[0].attr == 'outputs':
                outputs_seen = True
                if isinstance(node.value, ast.Dict):
                    outputs = _sock_dict_names(node.value, fn, 'outputs',
                                               problems)
                else:
                    problems.append(
                        '%s:%d compositor fake outputs assignment does not '
                        'parse as a socket dict; direction unenumerated'
                        % (fn, node.lineno))
        if not branch and not instantiated:
            continue
        if not outputs_seen:
            problems.append(
                '%s: compositor fake models no outputs dict; outputs '
                'direction unenumerated' % fn)
        def emit(t, inputs, lineno):
            if t in COMPOSITOR_TYPE_MAP:
                out.append(dict(source=fn,
                                node_type=COMPOSITOR_TYPE_MAP[t],
                                inputs=list(inputs) if inputs is not None
                                else None,
                                outputs=list(outputs) if outputs is not None
                                else None))
            else:
                problems.append(
                    "%s:%d compositor fake type %r has no verified "
                    "bl_idname mapping; probe it in the dump session "
                    "and add it to COMPOSITOR_TYPE_MAP from evidence"
                    % (fn, lineno, t))
        for t, (names, lineno) in branch.items():
            emit(t, names, lineno)
        for t in instantiated:
            if t in branch:
                continue
            if not else_seen:
                problems.append(
                    '%s: compositor fake type %r instantiated but has no '
                    'branch and no else ins dict; inputs unenumerated'
                    % (fn, t))
            else:
                emit(t, else_inputs, 0)
    return out


def compare(models, table):
    """Exact fake-vs-table comparison. Returns problem strings."""
    problems = []
    rows = table.get('nodes', {})
    for m in models:
        row = rows.get(m['node_type'])
        if row is None:
            problems.append('%s: fake %s has no table row' % (m['source'], m['node_type']))
            continue
        for direction in ('inputs', 'outputs'):
            fake = m[direction]
            if fake is None:
                continue
            real = row[direction]
            for i, name in enumerate(fake):
                if i >= len(real):
                    problems.append(
                        '%s: fake %s %s[%d] %r does not exist in Blender %s '
                        '(real count %d: %s)' % (
                            m['source'], m['node_type'], direction, i, name,
                            table.get('blender_version', '?'), len(real),
                            [s['name'] for s in real]))
                elif name not in (real[i]['name'], real[i]['identifier']):
                    problems.append(
                        '%s: fake %s %s[%d] is %r, Blender has %r (identifier %r)'
                        % (m['source'], m['node_type'], direction, i, name,
                           real[i]['name'], real[i]['identifier']))
            if len(fake) < len(real):
                problems.append(
                    '%s: fake %s %s truncated at %d, Blender has %d '
                    '(first missing [%d] %r)' % (
                        m['source'], m['node_type'], direction, len(fake),
                        len(real), len(fake), real[len(fake)]['name']))
    return problems


def check(table_path=TABLE):
    created, problems = created_node_types()
    models, mproblems = fake_models()
    problems += mproblems
    modelled = {m['node_type'] for m in models}
    if not os.path.exists(table_path):
        problems.append(
            'table missing: %s does not exist -- run kit/dump_node_sockets.py '
            'in ONE Ravi-admitted Blender session (after RENDER-U2 preview '
            'admission); the check fails closed until then' % table_path)
        return problems, created, models
    table = json.load(open(table_path))
    if not str(table.get('blender_version', '')).startswith('4.3'):
        problems.append('table blender_version %r is not 4.3.x'
                        % table.get('blender_version'))
    if table.get('generated_by') != 'kit/dump_node_sockets.py':
        problems.append('table generated_by %r is not kit/dump_node_sockets.py '
                        '(hand-typed tables are refused)' % table.get('generated_by'))
    rows = set(table.get('nodes', {}))
    want = created | modelled
    for t in sorted(want - rows):
        problems.append('table has no row for %s (created or fake-modelled)' % t)
    for t in sorted(rows - want):
        problems.append('table row %s is neither created nor fake-modelled '
                        '(stale row)' % t)
    problems += compare(models, table)
    return problems, created, models


def _fixture_table():
    def sock(name, ident=None, typ='VALUE'):
        return dict(name=name, identifier=ident or name, type=typ)
    return dict(blender_version='4.3.2', generated_by='kit/dump_node_sockets.py',
                nodes={
                    'ShaderNodeCombineColor': dict(
                        inputs=[sock('Red'), sock('Green'), sock('Blue')],
                        outputs=[sock('Color', typ='RGBA')]),
                    'ShaderNodeMath': dict(
                        inputs=[sock('Value'), sock('Value', 'Value_001'),
                                sock('Value', 'Value_002')],
                        outputs=[sock('Value')]),
                    # Fixture compositor rows isolating the generic-outputs
                    # failure (not a claim about real Blender socket lists;
                    # the dumped table is the only real one).
                    'CompositorNodeComposite': dict(
                        inputs=[sock('Image')], outputs=[]),
                    'CompositorNodeMixRGB': dict(
                        inputs=[sock('Fac'), sock('Image'),
                                sock('Image', 'Image_001')],
                        outputs=[sock('Image')]),
                    'CompositorNodeAlphaOver': dict(
                        inputs=[sock('Fac'), sock('Image'),
                                sock('Image', 'Image_001')],
                        outputs=[sock('Image')]),
                    'CompositorNodeRLayers': dict(
                        inputs=[], outputs=[sock('Image'), sock('Alpha')]),
                    'CompositorNodeValue': dict(
                        inputs=[], outputs=[sock('Value')]),
                })


def selftest():
    fails = []

    def t(name, cond, detail=''):
        print(('PASS ' if cond else 'FAIL ') + name + ((' -- ' + str(detail)) if detail and not cond else ''))
        if not cond:
            fails.append(name)

    table = _fixture_table()
    exact = [dict(source='fixture', node_type='ShaderNodeCombineColor',
                  inputs=['Red', 'Green', 'Blue'], outputs=['Color'])]
    t('exact fake passes', compare(exact, table) == [], compare(exact, table))
    bad4 = [dict(source='fixture', node_type='ShaderNodeCombineColor',
                 inputs=['Red', 'Green', 'Blue', 'Alpha'], outputs=['Color'])]
    p = compare(bad4, table)
    t('4th Combine Color input fails naming type and index 3',
      len(p) == 1 and 'ShaderNodeCombineColor' in p[0] and '[3]' in p[0], p)
    trunc = [dict(source='fixture', node_type='ShaderNodeCombineColor',
                  inputs=['Red', 'Green'], outputs=['Color'])]
    p = compare(trunc, table)
    t('truncated fake fails naming first missing index',
      any('truncated' in x and '[2]' in x for x in p), p)
    wrong = [dict(source='fixture', node_type='ShaderNodeCombineColor',
                  inputs=['Red', 'Blue', 'Green'], outputs=['Color'])]
    t('wrong order fails', compare(wrong, table) != [])
    ident = [dict(source='fixture', node_type='ShaderNodeMath',
                  inputs=['Value', 'Value_001', 'Value_002'], outputs=['Value'])]
    t('identifier spelling passes (Math Value_001)', compare(ident, table) == [],
      compare(ident, table))
    norow = [dict(source='fixture', node_type='ShaderNodeEmission',
                  inputs=[], outputs=[])]
    t('fake without table row fails', compare(norow, table) != [])
    created, cprob = created_node_types()
    t('enumeration finds ShaderNodeCombineColor created by kit',
      'ShaderNodeCombineColor' in created, sorted(created))
    t('no dynamic nodes.new in kit', cprob == [], cprob)
    models, mprob = fake_models()
    modelled = {(m['source'], m['node_type']) for m in models}
    t('enumeration finds dryrun Combine Color fake',
      ('dryrun_build.py', 'ShaderNodeCombineColor') in modelled, sorted(modelled))
    t('enumeration finds SPEC fakes (fades + leader_fade)',
      ('selftest_fades.py', 'ShaderNodeMixShader') in modelled
      and ('selftest_leader_fade.py', 'ShaderNodeAddShader') in modelled,
      sorted(modelled))
    t('enumeration finds compositor MixRGB fake',
      ('selftest_fades.py', 'CompositorNodeMixRGB') in modelled, sorted(modelled))
    t('unmapped compositor MIX fake is a named problem, never dropped',
      any("'MIX'" in x for x in mprob), mprob)
    dry = [m for m in models if m['source'] == 'dryrun_build.py'
           and m['node_type'] == 'ShaderNodeCombineColor'][0]
    t('live dryrun Combine Color fake is exactly Red/Green/Blue',
      dry['inputs'] == ['Red', 'Green', 'Blue'], dry)
    # Alias/wrapper creation shapes (REV-SYS-FAKE-BPY-FIDELITY): dynamic
    # argument through every live shape fails by name; literal enumerates.
    for src in ('tree.nodes.new(kind)', 'N.new(kind)', 'n.new(kind)',
                'N = tree.nodes\nN.new(kind)',
                'alias = tree.nodes\nalias.new(kind)',
                'self.n.new(kind)', 'g.node(kind)', 'self.node(kind)',
                'new(kind)', 'mk = nt.nodes.new\nmk(kind)'):
        _, probs = created_node_types({'probe.py': src})
        t('dynamic creation flagged: %s' % src.splitlines()[-1],
          len(probs) == 1 and 'not enumerable' in probs[0], probs)
    for src in ("N.new('ShaderNodeMath')", "n.new('ShaderNodeMath')",
                "self.n.new('ShaderNodeMath')", "g.node('ShaderNodeMath')",
                "new('ShaderNodeMath')"):
        got, probs = created_node_types({'probe.py': src})
        t('literal creation enumerates: %s' % src,
          'ShaderNodeMath' in got and probs == [], (got, probs))
    got, probs = created_node_types({'probe.py':
        'class G:\n    def node(self, kind):\n'
        '        return self.n.new(kind)\n'
        "g.node('ShaderNodeMath')\n"})
    t('wrapper definition exempt, literal call site enumerates',
      'ShaderNodeMath' in got and probs == [], (got, probs))
    _, probs = created_node_types({'probe.py':
        'class G:\n    def node(self, kind):\n'
        '        return self.n.new(kind)\n'
        'g.node(kind)\n'})
    t('dynamic wrapper call site flagged once, naming g.node',
      len(probs) == 1 and 'g.node(kind)' in probs[0], probs)
    _, probs = created_node_types({'probe.py':
        'L.new(a, b)\nlink(a, b)\nbpy.data.objects.new(name, me)\n'
        'act.fcurves.new(path)\ncr.elements.new(x)\n'
        "md = ob.modifiers.new(name, 'NODES')\n"})
    t('link/data/fcurve/element .new are not node creation', probs == [], probs)
    _, probs = created_node_types({'probe.py': "N.new('FooNode')"})
    t('unknown literal node type fails by name',
      len(probs) == 1 and 'FooNode' in probs[0], probs)
    # Compositor fake: every modelled direction enumerated.
    comp = {m['node_type']: m for m in models
            if m['source'] == 'selftest_fades.py'
            and m['node_type'].startswith('CompositorNode')}
    t('live compositor models incl. else-branch R_LAYERS/VALUE',
      set(comp) == {'CompositorNodeComposite', 'CompositorNodeMixRGB',
                    'CompositorNodeAlphaOver', 'CompositorNodeRLayers',
                    'CompositorNodeValue'}, sorted(comp))
    t('live compositor generic outputs enumerated for every type',
      all(m['outputs'] == ['Image', 'Value'] for m in comp.values()), comp)
    t('live compositor else inputs are the empty model, not dropped',
      comp['CompositorNodeRLayers']['inputs'] == []
      and comp['CompositorNodeValue']['inputs'] == [], comp)
    probe_src = (
        "class _Node:\n"
        "    def __init__(self, name, type_):\n"
        "        if type_ == 'COMPOSITE':\n"
        "            ins = {'Image': _Sock(self, 'Image')}\n"
        "        elif type_ in ('MIX_RGB', 'ALPHAOVER'):\n"
        "            ins = {0: _Sock(self, 'Fac'), 1: _Sock(self, 'Image'),"
        " 2: _Sock(self, 'Image_001')}\n"
        "        else:\n            ins = {}\n"
        "        self.inputs = ins\n"
        "        self.outputs = {'Image': _Sock(self, 'Image'),"
        " 'Value': _Sock(self, 'Value')}\n"
        "a = _Node('rl', 'R_LAYERS'); b = _Node('v', 'VALUE')\n"
        "c = _Node('comp', 'COMPOSITE'); d = _Node('mix', 'MIX_RGB')\n")
    pmodels, pprobs = fake_models({'probe.py': probe_src})
    p = compare(pmodels, table)
    t('compositor wrong generic outputs fail naming type and index',
      pprobs == []
      and any('CompositorNodeComposite outputs[0]' in x for x in p)
      and any('CompositorNodeMixRGB outputs[1]' in x for x in p)
      and any('CompositorNodeRLayers outputs[1]' in x for x in p)
      and any('CompositorNodeValue outputs[0]' in x for x in p), (p, pprobs))
    _, pprobs = fake_models({'probe.py': probe_src.replace(
        "        else:\n            ins = {}\n", '')})
    t('instantiated type with no branch and no else is a named problem',
      any('no branch and no else' in x for x in pprobs), pprobs)
    _, pprobs = fake_models({'probe.py': probe_src + "e = _Node('x', kind)\n"})
    t('dynamic _Node type is a named problem',
      any('dynamic _Node(kind)' in x for x in pprobs), pprobs)
    emodels, _ = fake_models({'probe.py': probe_src.replace(
        "{'Image': _Sock(self, 'Image'), 'Value': _Sock(self, 'Value')}",
        '{}')})
    t('empty generic outputs model compared, not dropped (truncated)',
      all(m['outputs'] == [] for m in emodels)
      and any('truncated' in x for x in compare(emodels, table)),
      emodels)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tp = os.path.join(td, 't.json')
        bad = _fixture_table(); bad['generated_by'] = 'hand'
        json.dump(bad, open(tp, 'w'))
        p, _, _ = check(table_path=tp)
        t('hand-typed table refused', any('hand-typed' in x for x in p), p)
        bad = _fixture_table(); bad['blender_version'] = '4.2.0'
        json.dump(bad, open(tp, 'w'))
        p, _, _ = check(table_path=tp)
        t('wrong Blender version refused', any('not 4.3' in x for x in p), p)
        bad = _fixture_table()
        bad['nodes']['ShaderNodeTexVoronoi'] = dict(inputs=[], outputs=[])
        json.dump(bad, open(tp, 'w'))
        p, _, _ = check(table_path=tp)
        t('stale extra table row fails (set equality, table side)',
          any('stale row' in x for x in p), p)
        t('missing table rows fail (set equality, kit side)',
          any('table has no row for ShaderNodeCombineColor' not in x
              and 'table has no row for' in x for x in p), p)
    problems, _, _ = check(table_path=os.path.join(KIT, 'no-such-table.json'))
    t('missing table fails closed by name',
      any('table missing' in x for x in problems), problems)
    print('SELFTEST %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
    return 1 if fails else 0


def main(argv):
    if '--selftest' in argv:
        return selftest()
    created, _ = created_node_types()
    models, _ = fake_models()
    if '--list' in argv:
        print(json.dumps(dict(created=sorted(created),
                              fake_models=models), indent=1, sort_keys=True))
        return 0
    problems, created, models = check()
    print('fake-bpy fidelity: %d node types created, %d fake models checked'
          % (len(created), len(models)))
    for m in models:
        print('  %s %s inputs=%s outputs=%s'
              % (m['source'], m['node_type'], m['inputs'], m['outputs']))
    for p in problems:
        print('FAIL ' + p)
    print('FAKE-BPY FIDELITY %s (%d problems)'
          % ('PASS' if not problems else 'FAIL', len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
