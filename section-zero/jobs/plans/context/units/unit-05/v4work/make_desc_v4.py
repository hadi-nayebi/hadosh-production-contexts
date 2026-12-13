"""desc_v4.json = desc_v3.json with the rebuilt panels' pictures + honest moves text (v4 visual rebuild, Hadi review 03:47)."""
import json, os, shutil
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(H, 'desc_v3.json'))); PV = os.path.join(H, 'panels_v4'); os.makedirs(PV, exist_ok=True)
KEEP = {1, 10, 11, 12}
R3D = 'NEW VISUAL (not yet in film) · real 3D render (Blender Cycles, v4work/scene_u05_v4.py, seeded data_u05_v4.json): '
M = {
 2: 'NEW VISUAL (not yet in film): the actual B033 shutter photograph of the tray (asset J0065-snapshot-6322.webp: 13 cream word tags, "Longer history" / "More recent designs" / "Size" handwritten, thin arrows from one dot) hangs as a cream-bordered print in the dark void, slightly tilted, softly glowing.',
 3: 'NEW VISUAL: camera moves closer and tilts over the same print; two glowing 3D tubes trace the photo\'s two axes — Size across, history up — over the tray grid, so the two numbers per boat word are visible.',
 4: R3D + 'the print is gone; the 13 boat directions stand as lit 3D tube arrows with cone heads from one glowing origin, in the size × history plane seen from above at a slight angle; tips where the photo\'s tags were. No board, no rectangle.',
 5: R3D + '(silent) the camera tilts down to an oblique view; the same 13 arrows still lie flat in their plane — nothing under them, the plane is only implied by the arrows themselves.',
 6: R3D + 'a thin white speed axis rises perpendicular out of the origin; arrows still flat; handwritten "speed" label at its top. No shaded area.',
 7: R3D + 'each arrow lifts or sinks by its speed number: fast designs (speedboat, hovercraft, runabout) rise above, slow/old ones (coracle, houseboat, canoe) sink below; a faint ghost of each flat arrow and a dashed link show how far it moved. No plane drawn.',
 8: R3D + 'same 3D arrows; a cream word tag (the photo\'s tag style) sits at every tip, so each boat word is readable at its arrow\'s tip.',
 9: R3D + 'camera swings to a 3/4 view; three thin glowing axes (size, history, speed, handwritten labels) through the origin; tags dimmer; film style (dark void, glow), no wireframe boats, no dashed axes.',
 13: R3D + 'slow reveal 1/4: close on the tips; every shaft now runs back out of frame to the left, the 13 tips unchanged.',
 14: R3D + 'slow reveal 2/4: camera pulls back further; the shafts converge toward a small glowing far origin now visible deep on the left.',
 15: R3D + 'slow reveal 3/4: pure side view from far away; the 13 arrows run together from the distant origin almost as one line and separate only near their tips.',
 16: R3D + 'slow reveal 4/4: a low 3/4 view along the whole length — straight lines from the distant origin, a thin bundle that opens only at the tips.',
 17: R3D + 'the bundle arrives from the left as one shared straight stem and bends only near a small glowing local origin, each arrow curving (cubic Hermite tangent blend, k0=0.35R, k1=0.9R) into its own 3D direction — up, down, back, sideways — a small 3D ball of directions, no flat fan; "local origin" label.',
 18: R3D + 'back to the straight lines seen from the side, a little higher: the bundle from the distant origin again.',
 19: R3D + 'close 3/4 view at the tips: with the word tags back on, the tips look far apart, each boat pointing its own way.',
 20: R3D + 'pull back to the side view: the same 13 arrows are one narrow bundle from the far origin — pointing the same way all along.',
 21: R3D + '3/4 side view of the bundle from the far origin; one thicker warm-white arrow runs through its middle = their average.',
 22: R3D + 'the coloured arrows dim; the white average arrow brightens and a glowing "boatness" tag appears at its tip.',
 23: R3D + 'same, closer: a handwritten "a made-up word" note beside the boatness tag.',
 24: R3D + 'closer: the tag splits "boat · ness"; handwritten kind·ness and dark·ness appear above and below as the usual home of -ness.',
 25: R3D + 'the 13 word tags return dimly at the tips; the boatness tag glows brightest on the average arrow.',
 26: R3D + 'camera behind the bundle looks down the arrows toward the tips / local end; the average arrow leads the eye.',
 27: R3D + 'camera swings onto the axis, head-on: the shafts line up and the 13 tips with their word tags spread out again in the pattern of the photograph.',
}
for p in D['panels']:
    n = p['panel']
    if n in KEEP:
        shutil.copy(os.path.join(H, 'panels_v3', p['img']), os.path.join(PV, p['img']))
        if p.get('occ_path') and 'panels_v3' in p['occ_path']: p['occ_path'] = os.path.join(PV, p['img'])
        continue
    p['visual'] = 'new'; p['moves'] = M[n]; p['keepout'] = []; p['free_below'] = None; p['occ_path'] = os.path.join(PV, p['img'])
    p['sens_thr'] = 12; p['pad'] = 6; p['source'] = 'v4work/render/p%02d.png + overlay_u05_v4.py' % n
D['version'] = 'v4'
json.dump(D, open(os.path.join(H, 'desc_v4.json'), 'w'), indent=1, ensure_ascii=False)
print('desc_v4 written')
