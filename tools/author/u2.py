"""U2 · Work (film 39.90 – 87.80 s). Place: one night street of the model city, then the city from above.
Each station on the street is one kind of work a token does. Plates S1–S5 are joined by horizontal
whips (the camera trucks along the street); S5 whips up into the night city.
Positions come from the Blender projections (units/u2/anchors-*.json), times from cues.json."""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
U = 'u2'; START, END = 39.90, 87.80
AS = '../../assets/u2/'
INK = '#1E1A16'                       # printed ink on the paper cards
ELEC, ELEC2 = '#CFE0FF', '#AFC3E0'    # cold electric blue-white (WCAG checked on the plates in QA)
AN = {s: json.load(open(os.path.join(ROOT, 'units', U, f'anchors-{s}.json'))) for s in ['S1', 'S2', 'S3', 'S4', 'S5']}
CITY = json.load(open(os.path.join(ROOT, 'units', U, 'anchors-city.json')))
PW = {'S1': 2304, 'S2': 2976, 'S3': 2304, 'S4': 2304, 'S5': 2304}
def pbox(s): return [-(PW[s]-1920)/2, -54, PW[s], 1188]
CBOX = [-480, -270, 2880, 1620]
def cfilm(p): return [p[0]-480, p[1]-270]           # city anchors are in 2880 x 1620 plate pixels

assets = {}
for s in PW:
    assets[s] = {'src': AS+f'{s}_main.webp'}; assets[s+'fg'] = {'src': AS+f'{s}_fg.webp'}
assets.update({'city': {'src': AS+'city_base.webp'}, 'city_net': {'src': AS+'city_net.webp'}, 'city_ind': {'src': AS+'city_ind.webp'},
               'tile': {'src': '../../assets/sprites/tile_amber.webp'}, 'spark': {'src': '../../assets/sprites/electron.webp'}})

# ---------------- timing ----------------
C1, C2, C3, C4, C5 = 49.20, 52.95, 58.98, 62.75, 70.65   # cuts, each inside a pause of the voice
WH = 0.26                                               # whip half-length (s): 16 frames total, 1/3 rule kept by the smear
DX = 760                                                # whip travel (px)
def quad_c(q): return [sum(p[0] for p in q)/4, sum(p[1] for p in q)/4]
def scale_path(pts, zref, lo=0.25, hi=2.6):
    return [[round(p[0], 1), round(p[1], 1), round(max(lo, min(hi, zref/max(p[2], 0.01))), 3)] for p in pts]

def shot(name, t0, t1, keys, layers, win=('x', 1), wout=('x', 1), extra=None):
    """keys: [[t,[x,y,z],ease]] inside (t0,t1). Adds the whip in at t0 and the whip out at t1."""
    ax_in = 0 if win[0] == 'x' else 1; ax_out = 0 if wout[0] == 'x' else 1
    k0 = list(keys[0][1]); k1 = list(keys[-1][1])
    a = list(k0); a[ax_in] -= DX*win[1]
    b = list(k1); b[ax_out] += DX*wout[1]
    cam = [[t0-0.04, a], [t0+WH, k0, 'out']] + [k for k in keys if t0+WH < k[0] < t1-WH] + [[t1-WH, k1], [t1+0.04, b, 'in']]
    sm0 = [0, 0]; sm0[ax_in] = 420*win[1]
    sm1 = [0, 0]; sm1[ax_out] = 420*wout[1]
    smear = [[t0-0.04, sm0], [t0+WH, [0, 0], 'out'], [t1-WH, [0, 0]], [t1+0.04, sm1, 'in']]
    tr = {'cam': cam, 'smear': smear, 'opacity': [[t0-0.04, 0], [t0+0.05, 1]]}
    if extra: tr.update(extra)
    return {'type': 'stage', 'name': name, 'time': [t0-0.04, t1+0.04], 'tracks': tr, 'layers': layers}

