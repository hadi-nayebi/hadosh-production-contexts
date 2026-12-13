"""U3 · Origin (film 87.80 – 125.24 s). Place: one lit window in the night city, and the 2017 desk behind it.
Camera grammar: push in (going back to the source). The opening pushes through the window; inside, shots
change by rack focus (the desk is shot at f/1.4-2.8), each with a small move in the direction of the next.
The token (amber resin tile) is the only coloured thing: it leads the push, becomes the predicted word,
and finally streams in from the city to build the Transformer layer by layer (text made the model).
Positions come from the Blender projections (units/u3/*_anchors.json), times from cues.json."""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from stagekit import *
U = 'u3'; START, END = 87.80, 125.24
AS = '../../assets/u3/'; SP = '../../assets/sprites/'
INK = '#1E1A16'
AN = {p: json.load(open(os.path.join(ROOT, 'units', U, f'{p}_anchors.json'))) for p in ['win', 'paper', 'cards', 'top', 'tower6']}
TILES = json.load(open(os.path.join(ROOT, 'units', U, 'tiles.json')))
PBOX = [-192, -54, 2304, 1188]; WBOX = [-480, -270, 2880, 1620]
assets = {k: {'src': AS+f'{k}.webp'} for k in ['win', 'paper', 'cards', 'top'] + [f'tower{i}' for i in range(7)]}
assets.update({'tile': {'src': SP+'tile_amber.webp'}, 'tile_paper': {'src': SP+'tile_paper.webp'}, 'tile_resin': {'src': SP+'tile_resin.webp'}})
w, e = word, wend
C_W, C_B, C_C, C_D = 90.95, 94.95, 101.95, 118.15        # cuts, each in a pause of the voice (or on the push-through)
STAGES, TXT = [], []

# ======================= W · the window: the trail leads back =======================
wc = AN['win']['win_c'][0]; wq = AN['win']['window']
k_w = [[START, [0, 17, 1.12]], [w('L18', 'the')-0.1, [0, 17, 1.32], 'sine'], [C_W, [0, 17, 3.6], 'in']]   # the lit window is a third of the frame from the start, with its dark neighbours for context
trail = [[60, 1150, 1.0], [380, 900, 0.82], [680, 730, 0.6], [wc[0]-60, wc[1]+60, 0.34], [wc[0], wc[1]+30, 0.26]]
LW = [img('win', WBOX),
      # the token trail: from the city behind the camera into the one lit window
      flock(trail, 89.25, C_W+0.1, 46, 62, 60, 980, emit=0.9, head=1.0, speedVar=0.2, wave=[0.3, 0.5], fadeEnds=40,
            tracks={'opacity': [[89.25, 0], [89.55, 1, 'quint']]})]
STAGES.append({'type': 'stage', 'name': 'U3 window', 'time': [START-0.04, C_W+0.12],
               'tracks': {'cam': k_w, 'blur': [[START, 10], [START+0.6, 0, 'quint'], [C_W-0.25, 0], [C_W+0.1, 12, 'in']],
                          'opacity': [[START-0.04, 0], [START+0.3, 1, 'out'], [C_W-0.12, 1], [C_W+0.12, 0, 'in']]}, 'layers': LW})

# ======================= P · the paper =======================
A = AN['paper']; pq = A['paper']; pb = bbox(pq); pcx = (pb[0]+pb[2])/2
k_p = [[C_W-0.15, [0, 0, 0.86]], [C_W+0.75, [0, 0, 1.0], 'quint'], [C_B, [30, 0, 1.05], 'sine']]
t_20, t_17 = w('L18', 'twenty'), w('L18', 'seventeen')
t_att, t_is, t_all, t_you, t_need = [w('L18', x) for x in ['attention', 'is', 'all', 'you', 'need']]
cam = cam_at(k_p, 94.5)
LP = [img('paper', PBOX)]
y1 = pb[1] + 0.22*(pb[3]-pb[1])
LP.append(stext([('Attention', t_att), ('Is', t_is)], (pcx, y1), 66, INK, weight=600, cam=cam, card=pq, until=C_B, note='U3 paper title 1'))
LP.append(stext([('All', t_all), ('You', t_you), ('Need', t_need)], (pcx, y1+82), 66, INK, weight=600, cam=cam, card=pq, until=C_B, note='U3 paper title 2'))
LP.append(stext([('Vaswani', t_20), ('et', t_20+0.06), ('al.', t_20+0.12), ('·', t_17), ('2017', t_17)], (pcx, y1+172), 52, INK, weight=500,
                tier='secondary', cam=cam, card=pq, until=C_B, note='U3 paper authors'))
