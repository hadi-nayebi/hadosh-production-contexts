"""kit/look_census.py proof: synthetic node trees, every known-bad
refused by name, plus the live census over unit1/2/3 specs.
Run from PROJ: python3 kit/test_look_census.py"""
import copy
import os
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import look_census as LC  # noqa: E402

FAILS = []


def t(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, extra if not cond else '')
    if not cond:
        FAILS.append(name)


OWNER, NODE = 'Map | canoe | head honey W4b', 'Body'
PROP = 'look|%s|%s|0|%d'


def colour_tree():
    nodes = {NODE: dict(idname='ShaderNodeBsdfDiffuse', custom1=0,
                        attr_name=None, attr_type=None),
             'Look colour | Body|0': dict(idname='ShaderNodeCombineColor',
                                          custom1=0, attr_name=None,
                                          attr_type=None)}
    inputs = {(NODE, 0): dict(name='Color', idname='NodeSocketColor',
                              default=[0.2, 0.2, 0.16, 1.0],
                              **{'from': ('Look colour | Body|0', 0)})}
    for idx in range(3):
        prop = PROP % (OWNER, NODE, idx)
        nodes['Look add | ' + prop] = dict(idname='ShaderNodeMath', custom1=0,
                                           attr_name=None, attr_type=None)
        nodes['Look attr | ' + prop] = dict(idname='ShaderNodeAttribute',
                                            custom1=0, attr_name=prop,
                                            attr_type=3)
        inputs[('Look colour | Body|0', idx)] = dict(
            name='RGB'[idx], idname='NodeSocketFloatFactor', default=0.0,
            **{'from': ('Look add | ' + prop, 0)})
        inputs[('Look add | ' + prop, 0)] = dict(
            name='Value', idname='NodeSocketFloat', default=0.0,
            **{'from': ('Look attr | ' + prop, 0)})
        inputs[('Look add | ' + prop, 1)] = dict(
            name='Value', idname='NodeSocketFloat', default=0.2,
            **{'from': None})
    return dict(library=None, nodes=nodes, inputs=inputs)


def group(idxs=(0, 1, 2)):
    return {i: dict(owner=OWNER, prop=PROP % (OWNER, NODE, i), index=i)
            for i in idxs}


def judge(tree, grp=None, lib='unit3-build/assets/u3_props.blend'):
    return LC.judge_group(OWNER, NODE, 0, grp or group(),
                          {lib: {OWNER: [tree]}})


t('prepared colour group passes', judge(colour_tree()) == [], judge(colour_tree()))

# Brief known-bad: library material with scalar exposure for a
# 3-component group is named.
scalar = colour_tree()
scalar['inputs'][(NODE, 0)]['from'] = ('Look add | ' + PROP % (OWNER, NODE, 0), 0)
p = judge(scalar)
t('scalar exposure for colour group named',
  len(p) == 1 and 'exposed as one scalar' in p[0] and OWNER in p[0], p)

unlinked = colour_tree()
unlinked['inputs'][(NODE, 0)]['from'] = None
p = judge(unlinked)
t('unlinked colour input named', len(p) == 1 and 'not exposed' in p[0], p)

lost = colour_tree()   # Combine Color lost: component inputs unlinked
for idx in range(3):
    lost['inputs'][('Look colour | Body|0', idx)]['from'] = None
p = judge(lost)
t('lost per-component exposure named x3',
  len(p) == 3 and all('not exposed' in x for x in p), p)

wrong_prop = colour_tree()
wrong_prop['nodes']['Look attr | ' + PROP % (OWNER, NODE, 1)]['attr_name'] = 'look|other|Body|0|1'
p = judge(wrong_prop)
t('wrong exposed prop named', len(p) == 1 and 'differs from spec' in p[0], p)

wrong_type = colour_tree()
wrong_type['nodes']['Look attr | ' + PROP % (OWNER, NODE, 2)]['attr_type'] = 0
p = judge(wrong_type)
t('non-VIEW_LAYER attribute named', len(p) == 1 and 'VIEW_LAYER' in p[0], p)