def cam_at(keys, t):          # piecewise-linear read of the authored camera (holds are flat), for QA placement
    if t <= keys[0][0]: return keys[0][1]
    for (ta, a, *_), (tb, b, *_) in zip(keys, keys[1:]):
        if ta <= t <= tb: f = (t-ta)/(tb-ta or 1); return [a[i]+(b[i]-a[i])*f for i in range(3)]
    return keys[-1][1]

def stext(words, stage_at, size, color=INK, family=SANS, weight=500, align='center', fade=None, tier='primary', note='', shadow=False, card=None, cam=(0, 0, 1), until=None):
    """Text printed on a card in the plate: authored in stage space, checked in screen space at camera `cam`."""
    z = cam[2]
    scr = ((stage_at[0]-960-cam[0])*z+960, (stage_at[1]-540-cam[1])*z+540)
    n = text(words, (round(scr[0], 1), round(scr[1], 1)), round(size*z), color, family, weight, align, fade=fade, tier=tier, shadow=shadow, note=note)
    n['at'] = [round(stage_at[0], 1), round(stage_at[1], 1)]; n['style']['size'] = size
    if card:   # the printed line must sit inside the card face (projected quad bbox, 6% margin)
        lb = LABELS[-1]['box']; xs = [(p[0]-960-cam[0])*z+960 for p in card]; ys = [(p[1]-540-cam[1])*z+540 for p in card]
        mx = 0.06*(max(xs)-min(xs)); my = 0.06*(max(ys)-min(ys))
        assert min(xs)+mx <= lb[0] and lb[2] <= max(xs)-mx and min(ys)+my <= lb[1] and lb[3] <= max(ys)-my, f'{note}: text {lb} spills off its card'
    if until: LABELS[-1]['t'][1] = round(until, 3)     # visible only while its shot is on screen
    return n

def img(asset, box, depth=1.0, **kw):
    d = {'type': 'image', 'asset': asset, 'box': box, 'depth': depth}; d.update(kw); return d

TOKEN = dict(type='flock', asset='tile', streak=3, streakColor='rgba(255,160,60,0.45)', orient=0)
def flock(path, t0, t1, count, size, spread, speed, **kw):
    d = dict(TOKEN); d.update({'path': path, 'count': count, 'size': size, 'spread': spread, 'speed': speed, 'time': [t0, t1]}); d.update(kw); return d

STAGES, TXT = [], []
# ======================= S1 · search → written answer =======================
A = AN['S1']
lane = scale_path([p for p in A['kerb'] if -500 < p[0] < 2500], 14.0)     # the kerb in front of the stations
k_s1 = [[START, [-150, 0, 1.0]], [46.0, [0, 0, 1.0], 'sine'], [C1, [0, 0, 1.0]]]
t_search, t_back, t_written, t_answer = word('L09', 'search'), word('L09', 'back'), word('L09', 'written'), word('L09', 'answer')
qin, qout, lens = A['S1_in'], A['S1_out'], A['S1_lens'][0]
cin, cout = quad_c(qin), quad_c(qout)
def lane_y(x): return min(lane, key=lambda p: abs(p[0]-x))[1]
L1 = [img('S1', pbox('S1')),
      flock(lane, START+0.2, C1+0.1, 70, 24, 40, 420, loop=True, speedVar=0.25, wave=[0.3, 0.4], emit=2.0, fadeEnds=160,
            tracks={'opacity': [[START+0.2, 0], [START+0.9, 1, 'quint']]}),
      # the question goes in: tokens leave the lane and enter the query card, then pass the lens into the answer card
      flock([[cin[0]-140, lane_y(cin[0]-140), 1.0], [cin[0]-60, (lane_y(cin[0])+cin[1])/2+40, 0.9], [cin[0]-40, qin[2][1]-8, 0.85]], t_search-0.2, C1, 26, 18, 26, 520, head=1.0, emit=0.5, speedVar=0.2,
            tracks={'opacity': [[t_search-0.2, 0], [t_search, 1], [t_back-0.1, 1], [t_back+0.2, 0]]}),
      flock([[qin[1][0]-10, cin[1], 0.8], [lens[0], lens[1]+20, 0.8], [qout[0][0]+20, cout[1], 0.8]], t_back-0.1, C1, 30, 18, 24, 560, head=1.0, emit=0.5,
            tracks={'opacity': [[t_back-0.1, 0], [t_back+0.05, 1], [t_answer+0.2, 1], [t_answer+0.6, 0]]}),
      ]
