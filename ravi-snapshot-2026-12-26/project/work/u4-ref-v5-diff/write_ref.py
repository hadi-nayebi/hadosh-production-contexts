"""U4-REF-V5-DIFF: write unit4-build/ref-v5-diff.json + unit4-build/ref-v5-requirements.json from the measured
diff (work/u4-ref-v5-diff/diff-raw.json, probe-groups.json, boats-v3-v5.json, words.log). Classification is data here."""
import json
P = '/home/hatch/workspace/projects/section-zero-blender/'
W = P + 'work/u4-ref-v5-diff/'
raw = json.load(open(W + 'diff-raw.json'))
boats = json.load(open(W + 'boats-v3-v5.json'))
fam = {g['family']: g for g in raw['families']}

GROUPS = [
 dict(id='G1', name='12 shared boats to true map XY (v5 C1b) + boat-attached props',
      families=['Vector | *', 'Length | *', 'Shaft | *', 'Head | *', 'Arrowhead', 'Map pin | *', 'Porcelain pin', 'Filament | *',
                'B039 | Drop *', 'B039 | Fine leader *', 'B039 | Vertical projection *', 'Focus ring', 'B038 | Size and history stay fixed',
                'B036 | * coordinates', 'Coordinates | ink', 'Ink | [', 'Ink | ,', 'Ink | ]', 'Ink | 6', 'Ink | 2', 'Ink | 0', 'Ink | 3', 'Ink | 4',
                'Third slot | ,', 'Third slot | 0', 'Third slot | 3', 'Third slot | 4', 'B037 | Lift *', 'Model | *', 'Fleet | *(speedboat, houseboat)'],
      frames='1-1962', v3_to_v5='boat arrows/pins rotated +1.99..+3.06 deg to the Unit 3 story angles (radial() compensation removed), '
      'props attached to those boats moved with them (<=0.119 u); arrow world sizing (v5 C4) rides in the same basis diffs',
      cls='CARRIED', by=['boats-u3-continuity (intended-differences)', 'map-true-xy (P5a)', 'arrow-world-size (P5c)', 'CO-3', 'CO-6'],
      evidence='boats.log: v5 angle - spec angle = 0.0000 deg for all 12 shared boats; length differs by a constant +0.07200 u '
      'for all 12, including the 7 boats v5 never moved (carrack, coracle, galleon, longship, runabout, trireme, yacht: v5 == v3) '
      '-> measurement convention of the fill method, not a change'),
 dict(id='G2', name='cutter arrow to true map XY (v5 C2)', families=['Vector | *', 'Head | *', 'Map pin | *(cutter)'],
      frames='1-1962', v3_to_v5='cutter azimuth -62.5128 -> -60.5202 deg, in-plane length 0.80095 -> 0.78100 (fill-method convention)',
      cls='MUST-CARRY', by=['REFV5-1'],
      evidence='boats.log cutter row: spec/boats_map.json cutter = v3 radial()-compensated row (-62.51283, 0.80095) '
      'taken from spec-boats-map-fill.json (v3 dump); v5 -60.5202 deg / 0.78100 = houseboat\'s v5 length; spec length is also on the '
      'v3-measurement convention while the other 12 rows are on the Unit 3 spec convention (-0.072 u)'),
 dict(id='G3', name='cutter model + patrol rig placed on the map at the cutter pin (v5 C2 patrol glide)',
      families=['Fleet | *(cutter)', 'B043 | Patrol course', 'Patrol | Wake', 'Foam', 'Bow wash', 'Function | Patrol', 'Connection | Patrol'],
      frames='1-1962 (moves f985-1040, thread f1019-1281)',
      v3_to_v5='Fleet | Cutter from (1.20..1.478, -2.24, 0.712) to (0.216..0.494, -1.276, 0.794) = onto the cutter pin; '
      'Function | Patrol moved 0.124 u; Connection | Patrol thread re-stretched (scale z up to 3.4)',
      cls='DROPPED', by=['U4-G11-PATROL (cutter model placement by clearance search)', 'RD-C2C3 (sparse glide keys)',
                         'Hadi screenshot #10 Dec 24 20:24: "U4 cutter model sits on the houseboat pin" (taken on this v5 picture)'],
      evidence='probe-groups.json cutter_patrol'),
 dict(id='G4', name='speed grid fade-out f504-548, then no grid to the unit end (v4c)',
      families=['B037 | Parallel to size', 'B037 | Parallel to history', 'Principal measure',
                'channels: Speed grid | Grid*/History axis/Principal axes Glow f493-1962'],
      frames='501-1962',
      v3_to_v5='v3 shrinks Parallel z 1->0.48 / Principal xy 1->0.36 f501-548 and holds to f1801; v5 object alpha 1->0 by f548 '
      '(no ghost) and the grid stays invisible f548-1801 (~42 s)',
      cls='DROPPED', by=['EX-2 (one whole-grid exit in the B047->B048 pause)', 'OG-7 (no shrink while on)',
                         'Hadi screenshots #8, #9 ("44 s with no grid"), #12 (grid gone while the 13-arrow fan is the subject)'],
      evidence='probe-groups.json grid: v5 col alpha 0.662 at f520, 0.0 from f548; v3 alpha 1.0 throughout'),
 dict(id='G5', name='steady grid contrast (v4c)', families=['channels: Speed grid | Grid*.Glow f131-201'],
      frames='131-201 (+ hold after)', v3_to_v5='v3 glow drifts and drops to 0.1878 by f540; v5 holds 0.6514 with re-shaped rise f131-201',
      cls='CARRIED', by=['OG-5 (hold settled contrast, kit grid glow constant, source keys dropped)', 'OG-4 (pulses on words)'],
      evidence='probe-groups.json grid_glow_ch1'),
 dict(id='G6', name='screen-edge grid fade GRID_EDGE_FADE=1 (v4c, render env)', families=[], frames='77-1962',
      v3_to_v5='overlay alpha x smoothstep((edge margin-12)/120 px) inside opening/fast/raster.cpp (the tabletop C++ rasterizer); '
      'not scene data, so no Blender dump can show it (v5 dump made with the env set, as the render)',
      cls='CARRIED', by=['OG-6 (grid size per grid so lines dissolve inside the frame, kit grid shader fade, margin proved on a full-res still per chunk)',
                         'RS-0 (native Cycles, no tabletop rasterizer)'],
      evidence='unit4-ravi-v2/work/project/opening/fast/raster.cpp lines 204-208; render-v5/ru4_render.sh'),
 dict(id='G7', name='B040 print as a world object (v5 C4 print)', families=['B040 | Photograph', 'Photo | rim', 'Photo | paper', 'Photo | Full frame'],
      frames='708-791 drawn', v3_to_v5='v3 print parented to the camera at 4.367 u, scale 1; v5 world-fixed at (-4.477, 5.294, 3.043), '
      'scale 2.967, 12.954 u from the camera at the hold (same on-screen box: print-undo px err < 1e-4)',
      cls='CARRIED + MUST-CARRY', by=['print-world (P5b) intended difference', 'REFV5-3 (PS-2/layout conflict)'],
      evidence='probe-groups.json photo; render-v5/print-undo.log'),
 dict(id='G8', name='B040 photo re-exposure f697 (v4c)', families=[], frames='708-791',
      v3_to_v5='packed image re-exposed from the v4c scene (image data, not in the dump)', cls='CARRIED',
      by=['IMG (re-expose from the GEN scene, Unit 3 photo_apply pattern)'], evidence='render-v4c/expose.log'),
 dict(id='G9', name='speedboat word snap f14-17 eased (v5 C5)', families=['Word | *', 'Rim | *', 'Glaze | *', 'Ink | *(speedboat)'],
      frames='14-60', v3_to_v5='v3 jumps 0.0609 u/frame for 4 frames (f14-17) then 0.0038; v5 eases 0.0002 -> 0.017 u/frame over f14-45',
      cls='MUST-CARRY', by=['REFV5-2'],
      evidence='words.log + probe-groups.json word_speedboat; spec/anim.json Word | speedboat location keys are source v3, fix null (snap carried)'),
 dict(id='G10', name='speedboat/houseboat word lanes on world paths (v5 C3)', families=['Word | *', 'Rim | *', 'Glaze | *', 'Ink | *'],
      frames='61-591', v3_to_v5='speedboat word <= 0.0617 u (f324-539 lift), houseboat word <= 0.0063 u (f147-591)',
      cls='CARRIED', by=['CC-1 (speedboat card landing + route by clearance search)', 'CC-2', 'TC-3 (cards world-fixed)', 'NE-2 + RD-J28 (sparse eased card lift)'],
      evidence='words.log'),
 dict(id='G11', name='B048 | Interior', families=['B048 | Interior'], frames='none visible',
      v3_to_v5='differs (4.5 u) only on frames where it is not render-present in either file; equal on its 13 present frames',
      cls='NO VISIBLE DIFFERENCE', by=[], evidence='diff-raw.json keys: frames_t_drawn 0, pres drawn 13/13'),
 dict(id='G12', name='camera', families=['Camera | Wide → Tray'], frames='1-1962', v3_to_v5='identical (max 0)', cls='IDENTICAL', by=[],
      evidence='diff.log camera max_t 0 max_b 0'),
]

