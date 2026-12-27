import json
P='/home/hatch/workspace/projects/section-zero-blender/unit3-build/'
d=json.load(open(P+'method_audit.json')); c=d['counts']; rv=c['row_verdicts']
L=[]
A=L.append
A('# Unit 3 · Method audit (AUDIT-U3-METHOD-3, Dec 25, 2026 (evidence fixes per REV-AUDIT-U3-METHOD-2))')
A('')
A('Every Unit 3 element judged the way Unit 1 was. Read-only: no Blender, no scene, spec or kit edits.')
A('')
A('## The short version')
A('')
A(f"- **{c['rows']} rows:** {rv.get('right way',0)} right way · {rv.get('shortcut',0)} shortcut · {rv.get('unprofessional',0)} unprofessional · 0 unsure.")
A(f"- **7 unit-wide items:** {c['unit_wide'].get('right way',0)} right way · {c['unit_wide'].get('shortcut',0)} shortcut · {c['unit_wide'].get('unprofessional',0)} unprofessional.")
A('- **The story and timing are mostly right.** The motion lands on its words almost everywhere. What is wrong is how things are built, the same faults Unit 2 had.')
A('- **The 8 right-way rows are holds** under narration (U3-55 is no longer a hold: its pulse on "both" is per-material keys, MATKEYS/look.json). Every row that moves needs rebuilding from the spec.')
A('- **10 rows are unprofessional:** they break the world-space rule. Arrows are sized from the camera, boat positions are bent so arrows look equal from one camera, and the viewfinder/flash are pinned to the lens (the photo print itself is a world object, parent=None).')
A('- **Every shortcut and unprofessional row maps to a spec entry** or to one of 6 new intended differences (listed below). None is left unmapped.')
A(f"- **{c['hadi_calls']} questions for Hadi**, all taste, none blocks the build. They are at the end.")
A('- **Evidence:** every class cites a channel/key from the accepted v6 dump (`dump/keys-v6.json`, `dump/dump-v6.json`) on the row\'s own objects in `method_audit.json` `evidence[]`; no keyword default, no inventory Driver fields. Two claims have no dump source and say so in their entries: overlap shrink x0.904/x0.612 (INVENTORY-GEN.md:20; absent from dump scale keys/rest scales) and bent XY (FIX-PATTERNS.md P5a radial(); boats_map numbers vs Head world_loc are cited per boat and agree, the map being derived from v6). Pulses/swells on visible objects are their own class (PULSE), not scale-hide.\n- **Counts checked against the dump (AUDIT-U3-METHOD-3):** camera-bent XY 8 rows (RADIAL). Hide-by-scale **38 rows** (U3-14 gained it: label scale 0.0 at f202, entrance 202-219; row frames corrected from 246-261). Per-frame keys **5 rows**: PERFRAME dropped on U3-06/09/20/23/28/57, whose v6 keys are sparse pose keys.\n- **Q2 bounce check: REFUTED for v6.** Every name-tag entrance is a monotonic 0.03->1.0 grow, max 1.0, no overshoot/bounce. label-entrance-grammar is now declared in intended_difference_declarations (rows U3-14/22/27/38); U3-50 option A no longer claims a bounce.')
A('')
A('## The faults, by how often they appear')
A('')
A('| Fault (how v6 is built) | Rows | Right way | Spec |')
A('|---|---:|---|---|')
names={'SCALE_ABS':'Hidden by scaling to ~0, still renderable','PERFRAME':'Moves keyed every frame, linear','LINE_SCALE':'Lines grown by stretching scale','MATKEYS':'Dims keyed on duplicate materials','RADIAL':'Positions bent for one camera view','ARROW':'Arrows sized from the camera each frame','FACECAM':'Text rotation baked from the camera','TETHER':'Lines tied to fixed world points; threads cast shadows','CAMKEYS':'Camera keyed directly','COMPOSITOR':'Dissolve in the compositor','GRID':'Grid built in the shot, not the master asset','LENSPIN':'Viewfinder/flash pinned to the lens (print is world)','NONE':'Hold (no construction)','PULSE':'Pulse/swell on a visible object'}
cls={'PERFRAME':('Pose-to-pose sparse Bezier keys (kit/sparse_keys) or a rig; flights via kit/labels.fly_in / kit/motion arcs.','anim.json (sparse_keys)'),
'RADIAL':('XY from story angle and length on the tray; no camera input.','boats_map.json + map-true-xy'),
'PULSE':('Sparse scale keys on the visible object (grow_profile pulse), presence by hide_render; never scale-to-0 to hide.','anim.json + u3-hide-render.json'),
'TETHER':('Leader rig: end empties parented to boat and word, kit cylinder + Stretch To, no keys, visible_shadow off.','leaders.json + tether-live-anchor + thread-shadows-off')}
for o in d['rows']:
    for i,k in enumerate(o['classes']):
        cls.setdefault(k,(o['right_way'][i] if i<len(o['right_way']) else o['right_way'][0],o['spec_entries'][i] if i<len(o['spec_entries']) else (o['spec_entries'][0] if o['spec_entries'] else '')))