cam = cam_at(k_s1, t_search)
L1.append(stext([('rain', t_search+0.05), ('today?', t_search+0.25)], (cin[0], cin[1]+24), 64, family=MONO, weight=500, cam=cam, card=qin, until=C1, note='S1 query card'))
L1.append(stext([('Light', t_back+0.22), ('rain', t_back+0.37)], (cout[0], cout[1]-14), 72, weight=600, cam=cam, card=qout, until=C1, note='S1 answer card 1'))
L1.append(stext([('after', t_back+0.5), ('4', t_back+0.62), ('pm', t_back+0.7)], (cout[0], cout[1]+74), 64, cam=cam, card=qout, until=C1, note='S1 answer card 2'))
L1.append(img('S1fg', pbox('S1'), 1.12))
STAGES.append(shot('S1', START, C1, k_s1, L1, win=('y', 1)))

# ======================= S2 · voice → text, long document → summary =======================
A = AN['S2']
t_voice, t_text, t_long, t_doc, t_sum = word('L10', 'voice'), word('L10', 'text'), word('L10', 'long'), word('L10', 'document'), word('L10', 'summary')
k_s2 = [[C1, [-300, 0, 1.0]], [t_long+0.25, [-300, 0, 1.0]], [t_sum-0.05, [300, 0, 1.0], 'inout'], [C2, [310, 0, 1.0]]]
vq, sq, mic, stack = A['S2_voice'], A['S2_sum'], A['S2_mic'][0], A['S2_stack'][0]
vc, sc_ = quad_c(vq), quad_c(sq)
x0, x1 = vq[0][0]+40, vq[1][0]-40
wave = [[round(x0+(x1-x0)*i/80, 1), round(vc[1] + 30*math.sin(i*0.9)*math.sin(i*math.pi/80)*(0.6+0.4*math.sin(i*0.23)), 1)] for i in range(81)]
L2 = [img('S2', pbox('S2')),
      {'type': 'path', 'points': wave, 'stroke': AMBER, 'width': 6, 'depth': 1, 'time': [t_voice-0.05, t_text+0.5],
       'tracks': {'draw': [[t_voice-0.05, 0], [t_voice+0.55, 1, 'out']], 'opacity': [[t_text-0.25, 1], [t_text+0.1, 0, 'in']]}},
      flock([[stack[0], stack[1]-30, 1.0], [stack[0]+100, stack[1]-160, 0.95], [sq[0][0]+30, sc_[1], 0.9]], t_doc, C2, 40, 18, 30, 520, head=1.0, emit=0.7,
            tracks={'opacity': [[t_doc, 0], [t_doc+0.15, 1], [t_sum+0.3, 1], [t_sum+0.7, 0]]})]
cam = cam_at(k_s2, t_text)
n = stext([('see', t_text+0.1), ('you', t_text+0.22), ('at', t_text+0.34), ('six', t_text+0.46)], (vc[0], vc[1]+22), 64, cam=cam, card=vq, fade=(t_long+0.3, 0.35), note='S2 voice card')
LABELS[-1]['t'][1] = t_long+0.3   # QA window: until the camera leaves the card
L2.append(n)
cam = cam_at(k_s2, t_sum+0.2)
L2.append(stext([('Summary', t_sum)], (sc_[0], sq[0][1]+82), 64, weight=600, cam=cam, card=sq, until=C2, note='S2 summary card'))
for i, (w, dt) in enumerate([(0.74, 0.25), (0.68, 0.4), (0.5, 0.55)]):       # printed lines under the heading: texture, not text
    bw = (sq[1][0]-sq[0][0])*w
    L2.append({'type': 'rect', 'box': [round(sc_[0]-bw/2, 1), round(sq[0][1]+112+i*30, 1), round(bw, 1), 10], 'fill': 'rgba(30,26,22,0.55)', 'depth': 1, 'texture': True,
               'time': [t_sum+dt, 1e4], 'tracks': {'opacity': [[t_sum+dt, 0], [t_sum+dt+0.3, 1, 'out']]}})
