"""Three independently timed axis selectors, using the fleet's original drum parts."""
from fleet import *


def _attach(obj, parent, colour, xyz, scale):
    solid(obj, (*colour, 1.))
    obj.parent = parent
    obj.location = xyz
    obj.scale = scale
    return obj


def _expose(obj, start, roll, dim, fade, light=False, words=None):
    """Keep the glaze opaque during the dim. Only the entrance and exit dissolve."""
    a, b = roll
    d, e = dim
    u, v = fade
    for i, base in enumerate(tuple(obj.color[:3])):
        tones = [(d, base), (e, .60 * base)]
        if light:
            lit = (1., .73, .29)[i]
            tones = [(a, base), (a + 6, lit), (b - 3, lit), (b + 7, base)] + tones
        keys(obj, "color", i, tones)
    if words is None:
        alpha(obj, [(start, 0.), (start + 19, 1.), (u, 1.), (v, 0.)])
        visible(obj, [(start + 1, v - 1)])
        return
    # Only one front-facing sector is open. The angular falloff keeps
    # passing lettering clear of the top and bottom of the brass window.
    opacity = [(start, 0.), (start + 19, words[0])]
    opacity.extend((a + j, x) for j, x in enumerate(words))
    opacity.extend([(u, words[-1]), (v, 0.)])
    keep = [opacity[0]]
    for prev, cur, nxt in zip(opacity, opacity[1:], opacity[2:]):
        if not prev[1] == cur[1] == nxt[1]:
            keep.append(cur)
    keep.append(opacity[-1])
    keys(obj, "color", 3, keep, "LINEAR")
    shown = [f for f, x in opacity if x > 0.]
    visible(obj, [(min(shown)-18, max(shown)+29)])


def _housing(base, parent, exposure):
    # Reuse all three rounded shells. The back of the well sits behind
    # the furthest visible point of a letter turning on the reel.
    def part(key, rgb, xyz, scale, bright=False):
        obj = _attach(ob(base + key), parent, rgb, xyz, scale)
        # The brass backplate must leave first to avoid a gold rectangle under the fading glaze.
        if key=='rim':
            start, roll, dim, (a,b) = exposure
            _expose(obj, start+12, roll, dim, (a,a+6), light=bright)
        else:
            _expose(obj, *exposure, light=bright)
        return obj

    part("rim", (.83, .44, .105), (0, 0, -16), (.96, .90, 1), True)
    part("housing", (.020, .043, .056), (0, 0, -15), (.96, .90, 1))
    part("well", (.0016, .004, .010), (0, 0, -14), (.946, .895, 1))
    # The fifteen original bands model the soft reflection across a glazed roll.
    for j in range(-7, 8):
        key = "glaze " + str(j)
        band = ob(base + key)
        height = max(p[1] for p in band.bound_box) - min(p[1] for p in band.bound_box)
        w = .18 + .82 * cos(j * pi / 16) ** 2
        part(key, (.014 * w, .048 * w, .061 * w),
             (0, j * 5.65, -13 + j * .015), (.945, 5.87 / height, 1))

    # Two small brass chevrons mark the axis currently facing the viewer.
    for sign in (-1, 1):
        part("lamp" + str(sign), (.98, .55, .15),
             (sign * 130., 0, -8), (2.4, 2.4, 1.8), True)
        for j in (0, 1):
            rod = part(str((sign, j)), (.85, .52, .21), (sign * 120., 0, -9),
                       (.82, .82, 8.5), True)
            rod.rotation_quaternion = V((sign * 5., (-1) ** j * 7., 0.)).to_track_quat("Z", "Y")


def _roll(base, parent, exposure, cap_height):
    start, (a, b), dim, fade = exposure
    words = sorted((o for o in sc.objects if o.name.startswith(base + "engraved ")),
                   key=lambda o: int(o.name.split()[3]))
    assert len(words) >= 2 and b > a, (base, len(words))
    # Each label has a fixed position and tangent on a rotating cylinder.
    # The longest reel carries fourteen labels around one circumference.
    pitch = 2 * pi / 14
    radius = 65.
    rotor = empty(base + "reel")
    rotor.parent = parent
    rotor.location = (0, 0, 1.5 - radius)
    rotor.rotation_mode = "XYZ"
    travel = (len(words) - 1) * pitch
    keys(rotor, "rotation_euler", 0, [(a, 0.), (b, travel)])
    spin = curve(rotor, "rotation_euler", 0)
    phases = [spin.evaluate(f) / pitch for f in range(a, b + 1)]
    for i, word in enumerate(words):
        bb = [V(v) for v in word.bound_box]
        width = max(v.x for v in bb) - min(v.x for v in bb)
        height = max(v.y for v in bb) - min(v.y for v in bb)
        assert min(width, height) > 0., (word.name, width, height)
        scale = min(cap_height / height, 215. / width)
        centre = sum(bb, V()) / 8
        turn = Quaternion((1., 0., 0.), -i * pitch)
        pos = turn @ (V((0., 0., radius)) - centre * scale)
        _attach(word, rotor, (1., .881, .622), pos, (scale,) * 3)
        word.rotation_quaternion = turn
        levels = [smooth((1. - abs(phase - i)) / .82) for phase in phases]
        levels[0], levels[-1] = float(i == 0), float(i == len(words) - 1)
        _expose(word, start, (a, b), dim, fade, words=levels)


def install(place):
    data = spec["drums"]
    original = sc.frame_current
    sc.frame_set(335)
    roots = []
    for i in range(3):
        x, y = data["x"][i], data["y"][i]
        start, roll = data["enter"][i], data["roll"][i]
        assert start + 21 <= roll[0] < roll[1] <= data["dim"][0]
        if i:
            assert data["roll"][i - 1][1] < roll[0]
        base = "Drum %d " % (i + 1)
        parent = empty(base + "assembly")
        place(parent, [(start, x, y - 6), (start + 21, x, y),
                       (data["exit"][1], x, y)], depth=.115)
        exposure = (start, roll, data["dim"], data["exit"])
        _housing(base, parent, exposure)
        _roll(base, parent, exposure, data["cap"])
        roots.append(parent)
    sc.frame_set(original)
    return roots
