import json, re, datetime
P='/home/hatch/workspace/projects/section-zero-blender/'
rows=json.load(open(P+'unit3-inventory/logs/inventory_u3.json'))['rows']
PAUSES=[[420,-9],[855,-12],[1098,11],[1648,-10],[3235,-8],[3480,-16],[4070,-17]]
def v6(f): return f+sum(d for p,d in PAUSES if f>p)
M='https://docs.blender.org/manual/en/latest/'
CITE={
 'SCALE_ABS':('Absence made by scaling objects to 0 / 1e-5 while they stay renderable (all 1,619 objects hide_render False, 0 hide_render curves in the v6-era scene scan; v6 heads seen at world scale 1e-5).',
   'Absent = keyed Constant hide_render via kit/asset_place.add_presence; entrances/exits as sparse scale keys (kit/exits.exit_shrink, kit/motion grow_profile).',
   M+'scene_layout/object/properties/visibility.html (hide_render is the render switch); REV-U1-SCALEHIDE right way','u3-hide-render.json + anim.json'),
 'PERFRAME':('Moves keyed frame-by-frame, linear (v6 probe: word flight 38 location keys over 37 frames; B035 tether 148 scale/rotation keys).',
   'Pose-to-pose sparse Bezier keys (kit/sparse_keys) or a rig; flights via kit/labels.fly_in / kit/motion arcs.',
   M+'animation/keyframes/introduction.html (keys at poses, curves interpolate); Unit 1 arcs reviewed right way','anim.json (sparse_keys)'),
 'MATKEYS':('Dim/highlight by keying default_value on per-object duplicate materials.',
   'One shared library material reading a property through the Attribute node; keys only on the property (Unit 2 look contract).',
   M+'render/shader_nodes/input/attribute.html; Blender Studio Rigging Shaders','look.json'),
 'CAMKEYS':('Camera location + rotation keyed directly.',
   'kit/rigs.camera_dolly_rig: Bezier dolly rails + Damped Track, one eased dolly value (Unit 2 U2-CAM-RIG right way).',
   M+'animation/constraints/tracking/damped_track.html; '+M+'animation/constraints/relationship/follow_path.html','camera.json'),
 'FACECAM':('Text kept readable by keyed rotation copied from the camera move (follow_lens): world position is right, rotation is baked.',
   'Rotation-only constraint to the camera (Locked/Damped Track), so text follows any camera re-time; position stays world.',
   M+'animation/constraints/tracking/locked_track.html','NEW text-face-constraint'),
 'COMPOSITOR':('Dissolve done in the compositor over a second view layer.',
   'kit/fades.py single view layer: material Mix(Transparent) on sz_fade at the library reference.',
   M+'render/shader_nodes/shader/mix.html + transparent.html; Unit 2 fade fix reviewed right way','fades.json'),
 'LINE_SCALE':('Drawn lines (projections, guides, traces, tethers) grown by stretching the object scale.',
   'One curve per line revealed by bevel factor end / Trim Curve (kit/ink_dash.py, dashes constant on screen).',
   M+'modeling/curves/properties/geometry.html (Bevel Start/End); Unit 1 U1-DASH-METHOD right way','NEW stroke-reveal'),
 'ARROW':('Arrows drawn by scaling a vector/length object, with head and shaft re-sized every frame from the camera (WORLD-AUDIT U3 #8).',
   'Fixed world size from arrows.head_dims, seated on the tray, drawn by one length control (kit/arrows; kit-staging arrow_seat/world_sizing).',
   M+'animation/constraints/tracking/stretch_to.html; world-space rule (Hadi Dec 24 15:18)','arrows.json (P1/P2/P5c) + arrow-world-size'),
 'RADIAL':('Boat/pin/arrow XY distorted (radial()) so arrows look equal from one camera pose (WORLD-AUDIT U3 #2).',
   'XY from story angle and length on the tray; no camera input.',
   'world-space rule (Hadi Dec 24 15:18); FIX-PATTERNS P5a','boats_map.json + map-true-xy'),
 'LENSPIN':('Print parented to the camera at a pixel box: pinned to the lens (WORLD-AUDIT U3 #7).',
   'World plane with the photo texture at a fixed world spot and size; camera reframes.',
   'world-space rule (Hadi Dec 24 15:18); FIX-PATTERNS P5b','print-world (leaders/print entry)'),
 'TETHER':('Copper line / leaders keyed to hard-coded world points; carrack/houseboat threads cast shadows.',
   'Leader rig: end empties parented to boat and word, kit cylinder + Stretch To, no keys, visible_shadow off.',
   M+'animation/constraints/tracking/stretch_to.html; '+M+'scene_layout/object/properties/visibility.html (Ray Visibility)','leaders.json + tether-live-anchor + thread-shadows-off'),
 'GRID':('Grid built in the shot as world boxes (OK in world space) but not the one master grid asset.',
   'kit/grid_asset master grid linked and instanced at the tray origin; only location/size/alpha timing per grid.',
   M+'files/linked_libraries/index.html; Hadi Dec 24 23:06 one grid asset','NEW grid-master-instance'),
 'NONE':('No construction: a hold under narration.','Hold under narration.','pacing standard (researched pause bounds)','none'),
}
UNPRO={'ARROW','RADIAL','LENSPIN'}
def classes(r):
    d=r['Driver']; c=[]
    cat=r['Category']
    if d.startswith('(no keys)'): return ['NONE']
    if 'Camera' in d and cat=='Camera': c.append('CAMKEYS')
    if 'follow_lens' in d or 'counter-rotate' in r['What'] or (cat=='Camera' and 'rotation_euler 1314' in d): c.append('FACECAM')
    if 'compositor' in d: c.append('COMPOSITOR')
    if 'aterial' in d: c.append('MATKEYS')
    if re.search(r'scale|off ',d): c.append('SCALE_ABS')
    if re.search(r'location|loc\b|loc\+|glide|slide',d+r['What']) and cat not in ('Camera',): c.append('PERFRAME')
    if cat in ('Projections','Guide') or 'trace' in r['What'] or 'Tether' in d or 'tether' in r['What'].lower(): c.append('LINE_SCALE')
    if 'Vector/Head/Length' in d or cat=='Arrows': c.append('ARROW')
    if cat=='Grid' and 'Grid' in d: c.append('GRID')
    if 'Tether' in d or 'Leader' in d: c.append('TETHER')
    return list(dict.fromkeys(c)) or ['SCALE_ABS']
