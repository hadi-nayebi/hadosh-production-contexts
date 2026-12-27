"""Exits, decided PER ASSET (Hadi, Dec 23 2026). There is deliberately NO unit-wide or film-wide default.

Each exit is recorded with asset, asset type, unit, film frame, kind and the reason it is objectively right for that
asset. neighbourhood_check() then flags the same asset type leaving in different ways within a few seconds
(including across a unit boundary, because frames are FILM frames).

Kinds:
  shrink  - scale 1 -> 0 into its base, Unit 1's exit: 14 frames, Bezier auto-clamped (slow-fast-slow).
            (length constant lives in motion.U1_SHRINK_FRAMES, measured from Unit 1 FINAL)
  dissolve- opacity 1 -> 0 on the fade GROUP CONTROL's sz_fade (kit/fades.py: shared material alpha via Attribute
            Instancer, one view layer; smoothstep; hidden from the frame after). Not per-object colour alpha.
  return  - flies back into its origin on the shared arc (motion.arc_points reversed) while shrinking to the dot.
"""
import motion as M
import asset_place as AP   # presence (hide_render) only through AP.add_presence -> key_presence

KINDS = ('shrink', 'dissolve', 'return')
GUIDE = ('Mirror the entrance (grew from a dot -> shrink or return); a single solid prop reads best shrinking; '
         'a whole layer clearing at once may read best dissolving; text that must stay readable to the end should '
         'not blur early. Same asset type in nearby scenes -> same exit.')

class ExitPlan:
    def __init__(self, fps=30):
        self.fps = fps; self.rows = []

    def add(self, asset, asset_type, unit, film_frame, kind, reason):
        if kind not in KINDS:
            raise ValueError('exit kind must be one of %s' % (KINDS,))
        if not reason or len(reason.strip()) < 8:
            raise ValueError('every exit needs its own reason (no defaults): %s' % asset)
        self.rows.append(dict(asset=asset, type=asset_type, unit=unit, frame=int(film_frame), kind=kind, reason=reason))
        return self.rows[-1]

    def neighbourhood_check(self, window_s=5.0):
        """Flags: same asset type, different exit kind, within window_s seconds. Returns list of dicts."""
        w = window_s * self.fps; rows = sorted(self.rows, key=lambda r: r['frame']); out = []
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                if b['frame'] - a['frame'] > w: break
                if a['type'] == b['type'] and a['kind'] != b['kind']:
                    out.append(dict(type=a['type'], a=a['asset'], a_kind=a['kind'], a_frame=a['frame'], a_unit=a['unit'],
                                    b=b['asset'], b_kind=b['kind'], b_frame=b['frame'], b_unit=b['unit'],
                                    gap_s=round((b['frame'] - a['frame']) / self.fps, 2)))
        return out

    def markdown(self):
        lines = ['| Asset | Type | Unit | Film frame | Exit | Why |', '|---|---|---|---|---|---|']
        lines += ['| %(asset)s | %(type)s | %(unit)s | %(frame)d | %(kind)s | %(reason)s |' % r for r in sorted(self.rows, key=lambda r: r['frame'])]
        return '\n'.join(lines)

# ---- Blender helpers (import bpy lazily so the planning part runs anywhere)
def _bezier_clamped(obj, path):
    ad = obj.animation_data
    for c in ad.action.fcurves:
        if c.data_path == path:
            for k in c.keyframe_points:
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()

def exit_shrink(obj, start, frames=M.U1_SHRINK_FRAMES, full=1.0):
    """Unit 1 exit: full size at `start`, zero at start+frames, slow-fast-slow."""
    obj.scale = (full,) * 3; obj.keyframe_insert('scale', frame=start)
    obj.scale = (0.0,) * 3; obj.keyframe_insert('scale', frame=start + frames)
    _bezier_clamped(obj, 'scale')
    # absent once it reaches zero: keyed CONSTANT hide_render, never left renderable at scale 0 (REV-U1-SCALEHIDE)
    AP.add_presence(obj, [(start, 0), (start + frames, 1)])
    return start, start + frames

def exit_dissolve(obj, start, frames=M.U1_SHRINK_FRAMES, carriers=None, handle=None):
    """Dissolve exit keyed on the fade-group CONTROL obj (instancer empty / rig control / local group root):
    2 sparse keys on obj['sz_fade'] (0 -> 1; flat handles at ratio `handle` of the span, default 1/3 = smoothstep;
    pass the ratio fitted from the measured FIX1 curve, fades.fit_handle / spec 'handle') + presence through add_presence (shown through the fade,
    hidden from start+frames+1). Materials read it via kit/fades.ensure_fade_material (U2-FADES-KIT, Dec 25 2026,
    replacing FIX1's per-object colour-alpha keys + Clear-plate second view layer)."""
    import fades as F
    return F.key_fade(obj, start, start + frames, 'exit', hide_after=True, carriers=carriers,
                      handle=F.HANDLE_SMOOTHSTEP if handle is None else handle)

def exit_return(obj, start, origin, up, g, frames=M.FLIGHT_FRAMES, dot=M.DOT):
    """Fly back into the origin on the shared arc, shrinking to the dot at the end (reverse of the entrance)."""
    here = obj.location.copy()
    pts = M.arc_points(here, origin, frames, up, g)
    k = list(reversed(M.grow_profile(frames, frames // 2, dot)))
    for i, p in enumerate(pts):
        obj.location = p; obj.keyframe_insert('location', frame=start + i)
        obj.scale = (k[i],) * 3; obj.keyframe_insert('scale', frame=start + i)
    obj.scale = (0.0,) * 3; obj.keyframe_insert('scale', frame=start + frames + 1)
    AP.add_presence(obj, [(start, 0), (start + frames + 1, 1)])   # absent once back in the origin
    return start, start + frames + 1
