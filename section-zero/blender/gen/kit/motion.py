"""Section Zero shared motion grammar (Hadi's every-unit rules), used by every unit's apply script.

One rule set, written once:
  * flight  = true ballistic arc: p(i) = lerp(launch, land, i/T) + up * g/2 * i * (T - i)
              -> constant sideways speed, constant "gravity" along `up`, lands exactly on `land` at frame T.
              Unit 1 (camera looks across the bench): up = world +Z.
              Unit 2 (camera looks straight down):     up = world +Y (screen up) plus a small +Z lift.
  * arc rise = the SAME screen rule everywhere: the smallest gravity whose apex sits >= MIN_RISE_PX above the
              launch point on screen (Unit 1 apply_v5.ballistic rule, 80 px). If the frame edge stops the arc first,
              the highest arc that still fits is used and reported as `met=False` with the measured px.
  * grow    = 3 % dot at launch, quadratic ease-out, 100 % exactly at the apex, never above 100 %.
  * landing = Unit 1's three shrinking rebounds, measured from Unit 1 FINAL (Atelier-Ravi-FINAL.blend):
              contact frames C, C+9, C+15, C+19 (hops of 9, 6, 4 frames), every hop a parabola under ONE gravity,
              so hop peaks (on whole frames) fall 10g : 4.5g : 2g = 1 : 0.45 : 0.20. Unit 1 first-hop height on screen: 22.9 px (WORDS, ENGLISH,
              "1, 2, 3"), 16.5 px (NUMBERS).
Pure Python: works with mathutils.Vector (Blender) or any type with lerp / + / * scalar.
"""

DOT = 0.03
FLIGHT_FRAMES = 16
MIN_RISE_PX = 80.0
U1_HOPS = (9, 6, 4)              # measured: contact_frames [95, 104, 110, 114] etc. in Unit 1 FINAL
U1_HOP_PX = 22.9                 # measured first-hop rise on screen in Unit 1 FINAL (WORDS / ENGLISH / "1, 2, 3")


def arc_point(launch, land, T, i, up, g):
    return launch.lerp(land, i / T) + up * (0.5 * g * i * (T - i))


def arc_points(launch, land, T, up, g):
    return [arc_point(launch, land, T, i, up, g) for i in range(T + 1)]


def solve_arc(launch, land, T, up, project, g0=0.0, g_step=0.0025, g_max_steps=4000,
              min_rise_px=MIN_RISE_PX, fits=None, min_above_land_px=0.0):
    """Find the arc gravity by the shared rule.
    project(point, i) -> (x_px, y_px) on screen (y down) for flight frame i.
    fits(pix_list, pts) -> True if the whole element stays inside the frame for that path.
    Returns dict(g, pts, pix, rise_px, above_land_px, apex_i, met)."""
    best = None
    for s in range(g_max_steps):
        g = g0 + g_step * s
        pts = arc_points(launch, land, T, up, g)
        pix = [project(p, i) for i, p in enumerate(pts)]
        ys = [y for _, y in pix]
        top = min(ys); ia = ys.index(top)
        if fits is not None and not fits(pix, pts):
            break
        cand = dict(g=g, pts=pts, pix=pix, rise_px=pix[0][1] - top, above_land_px=pix[-1][1] - top, apex_i=ia)
        ok_shape = 0 < ia < T and cand['above_land_px'] >= min_above_land_px
        if ok_shape and (best is None or cand['rise_px'] > best['rise_px']):
            best = cand
        if ok_shape and cand['rise_px'] >= min_rise_px:
            best = cand; best['met'] = True
            return best
    if best is None:
        raise AssertionError('no arc fits the frame')
    best['met'] = False
    return best


def grow_profile(T, apex_i, dot=DOT):
    """Scale for flight frames 0..T: dot at launch, quadratic ease-out, 1.0 at the apex and after."""
    return [dot + (1 - dot) * (1 - (1 - min(i, apex_i) / apex_i) ** 2) for i in range(T + 1)]


def bounce_heights(g, hops=U1_HOPS):
    """Height along `up` for frames C..C+sum(hops) (index 0 = first contact). One gravity for all hops."""
    h = [0.0]
    for n in hops:
        h += [0.5 * g * j * (n - j) for j in range(1, n + 1)]
    return h


def contact_frames(C, hops=U1_HOPS):
    out = [C]
    for n in hops:
        out.append(out[-1] + n)
    return out


# ---------------------------------------------------------------- exits
U1_SHRINK_FRAMES = 14   # measured: Unit 1 FINAL "WORDS", "1, 2, 3", prompt card shrink 1 -> 0 over 14 frames
                        # (BEZIER, AUTO_CLAMPED handles: slow-fast-slow, 0.5 at the midpoint)


def shrink_window(fade_start, fade_end, n=U1_SHRINK_FRAMES):
    """Place a Unit 1-length shrink where an old fade was: centred on the fade's midpoint, never ending after it."""
    S = int(round((fade_start + fade_end) / 2 - n / 2))
    return min(S, fade_end - n), min(S, fade_end - n) + n