RADIAL_ROWS={'U3-38','U3-39','U3-41','U3-50','U3-54','U3-60','U3-62','U3-65'}
EXIT14={'U3-02':'19 f','U3-03':'16 f','U3-12':'19 f','U3-20':'ticket fold 22 f','U3-49':'22 f','U3-63':'18 f'}
TAGS={'U3-14','U3-22','U3-27','U3-38'}
SYNC={'U3-45':'SIZE pulse ~40 f (1.3 s) before "bigger"','U3-48':'size drop lands 13–19 f before "in size"; EARLIER pulse ends 26 f before "history"'}
FIXED={'U3-05':'"smaller" now SMALLER upright Oswald caps at the 16 px axis standard (v3 C2).',
 'U3-55':'pulse on "both" added (v5, peak 2893–2895 pre-retime).',
 'U3-26':'pause trimmed −12 f in the v2d retime.','U3-36':'B027 pause trimmed −10 f in the retime.',
 'U3-59':'pause trimmed −8 f in the retime.','U3-61':'pause trimmed −16 f in the retime.','U3-66':'pause trimmed −17 f in the retime.'}
HADI={
 'U3-36':'Unit 3, about 0:48 to 0:55 of the unit (v6 frames ~1439–1640): narration "Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings..." The picture holds still for about 7 seconds with three arrows on the tray. Options: (A) keep the still; (B) one small pulse on the three arrows on the word "direction", no timing change; (C) a short prose line, A/B tested as two video versions. Recommendation: B, because the word names what the arrows show and it costs no retime.',
 'U3-66':'Unit 3, last 8 seconds (v6 frames ~3820–4084): narration "So speed needs its own direction, perpendicular to both. Can you find it? ... You guessed it again." The tray holds still. Options: (A) keep the still into Unit 4, which shows the SPEED axis; (B) a faint vertical hint at the origin on "perpendicular" that Unit 4 then turns into the SPEED axis. Recommendation: A, because Unit 4 opens on the answer and a hint would give it away before "Can you find it?".',
 'U3-57':'Unit 3, about 1:38 (v6 frames ~2930–2965): viewfinder, flash and shutter sound happen about half a second before "Let\'s keep that picture for later." Options: (A) keep; (B) move the flash and shutter onto "keep" (about 20 frames later). Recommendation: B, so the photo is taken when the narration says it is kept.',
 'U3-50':'Unit 3, about 1:24 (v6 frames ~2499–2579): "Let\'s add a few more vessel words." Seven new words (coracle, longship, trireme, carrack, hovercraft, houseboat, speedboat) grow in place at their arrow tips. Options: (A) keep growing at the tips, with the standard dot-grow and bounce; (B) fly them from the dictionary on ballistic arcs like Unit 2, if the book is in frame. Recommendation: A unless the book is in frame, because the arrow tip is where each word belongs and a flight across the tray would cross the other arrows.',
 'U3-60':'Unit 3, about 1:51 (v6 frames ~3200–3600): houseboat and speedboat arrowheads overlap at full size, so v6 shrinks both heads to 0.612. Options: (A) keep the uniform 0.612 shrink; (B) thinner heads only (narrower, same length). Recommendation: A, it keeps the head shape identical to every other arrow in the unit.',
 'U3-58':'Unit 3, about 1:39 (v6 frames ~2962–3047): the photo thumbnail is pinned to the camera lens at top-left. In the rebuild it must sit somewhere real in the room. Options: (A) lying on the tray rim; (B) pinned on a board beside the tray. Recommendation: A, it is in frame already and needs no camera change.',
}
out=[]
for r in rows:
    cl=classes(r)
    if r['ID'] in RADIAL_ROWS: cl.append('RADIAL')
    if r['ID']=='U3-58': cl=['LENSPIN','SCALE_ABS']
    if r['ID']=='U3-57': cl=['SCALE_ABS','PERFRAME']
    if r['ID']=='U3-32': cl=['LINE_SCALE','SCALE_ABS']
    cl=list(dict.fromkeys(cl))
    verdict='right way' if cl==['NONE'] else ('unprofessional' if UNPRO & set(cl) else 'shortcut')
    spec=[CITE[c][3] for c in cl]
    extra=[]
    if r['ID'] in EXIT14: extra.append(('NEW exit-shrink-14f','exit is %s vs the kit 14-frame shrink used by the same asset family across the join'%EXIT14[r['ID']]))
    if r['ID'] in TAGS: extra.append(('NEW label-entrance-grammar','tag grows from nothing with no bounce; film-wide label entrance is a 3%% dot grow with the standard bounces, origin stays at its boat'))
    if r['ID'] in SYNC: extra.append(('NEW emphasis-on-word',SYNC[r['ID']]+'; named thing should land within ~0.5 s'))
    rational='yes'
    if r['ID'] in ('U3-36','U3-66'): rational='flag: long still, Hadi\'s call'
    if r['ID'] in SYNC: rational='timing off the named word: '+SYNC[r['ID']]
    if verdict=='right way': action='keep (hold)'
    else: action='rebuild from spec: '+'; '.join(dict.fromkeys(spec+[e[0] for e in extra]))
    if r['ID'] in HADI: action+=' | Hadi\'s call (taste)'
    out.append({'id':r['ID'],'category':r['Category'],'what':r['What'],'frames_pre_retime':[r['Start'],r['End']],'frames_v6_derived':[v6(r['Start']),v6(r['End'])],
      'words':r['Words'],'rational':rational,'quality_as_seen':r['Critique'],'already_fixed_in_v6':FIXED.get(r['ID']),
      'construction_now':[CITE[c][0] for c in cl],'right_way':[CITE[c][1] for c in cl],'method_source':[CITE[c][2] for c in cl],
      'classes':cl,'verdict':verdict,'gen_action':action,'spec_entries':list(dict.fromkeys(spec+[e[0] for e in extra])),
      'extra_findings':[e[1] for e in extra],'hadi_call':HADI.get(r['ID'])})