rnd = [0.93, 0.88, 0.95, 0.90, 0.84, 0.94, 0.91, 0.62]
pw = (pb[2]-pb[0])*0.74
for i, f in enumerate(rnd):      # the abstract: printed lines, texture only (carries no information)
    LP.append({'type': 'rect', 'box': [round(pcx-pw/2, 1), round(y1+232+i*34, 1), round(pw*f, 1), 9], 'fill': 'rgba(30,26,22,0.42)', 'texture': True,
               'time': [t_17, 1e4], 'tracks': {'opacity': [[t_17+0.02*i, 0], [t_17+0.3+0.02*i, 1, 'quint']]}})
STAGES.append({'type': 'stage', 'name': 'U3 paper', 'time': [C_W-0.15, C_B+0.3], 'tracks': merge({'cam': k_p},
               {'opacity': [[C_W-0.15, 0], [C_W+0.1, 1, 'out']], 'blur': [[C_W-0.15, 16], [C_W+0.55, 0, 'quint']]}, rack_out(C_B)), 'layers': LP})

# ======================= K · two cards: understand and translate =======================
A = AN['cards']; en, de = A['card_en'], A['card_de']; ce, cd = quad_c(en), quad_c(de); be, bd = bbox(en), bbox(de)
k_k = [[C_B-0.25, [-50, 0, 1.0]], [C_B+0.7, [0, 0, 1.0], 'quint'], [w('L19', 'had'), [0, 0, 1.0]], [C_C, [0, 60, 1.05], 'sine']]
t_und, t_tr, t_lang, t_holy = w('L19', 'understand'), w('L19', 'translate'), w('L19', 'language'), w('L19', 'holy')
cam = cam_at(k_k, 100.0)
def two(lines, cx, cy, t0, note, quad, dt=0.07):
    out = []; k = 0
    for j, ln in enumerate(lines):
        ws = []
        for wd in ln.split(): ws.append((wd, round(t0+dt*k, 3))); k += 1
        out.append(stext(ws, (cx, cy - 40 + j*80 + 23), 64, INK, cam=cam, card=quad, until=C_C, note=f'{note} {j+1}'))
    return out
LK = [img('cards', PBOX)]
LK += two(['The cat sat', 'on the mat.'], ce[0], ce[1], t_und, 'U3 English card', en)
thread = arc([be[2]-60, be[3]+8], [bd[0]+60, bd[3]+8], 34)
LK.append({'type': 'path', 'points': thread, 'stroke': '#FF9A3C', 'width': 6, 'dash': [16, 12], 'depth': 1, 'time': [t_tr-0.05, 1e4],
           'tracks': {'draw': [[t_tr-0.05, 0], [t_tr+0.55, 1, 'quint']]}})
LK.append(flock([[p[0], p[1], 0.8] for p in thread], t_tr+0.1, C_C+0.3, 14, 30, 10, 240, emit=1.2, head=1.0,
                tracks={'opacity': [[t_tr+0.1, 0], [t_tr+0.3, 1], [t_holy, 1], [t_holy+0.5, 0.0]]}))
LK += two(['Die Katze saß', 'auf der Matte.'], cd[0], cd[1], t_lang, 'U3 German card', de)
STAGES.append({'type': 'stage', 'name': 'U3 cards', 'time': [C_B-0.25, C_C+0.3], 'tracks': merge({'cam': k_k}, rack_in(C_B), rack_out(C_C)), 'layers': LK})

# ======================= T · the desk top: predict the next word, attention =======================
A = AN['top']
S = 0.56; SW, SH = 520*S, 340*S                                # tile sprite drawn at 56%
ROWC = A['desk_mid'][0][1] - 10                                # row face centre on the desk
FACE = {k: [[p[0]*S, p[1]*S] for p in v['top']] for k, v in TILES.items()}
def face_c(kind): q = FACE[kind]; return quad_c(q)
Y0 = ROWC - face_c('tile_paper')[1]
XS = [960 + (i-2.5)*262 for i in range(6)]
k_t = [[C_C-0.25, [0, -80, 1.0]], [C_C+0.8, [0, 0, 1.0], 'quint'], [w('L21', 'architecture'), [0, 0, 1.0]],
       [w('L21', 'attention')+0.4, [0, 10, 1.06], 'inout'], [C_D, [0, 14, 1.08], 'sine']]