not_add = colour_tree()
not_add['nodes']['Look add | ' + PROP % (OWNER, NODE, 0)]['custom1'] = 1
p = judge(not_add)
t('non-ADD Math named', len(p) == 1 and 'not Attribute/Math ADD' in p[0], p)

nan_rest = colour_tree()
nan_rest['inputs'][('Look add | ' + PROP % (OWNER, NODE, 0), 1)]['default'] = float('nan')
p = judge(nan_rest)
t('NaN rest named', len(p) == 1 and 'finite' in p[0], p)

bool_rest = colour_tree()
bool_rest['inputs'][('Look add | ' + PROP % (OWNER, NODE, 0), 1)]['default'] = True
p = judge(bool_rest)
t('bool rest named', len(p) == 1 and 'finite' in p[0], p)

stale = colour_tree()
p = judge(stale, group((0, 1)))
t('stale unanimated component named',
  len(p) == 1 and 'stale look exposure' in p[0], p)

t('two-component group on prepared tree passes',
  judge(colour_tree(), group((0, 1))) != [] and
  all('stale' in x for x in judge(colour_tree(), group((0, 1)))))

p = LC.judge_group(OWNER, NODE, 0, group(), {'a.blend': {}})
t('owner in no library named', len(p) == 1 and 'none of the linked' in p[0], p)

p = LC.judge_group(OWNER, NODE, 0, group(),
                   {'a.blend': {OWNER: [colour_tree()]},
                    'b.blend': {OWNER: [colour_tree()]}})
t('owner twice across libraries named',
  len(p) == 1 and '2 times' in p[0], p)

p = LC.judge_group(OWNER, 'Nope', 0, group(), {'a.blend': {OWNER: [colour_tree()]}})
t('missing node named', len(p) == 1 and 'missing' in p[0], p)

p = LC.judge_group(OWNER, NODE, 9, group(), {'a.blend': {OWNER: [colour_tree()]}})
t('missing input named', len(p) == 1 and 'no input 9' in p[0], p)

# Scalar group: direct ADD and Combine-component-0 both pass (consumer
# ensure_look_input accepts both); unlinked scalar refuses.
direct = colour_tree()
direct['inputs'][(NODE, 0)]['from'] = ('Look add | ' + PROP % (OWNER, NODE, 0), 0)
t('scalar group direct ADD passes', judge(direct, group((0,))) == [],
  judge(direct, group((0,))))
t('scalar group via Combine component 0 passes',
  all('stale' in x for x in judge(colour_tree(), group((0,)))))
bare = colour_tree()
bare['inputs'][(NODE, 0)]['from'] = None
p = judge(bare, group((0,)))
t('unlinked scalar named', len(p) == 1 and 'not exposed' in p[0], p)

# Malformed spec params refuse by name, never crash or pass empty.
for name, params in (
        ('params not a list', {}),
        ('param not an object', ['x']),
        ('prop malformed', [dict(owner=OWNER, prop='look|x')]),
        ('component 3', [dict(owner=OWNER, prop=PROP % (OWNER, NODE, 3))]),
        ('duplicate component', [dict(owner=OWNER, prop=PROP % (OWNER, NODE, 0)),
                                 dict(owner=OWNER, prop=PROP % (OWNER, NODE, 0))]),
        ('owner missing', [dict(prop=PROP % (OWNER, NODE, 0))])):
    try:
        LC.look_groups(params)
        t('malformed refused: ' + name, False, 'no refusal')
    except ValueError as e:
        t('malformed refused: ' + name, 'look census:' in str(e), e)

# Live: every unit spec judged against its real linked libraries.
for unit in (1, 2, 3):
    problems, counts = LC.judge_spec(
        os.path.join(ROOT, 'unit%d-build' % unit, 'spec'))
    t('live unit%d census clean (%d groups, %d multi)'
      % (unit, counts['groups'], counts['multi']),
      problems == [] and counts['groups'] > 0, problems[:3])

print('FAILURES', FAILS if FAILS else 'none')
sys.exit(1 if FAILS else 0)