# unit-wide items
UW=[('W1','Renderer','Fast home-made compositor over cached Cycles backdrop plates (157 poses) — a second production method','unprofessional','One method film-wide: full Cycles with kit/render_preset; drafts at the draft step, final after lock','render.json',M+'render/cycles/index.html; Hadi Dec 24 23:33 one production method'),
 ('W2','Workshop set + LANGUAGE MODELS sign','Local duplicate of the workshop (Atelier room 390, CRT 173, brush pot 42 objects); sign from cached plates','shortcut','Link kit/workshop_set.blend (sign permanent, never overridden)','sets.json',M+'files/linked_libraries/index.html'),
 ('W3','Unit 1–2 leftovers in the file','Prompt card, lamp, back bench, closing hinge, dictionary root kept in the scene and hidden','shortcut','Not in the GEN; only what the spec writes','layout.json (kept-object list) + assets.json',M+'files/linked_libraries/index.html'),
 ('W4','Unit 3 props (boats, pins, cards, tickets, readouts)','Built by opening/*.py into the shot, local','shortcut','Extracted once into unit3-build/assets/u3_props.blend, linked and instanced (Unit 2 U2-ASSETS pattern)','assets.json',M+'files/linked_libraries/index.html; Unit 2 assets right way'),
 ('W5','Labels','Style B already (boat 20 px lowercase, axis 16 px caps, readouts ≥24 px, SPEED violet)','right way','Keep values; declare label rescale exactly','assets.json label_rescale','section_zero_standards Labels; v3/v4 pixel proofs'),
 ('W6','Music and shutter','Clean continuous bed + one separate shutter sound','right way','Keep: clean bed u3-clean-bed.wav, shutter-x0346.wav separate','sound.json','Hadi music rule Dec 22–23; clean-music PLAN'),
 ('W7','Dead data','Flat curves, Clear plates, 2nd view layer','shortcut','GEN has only channels the spec writes','anim.json static/refused','Unit 2 inventory row "dead data"')]