t_learn, t_pred, t_next, t_word = w('L20', 'learning'), w('L20', 'predict'), w('L20', 'next'), w('L20', 'word')
t_arch, t_att2 = w('L21', 'architecture'), w('L21', 'attention')
t_which, t_matt, t_pay, t_pred2, t_word2 = w('L22', 'which'), w('L22', 'mattered'), w('L22', 'pay'), w('L22', 'predicting'), w('L22', 17)
assert LINES['L22']['words'][17]['w'] == 'word'
camT = cam_at(k_t, 112.0)
def tile(kind, label, cx, y0, t_in, note, tracks=None, until=C_D, on=('tile row',), group=None):
    q = [[cx-SW/2+p[0], y0+p[1]] for p in FACE[kind]]; fc = quad_c(q)
    ch = [img(kind, [round(cx-SW/2, 1), round(y0, 1), round(SW, 1), round(SH, 1)])]
    if label:
        n = stext([(label, t_in)], (fc[0], baseline_for(label, 64, fc[1])), 64, INK, weight=600, cam=camT, card=q, until=until, note=note, on=list(on), group=group)
        n['style']['reveal'] = 0.01; n['style']['rise'] = 0; ch.append(n)
    tr = {'y': [[t_in, -36], [t_in+0.42, 0, 'back-out']], 'opacity': [[t_in, 0], [t_in+0.18, 1, 'out']]}
    if tracks:
        for k, v in tracks.items(): tr[k] = (tr.get(k, [])[:] if k in ('y', 'opacity') else []) + v
        for k in tr: tr[k].sort(key=lambda x: x[0])
    return {'type': 'group', 'time': [t_in, 1e4], 'anchor': [cx, y0+SH/2], 'children': ch, 'tracks': tr, 'depth': 1}
# the sentence: the cat sat on the ___   (illustrative example; weights and ranking are illustrative too)
WORDS = ['the', 'cat', 'sat', 'on', 'the']
DIM, LIFT = 0.72, 1.16
MATTERS = {1: LIFT, 2: LIFT, 3: LIFT}                         # cat, sat, on
LT = [img('top', PBOX)]
for i, wd in enumerate(WORDS):
    b = MATTERS.get(i, DIM)
    LT.append(tile('tile_paper', wd, XS[i], Y0, t_learn+0.09*i, f'U3 tile {i}', group='the cat sat on the', tracks={'brightness': [[t_pay-0.05, 1.0], [t_pay+0.5, b, 'inout']]}))
# the blank: a token waiting to become the next word
LT.append(tile('tile_resin', None, XS[5], Y0, t_next, 'U3 blank', tracks={'opacity': [[t_pred2+0.55, 1], [t_pred2+0.75, 0]],
           'brightness': [[t_next+0.4, 1.0], [t_next+1.1, 1.25, 'sine'], [t_next+1.8, 1.0, 'sine'], [t_att2, 1.0], [t_att2+0.5, 1.3, 'sine'], [t_att2+1.2, 1.05, 'sine']]}))
# candidates hover above the blank, most likely lowest; on "predicting" the first drops into place
# all three are read at full strength (their order above the blank already ranks them); the two that lose
# fade back once "pay attention" is said. RB lifts the resin face so its dark ink clears 4.5:1 (measured).
CANDS = [('mat', 1.0, 0.0), ('floor', 1.0, 0.35), ('sofa', 1.0, 0.25)]
RB = 1.2
arcs_y = Y0 + 253*S + 10
for j, (wd, op, op2) in enumerate(CANDS):
    yy = Y0 - 125*(j+1); ti = t_word+0.09*j
    bob = [[ti+0.5+0.8*k, [-4, 4][k % 2], 'sine'] for k in range(int((t_pred2-ti)/0.8))]
    if j == 0:
        tr = {'y': bob + [[t_pred2, 0, 'sine'], [t_pred2+0.62, 125, 'back-out']], 'opacity': [[ti+0.2, op]],
              'brightness': [[ti, RB], [t_word2-0.1, RB], [t_word2+0.15, 1.45, 'out'], [t_word2+0.9, RB, 'sine']]}
    else:
        tr = {'y': bob, 'opacity': [[ti+0.2, op], [t_pay, op], [t_pay+0.5, op2, 'inout'], [t_pred2+0.3, op2], [t_pred2+0.6, 0, 'in']],
              'brightness': [[ti, RB]]}
    n = tile('tile_resin', wd, XS[5], yy, ti, f'U3 candidate {wd}', tracks=tr, until=(C_D if j == 0 else t_pred2+0.6), on=('candidates', 'tile row'))
    LT.append(n)
