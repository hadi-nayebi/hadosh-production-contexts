"""World-space grid occurrences and camera-aware dashed lines for the boat map.

The kit library supplies the line mesh, screen-width nodes and screen-dash
nodes. Each new occurrence carries only its transform and animation envelope.
Distances use the final median tip radius or the actual distance between hubs.
"""
from pathlib import Path
from statistics import median
import sys


DEFAULTS = {
    # Each window includes its last visible frame. The last map carries into
    # the next unit, so its fade-out is outside this unit's timeline.
    "events": [
        {"name": "first map", "hub": "local", "window": [186, 879],
         "scale": 1.0, "z_axis": False, "reason": "Size and history, then the speed axis"},
        {"name": "shared direction", "hub": "distant", "window": [880, 1743],
         "scale": 0.30, "z_axis": True, "reason": "Follow the arrows back to their origin"},
        {"name": "bend", "hub": "local", "window": [1744, 2224],
         "scale": 0.425, "z_axis": True, "reason": "The bend at the local origin"},
        {"name": "common part", "hub": "distant", "window": [2225, 2971],
         "scale": 0.30, "z_axis": True, "reason": "The long part shared by all boats"},
        {"name": "landed map", "hub": "local", "window": [2972, 3236],
         "scale": 1.0, "z_axis": False, "reason": "Return to the local map"}
    ],
    "open": 54, "exit": 24, "level": 1.0,
    "early": {"window": [186, 879], "pattern": [20, 16, 8], "pixels": 1.8,
              "spans": [1.65, 1.00, 1.15]},
    "straight": {"keys": [1644, 1701, 1819, 1871], "pattern": [50, 41, 0],
                 "radius": 0.0006, "alpha": 1.0},
    "landed": {"keys": [3075, 3136], "pattern": [20, 16, 8],
               "span": 1.5, "pixels": 1.8, "alpha": 0.9},
    "composite": False,
}


def _kit():
    root = Path(__file__).resolve().parent
    for path in (root / "kit", root / "origin-grid" / "stability" / "dashes"):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    import grid_asset as ga
    import gn_screen_dash as gd
    return ga, gd


def _visible(ob, first, last):
    """Skip geometry and ray visibility outside an inclusive exposure range."""
    ga, _ = _kit()
    if first > last:
        raise ValueError((ob.name, first, last))
    presence = [(first - 1, 1.), (first, 0.), (last + 1, 1.)]
    for prop in ("hide_render", "hide_viewport"):
        ga._key_fc(ob, prop, 0, presence, "CONSTANT")
    ob.visible_shadow = False


def _line(name, hub, end, scene, coll, pattern, material, rgb, keys,
          radius=0.0006, pixels=None):
    ga, gd = _kit()
    cam = scene.camera
    ob = gd.make_dash_line(name, hub, end, cam, *pattern, radius=radius,
                           material=material, color=(*rgb, 0.), collection=coll, samples=1536 if pixels is None else 512,
                           res_x=scene.render.resolution_x)
    md = ob.modifiers["Screen dash"]
    assert md.node_group.library, (name, "screen dash must be linked")
    ga._key_fc(ob, "color", 3, keys, "BEZIER")
    if pixels is not None:
        # Scale the radius at the origin, keeping perspective along the line.
        factor = 0.5 * pixels * cam.data.sensor_width / scene.render.resolution_x
        ga._driver(ob, 'modifiers["Screen dash"]["%s"]' % ga._ident(md.node_group, "Radius"),
                   None, "%r*d/lens" % factor,
                   [("d", "LOC_DIFF", (cam, hub)),
                    ("lens", "SINGLE_PROP", ("CAMERA", cam.data, "lens"))])
    _visible(ob, keys[0][0] + 1, keys[-1][0] - int(keys[-1][1] == 0.))
    return ob


def _axis_material():
    import bpy
    ga, _ = _kit()
    name = "Map axes | emission"
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        _, new, link = ga._nodes(mat)
        obj = new("ShaderNodeObjectInfo")
        ga._finish(new, link, obj.outputs["Color"], obj.outputs["Alpha"], mat)
    return mat


