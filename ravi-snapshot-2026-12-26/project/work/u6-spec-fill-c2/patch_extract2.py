"""Patch 2: full-scope fill declares all 243 library objects; the 2 whose only
drawn frames fall inside an MF7 cut are always-hidden, never silently dropped."""
import pathlib
p = pathlib.Path('unit6-build/extract_spec_u6.py'); s = p.read_text()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("""kept_all = sorted(n for n, c in cls.items() if c == 'library')
kept = [n for n in kept_all if gen_vis(n).any()]
later = [n for n in kept_all if n not in kept]""",
"""kept_all = sorted(n for n, c in cls.items() if c == 'library')
# Full scope declares every library object (243): Drum 1 engraved 02/03 are drawn
# only v5g f~694-713, inside the MF7 drum-pause cut f696-726, so GEN never draws
# them; they stay declared always-hidden (census exact) instead of silently dropped.
kept = kept_all if END >= G1 else [n for n in kept_all if gen_vis(n).any()]
later = [n for n in kept_all if n not in kept]
never_drawn = [n for n in kept if not gen_vis(n).any()]""")

rep("""    _vis = gen_vis(n); _, _q = decompose(mw[GV, kidx[n]][:, :, :3])""",
"""    _vis = gen_vis(n)
    if not _vis.any():  # never drawn in GEN (MF7 cut): classify on its v5g drawn frames
        _src = (pres[:, kidx[n]] > 0) & (col[:, kidx[n], 3] > 0.01)
        _vis = np.zeros(END, bool); _vis[min(END, int(np.flatnonzero(_src)[0]))] = True
    _, _q = decompose(mw[GV, kidx[n]][:, :, :3])""")

rep("""    hide[n] = dict(runs=runs_of(vis), group='u6_props:'+fam(n))
    first = int(np.flatnonzero(vis)[0])""",
"""    hide[n] = dict(runs=runs_of(vis), group='u6_props:'+fam(n))
    first = int(np.flatnonzero(vis)[0]) if vis.any() else int(np.argmax(tr['color'][:, 3]))""")

rep("""        for idx in range(arr.shape[1]):
            keys, val, err = refit(GF, hold_hidden(arr[:, idx], vis), TOL[path]); worst[path] = max(worst[path], err)""",
"""        for idx in range(arr.shape[1]):
            if vis.any():
                keys, val, err = refit(GF, hold_hidden(arr[:, idx], vis), TOL[path]); worst[path] = max(worst[path], err)
            else:  # never drawn in GEN: static rest values, always hidden, no fake motion
                keys, val, err = None, float(arr[first, idx]), 0.0""")

rep("""    always_visible=[], always_hidden=[], intended_diff_frames=[]))""",
    """    always_visible=[], always_hidden=never_drawn,
    always_hidden_why='drawn only inside an MF7 cut (Drum 1 engraved 02/03, v5g f~694-713 in cut f696-726); GEN never draws them, declared always-hidden so the library census stays exact at 243',
    intended_diff_frames=[]))""")

rep("""              mf3_objects=len(mf3), later_arrows=len(later_tips), camera_rig_fill=CAM_FILL,""",
    """              mf3_objects=len(mf3), later_arrows=len(later_tips), camera_rig_fill=CAM_FILL,
              never_drawn_gen=never_drawn,""")
p.write_text(s); print('patched2 ok')