uw=[dict(id=a,item=b,construction_now=c,verdict=d,right_way=e,spec_entries=[f],method_source=[g]) for a,b,c,d,e,f,g in UW]
from collections import Counter
cnt=Counter(o['verdict'] for o in out); cu=Counter(o['verdict'] for o in uw)
cc=Counter(c for o in out for c in o['classes'])
newids=sorted({s for o in out for s in o['spec_entries'] if s.startswith('NEW')})
res={'job':'AUDIT-U3-METHOD','made':datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
 'reference':'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend (4,084 frames); rows from unit3-inventory/logs/inventory_u3.json (Cut 15 Picture-03, PRE-RETIME frames to 4145)',
 'frames_note':'frames_pre_retime are inventory frames; frames_v6_derived apply the v2d retime pause map (420 −9, 855 −12, 1098 +11, 1648 −10, 3235 −8, 3480 −16, 4070 −17). Both are refreshed from the U3-DUMP v6 dump when it lands.',
 'counts':{'rows':len(out),'row_verdicts':dict(cnt),'unit_wide':dict(cu),'unsure':0,'construction_classes':dict(cc),'hadi_calls':sum(1 for o in out if o['hadi_call'])},
 'new_intended_differences':newids,'unit_wide':uw,'rows':out}
json.dump(res,open(P+'unit3-build/method_audit.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(res['counts'],indent=0)); print(newids)
# every non-right row maps
bad=[o['id'] for o in out if o['verdict']!='right way' and not o['spec_entries']]; print('unmapped',bad)