def axes(scene, local, L, start, full, hold, stop=None, spec=None):
    """Six half-axes through the local hub. Omit stop to hold across a cut."""
    import bpy
    ga, _ = _kit()
    settings = {**DEFAULTS["landed"], **(spec or {})}
    alpha = settings["alpha"]
    keys = [(start, 0.), (full, alpha), (hold, alpha)]
    if stop is not None:
        keys.append((stop, 0.))
    coll = ga._out_coll()
    mat = _axis_material()
    obs = []
    for i, hue in enumerate(("#BCF9EA", "#BCF9EA", "#FFD592")):
        for sign in (1, -1):
            label = "XYZ"[i] + ("+" if sign > 0 else "-")
            end = bpy.data.objects.new("Axis end | " + label, None)
            coll.objects.link(end)
            end.parent = local
            end.matrix_parent_inverse.identity()
            end.location[i] = sign * settings["span"] * L
            end.empty_display_size = 0.02 * L
            end.hide_render = True
            obs.append(_line("Landed axis | " + label, local, end, scene, coll,
                             settings["pattern"], mat, ga._lin(hue), keys,
                             pixels=settings["pixels"]))
    return obs


def _fit(values, start, error=0.003):
    """Reduce the original opacity track to a bounded piecewise linear fit."""
    keep = {0, len(values) - 1}
    work = [(0, len(values) - 1)]
    while work:
        a, b = work.pop()
        if b - a < 2:
            continue
        slope = (values[b] - values[a]) / (b - a)
        gap, k = max((abs(values[i] - values[a] - slope * (i - a)), i)
                     for i in range(a + 1, b))
        if gap > error:
            keep.add(k)
            work.extend(((a, k), (k, b)))
    return [(start + i, values[i]) for i in sorted(keep)]


def _early(scene, local, length, settings):
    """Replace the opening axis fragments, retaining their exposure and hue."""
    import bpy
    ga, _ = _kit()
    coll = ga._out_coll()
    start, end = settings["window"]
    for axis, word in enumerate(("size", "history", "speed")):
        for sign, token in ((1, "+"), (-1, "−")):
            label = word + " " + token
            old = [o for o in scene.objects if o.name.startswith("Axis " + label + " ")]
            if not old:
                continue
            def channel(ob, idx):
                a = ob.animation_data
                return a.action.fcurves.find("color", index=idx) if a and a.action else None
            curves = [channel(ob, 3) for ob in old]
            values = [max(fc.evaluate(f) if fc else ob.color[3]
                          for ob, fc in zip(old, curves)) for f in range(start, end + 1)]
            active = [i for i, alpha in enumerate(values) if alpha > 0.001]
            if active:
                peak = values.index(max(values)) + start
                ref = max(old, key=lambda o: channel(o, 3).evaluate(peak)
                          if channel(o, 3) else o.color[3])
                rgb = tuple(channel(ref, i).evaluate(peak) if channel(ref, i)
                            else ref.color[i] for i in range(3))
                first, last = active[0], active[-1]
                keys = _fit([0.] + values[first:last + 1] + [0.], start + first - 1)
                endpoint = bpy.data.objects.new("Map axis end | " + label, None)
                coll.objects.link(endpoint)
                endpoint.parent = local
                endpoint.matrix_parent_inverse.identity()
                endpoint.location[axis] = sign * length * settings["spans"][axis]
                endpoint.empty_display_size = 0.02 * length
                endpoint.hide_render = True
                ob = _line("Map axis | " + label, local, endpoint, scene, coll,
                           settings["pattern"], _axis_material(), rgb, keys,
                           pixels=settings["pixels"])
                for key in ob.animation_data.action.fcurves.find("color", index=3).keyframe_points:
                    key.interpolation = "LINEAR"
            # Unlink only the obsolete pieces in the new working scene.
            for rod in old:
                for collection in list(rod.users_collection):
                    if collection.library is None:
                        collection.objects.unlink(rod)


def _straight(scene, distant, tips, settings):
    ga, gd = _kit()
    coll = ga._out_coll()
    a, b, c, d = settings["keys"]
    assert a < b <= c < d
    scene.frame_set(a - 1)
    for boat, tip in tips.items():
        shaft = scene.objects.get("Shaft | " + boat)
        if shaft is None:
            raise ValueError("Missing shaft for " + boat)
        alpha = settings["alpha"]
        line = _line("Dash | " + boat, distant, tip, scene, coll,
                     settings["pattern"], shaft.active_material, tuple(shaft.color[:3]),
                     [(a, 0.), (b, alpha), (c, alpha), (d, 0.)], radius=settings["radius"])
        gd.key_trim(line, [(c, 0.), (d, 1.)])


