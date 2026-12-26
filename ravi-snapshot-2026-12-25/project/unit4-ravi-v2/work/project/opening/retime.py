"""Map a re-timed unit's local frame back to its ORIGINAL frame (before the pause edits).

Some tabletop backdrop code keys workshop camera poses to original frame numbers (opening/move.py
workshop_pose, Unit 4's portal 1788..1908). A scene re-timed by kit/retime_scene.py carries
scene['retime'] = '{"orig_frames": N0, "pauses": [[P, d], ...]}'; production.json carries the same as
units[i]['retime']. No retime -> identity. Same frame order as the assemblers (order_from_pauses).
"""
import json

def order_from_pauses(n_orig, pauses):
    hold, drop, cur = {}, set(), {}
    for p, d in sorted(pauses):
        if d > 0: hold[p] = hold.get(p, 0) + d
        else:
            s = cur.get(p, p)
            for f in range(s + 1, s + 1 - d): drop.add(f)
            cur[p] = s - d
    o = []
    for f in range(1, n_orig + 1):
        if f in drop: continue
        o.append(f); o += [f] * hold.get(f, 0)
    return o

def mapper(retime):
    """retime: dict, JSON string or None -> function new_local_frame -> original_frame."""
    if isinstance(retime, str): retime = json.loads(retime or 'null')
    if not retime: return lambda f: f
    o = order_from_pauses(int(retime['orig_frames']), retime['pauses'])
    return lambda f: o[f - 1] if 1 <= f <= len(o) else f