# attention: threads from the blank back to every earlier word, then weighted by how much each matters
WT = [4, 16, 12, 12, 5]                                        # illustrative weights (px of thread)
for i in range(5):
    span = XS[5]-XS[i]; d = min(0.2*span, 230)+20
    pts = arc([XS[5]-30, arcs_y], [XS[i], arcs_y], d)
    t0 = t_att2+0.06*(4-i)
    LT.append({'type': 'path', 'points': pts, 'stroke': 'rgba(255,154,60,0.92)', 'width': 6, 'depth': 1, 'time': [t0, 1e4],
               'tracks': {'draw': [[t0, 0], [t0+0.6, 1, 'quint']], 'width': [[t_matt, 6], [t_matt+0.6, WT[i], 'inout']],
                          'opacity': [[C_D-0.4, 1], [C_D, 0.6]]}})
STAGES.append({'type': 'stage', 'name': 'U3 desk top', 'time': [C_C-0.25, C_D+0.3], 'tracks': merge({'cam': k_t}, rack_in(C_C), rack_out(C_D)), 'layers': LT})
KEEPOUT.append({'name': 'tile row', 'poly': [to_screen(p, camT) for p in [[XS[0]-SW/2, Y0+60], [XS[5]+SW/2, Y0+60], [XS[5]+SW/2, arcs_y+260], [XS[0]-SW/2, arcs_y+260]]], 't': [t_learn, C_D]})
KEEPOUT.append({'name': 'candidates', 'poly': [to_screen(p, camT) for p in [[XS[5]-SW/2, Y0-375+40], [XS[5]+SW/2, Y0-375+40], [XS[5]+SW/2, Y0+60], [XS[5]-SW/2, Y0+60]]], 't': [t_word, C_D]})

# ======================= TW · the Transformer, built from a stream of text =======================
A = AN['tower6']; lv = [p[1] for p in A['tower_levels']]; tb_ = bbox(A['tower_side']); feed = A['tower_feed'][0]
k_tw = [[C_D-0.25, [0, 90, 1.0]], [C_D+0.85, [0, 0, 1.0], 'quint'], [END, [0, -12, 1.05], 'sine']]
t_tf, t_born, t_model, t_vast, t_text = w('L23', 'transformer'), w('L23', 'born'), w('L23', 'model'), w('L23', 'vast'), w('L23', 'text')
TK = [t_tf + k*(t_born+0.05-t_tf)/5 for k in range(6)]          # layer k+1 is built at TK[k]
streams = []
for side in (-1, 1):
    p = [[960+side*660, 150, 0.55], [960+side*340, 330, 0.8], [feed[0]+side*90, feed[1]+20, 1.0], [feed[0], feed[1]+40, 1.0]]
    streams.append(flock(p, C_D+0.05, END+0.3, 70, 40, 40, 520, loop=True, emit=1.6, speedVar=0.25, wave=[0.3, 0.5], fadeEnds=60,
                         tracks={'opacity': [[C_D+0.05, 0], [C_D+0.35, 1, 'quint']], 'speed': [[t_vast-0.2, 520], [t_text, 760, 'inout']],
                                 'spread': [[t_vast-0.2, 40], [t_text, 64, 'inout']]}))
LTW = [img('tower0', PBOX)] + [img(f'tower{k+1}', PBOX, time=[TK[k]-0.02, 1e4], tracks={'opacity': [[TK[k]-0.02, 0], [TK[k]+0.14, 1, 'out']]}) for k in range(6)] + streams
STAGES.append({'type': 'stage', 'name': 'U3 tower', 'time': [C_D-0.25, END+0.3], 'tracks': merge({'cam': k_tw}, rack_in(C_D), rack_out(END+0.02)), 'layers': LTW})
camW = cam_at(k_tw, 121.0)
KEEPOUT.append({'name': 'the Transformer tower', 'poly': [to_screen(p, camW) for p in [[tb_[0], tb_[1]], [tb_[2], tb_[1]], [tb_[2], tb_[3]], [tb_[0], tb_[3]]]], 't': [t_tf, END]})

