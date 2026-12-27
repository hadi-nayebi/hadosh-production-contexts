"""REV-U5-PROPS-LIB own probe: run inside Blender on u5_props.blend.
blender -b unit5-build/assets/u5_props.blend --factory-startup --python this
Compares live datablocks vs spec/assets.json + layout.json; known-bads
mutate the extracted state dict in memory and must fail by name."""
import copy, json, math, os, sys
import bpy

ROOT = os.getcwd()
A = json.load(open(os.path.join(ROOT, 'unit5-build/spec/assets.json')))
LAY = json.load(open(os.path.join(ROOT, 'unit5-build/spec/layout.json')))['objects']
PROOF = json.load(open(os.path.join(ROOT, 'unit5-build/proof/u5-props-extract.json')))

def state():
    objs = {}
    for o in bpy.data.objects:
        if o.library is not None:
            continue
        objs[o.name] = dict(
            type=o.type, parent=o.parent.name if o.parent else None,
            loc=list(o.location), quat=list(o.rotation_quaternion),
            scale=list(o.scale), color=list(o.color),
            hide_render=bool(o.hide_render), hide_viewport=bool(o.hide_viewport),
            rot_mode=o.rotation_mode,
            sz_fade=(float(o['sz_fade']) if 'sz_fade' in o else None),
            mats=[s.material.name if s.material else None for s in o.material_slots],
            constraints=len(o.constraints),
            anim=bool(o.animation_data and (o.animation_data.action or o.animation_data.drivers)),
            font=(o.data.font.name if o.type == 'FONT' and o.data.font else None),
            body=(o.data.body if o.type == 'FONT' else None))
    colls = {c.name: sorted(o.name for o in c.objects) for c in bpy.data.collections if c.library is None}
    root_children = []
    root = bpy.data.collections.get(A['animated_root']['collection'])
    if root:
        root_children = sorted(c.name for c in root.children)
    mats = {}
    for m in bpy.data.materials:
        if m.library is None:
            nt = m.node_tree
            nodes = {n.name: n for n in nt.nodes} if nt else {}
            at = nodes.get('SZ fade | attr')
            prep = bool(at and at.type == 'ATTRIBUTE' and at.attribute_type == 'INSTANCER'
                        and at.attribute_name == 'sz_fade'
                        and 'SZ fade | add0' in nodes and 'SZ fade | mix' in nodes
                        and 'SZ fade | transparent' in nodes)
            mats[m.name] = dict(sz_fade=prep, fake=bool(m.use_fake_user),
                                anim=bool(m.animation_data and m.animation_data.action))
    fonts = {f.name: dict(filepath=f.filepath, packed=bool(f.packed_file))
             for f in bpy.data.fonts if f.library is None}
    images = {i.name: dict(filepath=i.filepath, packed=bool(i.packed_file), users=i.users)
              for i in bpy.data.images if i.library is None}
    return dict(objs=objs, colls=colls, root_children=root_children, mats=mats,
                fonts=fonts, images=images,
                actions=[a.name for a in bpy.data.actions if a.library is None],
                libraries=[l.filepath for l in bpy.data.libraries])

def close(a, b, tol=2e-6):
    return len(a) == len(b) and all(math.isfinite(x) and abs(x - y) <= tol for x, y in zip(a, b))