REQS = [
 dict(id='REFV5-1', chunk='C1', scope='unit-wide', source='U4-REF-V5-DIFF G2 (watched v5 C2 cutter true map XY)',
      finding='spec/boats_map.json cutter row (-62.51283 deg, 0.80095) is the v3 radial()-compensated measurement (spec-boats-map-fill.json, '
              'v3 dump) and on the v3 length convention; the picture Hadi watched (v5) had the cutter at true map XY.',
      decision='Cutter row = true map XY: angle_deg -60.5202, length 0.709 (v5 in-plane 0.78100 minus the constant 0.07200 fill-method '
               'offset every other row carries; equals houseboat/speedboat 0.709). Derive it with boats_map_u4.measure on '
               'unit4-build/dump-v5 (work/u4-ref-v5-diff/boats_v5.py), never from v3.',
      apply='U4-SPEC-MERGE: spec/boats_map.json cutter row; cutter-attached props (pin, card, focus ring, leader end) re-placed by the same '
            'rigid rotation about the hub as boats-u3-continuity.',
      proof='boats_map_u4 measure on the built GEN dump: cutter azimuth -60.5202 +/- 1e-3 deg; known-bad v3 -62.5128 fails.',
      evidence='work/u4-ref-v5-diff/boats.log', taste=False),
 dict(id='REFV5-2', chunk='C1', scope='chunk', source='U4-REF-V5-DIFF G9 (watched v5 C5 speedboat word ease)',
      finding='spec/anim.json carries Word | speedboat location keys from v3 (fix null) with the f14-17 snap: 0.0609 u/frame for 4 frames, then 0.0038.',
      decision='No snap: the speedboat word card (Word | speedboat and its Rim/Glaze/Ink) starts its flight on the kit arc chosen by CC-1 '
               '(sparse eased keys); per-frame travel rises smoothly from rest, no 4-frame jump. Watched v5 reference: 0.0002 -> 0.017 u/frame '
               'over f14-45, max 0.0511 u/frame (f56).',
      apply='U4-SPEC-MERGE: replace the v3 Word | speedboat location keys f1-60 with the CC-1 route (fix field set); do not carry source keys.',
      proof='U4-REF-V5-DIFF-2 rule, run on the built GEN dump: Word | speedboat (+ Rim/Glaze) world translation over f13-60 has '
            'max per-frame second difference |p[f+1]-2p[f]+p[f-1]| <= 0.02 u/frame^2 (this also bounds the step-size change '
            '|step[f]-step[f-1]|). Command (PROJ): python3 work/u4-ref-v5-diff-2/refv5_2_check.py --dump <GEN dump dir> --label <label> '
            '--json <out.json>; exit 0 PASS, 1 FAIL, 2 input error. Known-bad v3 FAILS (0.0631 @f17; step change 0.0609 @f14); '
            'watched v5 PASSES (0.0075 @f48; step change 0.0054 @f50). 0.02 allows a CC-1 sparse-eased (AUTO_CLAMPED bezier) '
            'launch from rest: ~6*D/N^2, e.g. 1.1 u in one 20-frame segment = 0.0149 (selftest).',
      evidence='work/u4-ref-v5-diff-2/v3.log, v5.log, selftest.log; work/u4-ref-v5-diff/words.log', taste=False),
 dict(id='REFV5-3', chunk='C2', scope='chunk', source='U4-REF-V5-DIFF G7 (watched v5 world-space print)',
      finding='PS-2 applies camera_parent to 15 names including B040 | Photograph (and its children Photo | rim/paper/Full frame); '
              'spec/layout.json still parents B040 | Photograph to the camera at depth 4, scale 1e-5. That contradicts the carried '
              'print-world difference and regresses the watched v5, where the print was a world object (fixed at (-4.477, 5.294, 3.043), '
              'scale 2.967) with the same on-screen box.',
      decision='print-world wins for the print: B040 | Photograph + Photo | rim/paper/Full frame are world objects at a fixed spot whose '
               'on-screen box at the hold equals v3/v5 (v5 spot is an accepted default; Unit 3 Q3 tray-rim spot also acceptable since the '
               'camera holds f96-1843). Only the viewfinder corners, Flash and shutter stay camera-relative (PS-2 list minus the print).',
      apply='U4-SPEC-MERGE: remove B040 | Photograph (+ its 3 children inherit) from layout camera_parent; world transform per print-world.',
      proof='built GEN: B040 | Photograph parent is not the camera; world translation constant f708-791; hold box vs v5 render-v5 '
            'frame within 2 px; known-bad v3 (camera child at depth 4) fails.',
      evidence='probe-groups.json photo; render-v5/print-undo.log; spec/layout.json objects["B040 | Photograph"]', taste=False),
]

