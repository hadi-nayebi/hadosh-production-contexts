"""LIB-DESKWORDS font repath (part of U1-SET-EXPOSE session, admitted only):

  blender -b kit/assets/desk_words.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/fonts_repath.py

kit/assets/desk_words.blend came out of FIX1 with font paths '//../unit1-ravi-v5/fonts/Lora_700Bold.ttf' and
'.../Oswald_700Bold.ttf' (resolve to nothing from kit/assets) and an ABSOLUTE path for merged Fraunces.
A shared library must reference shared files with relative paths inside the kit (Blender 4.3 manual, Files >
Linked Libraries / File Paths: relative paths "//"; External Data > Make Paths Relative / Find Missing Files).
This points every non-builtin font at kit/fonts (relative '//../fonts/<file>'), checks the font file SHA-256
against the one copy used across the project, unpacks nothing silently (a packed font is compared byte-for-byte
with the kit file, then its packed copy is removed so the kit file is the single source), and asserts:
  * every font's file resolves and its SHA-256 is the expected one;
  * every FONT object's evaluated geometry (object space, 1e-5) equals FIX1's evaluated geometry hash in
    unit1-fix2/proof/dump-fix1.json -- i.e. the words are built from the same glyphs FIX1 rendered.
Saves only kit/assets/desk_words.blend (backup made by the session runner). Proof JSON written.
"""
import bpy, os, json, hashlib

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
LIB = os.path.join(ROOT, 'kit/assets/desk_words.blend')
assert os.path.abspath(bpy.data.filepath) == LIB, bpy.data.filepath
FONTS = os.path.join(ROOT, 'kit/fonts')
WANT = {'Lora_700Bold.ttf': '7d74015e950c2fb66519c7295b8155621d22200ae2ca2a4c6b43ce3c490cac87',
        'Oswald_700Bold.ttf': '21843a0ccca2e97030da1330961646510ed6e9b8bb39620974c1195b9803034a',
        'Fraunces_700Bold-merged.ttf': None}
fix1 = json.load(open(os.path.join(ROOT, 'unit1-fix2/proof/dump-fix1.json')))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
rep = dict(fonts={}, objects={})


def geo_hash(ob):  # same as unit1-fix2/set_dump.py
    dg = bpy.context.evaluated_depsgraph_get()
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    h = hashlib.sha1()
    for v in me.vertices:
        h.update(('%.5f,%.5f,%.5f;' % tuple(v.co)).encode())
    for p in me.polygons:
        h.update((','.join(map(str, p.vertices)) + '|%d;' % p.material_index).encode())
    n = [len(me.vertices), len(me.polygons), h.hexdigest()[:16]]
    oe.to_mesh_clear()
    return n


before = {o.name: geo_hash(o) for o in bpy.data.objects if o.type == 'FONT'}
for f in bpy.data.fonts:
    if f.filepath == '<builtin>':
        continue
    base = os.path.basename(f.filepath)
    assert base in WANT, ('unexpected font file', f.name, f.filepath)
    kit = os.path.join(FONTS, base)
    assert os.path.isfile(kit), kit
    ks = sha(kit)
    if WANT[base]:
        assert ks == WANT[base], (base, ks)
    old = dict(path=f.filepath, resolves=os.path.isfile(bpy.path.abspath(f.filepath)), packed=bool(f.packed_file))
    if f.packed_file:
        assert hashlib.sha256(bytes(f.packed_file.data)).hexdigest() == ks, ('packed font differs from kit file', base)
    f.filepath = bpy.path.relpath(kit)          # '//../fonts/<file>' from kit/assets
    if f.packed_file:
        f.unpack(method='REMOVE')                 # drop the packed copy; the kit file is the single source
    f.reload() if hasattr(f, 'reload') else None
    ap = bpy.path.abspath(f.filepath)
    assert os.path.isfile(ap) and sha(ap) == ks, (f.name, f.filepath)
    rep['fonts'][f.name] = dict(old=old, new=f.filepath, sha256=ks)
for c in bpy.data.curves:
    c.update_tag() if hasattr(c, 'update_tag') else None
bpy.context.view_layer.update()

fails = []
for o in bpy.data.objects:
    if o.type != 'FONT':
        continue
    g = geo_hash(o)
    ref = fix1['per_frame']['1']['objects'].get(o.name, {}).get('geo')
    rep['objects'][o.name] = dict(font=o.data.font.name, before=before[o.name], after=g, fix1=ref)
    if ref is None or g != ref:
        fails.append(o.name)
unresolved = [f.name for f in bpy.data.fonts if f.filepath != '<builtin>' and not os.path.isfile(bpy.path.abspath(f.filepath))]
rep['unresolved'] = unresolved; rep['geo_mismatch_vs_fix1'] = fails
json.dump(rep, open(os.path.join(ROOT, 'unit1-build/proof/fonts-repath.json'), 'w'), indent=1)
assert not unresolved, unresolved
assert not fails, ('text geometry differs from FIX1', fails)
bpy.ops.wm.save_mainfile()
print('FONTS REPATH OK', {k: v['new'] for k, v in rep['fonts'].items()}, 'font objects', len(rep['objects']))
