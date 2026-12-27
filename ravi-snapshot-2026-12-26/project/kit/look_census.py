"""Census of prepared look node setups in the asset libraries, judged
against each unit spec's look groups (KIT-LOOK-NODE-CENSUS).

Why: kit/dryrun_build.py _prepared_look_setup models a library
material's prepared exposure from the spec groups (scalar = Math
ADD(Attribute View Layer prop, rest); colour = one such ADD per
animated component into a Combine Color), because the dry run cannot
read node trees. A library that lost its Combine Color therefore
passes every dry run and dies only in the admitted GEN session, where
kit/build_unit.ensure_look_input refuses by name (no silent film, but
a wasted slot). This reads the real node trees in plain Python
(kit/blend_census.material_node_trees, SDNA, no Blender session) and
judges every look group of every unit spec against the libraries that
spec links, mirroring ensure_look_input/exposed_param exactly:

- owner material exactly once across the spec's linked libraries
  (build_unit L5_look asserts len == 1 in the built scene);
- node and input index exist in that material's tree;
- colour group (components != {0}): input fed by ShaderNodeCombineColor,
  every animated component exposed per component (direct Attribute, or
  Math ADD(Attribute, rest)); a scalar exposure of a colour group is
  named, never passed;
- scalar group ({0}): exposed direct/ADD, or via Combine Color
  component 0 (ensure_look_input accepts both);
- exposed prop is the spec's prop, Attribute type VIEW_LAYER (3),
  Math operation ADD (custom1 0), rest a finite number;
- an unanimated Combine component carrying a look exposure for this
  group is stale and named.

Report-tier: a FAIL prints and files a job; nothing here sits in
front of Blender, a draft or delivery (the GEN read-back remains the
gate). Run: python3 kit/look_census.py [--spec unit3-build/spec ...]
"""
import json
import math
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import blend_census  # noqa: E402

VIEW_LAYER = 3          # NodeShaderAttribute attribute_type (measured, honey probe)
MATH_ADD = 0            # ShaderNodeMath operation in bNode.custom1


def look_groups(params):
    """{(owner, node, input): {component: param}}; mirror of
    build_unit.look_groups, refusing by name instead of asserting."""
    if not isinstance(params, list):
        raise ValueError('look census: look params is not a list: %r' % (params,))
    groups = {}
    for ch in params:
        if not isinstance(ch, dict):
            raise ValueError('look census: look param is not an object: %r' % (ch,))
        if ch.get('replaced_by'):
            continue
        prop = ch.get('prop')
        if not isinstance(prop, str) or prop.count('|') < 3:
            raise ValueError('look census: look prop malformed: %r' % (prop,))
        node, inp, idx = prop.rsplit('|', 3)[1:]
        if not idx.isdigit() or int(idx) not in (0, 1, 2):
            raise ValueError('look census: look component outside 0..2: %r' % prop)
        if not inp.isdigit():
            raise ValueError('look census: look input not a number: %r' % prop)
        if ch.get('index', int(idx)) != int(idx):
            raise ValueError('look census: look index disagrees with prop: %r' % prop)
        owner = ch.get('owner')
        if not isinstance(owner, str) or not owner:
            raise ValueError('look census: look owner malformed: %r' % (owner,))
        g = groups.setdefault((owner, node, int(inp)), {})
        if int(idx) in g:
            raise ValueError('look census: duplicate look component: %r' % prop)
        g[int(idx)] = ch
    return groups


