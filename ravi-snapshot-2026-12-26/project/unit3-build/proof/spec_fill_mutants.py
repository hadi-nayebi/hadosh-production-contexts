"""U3-SPEC-FILL self-probe: 3 filled-value mutations must fail the checker by
name; leader records must validate against kit/leader_rig. Read-only."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
U3 = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(U3, 'spec'))
sys.path.insert(0, os.path.normpath(os.path.join(U3, '..', 'kit')))
import check_skeleton as C  # noqa: E402
import leader_rig  # noqa: E402

spec = C.load()
u2 = sorted(f for f in os.listdir(C.U2) if f.endswith('.json'))
man = C.manifest_paths()
live = C.check(spec, u2, man)
print('LIVE', 'PASS' if not live else 'FAIL %s' % live[:3])

def mut(name, fn):
    s = copy.deepcopy(spec); fn(s)
    r = C.check(s, u2, man)
    print('MUTANT', name, 'CAUGHT' if r else 'SURVIVED', r[:1])
    return bool(r)

ok = not live
ok &= mut('frame_end 4145 pre-retime', lambda s: s['render.json'].__setitem__('frame_end', 4145))
ok &= mut('tray top_z 0.086 grid plane', lambda s: s['sets.json']['tray'].__setitem__('top_z', 0.086))
def b023(s):
    for t in s['sound.json']['mix']['takes']:
        if t[0].endswith('B023.wav'):
            t[1] = 443
ok &= mut('B023 take 443 pre-retime', b023)
ok &= mut('map_arrows extra key', lambda s: s['arrows.json']['map_arrows']['items'][0].__setitem__('z_axis', 0))
def fade_floor(s):
    for g in s['fades.json']['groups']:
        g['handle'] = 0.02
ok &= mut('fade handle 0.02 invented-handle fit', fade_floor)
def dead_era(s):
    # more_items empty since U3-NO-ZAXIS-LEADER: plant as appended entry, never [0]
    it = copy.deepcopy(s['leaders.json']['items'][0])
    it['from']['local'] = [-41100.001203458, 8999.997449917, 15700.003745489]
    s['leaders.json'].setdefault('more_items', []).append(it)
ok &= mut('leader dead-era anchor local norm (more_items)', dead_era)

leaders = json.load(open(os.path.join(U3, 'spec', 'leaders.json')))
layout = json.load(open(os.path.join(U3, 'spec', 'layout.json')))
objects = layout['objects']
for r in leaders['items'] + leaders['more_items']:
    try:
        leader_rig.validate_leader_spec(r, objects)
        print('LEADER', r['id'], 'valid')
    except Exception as e:
        ok = False
        print('LEADER', r['id'], 'INVALID', e)
print('ALL PASS' if ok else 'FAILURES')
sys.exit(0 if ok else 1)
