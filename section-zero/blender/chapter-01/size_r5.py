"""Unit 2. Use the original SMALLER as the first step on a rising type scale.

The optional border covers only the static part of the cream porcelain tray.
All frame numbers are local and 1-based. Add 1,356 for the joined timeline.
"""
FIRST, LAST = 1576, 2455
RECT = (224, 536, 832, 72)
NAMES = ('Ink | smaller', 'Ink | SIZE', 'Ink | larger')
MAGNIFICATION = (1.0, 1.60, 2.28)


def apply(scene, unit, size=MAGNIFICATION[1]):
    if int(unit) != 2:
        return
    assert scene.frame_end == 2748 and not scene.get('R5 | Size labels')
    row = scene.objects['B016 | Qualitative size']
    factors = (MAGNIFICATION[0], float(size), MAGNIFICATION[2])
    assert factors[0] == 1.0 < factors[1] < factors[2]
    for name, label, factor in zip(NAMES, ('SMALLER', 'SIZE', 'LARGER'), factors):
        obj = scene.objects[name]
        assert obj.parent == row and obj.type == 'FONT' and obj.data.body == label
        assert all(abs(obj.delta_scale[i] - 1.) < 1e-6 for i in range(3))
        obj.delta_scale = (factor, factor, 1.0)
    scene['R5 | Size labels'] = factors
    scene.frame_set(scene.frame_current)


def pose(frame):
    """Original growth/shrink, active colour curves and three stable states."""
    assert FIRST <= frame <= LAST
    if frame < 1594 or frame > 2442:
        return frame
    if 1923 < frame < 2000:
        return 1933 if 1933 <= frame <= 1989 else frame
    if 2006 < frame < 2067:
        return 2016 if 2016 <= frame <= 2056 else frame
    return 1594


def border(scene, samples=8):
    """For the optional review strip only. Do not save these render settings."""
    a, b, c = scene['R5 | Size labels']
    assert a == MAGNIFICATION[0] < b < c == MAGNIFICATION[2]
    x, y, w, h = RECT
    r = scene.render
    assert r.engine == 'CYCLES' and (r.resolution_x, r.resolution_y) == (1280, 720)
    r.resolution_percentage = 100
    r.use_persistent_data = True
    r.use_sequencer = False
    r.use_border = r.use_crop_to_border = True
    r.border_min_x = (x + .02) / 1280
    r.border_max_x = (x + w + .02) / 1280
    r.border_min_y = (720 - y - h + .02) / 720
    r.border_max_y = (720 - y + .02) / 720
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
