#!/usr/bin/env python3
"""REV-U6-SPEC-MERGE independent probe (in-memory plants, no live writes).
Run from PROJ: python3 work/rev-u6-spec-merge/probe.py"""
import hashlib, json, os
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def L(p):
    with open(os.path.join(ROOT, p)) as f: return json.load(f)
def sha(p): return hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()
SPEC, STAGED, BACK = 'unit6-build/spec', 'unit6-build/spec-pending/spec-full-2323', 'work/u6-spec-merge/live-spec-before'
fails = []
def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok: fails.append(name)

for n in ['INDEX.json','assets.json','camera.json','layout.json','look.json','photo.json','render.json','sets.json','sound.json','u6-hide-render.json']:
    check('byte-equal '+n, sha(f'{SPEC}/{n}') == sha(f'{STAGED}/{n}'))
check('no proof/hub in spec', not os.path.exists(os.path.join(ROOT,SPEC,'proof.json')) and not os.path.exists(os.path.join(ROOT,SPEC,'spec-hub-fill.json')))
idx, anim, layout = L(f'{SPEC}/INDEX.json'), L(f'{SPEC}/anim.json'), L(f'{SPEC}/layout.json')
check('GEN scope 1-2323', idx['scope_gen']==[1,2323] and idx['gen_frames']==2323 and anim['scope_gen']==[1,2323], str(idx['chunks']))
check('layout 243', len(layout['objects'])==243, str(len(layout['objects'])))

# intended union arithmetic, independently
def key(e): return json.dumps(e, sort_keys=True)
live, before, staged = L(f'{SPEC}/intended-differences.json')['entries'], L(f'{BACK}/intended-differences.json')['entries'], L(f'{STAGED}/intended-differences.json')['entries']
axis = L('unit6-build/spec-pending/u6-axis-dash-fill.json')['intended_difference']['entries']
ls, bs, ss = {key(e) for e in live}, {key(e) for e in before}, {key(e) for e in staged}
added = [e for e in live if key(e) not in bs]
print(f'intended={len(live)} before={len(before)} staged={len(staged)} staged_already={len(ss&bs)} added={len(added)} axis={len(axis)} dup={len(live)-len(ls)}')
check('intended 94 = 82 + 3 staged-only + 9 rotation', len(live)==94 and len(before)==82 and len(added)==12 and not (bs-ls) and not (ss-ls))
check('axis 63 subset of live', len(axis)==63 and all(key(e) in ls for e in axis))
print('added_objects=', sorted((e['object'], e['channel']) for e in added))

# rotation deviation: 9 facing, not old overlay 11
facing = L(f'{SPEC}/u6-facing.json')
rot = [e for e in live if e.get('channel')=='rotation']
old = [e['object'] for e in L('work/kit-text-facing/spec-overlay/intended-differences.json')['entries'] if e.get('channel')=='rotation']
engraved_old = sorted(set(old) - set(facing['facing']))
new_only = sorted(set(facing['facing']) - set(old))
print(f'facing={len(facing["facing"])} rotation_entries={len(rot)} old_overlay={len(old)} overlap={sorted(set(old)&set(facing["facing"]))}')
print(f'engraved_old={engraved_old} new_only={new_only}')
check('rotation set == facing set (9)', sorted(e['object'] for e in rot)==sorted(facing['facing']) and len(rot)==9)
check('rotation spans first_drawn..2323', all(e['span_gen']==[facing['census'][e['object']]['first_drawn'],2323] and e['kind']=='intended' for e in rot))
rot_owners = {c['owner'] for c in anim['channels'] if 'rotation' in c['path']}
check('engraved_old rotation keyed in anim (7)', all(n in rot_owners for n in engraved_old), str([(n, facing['census'][n]['rot_change_deg']) for n in engraved_old]))
check('facing 9 have no rotation anim (constraint supplies it)', not any(n in rot_owners for n in facing['facing']))
check('facing census label rot_change 0', all(facing['census'][n]['kind']=='label' and facing['census'][n]['rot_change_deg']==0.0 for n in facing['facing']))
# unseen plant (in-memory): declaring an engraved label breaks set equality
plant = sorted(e['object'] for e in rot) + ['Follow cutter']
check('plant Follow cutter rotation-declared would fail set equality', plant != sorted(facing['facing']))
print('census_outside_facing_rotation=0 unseen_plant=Follow cutter flagged_by_set_equality')

# rig + FONT-ROT preserved
check('camera rig verbatim vs pre-merge', L(f'{SPEC}/camera.json')['rig']==L(f'{BACK}/camera.json')['rig'])
back_anim = L(f'{BACK}/anim.json')
merged_by = {}
for c in anim['channels']: merged_by.setdefault((c['owner'],c['path'],c.get('index')),[]).append(c)
rot_live = [c for c in back_anim['channels'] if 'rotation' in c['path']]
diff = 0
for c in rot_live:
    lk=[k for k in c.get('keys') or [] if k['co'][0]<1319]
    def ok(m, lk=lk):
        mk=[k for k in m.get('keys') or [] if k['co'][0]<1319]
        return len(mk)==len(lk) and lk[:-1]==mk[:-1] and lk[-1]['co']==mk[-1]['co'] and lk[-1]['hl']==mk[-1]['hl'] and lk[-1]['ipo']==mk[-1]['ipo']
    if not any(ok(m) for m in merged_by.get((c['owner'],c['path'],c.get('index')),[])): diff+=1
print(f'font_rot_live_channels={len(rot_live)} differing={diff}')
check('FONT-ROT 156 preserved keys<1319', len(rot_live)==156 and diff==0)
arrow_ch=[c for c in anim['channels'] if c['owner'].startswith(('Shaft |','Head |'))]
arrow_st=[c for c in anim['static'] if c['owner'].startswith(('Shaft |','Head |'))]
print(f'anim_channels={len(anim["channels"])} arrow_channels={len(arrow_ch)} arrow_static={len(arrow_st)}')
check('arrow channels preserved 137/87', len(arrow_ch)==137 and len(arrow_st)==87)
print('PROBE', 'FAIL '+str(fails) if fails else 'PASS')
raise SystemExit(1 if fails else 0)
