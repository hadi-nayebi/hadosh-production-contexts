"""U5-ARROW-3D-2 probes (pure python, kit plan level; temp copies only, live spec never written).
Positive: live spec plans; every boat: tail on O before the slide, on FAR after, slide track continuous;
plan tail step on every drawn frame <= v7 max + 10%; anim_keys reproduce tail and tip within TIP_TOL on
every frame (LINEAR location keys between key frames, CONSTANT only across hidden switches).
Known-bads, each must be refused BY NAME: the U5-ARROW-3D arrows.json (one-frame switch at 930 while drawn);
slide removed; slide first key off the hub; slide last key off the hub; slide overlapping a span; gap;
two slides back to back; slide at life start; slide keys outside window; unknown slide key; slide not a dict.
Run: render-slot/cpulock --job U5-ARROW-3D-2 -- nice -n 15 python3 work/u5-arrow-3d-2/probe_slide.py"""
import copy, json, math, os, shutil, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
SPEC = os.path.join(ROOT, 'unit5-build', 'spec')
BOUND = 0.0108 * 1.10
fails, passes = [], 0


def ok(c, msg):
    global passes
    if c:
        passes += 1
    else:
        fails.append(msg)
        print('FAIL', msg)


plan = AL.plan_layer(SPEC)
hubs = plan['hubs']
O, FAR = hubs['Hub | local'], hubs['Hub | distant']
tips = [p for p in plan['arrows'] if p['kind'] == 'tip']
ok(len(tips) == 13, '13 tip arrows, got %d' % len(tips))
for p in tips:
    sl = p['tail_slides']
    ok(len(sl) == 1, '%s one slide' % p['id'])
    a, b = sl[0]['first'], sl[0]['last']
    ok(math.dist(AL.tail_at(p, a - 1), O) < 1e-6 and math.dist(AL.tail_at(p, 1), O) < 1e-6, '%s on O before slide' % p['id'])
    ok(math.dist(AL.tail_at(p, b + 1), FAR) < 1e-6 and math.dist(AL.tail_at(p, 3380), FAR) < 1e-6, '%s on FAR after slide' % p['id'])
    drawn = lambda f: any(x <= f <= y for x, y in p['drawn_runs'])
    mx = max((math.dist(AL.tail_at(p, f), AL.tail_at(p, f - 1)) for f in range(2, 3381) if drawn(f) and drawn(f - 1)), default=0)
    ok(mx <= BOUND, '%s plan tail step %.5f <= %.5f' % (p['id'], mx, BOUND))
    # anim_keys interpolation reproduces tail + tip every frame
    keys = p['anim_keys']
    worst_t = worst_p = 0.0
    for (fa, ta, qa, la, ia), (fb, tb, qb, lb, _ib) in zip(keys, keys[1:]):
        for f in range(fa, fb):
            t = (f - fa) / (fb - fa)
            tail = ta if ia == 'CONSTANT' else tuple(ta[i] + t * (tb[i] - ta[i]) for i in range(3))
            q = tuple(qa[i] + t * (qb[i] - qa[i]) for i in range(4)); n = math.sqrt(sum(c * c for c in q)); q = tuple(c / n for c in q)
            L = la + t * (lb - la)
            d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]), 2 * (q[1] * q[3] - q[0] * q[2]))
            tip = tuple(tail[i] + L * d[i] for i in range(3))
            worst_t = max(worst_t, math.dist(tail, AL.tail_at(p, f)))
            if drawn(f):
                worst_p = max(worst_p, math.dist(tip, AL.tip_at(p, f)))
    ok(worst_t <= AL.TIP_TOL and worst_p <= AL.TIP_TOL, '%s anim_keys tail %.2g tip %.2g <= %g' % (p['id'], worst_t, worst_p, AL.TIP_TOL))
    ok(all(k[4] == 'LINEAR' for k in keys), '%s no CONSTANT location key (no hidden switch in Unit 5)' % p['id'])
print('positive: %d passes, %d fails' % (passes, len(fails)))

