import json
P='/home/hatch/workspace/projects/section-zero-blender/unit3-build/'
d=json.load(open(P+'method_audit.json')); c=d['counts']; rv=c['row_verdicts']
L=[]
A=L.append
A('# Unit 3 · Method audit (AUDIT-U3-METHOD, Dec 25, 2026)')
A('')
A('Every Unit 3 element judged the way Unit 1 was. Read-only: no Blender, no scene, spec or kit edits.')
A('')
A('## The short version')
A('')
A(f"- **66 rows:** {rv.get('right way',0)} right way · {rv.get('shortcut',0)} shortcut · {rv.get('unprofessional',0)} unprofessional · 0 unsure.")
A(f"- **7 unit-wide items:** {c['unit_wide'].get('right way',0)} right way · {c['unit_wide'].get('shortcut',0)} shortcut · {c['unit_wide'].get('unprofessional',0)} unprofessional.")
A('- **The story and timing are mostly right.** The motion lands on its words almost everywhere. What is wrong is how things are built, the same faults Unit 2 had.')
A('- **The 9 right-way rows are holds** under narration. Every row that moves needs rebuilding from the spec.')
A('- **10 rows are unprofessional:** they break the world-space rule. Arrows are sized from the camera, boat positions are bent so arrows look equal from one camera, and the photo print is pinned to the lens.')
A('- **Every shortcut and unprofessional row maps to a spec entry** or to one of 6 new intended differences (listed below). None is left unmapped.')
A(f"- **{c['hadi_calls']} questions for Hadi**, all taste, none blocks the build. They are at the end.")
A('- **Frames:** inventory frames are PRE-RETIME (to 4145). The v6 column applies the v2d retime pause map. Both get refreshed from the v6 dump (U3-DUMP, running now).')
A('')
A('## The faults, by how often they appear')
A('')
A('| Fault (how v6 is built) | Rows | Right way | Spec |')
A('|---|---:|---|---|')
names={'SCALE_ABS':'Hidden by scaling to ~0, still renderable','PERFRAME':'Moves keyed every frame, linear','LINE_SCALE':'Lines grown by stretching scale','MATKEYS':'Dims keyed on duplicate materials','RADIAL':'Positions bent for one camera view','ARROW':'Arrows sized from the camera each frame','FACECAM':'Text rotation baked from the camera','TETHER':'Lines tied to fixed world points; threads cast shadows','CAMKEYS':'Camera keyed directly','COMPOSITOR':'Dissolve in the compositor','GRID':'Grid built in the shot, not the master asset','LENSPIN':'Photo pinned to the lens','NONE':'Hold (no construction)'}
cls={}
for o in d['rows']:
    for i,k in enumerate(o['classes']):
        cls.setdefault(k,(o['right_way'][i],o['spec_entries'][i] if i<len(o['spec_entries']) else ''))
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
A('Existing intended differences used: axis-head-size-lift, boat-head-lift, tether-live-anchor, thread-shadows-off, map-true-xy, print-world, arrow-world-size.')
A('')
A('## Every row')
A('')
A('Frames: pre-retime → v6 (derived). "Fixed in v6" means a v3–v5 change already put it right; the rebuild keeps that result.')
A('')
A('| Row | What | Frames pre → v6 | Story fit | Built now | Verdict | GEN action |')
A('|---|---|---|---|---|---|---|')
short={'SCALE_ABS':'scale-hide','PERFRAME':'per-frame keys','LINE_SCALE':'scale-grown line','MATKEYS':'material keys','RADIAL':'camera-bent XY','ARROW':'camera-sized arrow','FACECAM':'baked face-camera','TETHER':'fixed-point line','CAMKEYS':'keyed camera','COMPOSITOR':'compositor dissolve','GRID':'local grid','LENSPIN':'lens-pinned','NONE':'hold'}
for o in d['rows']:
    fx=f" Fixed in v6: {o['already_fixed_in_v6']}" if o['already_fixed_in_v6'] else ''
    ex=(' '+'; '.join(o['extra_findings'])+'.') if o['extra_findings'] else ''
    fp,fv=o['frames_pre_retime'],o['frames_v6_derived']
    A(f"| {o['id']} | {o['what'][:110]} | {fp[0]}–{fp[1]} → {fv[0]}–{fv[1]} | {o['rational']}{ex}{fx} | {', '.join(short[k] for k in o['classes'])} | **{o['verdict']}** | {o['gen_action']} |")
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
A('Evidence for "how built now": `unit3-inventory/work/scene.json` (v6-era scene: 1,619 objects all hide_render False; animated channels 491 scale, 64 location, 20 rotation, 0 hide_render; B033 print parented to the camera), `fix-lane-u34/probe3-v6.json` (v6: word flight 38 keys over 37 frames, tether 148 keys, heads at world scale 1e-5, carrack/houseboat threads cast shadows), `origin-grid/stability/WORLD-AUDIT.md` Unit 3 rows 1–8, `unit3-ravi-v3/CHANGES.md` (v3–v5 fixes), `FIX-PATTERNS.md` P1–P5.')
open(P+'METHOD-AUDIT.md','w').write('\n'.join(L)+'\n')
print(len(L))