L2.append(img('S2fg', pbox('S2'), 1.12))
STAGES.append(shot('S2', C1, C2, k_s2, L2))

# ======================= S3 · the row: at the scale of millions and billions =======================
A = AN['S3']
row = scale_path([p for p in A['S3_walk'] if p[2] > 4.0], 12.0, lo=0.10)     # the kerb along the row, 1 m per point
k_s3 = [[C2, [-120, 0, 1.0]], [C3, [120, 0, 1.03], 'sine']]
L3 = [img('S3', pbox('S3')),
      flock(row, C2-0.1, C3+0.1, 220, 30, 50, 7.0, loop=True, byIndex=True, speedVar=0.3, wave=[0.35, 0.5], emit=len(row)/7.0, fadeEnds=3,
            tracks={'speed': [[C2, 7.0], [word('L12', 'billions'), 11.0, 'inout']]}),
      img('S3fg', pbox('S3'), 1.12)]
STAGES.append(shot('S3', C2, C3, k_s3, L3))
TXT.append({'type': 'gradient', 'box': [0, 0, 1920, 360], 'linear': [0, 0, 0, 360], 'stops': [[0, 'rgba(5,6,10,0.78)'], [0.6, 'rgba(5,6,10,0.40)'], [1, 'rgba(5,6,10,0)']],
            'time': [C2-0.1, C3+0.3], 'tracks': {'opacity': [[C2-0.1, 0], [C2+0.3, 1, 'out'], [C3-0.1, 1], [C3+0.25, 0, 'in']]}})
o11 = (word('L12', 'billions')-0.45, 0.3)
TXT.append(text([('millions', word('L11', 'millions')), ('of', word('L11', 1)), ('hours', word('L11', 'hours'))], (120, 160), 76, AMBER, SANS, 600, fade=o11, region=[96, 54, 1000, 300], note='S3 L11 value'))
TXT.append(text([('of', word('L11', 3)), ('speech', word('L11', 'speech')), ('become', word('L11', 'become')), ('text', word('L11', 'text'))], (120, 238), 56, CREAM, SANS, 500, tier='secondary', fade=o11, region=[96, 54, 1000, 300], note='S3 L11 words'))
o12 = (C3-0.1, 0.3)
TXT.append(text([('billions', word('L12', 'billions')), ('of', word('L12', 1)), ('searches', word('L12', 'searches'))], (120, 160), 76, AMBER, SANS, 600, fade=o12, region=[96, 54, 1000, 300], note='S3 L12 value'))
TXT.append(text([('answered', word('L12', 'answered')), ('in', word('L12', 'in')), ('written', word('L12', 'written')), ('words', word('L12', 'words'))], (120, 238), 56, CREAM, SANS, 500, tier='secondary', fade=o12, region=[96, 54, 1000, 300], note='S3 L12 words'))

# ======================= S4 · one language read in another =======================
A = AN['S4']
k_s4 = [[C3, [0, 0, 1.0]], [C4, [0, 0, 1.015], 'sine']]
en, es = A['S4_en'], A['S4_es']; ce, cs = quad_c(en), quad_c(es)
t_w, t_one, t_read, t_another = word('L13', 'written'), word('L13', 'one'), word('L13', 'read'), word('L13', 'another')
L4 = [img('S4', pbox('S4')),
      flock([[ce[0]+120, en[2][1]-10, 0.9], [ce[0]+260, (en[2][1]+es[0][1])/2+4, 0.85], [cs[0]+60, es[0][1]+14, 0.85]], t_one, C4, 30, 15, 20, 380, head=1.0, emit=0.6,
            tracks={'opacity': [[t_one, 0], [t_one+0.15, 1], [t_another, 1], [t_another+0.4, 0]]}),
      img('S4fg', pbox('S4'), 1.12)]
