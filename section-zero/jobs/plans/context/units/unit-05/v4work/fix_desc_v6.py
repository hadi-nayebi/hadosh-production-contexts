"""v6-check fixes to make_desc_v4.py moves text (fresh_check_v6, 2026-12-13)."""
s = open('make_desc_v4.py').read()
rep = {
"13 cream word tags,": "12 printed cream word tags plus one unlabelled dot (the 13th direction, cutter),",
"two glowing 3D tubes trace": "two lit 3D tubes (shaded, with highlight) trace",
"stand as lit 3D tube arrows with cone heads from one glowing origin, in the size × history plane seen from above at a slight angle": "stand as lit, shaded 3D tube arrows with cone heads from one glowing origin, in the size × history plane seen from above in perspective (near arrows thicker)",
"the camera tilts down to an oblique view": "the camera tilts down to a clearly oblique, low view",
"a faint ghost of each flat arrow and a dashed link show how far it moved": "for the three fastest and three slowest a faint ghost of the flat arrow and a dashed link show how far it moved; handwritten speed label on the axis",
"tag style) sits at every tip, so each boat word is readable at its arrow": "tag style) sits just past every arrowhead, placed from the data (thin leader line where tags crowd), so each boat word is readable at its arrow",
"camera swings to a 3/4 view;": "camera swings to a 3/4 view from the other side (no head points at the camera);",
"close on the tips; every shaft now runs back out of frame to the left, the 13 tips unchanged.": "same head-on tip layout as the film frame P12 (size right, history up), camera just off the axis: the tips stay where they are and every shaft runs back out of frame.",
"camera pulls back further; the shafts converge toward a small glowing far origin now visible deep on the left.": "camera steps back to a 3/4 view from the tips side with a wide lens: near tips large, the shafts converge in perspective toward a small glowing far origin deep in the frame.",
"pure side view from far away;": "side view from far away;",
"a low 3/4 view along the whole length": "camera low behind the far origin looking down the whole length toward the tips",
"cubic Hermite tangent blend, k0=0.35R, k1=0.9R) into its own 3D direction — up, down, back, sideways": "cubic Hermite tangent blend, k0=0.3R, k1=0.9R; end direction = the word minus the shared mean, so the directions surround the origin) into its own 3D direction — curling back, down-back, up, forward, sideways",
"back to the straight lines seen from the side, a little higher: the bundle from the distant origin again.": "back to the straight lines, seen high from behind the far origin: the bundle runs away from the viewer toward the tips.",
"close 3/4 view at the tips:": "near head-on view at the tips (as P8):",
"pull back to the side view: the same 13 arrows are one narrow bundle from the far origin": "pull back to a top-down view: the same 13 arrows are one narrow bundle from the far origin on the left",
"camera behind the bundle looks down the arrows toward the tips / local end; the average arrow leads the eye.": "camera just past the tips beside the white average arrow, looking back down it: strong perspective, the shafts recede to the far origin at the centre.",
"camera swings onto the axis, head-on: the shafts line up": "camera swings onto the axis, head-on from beyond the tips: the shafts line up behind the tips",
}
for k, v in rep.items():
    assert k in s, k[:50]
    s = s.replace(k, v)
old = """        if p.get('occ_path') and 'panels_v3' in p['occ_path']: p['occ_path'] = os.path.join(PV, p['img'])
        continue"""
assert old in s
s = s.replace(old, """        if p.get('occ_path') and 'panels_v3' in p['occ_path']: p['occ_path'] = os.path.join(PV, p['img'])
        if n in (11, 12):   # fresh check v6: these stills are held film frames; the drift happens between frames
            p['moves'] = 'Held film frame (staging B052, %.1f s; the style Hadi ticked). In the film the shared origin recedes up-left while the tips stay put; in this still only the origin glow differs from the previous panel, so read it as the same moment held.' % p['frame_t']
        continue""")
open('make_desc_v4.py', 'w').write(s)
print('ok')