for g in GROUPS:
    fs = [f for f in g['families'] if f in fam]
    g['measured_families'] = {f: dict(n=fam[f]['n'], max_t=fam[f]['max_t'], max_basis=fam[f]['max_b'], max_col=fam[f]['max_c'],
                                      visible_frames=fam[f]['visible_frames'], runs=fam[f]['visible_runs']) for f in fs}
covered = set()
for g in GROUPS:
    for f in g['families']:
        covered.add(f.split('(')[0].strip())
unclassified = [f for f in fam if f not in covered]
out = dict(job='U4-REF-V5-DIFF', a=raw['a'], b=raw['b'], frames=raw['frames'], tol=raw['tol'],
           render_env='GRID_EDGE_FADE=1 (ru4_render.sh); read only by opening/fast/raster.cpp (tabletop rasterizer)',
           counts=dict(keys_common=raw['n_common'], keys_differ=raw['n_keys_differ'], keys_differ_visible=raw['n_keys_differ_visible'],
                       families=len(fam), channels_differ=len(raw['channels']), only_v3=len(raw['only_a']), only_v5=len(raw['only_b'])),
           camera=raw['camera'], groups=GROUPS, requirements=REQS, unclassified_families=unclassified,
           not_in_dump=['GRID_EDGE_FADE screen-space alpha (G6)', 'B040 exposure image pixels (G8)', 'audio (v5 = v4c audio; not compared here)'])
json.dump(out, open(P + 'unit4-build/ref-v5-diff.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(job='U4-REF-V5-DIFF', consumer='U4-SPEC-MERGE', items=REQS), open(P + 'unit4-build/ref-v5-requirements.json', 'w'), indent=1, ensure_ascii=False)
print('WRITE OK groups', len(GROUPS), 'requirements', len(REQS), 'families', len(fam), 'unclassified', len(unclassified), unclassified)