def problems(S):
    bad = []
    keep = {n for v in A['groups'].values() for n in v['members']}
    if set(S['objs']) != keep:
        bad.append('object set differs missing=%r extra=%r' % (sorted(keep - set(S['objs']))[:4], sorted(set(S['objs']) - keep)[:4]))
    if len(A['groups']) != 27 or len(keep) != 145:
        bad.append('spec census groups=%d members=%d' % (len(A['groups']), len(keep)))
    for g, v in A['groups'].items():
        if S['colls'].get(v['collection']) != sorted(v['members']):
            bad.append('collection %r members differ' % v['collection'])
    want_root = sorted(v['collection'] for v in A['groups'].values())
    if S['root_children'] != want_root:
        bad.append('animated root children differ: %r' % S['root_children'])
    if set(S['colls']) != set(want_root) | {A['animated_root']['collection']}:
        bad.append('collection set differs extra=%r' % sorted(set(S['colls']) - set(want_root) - {A['animated_root']['collection']}))
    for n, r in LAY.items():
        o = S['objs'].get(n)
        if o is None:
            continue
        if o['type'] != r['type']: bad.append('%r type %r != %r' % (n, o['type'], r['type']))
        if o['parent'] is not None: bad.append('%r parent %r' % (n, o['parent']))
        if not close(o['loc'], r['loc']): bad.append('%r loc %r != %r' % (n, o['loc'], r['loc']))
        # quaternion sign equivalence
        q, rq = o['quat'], r['rot_quaternion']
        if not (close(q, rq, 2e-6) or close([-x for x in q], rq, 2e-6)):
            bad.append('%r quat %r != %r' % (n, q, rq))
        if not close(o['scale'], r['scale'], 2e-7): bad.append('%r scale %r != %r' % (n, o['scale'], r['scale']))
        if not close(o['color'], r['color'], 2e-6): bad.append('%r color %r != %r' % (n, o['color'], r['color']))
        if o['hide_render'] != bool(r['hide_render']) or o['hide_viewport'] != bool(r['hide_viewport']):
            bad.append('%r hide %r/%r != %r/%r' % (n, o['hide_render'], o['hide_viewport'], r['hide_render'], r['hide_viewport']))
        if o['rot_mode'] != r['rot_mode']: bad.append('%r rot_mode %r' % (n, o['rot_mode']))
        if o['sz_fade'] != 0.0: bad.append('%r sz_fade %r != 0' % (n, o['sz_fade']))
        if o['mats'] != r['materials']: bad.append('%r mats %r != %r' % (n, o['mats'], r['materials']))
        if o['constraints']: bad.append('%r constraints %d' % (n, o['constraints']))
        if o['anim']: bad.append('%r carries animation' % n)
    if S['actions']: bad.append('actions present %r' % S['actions'])
    if S['libraries']: bad.append('linked libraries %r' % S['libraries'])
    want_mats = {m for r in LAY.values() for m in r['materials']} | set(PROOF['excluded_materials'])
    if set(S['mats']) != want_mats:
        bad.append('materials %r != %r' % (sorted(S['mats']), sorted(want_mats)))
    kept_mats = {m for r in LAY.values() for m in r['materials']}
    for m, v in S['mats'].items():
        if m in kept_mats and not v['sz_fade']: bad.append('kept material %r no sz_fade prep' % m)
        if v['anim']: bad.append('material %r carries action' % m)
    for m in PROOF['excluded_only_fake_user']:
        if not S['mats'].get(m, {}).get('fake'): bad.append('excluded material %r no fake user' % m)
    want_fonts = {f[0]: f[1] for f in PROOF['fonts']}
    if set(S['fonts']) != set(want_fonts):
        bad.append('fonts %r != %r' % (sorted(S['fonts']), sorted(want_fonts)))
    for n, fp in want_fonts.items():
        got = S['fonts'].get(n, {})
        if got.get('filepath') != fp: bad.append('font %r filepath %r != %r' % (n, got.get('filepath'), fp))
        if fp != '<builtin>' and not got.get('packed'): bad.append('font %r not packed' % n)
    for lab in PROOF['labels']:
        o = S['objs'].get(lab['object'], {})
        if o.get('body') != lab['body'] or o.get('font') != lab['font']:
            bad.append('label %r body/font %r/%r != %r/%r' % (lab['object'], o.get('body'), o.get('font'), lab['body'], lab['font']))
    want_imgs = {i['name']: i for i in PROOF['images']}
    if set(S['images']) != set(want_imgs):
        bad.append('images %r != %r' % (sorted(S['images']), sorted(want_imgs)))
    for n, i in want_imgs.items():
        got = S['images'].get(n, {})
        if got.get('filepath') != i['filepath'] or not got.get('packed'):
            bad.append('image %r filepath/packed %r' % (n, got))
    return bad

S = state()
bad = problems(S)
print('REV_PROBE objects', len(S['objs']), 'collections', len(S['colls']),
      'materials', len(S['mats']), 'fonts', len(S['fonts']), 'images', len(S['images']),
      'actions', len(S['actions']), 'libraries', len(S['libraries']))
# own known-bads (in-memory state mutations; live file untouched)
first = sorted(S['objs'])[0]
def mut(fn):
    c = copy.deepcopy(S); fn(c); return problems(c)
probes = [
    ('loc shifted', mut(lambda c: c['objs'][first]['loc'].__setitem__(0, c['objs'][first]['loc'][0] + 0.01))),
    ('colour changed', mut(lambda c: c['objs'][first]['color'].__setitem__(3, 0.5))),
    ('hide flipped', mut(lambda c: c['objs'][first].__setitem__('hide_render', True))),
    ('sz_fade dropped', mut(lambda c: c['objs'][first].__setitem__('sz_fade', None))),
    ('parent set', mut(lambda c: c['objs'][first].__setitem__('parent', 'x'))),
    ('action added', mut(lambda c: c['actions'].append('FakeAction'))),
    ('font unpacked', mut(lambda c: c['fonts']['Lora Bold'].__setitem__('packed', False))),
    ('image swapped path', mut(lambda c: c['images']['B033-exposure.png'].__setitem__('filepath', '//other.png'))),
    ('unseen name trailing space', mut(lambda c: c['objs'].__setitem__(first + ' ', c['objs'].pop(first)))),
    ('extra collection', mut(lambda c: c['colls'].__setitem__('U5 | Extra', []))),
    ('material sz_fade dropped', mut(lambda c: c['mats']['Glass \u2022 object emission'].__setitem__('sz_fade', False))),
    ('label body changed', mut(lambda c: c['objs']['Axis word size'].__setitem__('body', 'S1ZE'))),
]
for name, got in probes:
    assert got, ('known-bad passed silently', name)
    print('probe %-26s FAILs by name: %s' % (name, got[0]))
if bad:
    print('REV_U5_PROPS FAIL')
    for b in bad[:30]: print(' -', b)
    sys.exit(1)
print('REV_U5_PROPS PASS kept 145 groups 27 transforms/colour/hide exact sz_fade 145 actions 0 fonts/images packed-exact')