live = json.load(open(os.path.join(SPEC, 'arrows.json')))


def refused(name, mutate, want):
    tmp = tempfile.mkdtemp(prefix='u5a3d2-probe-')
    try:
        sd = os.path.join(tmp, 'spec')
        shutil.copytree(SPEC, sd)
        shutil.copy(os.path.join(ROOT, 'unit5-build', 'spec-hub-fill.json'), tmp)
        doc = copy.deepcopy(live)
        mutate(doc)
        json.dump(doc, open(os.path.join(sd, 'arrows.json'), 'w'))
        try:
            AL.plan_layer(sd)
            ok(False, 'known-bad %s ACCEPTED' % name)
        except AL.LayerError as e:
            ok(want in str(e), 'known-bad %s refused by name (want %r, got %s)' % (name, want, e))
            print('refused', name, '->', str(e)[:160])
    finally:
        shutil.rmtree(tmp)


it0 = lambda d: d['tip_arrows']['items'][0]
old = json.load(open(os.path.join(HERE, 'before', 'arrows.json')))
refused('U5-ARROW-3D one-frame switch at 930', lambda d: d.update(old), 'no declared tail_slides entry')


def no_slide(d):
    e = it0(d); e.pop('tail_slides'); e['hub_spans'] = [[1, 929, 'Hub | local'], [930, 3380, 'Hub | distant']]
refused('slide removed, switch while drawn', no_slide, 'no declared tail_slides entry')


def off(which):
    def m(d):
        k = it0(d)['tail_slides'][0]['keys']['x'][0 if which == 'first' else -1]
        k['co'] = [k['co'][0], k['co'][1] + 0.01]
    return m
refused('slide first key off O', off('first'), 'first key must sit on Hub | local')
refused('slide last key off FAR', off('last'), 'last key must sit on Hub | distant')


def overlap(d):
    it0(d)['hub_spans'][0][1] += 5
refused('span overlaps slide', overlap, 'must be contiguous')


def gap(d):
    it0(d)['tail_slides'][0]['first'] += 3
refused('gap before slide', gap, 'must be contiguous')


def twoslides(d):
    e = it0(d); s = e['tail_slides'][0]; mid = (s['first'] + s['last']) // 2
    s2 = copy.deepcopy(s); s['last'] = mid; s2['first'] = mid + 1; e['tail_slides'].append(s2)
refused('two slides back to back', twoslides, 'back to back')


def atstart(d):
    e = it0(d); s = e['tail_slides'][0]; e['hub_spans'] = e['hub_spans'][1:]; s['first'] = 1
refused('slide at life start', atstart, 'must sit between two hub spans')


def outside(d):
    ks = it0(d)['tail_slides'][0]['keys']['y']
    ks.insert(1, dict(ks[1], co=[ks[0]['co'][0] + 0.5, ks[1]['co'][1]], hl=[ks[0]['co'][0] + 0.5, ks[1]['co'][1]], hr=[ks[0]['co'][0] + 0.5, ks[1]['co'][1]]))
    ks.insert(0, dict(ks[0], co=[ks[0]['co'][0] - 3, ks[0]['co'][1]], hl=[ks[0]['co'][0] - 3, ks[0]['co'][1]], hr=[ks[0]['co'][0] - 3, ks[0]['co'][1]]))
refused('slide key before window', outside, 'first key must sit on Hub | local at frame')


def unknown(d):
    it0(d)['tail_slides'][0]['ease'] = 'smooth'
refused('unknown slide key', unknown, 'ease')


def notdict(d):
    it0(d)['tail_slides'] = [[896, 1042]]
refused('slide not a dict', notdict, 'slide must be {first, last, keys}')


def nan(d):
    it0(d)['tail_slides'][0]['keys']['z'][1]['co'][1] = float('nan')
refused('NaN slide key', nan, 'tail_slides[0].keys.z')

print('PROBES %d/%d %s' % (passes, passes + len(fails), 'PASS' if not fails else 'FAIL'))
sys.exit(1 if fails else 0)
