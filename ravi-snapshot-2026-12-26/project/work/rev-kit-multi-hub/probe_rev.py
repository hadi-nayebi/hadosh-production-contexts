"""REV-KIT-MULTI-HUB own known-bads. From PROJ: python3 work/rev-kit-multi-hub/probe_rev.py"""
import copy, json, os, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL  # noqa: E402
F = os.path.join(ROOT, 'work', 'kit-multi-hub', 'frozen', 'unit3-build')
TMP = os.path.join(ROOT, 'work', 'rev-kit-multi-hub', 'tmp')
RES = []

def ok(name, cond, info=''):
    RES.append(bool(cond)); print('%s %s %s' % ('PASS' if cond else 'FAIL', name, '' if cond else info))

def make(tag, mut=None):
    root = os.path.join(TMP, tag, 'unit3-build')
    if os.path.exists(os.path.dirname(root)): shutil.rmtree(os.path.dirname(root))
    shutil.copytree(os.path.join(F, 'spec-chunk-0001-0842'), os.path.join(root, 'spec'))
    shutil.copy(os.path.join(F, 'spec-hub-fill.json'), os.path.join(root, 'spec-hub-fill.json'))
    d = os.path.join(root, 'spec')
    fx = {n: json.load(open(os.path.join(d, n + '.json'))) for n in ('sets', 'arrows')}
    fx['fill'] = json.load(open(os.path.join(root, 'spec-hub-fill.json')))
    ins = dict(fx['sets'].pop('grid')['instance']); pt = ins.pop('origin')
    ins.update(hub='Hub | tray', env='workshop')
    fx['sets'].update(hubs={'Hub | tray': pt}, grids=[ins], z_story_frame=None)
    fx['fill']['hubs'] = {'Hub | tray': pt}
    if mut: mut(fx)
    json.dump(fx['sets'], open(os.path.join(d, 'sets.json'), 'w'), indent=1)
    if fx['arrows'] is None: os.remove(os.path.join(d, 'arrows.json'))
    else: json.dump(fx['arrows'], open(os.path.join(d, 'arrows.json'), 'w'), indent=1)
    json.dump(fx['fill'], open(os.path.join(root, 'spec-hub-fill.json'), 'w'), indent=1)
    return d

def refused(name, mut, *words):
    d = make('kb', mut)
    try: AL.plan_layer(d)
    except AL.LayerError as e:
        m = str(e); ok(name, all(w.lower() in m.lower() for w in words), 'msg %r lacks %r' % (m[:200], words)); return
    except Exception as e:
        ok(name, False, 'crash %s: %s' % (type(e).__name__, e)); return
    ok(name, False, 'not refused')

def plans(name, mut, check=lambda p: True):
    d = make('ok', mut)
    try: p = AL.plan_layer(d)
    except Exception as e: ok(name, False, 'raised %s: %s' % (type(e).__name__, e)); return
    ok(name, check(p), 'plan check false')

def two(fx, zf=None):
    pt = fx['sets']['hubs']['Hub | tray']; far = [pt[0] + 5, pt[1], pt[2]]
    fx['sets']['hubs'] = {'Hub | local': pt, 'Hub | distant': far}
    fx['fill']['hubs'] = dict(fx['sets']['hubs']); fx['sets']['z_story_frame'] = zf
    g = fx['sets']['grids'][0]; g['hub'] = 'Hub | local'
    g2 = dict(g, name='far grid', hub='Hub | distant', env='computer')
    fx['sets']['grids'].append(g2)
    for e in fx['arrows']['map_arrows']['items']: e['hub'] = 'Hub | local'
    for e in fx['arrows'].get('history_axis', []): e['hub'] = 'Hub | local'
    return g, g2

# Z boundary: window opens exactly at z_story_frame -> allowed; one frame before -> refused
def z_at(fx):
    g, g2 = two(fx); g2['z_axis'] = True; g2['z_axis_reason'] = 'speed axis named'
    fx['sets']['z_story_frame'] = g2['appear']