# ======================= labels (screen space) =======================
def scrim_top(t0, t1, h=340): return {'type': 'gradient', 'box': [0, 0, 1920, h], 'linear': [0, 0, 0, h], 'stops': [[0, 'rgba(5,6,10,0.72)'], [0.6, 'rgba(5,6,10,0.36)'], [1, 'rgba(5,6,10,0)']],
                                      'time': [t0, t1], 'tracks': {'opacity': [[t0, 0], [t0+0.35, 1, 'out'], [t1-0.35, 1], [t1, 0, 'in']]}}
def scrim_bot(t0, t1, h=260): return {'type': 'gradient', 'box': [0, 1080-h, 1920, h], 'linear': [0, 1080-h, 0, 1080], 'stops': [[0, 'rgba(5,6,10,0)'], [0.5, 'rgba(5,6,10,0.45)'], [1, 'rgba(5,6,10,0.72)']],
                                      'time': [t0, t1], 'tracks': {'opacity': [[t0, 0], [t0+0.35, 1, 'out'], [t1-0.35, 1], [t1, 0, 'in']]}}
# the tile-row titles sit top-left; the candidate tiles float top-right. A diagonal scrim darkens behind the
# titles and is clear by the candidates, so the amber tiles keep their full light (measured: sofa 3.1 -> pass).
_sd = scrim_top(t_pred-0.3, C_D, 460); _sd['linear'] = [0, 0, 1500, 600]
_sd['stops'] = [[0, 'rgba(5,6,10,0.75)'], [0.5, 'rgba(5,6,10,0.55)'], [0.85, 'rgba(5,6,10,0)'], [1, 'rgba(5,6,10,0)']]
TXT.append(_sd)
o20 = (t_arch-0.9, 0.35)
TXT.append(text([('predict', t_pred), ('the', w('L20', 3)), ('next', t_next), ('word', t_word)], (120, 170), 76, CREAM, SANS, 600, fade=o20, region=[96, 54, 1300, 300], note='U3 L20'))
o21 = (C_D-0.45, 0.35)
TXT.append(text([('attention', t_att2)], (120, 190), 84, CREAM, SANS, 600, tier='title', fade=o21, region=[96, 54, 1300, 300], note='U3 L21 attention'))
TXT.append(scrim_bot(t_word-0.2, C_D))
TXT.append(text([('illustrative', t_word+0.3), ('example', t_word+0.3)], (120, 1000), 48, CREAM, SANS, 500, tier='secondary', fade=(C_D-0.4, 0.35), region=[96, 900, 900, 1026], note='U3 illustrative'))
TXT.append(scrim_top(t_tf-0.3, END+0.25, 300))
oT = (END-0.15, 0.35)
TXT.append(text([('the', t_tf-0.12), ('Transformer', t_tf)], (960, 140), 88, CREAM, SANS, 600, align='center', tier='title', fade=oT, region=[96, 54, 1824, 168], note='U3 the Transformer'))
TXT.append(scrim_bot(t_model-0.9, END+0.25, 220))
TXT.append(text([('a', w('L23', 'a')), ('model', t_model), ('of', w('L23', 'of')), ('language', w('L23', 'language'))], (960, 1010), 56, CREAM, SANS, 500, align='center', tier='secondary', fade=oT, region=[96, 950, 1824, 1026], note='U3 a model of language'))
# dust in the lamp light: a slow, out-of-focus foreground layer inside the room
TXT.append({'type': 'motes', 'count': 26, 'size': [3, 10], 'speed': 10, 'opacity': 0.28, 'time': [C_W, END+0.3],
            'tracks': {'opacity': [[C_W, 0], [C_W+0.6, 1], [END, 1], [END+0.3, 0]]}})

root = {'type': 'group', 'children': STAGES + TXT}
write(U, {'unit': U, 'title': 'Origin', 'place': 'one lit window in the night city, and the 2017 desk behind it', 'duration': round(END+0.3-START, 3),
          'start': START, 'assets': assets, 'root': root})