def spec_libraries(spec_dir):
    """Library .blend paths (project-relative) the spec links, from the
    fields build_unit reads: assets.json/sets.json 'library' (string or
    {path}), 'path' and 'asset' values ending .blend."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ('library', 'path', 'asset') and isinstance(v, str) \
                        and v.endswith('.blend') and v not in out:
                    out.append(v)
                if k == 'library' and isinstance(v, dict) \
                        and str(v.get('path', '')).endswith('.blend') \
                        and v['path'] not in out:
                    out.append(v['path'])
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    for name in ('assets.json', 'sets.json'):
        p = os.path.join(spec_dir, name)
        if os.path.isfile(p):
            with open(p) as fh:
                walk(json.load(fh))
    return out


def _exposed(tree, node, idx):
    """(prop, rest) exposed at inputs[(node, idx)], mirroring
    build_unit.exposed_param; (None, problem) when not exposed so."""
    slot = tree['inputs'].get((node, idx))
    if slot is None:
        return None, 'no input %d on node %r' % (idx, node)
    if slot['from'] is None:
        return None, 'input %r[%d] not exposed (unlinked)' % (node, idx)
    src_name, _out = slot['from']
    src = tree['nodes'].get(src_name)
    if src is None:
        return None, 'input %r[%d] fed by unknown node %r' % (node, idx, src_name)
    if src['idname'] == 'ShaderNodeAttribute':
        if src['attr_type'] != VIEW_LAYER:
            return None, 'attribute %r type %r, not VIEW_LAYER' % (src_name, src['attr_type'])
        if not src['attr_name']:
            return None, 'attribute %r has no name' % src_name
        return (src['attr_name'], 0.0), None
    if src['idname'] != 'ShaderNodeMath' or src['custom1'] != MATH_ADD:
        return None, ('input %r[%d] fed by %s %r, not Attribute/Math ADD'
                      % (node, idx, src['idname'], src_name))
    attrs, rests = [], []
    for i in (0, 1):
        s = tree['inputs'].get((src_name, i))
        if s is None:
            return None, 'Math node %r has no input %d' % (src_name, i)
        if s['from'] is None:
            rests.append(s)
        elif tree['nodes'].get(s['from'][0], {}).get('idname') == 'ShaderNodeAttribute':
            attrs.append(s)
    if len(attrs) != 1 or len(rests) != 1:
        return None, 'Math ADD %r is not Attribute + constant rest' % src_name
    at = tree['nodes'][attrs[0]['from'][0]]
    if at['attr_type'] != VIEW_LAYER:
        return None, 'attribute type %r, not VIEW_LAYER' % (at['attr_type'],)
    if not at['attr_name']:
        return None, 'attribute node has no name'
    rest = rests[0]['default']
    if isinstance(rest, bool) or not isinstance(rest, (int, float)) \
            or not math.isfinite(rest):
        return None, 'Math ADD %r rest is not a finite number: %r' % (src_name, rest)
    return (at['attr_name'], float(rest)), None


def judge_group(owner, node, inp, group, censuses):
    """Problems for one look group. censuses: {library path:
    material_node_trees dict} for the libraries the spec links."""
    label = '%s %s[%d] components %s' % (owner, node, inp, sorted(group))
    hits = []
    for lib in sorted(censuses):
        for tree in censuses[lib].get(owner, []):
            if tree['library'] is None:
                hits.append((lib, tree))
    if not hits:
        return ['%s: owner material in none of the linked libraries %s'
                % (label, sorted(censuses))]
    if len(hits) > 1:
        return ['%s: owner material %d times across linked libraries %s'
                % (label, len(hits), [h[0] for h in hits])]
    lib, tree = hits[0]
    if node not in tree['nodes']:
        return ['%s: node %r missing in %s' % (label, node, lib)]
    slot = tree['inputs'].get((node, inp))
    if slot is None:
        return ['%s: no input %d on node %r in %s' % (label, inp, node, lib)]
    problems = []

    def check_component(idx, at_node, at_inp):
        got, problem = _exposed(tree, at_node, at_inp)
        if problem:
            problems.append('%s component %d: %s (%s)' % (label, idx, problem, lib))
        elif got[0] != group[idx]['prop']:
            problems.append('%s component %d: exposed prop %r differs from spec %r (%s)'
                            % (label, idx, got[0], group[idx]['prop'], lib))

    src = tree['nodes'].get(slot['from'][0]) if slot['from'] else None
    if src is not None and src['idname'] == 'ShaderNodeCombineColor':
        comb = slot['from'][0]
        for idx in sorted(group):
            check_component(idx, comb, idx)
        for idx in range(3):
            if idx in group:
                continue
            got, _problem = _exposed(tree, comb, idx)
            if got is not None and got[0].startswith('look|%s|%s|%d|' % (owner, node, inp)):
                problems.append('%s: unanimated component %d carries stale look '
                                'exposure %r (%s)' % (label, idx, got[0], lib))
    elif set(group) == {0}:
        check_component(0, node, inp)
    elif slot['from'] is None:
        problems.append('%s: colour look input not exposed in its library (%s)'
                        % (label, lib))
    else:
        problems.append('%s: colour look input exposed as one scalar, not per '
                        'component: fed by %s %r (%s)'
                        % (label, src['idname'] if src else '?',
                           slot['from'][0], lib))
    return problems


def judge_spec(spec_dir, census_of=None):
    """(problems, counts) for one unit spec folder."""
    census_of = census_of or blend_census.material_node_trees
    with open(os.path.join(spec_dir, 'look.json')) as fh:
        look = json.load(fh)
    groups = look_groups(look.get('params'))
    libs = spec_libraries(spec_dir)
    if not libs:
        return (['%s: no linked libraries found in assets/sets' % spec_dir],
                dict(groups=len(groups), multi=0, libraries=0))
    censuses = {}
    for lib in libs:
        censuses[lib] = census_of(os.path.join(ROOT, lib))
    problems = []
    for (owner, node, inp), group in sorted(groups.items()):
        problems += judge_group(owner, node, inp, group, censuses)
    counts = dict(groups=len(groups),
                  multi=sum(1 for g in groups.values() if set(g) != {0}),
                  libraries=len(libs),
                  materials=sum(len(c) for c in censuses.values()))
    return problems, counts


def main(argv):
    specs = []
    args = list(argv[1:])
    while args:
        a = args.pop(0)
        if a == '--spec' and args:
            specs.append(args.pop(0))
        else:
            print('usage: look_census.py [--spec SPEC_DIR ...]')
            return 2
    if not specs:
        specs = [os.path.join(ROOT, 'unit%d-build' % u, 'spec') for u in (1, 2, 3)]
    bad = 0
    for spec_dir in specs:
        problems, counts = judge_spec(spec_dir)
        print('LOOK-CENSUS %s groups %d multi-component %d libraries %d '
              'materials %d problems %d'
              % (os.path.relpath(spec_dir, ROOT), counts['groups'],
                 counts['multi'], counts['libraries'], counts['materials'],
                 len(problems)))
        for p in problems:
            print('LOOK-CENSUS FAIL', p)
        bad += len(problems)
    print('LOOK-CENSUS %s' % ('FAIL %d' % bad if bad else 'PASS'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