cam = cam_at(k_s4, t_read)
L4.insert(1, stext([('Where', t_w), ('is', t_w+0.12), ('the', t_w+0.22), ('station?', t_w+0.34)], (ce[0], ce[1]+23), 64, cam=cam, card=en, until=C4, note='S4 English card'))
L4.insert(2, stext([('¿Dónde', t_read), ('está', t_read+0.14), ('la', t_read+0.26), ('estación?', t_read+0.36)], (cs[0], cs[1]+23), 64, cam=cam, card=es, until=C4, note='S4 Spanish card'))
STAGES.append(shot('S4', C3, C4, k_s4, L4))

# ======================= S5 · electron stream vs token stream =======================
A = AN['S5']
t_el, t_gen1, t_energy = word('L14', 'electron'), word('L14', 6), word('L14', 'energy')
t_tok, t_gen2, t_intel = word('L14', 'token'), word('L14', 15), word('L14', 'intelligence')
cable = scale_path(list(reversed([p for p in A['S5_cable'] if p[2] > 2.0])), 4.0, lo=0.05, hi=2.0)
chan = scale_path(list(reversed([p for p in A['S5_channel'] if p[2] > 2.0])), 4.0, lo=0.05, hi=2.0)
k_s5 = [[C4, [0, 0, 1.0]], [C5, [0, -20, 1.05], 'sine']]
L5 = [img('S5', pbox('S5')),
      # electrons: identical, evenly spaced, constant speed (a mechanical flow)
      flock(cable, C4-0.1, C5+0.1, 300, 50, 4, 34.0, loop=True, byIndex=True, even=True, speedVar=0.0, wave=[0, 0], asset='spark', streak=4,
            streakColor='rgba(200,222,255,0.55)', streakFade='rgba(200,222,255,0)', blend='lighter',
            tracks={'opacity': [[C4, 0.35], [t_el, 0.35], [t_el+0.4, 1, 'quint'], [t_tok-0.3, 1], [t_tok+0.3, 0.45, 'inout']]}),
      # tokens: a living flock, every agent its own speed and path
      flock(chan, t_tok-0.25, C5+0.1, 420, 46, 70, 16.0, loop=True, byIndex=True, speedVar=0.3, wave=[0.35, 0.5], emit=len(chan)/16.0,
            tracks={'opacity': [[t_tok-0.25, 0], [t_tok+0.3, 1, 'quint']]}),
      img('S5fg', pbox('S5'), 1.12)]
STAGES.append(shot('S5', C4, C5, k_s5, L5, wout=('y', -1)))
TXT.append({'type': 'gradient', 'box': [0, 0, 1920, 380], 'linear': [0, 0, 0, 380], 'stops': [[0, 'rgba(5,6,10,0.80)'], [0.6, 'rgba(5,6,10,0.42)'], [1, 'rgba(5,6,10,0)']],
            'time': [C4, C5+0.3], 'tracks': {'opacity': [[C4, 0], [t_el-0.3, 0], [t_el, 1, 'out'], [C5-0.1, 1], [C5+0.25, 0, 'in']]}})
o14 = (C5-0.3, 0.3)
TXT.append(text([('electron', t_el), ('stream', word('L14', 3))], (1800, 170), 68, ELEC, SANS, 600, align='right', fade=o14, region=[1000, 54, 1824, 320], note='S5 electron'))
TXT.append(text([('a', t_gen1-0.1), ('general', t_gen1), ('form', word('L14', 7)), ('of', word('L14', 8)), ('energy', t_energy)], (1800, 246), 52, ELEC2, SANS, 500, align='right', tier='secondary', fade=o14, region=[1000, 54, 1824, 320], note='S5 energy'))
TXT.append(text([('token', t_tok), ('stream', word('L14', 12))], (120, 170), 68, AMBER, SANS, 600, fade=o14, region=[96, 54, 960, 320], note='S5 token'))
TXT.append(text([('a', t_gen2-0.1), ('general', t_gen2), ('form', word('L14', 16)), ('of', word('L14', 17)), ('intelligence', t_intel)], (120, 246), 52, CREAM, SANS, 500, tier='secondary', fade=o14, region=[96, 54, 960, 320], note='S5 intelligence'))