def occurrence(scene, hub, size, event, spec=None, linked=None):
    """Place one linked grid, with a fixed world transform and a keyed opening."""
    ga, _ = _kit()
    config = {**DEFAULTS, **(spec or {})}
    first, last = event["window"]
    opening = event.get("open", config["open"])
    fade = event.get("exit", config["exit"])
    leave = last + 1 if last < scene.frame_end else last + 1 + fade
    occ = ga.Occurrence(event["name"], hub.name, hub.matrix_world.translation, size,
                        appear=first, leave=leave, open_len=opening, exit_len=fade,
                        level=event.get("level", config["level"]),
                        z_axis=event.get("z_axis", True), env="computer",
                        pulses=event.get("pulses", ()), reason=event.get("reason", ""))
    failures = ga.check_occurrences([occ], {hub.name: tuple(hub.matrix_world.translation)},
                                    range(scene.frame_start, scene.frame_end + 1))
    assert not failures, failures[:3]
    parts = ga.place(occ, hub, linked or ga.link_asset(), scene.camera)
    grid = parts["grid"]
    assert grid.modifiers[ga.MOD_WIDTH].node_group.library
    grid["world_size"] = float(size)
    # With very small alpha the computer grid can show up as dark ink for a
    # frame. End its exposure before that threshold, preserving the fade keys.
    cutoff = event.get("min_visible_alpha", 0.)
    if cutoff:
        while last > occ.exit0 and occ.alpha_at(last) < cutoff:
            last -= 1
    grid["window"] = [first, last]
    grid["full_window"] = list(occ.window())
    _visible(grid, first + 1, last)
    for ruler in parts.get("z", []):
        if ruler.type == "EMPTY":
            ruler.empty_display_size = 0.02 * size
            ruler.hide_render = True
        else:
            _visible(ruler, first + 1, last)
    if "ring" in parts:
        _visible(parts["ring"], occ.pulses[0]["ring0"], occ.pulses[-1]["ring1"] - 1)
    return grid


def check_frame(grids, frame, tol=1e-5):
    """Call after scene.frame_set(frame) in the animation audit."""
    from mathutils import Matrix
    errors = []
    for grid in grids:
        hub = grid.parent
        size = grid["world_size"]
        basis = hub.matrix_world if (hub.get("planar_house_map") or hub.get("stabilized_common_grid")) else Matrix.Translation(hub.matrix_world.translation)
        wanted = basis @ Matrix.Scale(size, 4)
        err = max(abs(grid.matrix_world[i][j] - wanted[i][j]) for i in range(4) for j in range(4))
        assert err < tol, (frame, grid.name, "hub or axis drift", err)
        a, b = grid["window"]
        assert grid.hide_render == (frame <= a or frame > b), (frame, grid.name, "visibility")
        if grid["full_window"][0] <= frame <= grid["full_window"][1]:
            assert grid["grid_reveal"] >= 0.9999, (frame, grid.name, "incomplete reveal")
            assert grid["grid_alpha"] >= 0.9, (frame, grid.name, "low contrast")
        errors.append(err)
    return max(errors, default=0.)


def install(scene, local, distant, tips, spec=None):
    """Install from a dict mapping boat names to animated tip objects."""
    if len(tips) != 13:
        raise ValueError("The boat map requires all thirteen tips")
    ga, _ = _kit()
    config = {**DEFAULTS, **(spec or {})}
    current = scene.frame_current
    scene.frame_set(scene.frame_end)
    centre = local.matrix_world.translation.copy()
    length = median((tip.matrix_world.translation - centre).length for tip in tips.values())
    distance = (distant.matrix_world.translation - centre).length
    if not 0 < length < distance:
        raise ValueError(("Check local and distant scales", length, distance))
    scene["map_radius"] = length
    linked = ga.link_asset()
    grids = []
    for event in config["events"]:
        hub, unit = {"local": (local, length), "distant": (distant, distance)}[event["hub"]]
        grids.append(occurrence(scene, hub, unit * event["scale"], event, config, linked))
    if config.get("early"):
        _early(scene, local, length, {**DEFAULTS["early"], **config["early"]})
    if config.get("straight") is not None: _straight(scene, distant, tips, {**DEFAULTS["straight"], **config["straight"]})
    landed = {**DEFAULTS["landed"], **config["landed"]}
    axes(scene, local, length, *landed["keys"], scene.frame_end, spec=landed)
    if config["composite"]:
        ga.setup_layers(scene, background_colls=config.get("background", ()))
    scene.frame_set(current)
    return grids
