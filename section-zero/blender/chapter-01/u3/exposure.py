"""The shutter records the clean map between the scheduled animation poses."""
from pathlib import Path
import hashlib
import os
import shutil

import bpy


def bind(sc, path, spec):
    paper = sc.objects[spec['paper']]
    slot = paper.material_slots[0]
    material = slot.material.copy()
    material.name = 'B033 | Photograph · Unit 03 GEN'
    textures = [n for n in material.node_tree.nodes if n.type == 'TEX_IMAGE']
    if not textures or any(n.image for n in textures):
        raise ValueError('Expected the clean props asset and an empty photograph texture')
    image = bpy.data.images.load(str(path), check_existing=False)
    image.name = 'B033 | R5 at frame ' + str(spec['frame'])
    image.pack()
    image.filepath = '//' + path.name
    image.use_fake_user = True
    assert tuple(image.size) == (1280, 720)
    assert image.packed_file and bytes(image.packed_file.data) == path.read_bytes()
    for node in textures:
        node.image = image
    slot.link = 'OBJECT'
    slot.material = material
    sc['unit3_exposure'] = image.name
    sc['B033 shutter frame'] = spec['frame']
    sc['B033 exposure sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()


def capture(sc, tmp, spec, print_shift):
    """Suppress finder and counter only for camera rays, leaving shadows intact."""
    sc.frame_set(spec['frame'])
    removed = [o for o in sc.objects if o.name.startswith(spec['prefix']) or o.name in spec['hide']]
    assert len(removed) == 7 and sc.objects['Shutter blade'].hide_render
    r = sc.render
    assert (r.resolution_x, r.resolution_y) == (1280, 720)
    changes = [
        (r, dict(threads_mode='FIXED', threads=2, resolution_percentage=100, filepath=str(tmp),
                 use_border=False, use_sequencer=False, use_persistent_data=False)),
        (sc.cycles, dict(samples=spec['samples'])),
        (r.image_settings, dict(file_format='PNG', color_mode='RGB')),
    ]
    changes.extend((o, dict(visible_camera=False)) for o in removed)
    if print_shift:
        word = sc.objects[spec['detail']]
        delta = word.delta_location.copy()
        delta.x += print_shift
        changes.append((word, dict(delta_location=delta)))
    restore = [(o, {k: getattr(o, k).copy() if k=='delta_location' else getattr(o, k)
                    for k in d}) for o, d in changes]
    try:
        for obj, props in changes:
            for k, v in props.items():
                setattr(obj, k, v)
        if bpy.ops.render.render(write_still=True) != {'FINISHED'}:
            raise RuntimeError('Shutter rendering failed')
    finally:
        for obj, props in restore:
            for k, v in props.items():
                setattr(obj, k, v)
        sc.frame_set(1)


def install(sc, target, spec, print_shift, exposure=None):
    """Only reuse a file explicitly selected and validated by the planner."""
    path = target.with_name('B033.png')
    tmp = path.with_suffix('.part.png')
    if exposure is None:
        capture(sc, tmp, spec, print_shift)
        os.replace(tmp, path)
    elif Path(exposure).resolve(strict=True) != path:
        shutil.copyfile(exposure, tmp)
        os.replace(tmp, path)
    bind(sc, path, spec)