# ======================= City · at this scale; physical power, cognitive power =======================
t_proc, t_scale, t_think = word('L15', 'processing'), word('L15', 'scale'), word('L16', 'think')
t_ind, t_phys, t_era, t_mult2, t_cog = word('L17', 'industrialization'), word('L17', 'physical'), word('L17', 'era'), word('L17', 'multiplies'), word('L17', 'cognitive')
END_PUSH = 85.95
k_c = [[C5, [0, 0, 1.0]], [t_scale+0.3, [0, -30, 1.06], 'sine'], [t_ind-0.1, [0, -36, 1.10], 'sine'],   # a slow lean in on the cube through "think about it": the beat holds, the frame does not freeze
       [t_phys+0.1, [40, 190, 1.12], 'inout'], [word('L17', 'this')-0.05, [46, 182, 1.135], 'sine'],   # a slow drift, not a stop, while "physical power" is read
       [t_cog+0.1, [0, -210, 1.10], 'inout'], [END_PUSH, [0, -210, 1.10]], [END, [-260, 40, 2.2], 'in']]
cam_c = [[C5-0.04, [0, 760, 1.0]], [C5+WH, [0, 0, 1.0], 'out']] + k_c[1:]
LC = [img('city', CBOX),
      img('city_net', CBOX, blend='lighter', tracks={'opacity': [[C5, 0.25], [t_proc-0.2, 0.25], [t_scale+0.2, 1.0, 'inout'],
                                                               [t_ind, 1.0], [t_phys, 0.4, 'inout'], [t_mult2, 0.4], [t_cog+0.2, 1.0, 'inout']],
                                                    'brightness': [[t_mult2, 1.0], [t_cog+0.4, 1.45, 'inout']]}),
      img('city_ind', CBOX, blend='lighter', tracks={'opacity': [[C5, 0.0], [t_ind-0.1, 0.0], [t_phys+0.2, 1.0, 'inout'], [t_mult2, 1.0], [t_cog+0.3, 0.45, 'inout']]})]
STAGES.append({'type': 'stage', 'name': 'city', 'time': [C5-0.04, END], 'tracks': {'cam': cam_c,
               'smear': [[C5-0.04, [0, -420]], [C5+WH, [0, 0], 'out'], [END_PUSH, [0, 0]], [END, [-60, 20], 'in']],
               'blur': [[END_PUSH, 0], [END, 14, 'in']], 'opacity': [[C5-0.04, 0], [C5+0.05, 1], [END-0.25, 1], [END, 0, 'in']]}, 'layers': LC})
# L15 callback to the opening number
o15 = (t_think-0.5, 0.4)
TXT.append({'type': 'gradient', 'box': [0, 0, 1920, 460], 'linear': [0, 0, 0, 460], 'stops': [[0, 'rgba(5,6,10,0.72)'], [0.75, 'rgba(5,6,10,0.45)'], [1, 'rgba(5,6,10,0)']],
            'time': [t_proc-0.5, sum(o15)], 'tracks': {'opacity': [[t_proc-0.5, 0], [t_proc-0.1, 1, 'out'], [o15[0], 1], [sum(o15), 0, 'in']]}})
# three short lines in the clear sky left of the cube (one long line ran into the cube: amber on amber)
TXT.append(text([('3.2', t_proc), ('quadrillion', t_proc+0.1)], (120, 150), 80, AMBER, SANS, 600, tier='title', fade=o15, region=[96, 54, 690, 340], note='city scale 1'))
TXT.append(text([('tokens', t_proc+0.2)], (120, 248), 80, AMBER, SANS, 600, tier='title', fade=o15, region=[96, 54, 690, 340], note='city scale 1b'))
TXT.append(text([('every', t_proc+0.3), ('month', t_proc+0.4)], (120, 328), 60, CREAM, SANS, 500, tier='secondary', fade=o15, region=[96, 54, 690, 400], note='city scale 2'))
# L17 two halves: physical (industry, cold blue) then cognitive (the amber network)
o17a = (word('L17', 'this')+0.2, 0.4)
TXT.append({'type': 'gradient', 'box': [0, 760, 1920, 320], 'linear': [0, 760, 0, 1080], 'stops': [[0, 'rgba(5,6,10,0)'], [0.55, 'rgba(5,6,10,0.5)'], [1, 'rgba(5,6,10,0.75)']],
            'time': [t_ind-0.2, sum(o17a)], 'tracks': {'opacity': [[t_ind-0.2, 0], [t_ind+0.2, 1, 'out'], [o17a[0], 1], [sum(o17a), 0, 'in']]}})
