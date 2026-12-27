# U3-C3-MAP-ARROWS-PREP proof (Dec 26 2026)

## 1. map_arrows records for C3 boats
Boats drawn in 1303-2188 (v6 dump, presence + world scale > 1e-3): galleon 1376, yacht 1394,
runabout 1412, canoe 1890, kayak 1899. Others start 2500+ (C4). Records already filled in
spec/arrows.json map_arrows.items (12 boats, exactly arrow_seat.SPEC_KEYS); verified against dump:
shaft_d = sdna-v6 Shaft mesh dims[0] 0.017999999, length = settled shaft basis Z (exact per boat),
surface_z 0.083 tray, clearance seats axis at hub z 0.1442, materials from v6 objects.
Overlap: canoe/kayak static shrink x0.826 is v6 built cone geometry (mesh dims 0.1025x0.1273 vs
standard 0.124x0.154) and applies in C3; "overlap null in this range" = no overlap EPISODE in C3
(Q4 episode is chunk 5), so static factors stay. Known-bad 6 proves nulling canoe overlap FAILs.
No arrows.json edit needed.

## 2. Boat arrowhead built_names in compare
unit3-build/compare_gen_u3.py BOAT_BUILT_NAMES: Arrowhead.002-.013 -> Arrowhead | <boat>, derived
from sdna-v6 parentage (parent == Head | <boat>). Refusals by name: boat with 0/2 mappings
(boat-no-built-name), drawn Arrowhead.NNN unmapped (boat-arrowhead-no-built-name), conflict with
intended-differences built_names, unknown boat. Boat shaft/head judged by geometry (tail at hub
seat, story-angle axis, drawn fraction + head pop vs v6, base at shaft end, seated) instead of
matrix equality / history rod path (was KeyError/rod-missing for boats).
Proof: synthetic GEN dump synth/ (v6 1303-2188, boat rigs replaced by GEN geometry, leader/spindle
hidden) compare PASS 0 fails, head_geometry 2974, boat_arrow 2974. known_bads.py ALL PASS:
honest, head +1cm, shaft tail +1cm, NaN head, canoe mapping deleted, canoe overlap nulled.

## 3. c02/c03 cut re-snap
draft/u3/chunks.json: c02 843-1302, c03 1303-2188. Frames 1302-1304 exactly identical in v6 dump
(max drawn matrix diff into 1303 = into 1304 = 0); cut between identical frames, silent gap
(B026 voice 1095-1283, B027 take 1334), 1303 on step-3 grid. Draft counts c02 154 images
(unchanged), c03 296. Table validates (draft_core.load_table).
WARNING: c02 manifest/assembly must use end 1302 (460 output frames); a c02 draft assembled at
end 1300 will mismatch the table at film_gate record/deliver.

## 4. Camera reframe TODO filled
Dry-run C3 first refused: camera.rig.reframe_for_map_true_xy TODO in range, no owner. Derived:
every boat tip (hub + length x story angle) projected through v6 camera on its drawn frames stays
in frame, min margin 208 px (trireme) / 238 px in C3 (galleon). Set false in spec/camera.json.
Dry-run 1303-2188 then: L2c_arrows ok, all layers ok except L5_look ASSERT on
'Map | canoe | head honey W4b' (library material exposed as one scalar, look.json animates RGB
components) -- blocks C3 GEN build, owner job U3-LOOK-HONEY-EXPOSE registered.
check_skeleton.py timed out at 90 s (mutant suite under load), not run to completion.
