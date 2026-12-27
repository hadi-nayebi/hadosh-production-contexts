"""kit/test_photo_apply.py: photo-apply core + fake-bpy apply (U3-PHOTO-APPLY).

Honest path on temp files only; every known-bad must refuse/fail by name:
wrong-frame exposure, exposure from another blend, wrong render-kind image,
image bytes changed, missing record (old packed picture), record of the other
kind, blend changed after apply, hostile spec/manifest shapes, surface or
material missing, several distinct image nodes. DATA-linked linked mesh (real C5 shape) relinks to OBJECT.
Run from PROJ: python3 kit/test_photo_apply.py
"""
import copy
import hashlib
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo_apply as PA  # noqa: E402

FAIL = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + ((' ' + str(detail)) if detail and not cond else ''))
    if not cond:
        FAIL.append(name)


def refuses(name, fn, needle):
    try:
        fn()
    except PA.PhotoApplyError as e:
        check(name, needle in str(e), e)
        return
    check(name, False, 'no refusal')


SPEC = {
    'material': 'B033 | Photograph', 'surfaces': ['Photo | Full frame'],
    'capture_frame': 2966, 'capture_source': 'test derivation',
    'exposure_dir': 'work/u3-photo-reexpose', 'manifest': 'manifest.json',
    'images': {'draft': 'B033-exposure-draft.png', 'final': 'B033-exposure-final.png'},
    'resolutions': {'draft': [512, 288], 'final': [1280, 720]},
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- fake bpy
class FakeImage:
    def __init__(self, name, filepath='', packed=False):
        self.name, self.filepath = name, filepath
        self.packed_file = object() if packed else None

    def pack(self):
        self.packed_file = object()


class FakeNode:
    bl_idname = 'ShaderNodeTexImage'

    def __init__(self, image):
        self.image = image


class FakeTree:
    def __init__(self, nodes):
        self.nodes = nodes


class FakeMaterial:
    def __init__(self, name, image, library=None):
        self.name, self.library, self.use_nodes = name, library, True
        self.node_tree = FakeTree([FakeNode(image)])

    def copy(self):
        m = FakeMaterial(self.name + '.001', self.node_tree.nodes[0].image)
        return m


class FakeSlot:
    # Real bpy MaterialSlot RNA: link/material/name only. No index attribute:
    # a fake that invents one hides a crash in the first real session
    # (REV-U3-PHOTO-APPLY); photo_apply enumerates material_slots instead.
    def __init__(self, material, link='DATA'):
        self.material, self.link = material, link
        self.name = material.name if material is not None else ''


class FakeMesh:
    def __init__(self, name, materials, library=None):
        self.name, self.materials, self.library = name, materials, library


class FakeObject:
    def __init__(self, name, slots, data):
        self.name, self.material_slots, self.data, self.library = name, slots, data, None


class FakeImages:
    def load(self, path, check_existing=False):
        return FakeImage(os.path.basename(path), path)


class FakeOps:
    class wm:
        saved = []

        @staticmethod
        def save_as_mainfile(filepath, compress, relative_remap):
            FakeOps.wm.saved.append(filepath)
            with open(filepath, 'ab') as f:
                f.write(b'\x00applied')


class FakeData:
    def __init__(self, filepath, objects):
        self.filepath, self.objects, self.images = filepath, objects, FakeImages()


class FakeBpy:
    def __init__(self, filepath, objects):
        self.data, self.ops = FakeData(filepath, objects), FakeOps


def make_world(tmp, kind='draft', mesh_library=None, nodes=None, material_library='lib'):
    """Temp exposure dir + blend + spec file; returns paths and fake bpy."""
    exp = os.path.join(tmp, 'work', 'u3-photo-reexpose')
    os.makedirs(exp)
    imgs = {}
    for k, res in (('draft', [512, 288]), ('final', [1280, 720])):
        p = os.path.join(exp, SPEC['images'][k])
        with open(p, 'wb') as f:
            f.write(b'PNG-' + k.encode())
        imgs[k] = {'path': SPEC['images'][k], 'sha256': PA.sha256_file(p),
                   'resolution': res, 'samples': 1 if k == 'draft' else 3}
    blend = os.path.join(tmp, 'Picture-03-GEN-c05.blend')
    with open(blend, 'wb') as f:
        f.write(b'BLEND-' + tmp.encode())
    manifest = {'job': 'U3-PHOTO-REEXPOSE-2', 'blend': blend,
                'blend_sha256': PA.sha256_file(blend), 'capture_frame': 2966,
                'camera': 'Camera', 'images': imgs}
    with open(os.path.join(exp, 'manifest.json'), 'w') as f:
        json.dump(manifest, f)
    spec_path = os.path.join(tmp, 'photo.json')
    with open(spec_path, 'w') as f:
        json.dump(SPEC, f)
    old = FakeImage('cam1385.png', '//cam1385.png', packed=True)
    mat = FakeMaterial(SPEC['material'], old, library=material_library)
    if nodes is not None:
        mat.node_tree = FakeTree(nodes)
    mesh = FakeMesh('Photo | Full frame', [mat], library=mesh_library)
    ob = FakeObject('Photo | Full frame', [FakeSlot(mat)], mesh)
    return blend, spec_path, manifest, FakeBpy(blend, [ob]), ob, mat, os.path.relpath(exp, PA.ROOT) if PA.ROOT else exp


def main():
    old_root = PA.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        PA.ROOT = tmp
        try:
            blend, spec_path, manifest, bpy, ob, mat, exp_rel = make_world(tmp)
            spec = PA.load_spec(spec_path)

            # honest apply (linked material -> local copy, library untouched)
            rec = PA.apply_in_blender(bpy, spec, spec_path, 'draft')
            check('apply draft record kind', rec['kind'] == 'draft')
            check('apply old image named', rec['old_image']['name'] == 'cam1385.png')
            check('apply local copy assigned', ob.data.materials[0].library is None
                  and ob.data.materials[0] is not mat)
            check('apply image swapped+packed',
                  ob.data.materials[0].node_tree.nodes[0].image.name == 'B033-exposure-draft.png'
                  and ob.data.materials[0].node_tree.nodes[0].image.packed_file is not None)
            check('check draft PASS', PA.check_record(spec, spec_path, 'draft', blend, rec) == [])
            probs = PA.check_record(spec, spec_path, 'final', blend, rec)
            check('check wrong kind FAILs by name',
                  any('wrong render-kind' in p for p in probs), probs)
            probs = PA.check_record(spec, spec_path, 'draft', blend, None)
            check('missing record FAILs (old picture)', any('old packed picture' in p for p in probs), probs)
            with open(blend, 'ab') as f:
                f.write(b'x')
            probs = PA.check_record(spec, spec_path, 'draft', blend, rec)
            check('blend changed after apply FAILs', any('blend changed' in p for p in probs), probs)

            # DATA-linked photo material in slot 1 (not 0): the index must come
            # from enumerating material_slots, since real MaterialSlot has none.
            blendS, spec_pathS, manifestS, bpyS, obS, matS, expS = make_world(
                os.path.join(tmp, 'w-slot1'))
            other = FakeMaterial('Other', FakeImage('x.png'))
            obS.material_slots.insert(0, FakeSlot(other))
            obS.data.materials.insert(0, other)
            recS = PA.apply_in_blender(bpyS, spec, spec_pathS, 'draft', expS)
            check('DATA slot 1 replaced by enumeration',
                  obS.data.materials[1] is not matS
                  and obS.data.materials[1].library is None
                  and obS.data.materials[0] is other)
            check('slot-1 apply check PASS',
                  PA.check_record(spec, spec_pathS, 'draft', blendS, recS, expS) == [])

            # manifest known-bads (pure validation, fresh world bytes)
            blend2, spec_path2, manifest2, bpy2, ob2, mat2, exp2 = make_world(os.path.join(tmp, 'w2'))
            os.makedirs(os.path.dirname(blend2), exist_ok=True)
            _, image_paths = PA.exposure_paths(spec, exp2)
            src = PA.sha256_file(blend2)
            m = copy.deepcopy(manifest2); m['capture_frame'] = 2972
            refuses('wrong-frame exposure refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'wrong-frame')
            m = copy.deepcopy(manifest2); m['blend_sha256'] = '0' * 64
            refuses('exposure from another blend refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'stale exposure')
            m = copy.deepcopy(manifest2); m['images']['draft']['resolution'] = [1280, 720]
            refuses('wrong-kind resolution refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'wrong render-kind')
            m = copy.deepcopy(manifest2); m['images']['draft']['path'] = 'B033-exposure-final.png'
            refuses('wrong-kind image path refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'images.draft path')
            m = copy.deepcopy(manifest2); m['capture_frame'] = True
            refuses('bool capture_frame refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'capture_frame')
            m = copy.deepcopy(manifest2); del m['images']['final']
            refuses('missing kind refused',
                    lambda: PA.validate_manifest(spec, m, 'draft', src, image_paths['draft']),
                    'exactly the kinds')
            with open(image_paths['draft'], 'ab') as f:
                f.write(b'y')
            refuses('image bytes changed refused',
                    lambda: PA.validate_manifest(spec, manifest2, 'draft', src, image_paths['draft']),
                    'changed since exposure')
            refuses('bad kind refused', lambda: PA.validate_kind('preview'), 'render kind')

            # spec hostile shapes
            for name, mutate, needle in [
                    ('spec unknown key', lambda s: s.update(bogus=1), 'unknown keys'),
                    ('spec missing key', lambda s: s.pop('material'), 'missing keys'),
                    ('spec bool frame', lambda s: s.update(capture_frame=True), 'capture_frame'),
                    ('spec NaN frame', lambda s: s.update(capture_frame=float('nan')), 'capture_frame'),
                    ('spec empty surfaces', lambda s: s.update(surfaces=[]), 'surfaces'),
                    ('spec dup surfaces', lambda s: s.update(surfaces=['A', 'A']), 'surfaces'),
                    ('spec traversal', lambda s: s.update(exposure_dir='../etc'), '..'),
                    ('spec abs path', lambda s: s.update(exposure_dir='/etc'), 'relative'),
                    ('spec one kind only', lambda s: s.update(images={'draft': 'x.png'}), 'exactly the kinds'),
                    ('spec bad resolution', lambda s: s['resolutions'].update(draft=[512]), 'resolutions.draft')]:
                s = copy.deepcopy(SPEC); mutate(s)
                refuses(name, lambda s=s: PA.validate_spec(s), needle)
            refuses('spec not object', lambda: PA.validate_spec([1]), 'JSON object')

            # apply-shape known-bads (fresh worlds)
            # Real C5 shape (U3-GEN-C5): override object, linked mesh,
            # DATA-linked slot -> relink slot to OBJECT, local copy assigned,
            # linked mesh materials untouched.
            b3, sp3, _m3, bpy3, ob3, _, exp3 = make_world(os.path.join(tmp, 'w3'),
                                                    mesh_library='lib')
            rec3 = PA.apply_in_blender(bpy3, spec, sp3, 'draft', exp3)
            check('DATA-linked linked mesh relinked to OBJECT',
                  ob3.material_slots[0].link == 'OBJECT'
                  and ob3.material_slots[0].material.library is None
                  and ob3.data.materials[0].library == 'lib')
            check('relink apply check PASS',
                  PA.check_record(spec, sp3, 'draft', b3, rec3, exp3) == [])
            two = [FakeNode(FakeImage('a.png')), FakeNode(FakeImage('b.png'))]
            b4, sp4, _m4, bpy4, ob4, _, exp4 = make_world(os.path.join(tmp, 'w4'), nodes=two)
            refuses('two distinct pictures refused',
                    lambda: PA.apply_in_blender(bpy4, spec, sp4, 'draft', exp4), 'exactly one picture')
            b5, sp5, _m5, bpy5, ob5, _, exp5 = make_world(os.path.join(tmp, 'w5'), nodes=[])
            refuses('no image node refused',
                    lambda: PA.apply_in_blender(bpy5, spec, sp5, 'draft', exp5), 'no image node')
            b6, sp6, _m6, bpy6, ob6, _, exp6 = make_world(os.path.join(tmp, 'w6'))
            bpy6.data.objects = []
            refuses('missing surface refused',
                    lambda: PA.apply_in_blender(bpy6, spec, sp6, 'draft', exp6), 'exactly 1')
            b7, sp7, _m7, bpy7, ob7, _, exp7 = make_world(os.path.join(tmp, 'w7'))
            ob7.material_slots[0].material = FakeMaterial('Other', FakeImage('x.png'))
            refuses('wrong material refused',
                    lambda: PA.apply_in_blender(bpy7, spec, sp7, 'draft', exp7), 'carries no material')

            # final kind honest path
            b8, sp8, _m8, bpy8, ob8, _, exp8 = make_world(os.path.join(tmp, 'w8'))
            rec8 = PA.apply_in_blender(bpy8, spec, sp8, 'final', exp8)
            check('apply final + check PASS',
                  PA.check_record(spec, sp8, 'final', b8, rec8, exp8) == [])
        finally:
            PA.ROOT = old_root

    # live spec entry validates
    live = os.path.join(old_root, 'unit3-build', 'spec', 'photo.json')
    if os.path.isfile(live):
        s = PA.load_spec(live)
        check('live spec/photo.json validates', s['capture_frame'] == 2966)
    print('FAILURES', FAIL if FAIL else 'none')
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