for k,n in sorted(c['construction_classes'].items(),key=lambda x:-x[1]):
    if k=='NONE': continue
    rw,sp=cls[k]; A(f'| {names[k]} | {n} | {rw} | {sp} |')
A('')
A('## Unit-wide items')
A('')
A('| Item | Built now | Verdict | GEN | Spec |')
A('|---|---|---|---|---|')
for u in d['unit_wide']:
    A(f"| {u['item']} | {u['construction_now']} | **{u['verdict']}** | {u['right_way']} | {u['spec_entries'][0]} |")
A('')
A('## New intended differences (to add to spec/intended-differences.json at spec fill)')
A('')
NI={'NEW exit-shrink-14f':'Exits that run 16–22 frames become the kit 14-frame shrink, the same as the same asset family across the Unit 2 join. Rows U3-02, 03, 12, 20, 49, 63.',
 'NEW label-entrance-grammar':'Boat tags grow from a 3% dot with the standard bounces, at their own boat (origin unchanged). Rows U3-14, 22, 27, 38.',
 'NEW emphasis-on-word':'Pulses and drops move onto the word they show (within about half a second). Rows U3-45 (SIZE pulse 1.3 s early), U3-48 (size drop and EARLIER pulse early).',
 'NEW stroke-reveal':'Projections, guides, traces and tethers become curves revealed by bevel end, not scale stretches. Same look, right construction.',
 'NEW text-face-constraint':'Text faces the camera through a rotation-only constraint instead of baked rotation keys, so it stays right on the new camera rig.',
 'NEW grid-master-instance':'The tray grid becomes the one master grid asset instanced at the tray origin; per-grid timing and size from v6.'}
for k in d['new_intended_differences']: A(f'- **{k[4:]}:** {NI[k]}')
A('')
A('Declared by this audit for spec/intended-differences.json (emphasis-on-word rows U3-45/48/57; exit-shrink-14f rows U3-02/03/12/20/49/63; text-face-constraint rows U3-05/08/33/67; label-entrance-grammar rows U3-14/22/27/38) — data in method_audit.json intended_difference_declarations; builder adds + re-pins compare (not edited mid-C1-build).')
A('')
A('Existing intended differences used: axis-head-size-lift, boat-head-lift, tether-live-anchor, thread-shadows-off, map-true-xy, print-world, arrow-world-size.')
A('')
A('## Every row')
A('')
A('Frames: pre-retime → v6 (derived). "Fixed in v6" means a v3–v5 change already put it right; the rebuild keeps that result.')
A('')
A('| Row | What | Frames pre → v6 | Story fit | Built now | Verdict | GEN action |')
A('|---|---|---|---|---|---|---|')
short={'SCALE_ABS':'scale-hide','PERFRAME':'per-frame keys','LINE_SCALE':'scale-grown line','MATKEYS':'material keys','RADIAL':'camera-bent XY','ARROW':'camera-sized arrow','FACECAM':'baked face-camera','TETHER':'fixed-point line','CAMKEYS':'keyed camera','COMPOSITOR':'compositor dissolve','GRID':'local grid','LENSPIN':'viewfinder/flash lens-pinned','NONE':'hold','PULSE':'pulse/swell'}
for o in d['rows']:
    fx=f" Fixed in v6: {o['already_fixed_in_v6']}" if o['already_fixed_in_v6'] else ''
    ex=(' '+'; '.join(o['extra_findings'])+'.') if o['extra_findings'] else ''
    fp,fv=o['frames_pre_retime'],o['frames_v6_derived']
    A(f"| {o['id']} | {o['what'][:110]} | {fp[0]}–{fp[1]} → {fv[0]}–{fv[1]} | {o['rational']}{ex}{fx} | {', '.join(('hold' if o['verdict']=='right way' else 'no fault class in v6') if k=='NONE' else short[k] for k in o['classes'])} | **{o['verdict']}** | {o['gen_action']} |")
A('')
A('## Questions for Hadi (taste only, none blocks the build)')
A('')
for i,o in enumerate([o for o in d['rows'] if o['hadi_call']],1):
    A(f"{i}. **{o['id']}.** {o['hadi_call']}")
A('')
A('## Method sources')
A('')
srcs=sorted({s for o in d['rows'] for s in o['method_source']}|{s for u in d['unit_wide'] for s in u['method_source']})
for s in srcs: A(f'- {s}')
A('')
A('Evidence for "how built now": accepted v6 dump `dump/keys-v6.json` + `dump/dump-v6.json` (1,626 objects, 323 actions; per-row citations in method_audit.json), `unit3-ravi-v3/CHANGES.md` (v3-v5, mapped in method_audit.json changes_map), `FIX-PATTERNS.md` P1-P5. Correction: B033 viewfinder and Flash are camera-parented (loc z -4.9/-4.6); B033 | Photograph itself is parent=None in v6.')
open(P+'METHOD-AUDIT.md','w').write('\n'.join(L)+'\n')
print(len(L))