TXT.append(text([('industry', t_ind), ('multiplied', word('L17', 'multiplied'))], (120, 920), 56, ELEC2, SANS, 500, tier='secondary', fade=o17a, region=[96, 820, 900, 1026], note='city industry'))
TXT.append(text([('physical', t_phys), ('power', word('L17', 'power'))], (120, 1000), 76, ELEC, SANS, 600, fade=o17a, region=[96, 820, 900, 1026], note='city physical'))
o17b = (END_PUSH-0.1, 0.35)
TXT.append({'type': 'gradient', 'box': [960, 0, 960, 520], 'radial': [1560, 220, 40, 1560, 220, 620], 'stops': [[0, 'rgba(5,6,10,0.62)'], [1, 'rgba(5,6,10,0)']],
            'time': [word('L17', 'could')-0.3, sum(o17b)], 'tracks': {'opacity': [[word('L17', 'could')-0.3, 0], [word('L17', 'could'), 1, 'out'], [o17b[0], 1], [sum(o17b), 0, 'in']]}})
TXT.append(text([('could', word('L17', 'could')), ('multiply', t_mult2)], (1240, 200), 56, CREAM, SANS, 500, tier='secondary', fade=o17b, region=[1200, 54, 1824, 400], note='city multiplying'))
TXT.append(text([('cognitive', t_cog), ('power', word('L17', 18))], (1240, 290), 76, AMBER, SANS, 600, fade=o17b, region=[1200, 54, 1824, 400], note='city cognitive'))
assert LINES['L17']['words'][18]['w'] == 'power'

# keep-outs: the subjects the labels must not cover, in screen space while they are discussed
def scr(p, cam): return [round((p[0]-960-cam[0])*cam[2]+960, 1), round((p[1]-540-cam[1])*cam[2]+540, 1)]
ct, cb = cfilm(CITY['cube_top'][0]), cfilm(CITY['cube_base'][0])
cub = [[ct[0]-230, ct[1]-30], [ct[0]+230, ct[1]-30], [cb[0]+230, cb[1]+10], [cb[0]-230, cb[1]+10]]     # half-width measured on the plate: ~220 px
camC = cam_at(k_c, t_cog+0.2); camP = cam_at(k_c, t_scale+0.3)
KEEPOUT.append({'name': 'month cube (city, scale line)', 'poly': [scr(p, camP) for p in cub], 't': [t_proc-0.5, sum(o15)]})
KEEPOUT.append({'name': 'month cube (city)', 'poly': [scr(p, camC) for p in cub], 't': [t_mult2, END_PUSH]})
ind = [cfilm(p) for p in CITY['ind'][1:]]; camI = cam_at(k_c, t_phys+0.2)      # [0] is the centre; the rest are the district's corners
cx_, cy_ = sum(p[0] for p in ind)/4, sum(p[1] for p in ind)/4
ind.sort(key=lambda p: math.atan2(p[1]-cy_, p[0]-cx_))
KEEPOUT.append({'name': 'industrial district', 'poly': [scr(p, camI) for p in ind], 't': [t_phys, sum(o17a)]})
for s, cards, tt in [('S1', ['S1_in', 'S1_out'], [t_search, C1]), ('S4', ['S4_en', 'S4_es'], [t_w, C4])]:
    for c in cards: pass   # card text sits inside its own card by construction (asserted above)

root = {'type': 'group', 'children': STAGES + TXT}
write(U, {'unit': U, 'title': 'Work', 'place': 'a night street of the model city, then the city from above', 'duration': END-START,
          'start': START, 'assets': assets, 'root': root})