plans('Z window opening exactly at z_story_frame plans', z_at)
def z_before(fx):
    z_at(fx); fx['sets']['z_story_frame'] = fx['sets']['grids'][1]['appear'] + 1
refused('Z window opening 1f before z_story_frame refused', z_before, 'before the story')
# same-hub touching windows refused; cross-hub touching allowed
def touch_same(fx):
    g = fx['sets']['grids'][0]
    fx['sets']['grids'].append(dict(g, name='second', appear=g['leave'], leave=g['leave'] + 200, pulses=[]))
refused('same-hub windows touching at one frame refused', touch_same, 'overlap')
def touch_cross(fx):
    g, g2 = two(fx); g2.update(appear=g['leave'], leave=g['leave'] + 200, pulses=[])
plans('cross-hub windows touching at one frame plan (slide)', touch_cross)
# unseen spellings / hostile shapes
refused('env "Computer" (case variant) refused', lambda fx: fx['sets']['grids'][0].update(env='Computer'), 'env')
refused('hub name "Hub|tray" refused', lambda fx: (fx['sets'].update(hubs={'Hub|tray': fx['sets']['hubs']['Hub | tray']}),
        fx['fill'].update(hubs={'Hub|tray': fx['sets']['hubs']['Hub|tray']})), 'Hub | <space>')
refused('grid hub unhashable list refused by name', lambda fx: fx['sets']['grids'][0].update(hub=['Hub | tray']), 'not declared')
refused('arrow hub unhashable list refused by name',
        lambda fx: fx['arrows']['history_axis'][0].update(hub=['Hub | tray']), 'not declared')
refused('hub point NaN refused', lambda fx: fx['sets']['hubs'].update({'Hub | tray': [float('nan'), 0, 0]}))
refused('hub point bool refused', lambda fx: fx['sets']['hubs'].update({'Hub | tray': [True, 0, 0]}))
refused('z_story_frame bool refused', lambda fx: fx['sets'].update(z_story_frame=True), 'z_story_frame')
refused('fill point off by 1e-3 refused',
        lambda fx: fx['fill']['hubs'].update({'Hub | tray': [fx['fill']['hubs']['Hub | tray'][0] + 1e-3] +
                                             fx['fill']['hubs']['Hub | tray'][1:]}), 'reviewed point')
def fill_extra(fx):
    pt = fx['sets']['hubs']['Hub | tray']
    fx['sets']['hubs']['Hub | spare'] = [pt[0] + 9, pt[1], pt[2]]
    fx['fill']['hubs'] = dict(fx['sets']['hubs'])
    for e in fx['arrows'].get('history_axis', []): e['hub'] = 'Hub | tray'
refused('declared hub with no grid/arrow refused', fill_extra, 'no grid window')
# arrows naming distant hub: tail on distant point
def arrow_far(fx):
    two(fx)
    full = json.load(open(os.path.join(F, 'spec', 'arrows.json')))
    item = copy.deepcopy(full['map_arrows']['items'][0]); item['hub'] = 'Hub | distant'
    fx['arrows']['map_arrows']['items'] = [item]
    bm = json.load(open(os.path.join(F, 'spec', 'boats_map.json')))
    bm['boats'] = [b for b in bm['boats'] if b['boat'] == item['id']]
    json.dump(bm, open(os.path.join(TMP, 'ok', 'unit3-build', 'spec', 'boats_map.json'), 'w'))
plans('arrow naming distant hub: tail on distant point', arrow_far,
      lambda p: p['arrows'][0]['hub'] == 'Hub | distant' and
      list(p['arrows'][0]['tail']) == list(p['hubs']['Hub | distant']))
# grid-only with leaders refused
def gridonly(fx):
    fx['arrows'] = None
    os.remove(os.path.join(TMP, 'ok', 'unit3-build', 'spec', 'leaders.json'))
plans('grid-only plans (no arrows.json, no leaders.json)', gridonly, lambda p: p['arrows'] == [] and len(p['grids']) == 1)
refused('leaders.json without arrows.json refused', lambda fx: fx.update(arrows=None), 'leaders.json without')
print('REV PROBES %d/%d' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
