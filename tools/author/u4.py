"""U4 · The road ahead (film 125.24 – 151.00 s). Places: the same 2017 desk, now with a ruler from 2017 to
today and three small job cards; then out through the window and up to the night city of U1-U2.
Camera grammar: pull back and rise (the whole picture). The token stream grows along the ruler, leaves it
as agents that work on the job cards, then the film pulls out through the window to the city it opened in,
and ends on the title. Positions from units/u3/*_anchors.json and units/u2/anchors-city.json."""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from stagekit import *
U = 'u4'; START, END = 125.24, 151.00
A3, A2 = '../../assets/u3/', '../../assets/u2/'
INK = '#1E1A16'
R = json.load(open(os.path.join(ROOT, 'units', 'u3', 'ruler_anchors.json')))
WA = json.load(open(os.path.join(ROOT, 'units', 'u3', 'win_anchors.json')))
CITY = json.load(open(os.path.join(ROOT, 'units', 'u2', 'anchors-city.json')))
PBOX = [-192, -54, 2304, 1188]; WBOX = [-480, -270, 2880, 1620]; CBOX = [-480, -270, 2880, 1620]
def cfilm(p): return [p[0]-480, p[1]-270]
assets = {'ruler': {'src': A3+'ruler.webp'}, 'win': {'src': A3+'win.webp'}, 'city': {'src': A2+'city_base.webp'},
          'city_net': {'src': A2+'city_net.webp'}, 'tile': {'src': '../../assets/sprites/tile_amber.webp'}}
w = word
STAGES, TXT = [], []
T_IN = START+0.25                                   # rack-focus change from the tower, centred here
C_OUT = 139.00                                      # out through the window (pause after "today")
C_CITY = 141.55                                     # up to the city (pause after "understanding of it" ends 141.5)

# ======================= R · the ruler: 2017 to today, and jobs =======================
rul = [[p[0], p[1]-6, 1.0] for p in R['ruler']]
RUN = [[rul[0][0]-420, rul[0][1]+5, 1.0]] + rul + [[rul[-1][0]+420, rul[-1][1]-5, 1.0]]
RUN_L = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(RUN, RUN[1:]))
J = [R[f'job{k}'] for k in range(3)]
t_how, t_grew, t_another = w('L24', 'how'), w('L24', 'grew'), w('L24', 'another')
t_pred, t_became, t_agentic, t_systems, t_doing, t_jobs = w('L24', 'predicting'), w('L24', 'became'), w('L24', 'agentic'), w('L24', 'systems'), w('L24', 'doing'), w('L24', 'jobs')
t_trace, t_from, t_20, t_today = w('L25', 'trace'), w('L25', 'from'), w('L25', 'twenty'), w('L25', 'today')
t_17e = LINES['L25']['words'][8]['e']
k_r = [[START, [-60, 0, 1.0]], [t_pred-0.2, [0, -12, 1.03], 'out'],   # one slow settle while "in this series" is said, before the stream starts
       [t_agentic, [0, -20, 1.04], 'inout'], [t_trace, [0, -20, 1.04]],   # still while the job cards are written and read
       [t_from-0.2, [-260, 60, 1.12], 'inout'], [t_17e+0.05, [-260, 60, 1.12]],          # hold on the 2017 end while "twenty seventeen" is said
       [t_today+0.08, [260, 60, 1.12], 'inout'],                                          # one pan along the ruler, landing on "today"
       [C_OUT+0.3, [280, 60, 1.14], 'sine']]
LR = [img('ruler', PBOX),
      # one ability grows into another: a continuous stream along the ruler, revealed from 2017 toward today.
      # The loop runs from off-screen left to off-screen right so no token is seen to wrap.
      flock(RUN, t_how-0.1, C_OUT+0.4, 54, 30, 14, 520, loop=True, emit=RUN_L/520, speedVar=0.15, wave=[0.25, 0.5], streak=2,
            tracks={'clip': [[t_how-0.1, [-400, 0, 520, 1200]], [t_another+0.3, [-400, 0, 2600, 1200], 'inout']],
                    'opacity': [[t_how-0.1, 0], [t_how+0.2, 1, 'out'], [t_agentic, 1], [t_agentic+0.6, 0.55, 'inout'], [t_trace, 0.55], [t_trace+0.5, 1, 'inout']]})]
# agents: tokens leave the ruler and work on the three job cards
for k, q in enumerate(J):
    b = bbox(q); t0 = t_agentic + 0.22*k
    start = rul[[2, 5, 8][k]]
    up = [[x, y, 1.0] for x, y in arc(start[:2], [quad_c(q)[0], b[3]-16], 60, n=16, up=True)]
    LR.append(flock(up, t0, t0+1.3, 14, 26, 18, 760, emit=0.5, speedVar=0.25, streak=2, tracks={'opacity': [[t0, 0], [t0+0.1, 1], [t0+1.0, 1], [t0+1.3, 0]]}))
    # the agents work along the card's foot, below the words (no token crosses the text)
    lane = [[b[0]+50, b[3]-12, 0.9], [b[2]-50, b[3]-12, 0.9], [b[2]-50, b[3]-16, 0.9], [b[0]+50, b[3]-16, 0.9], [b[0]+50, b[3]-12, 0.9]]
    LR.append(flock(lane, t0+0.75, C_OUT+0.4, 7, 26, 6, 170, loop=True, emit=2.0, speedVar=0.35, wave=[0.2, 0.6], streak=1,
                    tracks={'opacity': [[t0+0.75, 0], [t0+1.05, 1, 'out'], [t_trace-0.3, 1], [t_trace+0.2, 0.0]]}))
camJ = cam_at(k_r, t_jobs+0.3)
JOBS = [('contract', 'summary'), ('translated', 'notice'), ('two bids', 'compared')]
for k, (l1, l2) in enumerate(JOBS):
    q = J[k]; c = quad_c(q); t0 = t_systems + 0.3*k
    g = f'job {k}'
    LR.append(stext([(x, t0+0.06*i) for i, x in enumerate(l1.split())], (c[0], baseline_for(l1, 64, c[1]-46)), 64, INK, cam=camJ, card=q, on=f'job card {k}', until=t_trace+0.15, fade=(t_trace+0.15, 0.3), note=f'U4 {l1}', group=g))
    LR.append(stext([(l2, t0+0.14)], (c[0], baseline_for(l2, 64, c[1]+30)), 64, INK, cam=camJ, card=q, on=f'job card {k}', until=t_trace+0.15, fade=(t_trace+0.15, 0.3), note=f'U4 {l2}', group=g))
# the years, spoken in L25, under the two ends of the ruler
cam17 = cam_at(k_r, t_20); camTd = cam_at(k_r, t_today+0.1)
LR.append(stext([('2017', t_20)], (rul[0][0], rul[0][1]+96), 64, CREAM, MONO, 500, cam=cam17, shadow=True, until=t_17e+0.05, fade=(t_17e-0.15, 0.2), note='U4 2017'))   # gone before the pan to today moves it
LR.append(stext([('today', t_today+0.1)],   # appears as the pan lands on it
           (rul[-1][0], rul[-1][1]+96), 64, CREAM, MONO, 500, cam=camTd, shadow=True, until=C_OUT, note='U4 today'))
STAGES.append({'type': 'stage', 'name': 'U4 ruler', 'time': [START, C_OUT+0.4], 'tracks': merge({'cam': k_r}, rack_in(T_IN),
               {'opacity': [[C_OUT, 1], [C_OUT+0.3, 0, 'in']], 'blur': [[C_OUT-0.2, 0], [C_OUT+0.3, 16, 'in']]}), 'layers': LR})
for k, q in enumerate(J):
    KEEPOUT.append({'name': f'job card {k}', 'poly': [to_screen(p, camJ) for p in q], 't': [t_agentic, t_trace]})

# ======================= W · back out through the window =======================
wc = WA['win_c'][0]
k_w = [[C_OUT-0.1, [0, 17, 3.6]], [C_CITY-0.2, [0, 17, 1.0], 'quint']]
STAGES.append({'type': 'stage', 'name': 'U4 window', 'time': [C_OUT-0.1, C_CITY+0.35], 'tracks': {'cam': k_w,
               'blur': [[C_OUT-0.1, 14], [C_OUT+0.6, 0, 'quint'], [C_CITY-0.1, 0], [C_CITY+0.35, 14, 'in']],
               'opacity': [[C_OUT-0.1, 0], [C_OUT+0.2, 1, 'out'], [C_CITY, 1], [C_CITY+0.35, 0, 'in']]},
               'layers': [img('win', WBOX)]})

# ======================= City · the whole picture, and the title =======================
k_c = [[C_CITY-0.1, [-260, 40, 2.2]], [145.4, [0, -40, 1.0], 'quint'], [END, [0, -52, 1.03], 'sine']]
STAGES.append({'type': 'stage', 'name': 'U4 city', 'time': [C_CITY-0.1, END], 'tracks': {'cam': k_c,
               'blur': [[C_CITY-0.1, 14], [C_CITY+0.7, 0, 'quint']],
               'opacity': [[C_CITY-0.1, 0], [C_CITY+0.25, 1, 'out'], [END-0.7, 1], [END, 0, 'in']]},
               'layers': [img('city', CBOX), img('city_net', CBOX, blend='lighter', tracks={'opacity': [[C_CITY, 0.5], [144.6, 1.0, 'inout']]})]})
camC = cam_at(k_c, 147.0)
ct, cb = cfilm(CITY['cube_top'][0]), cfilm(CITY['cube_base'][0])
KEEPOUT.append({'name': 'month cube (end)', 'poly': [to_screen(p, camC) for p in [[ct[0]-150, ct[1]-20], [ct[0]+150, ct[1]-20], [cb[0]+150, cb[1]], [cb[0]-150, cb[1]]]], 't': [145.0, END]})

# the promise of the series, one phrase per spoken clause, on a scrim at the bottom
t_und, t_use, t_live = w('L25', 'understanding'), w('L25', 'use'), w('L25', 'live')
TXT.append({'type': 'gradient', 'box': [0, 700, 1920, 380], 'linear': [0, 700, 0, 1080], 'stops': [[0, 'rgba(5,6,10,0)'], [0.4, 'rgba(5,6,10,0.62)'], [1, 'rgba(5,6,10,0.86)']],
            'time': [t_und-0.4, END], 'tracks': {'opacity': [[t_und-0.4, 0], [t_und, 1, 'out'], [END-0.7, 1], [END, 0, 'in']]}})
oP = (144.55, 0.35)
TXT.append(text([('understand', t_und), ('it', w('L25', 17)), ('·', t_use-0.1), ('use', t_use), ('it', w('L25', 21)), ('·', t_live-0.12), ('live', t_live), ('through', w('L25', 'through')), ('it', w('L25', 27))],
                (960, 960), 64, CREAM, SANS, 500, align='center', fade=oP, region=[96, 860, 1824, 1026], note='U4 promise'))
assert [LINES['L25']['words'][i]['w'] for i in (17, 21, 27)] == ['it', 'it', 'it']
# end title
T0 = 145.0; oE = (END-0.7, 0.7)
TXT.append(text([('3.2', T0), ('quadrillion', T0+0.08)], (960, 860), 110, AMBER, SANS, 600, align='center', tier='title', fade=oE, region=[96, 700, 1824, 1026], note='U4 title number'))
TXT.append(text([('tokens', T0+0.16)], (960, 860+0), 110, CREAM, SANS, 600, align='left', tier='title', fade=oE, note='U4 title word') if False else None)
TXT.pop()
TXT.append(text([('tokens', T0+0.16), ('every', T0+0.24), ('month', T0+0.32), ('·', T0+0.4), ('Google', T0+0.48), ('alone', T0+0.56)], (960, 962), 64, CREAM, SANS, 500, align='center', fade=oE, region=[96, 700, 1824, 1026], note='U4 title line 2'))
TXT.append(text([('an', T0+1.2), ('explainer', T0+1.26), ('series', T0+1.32), ('·', T0+1.38), ('part', T0+1.44), ('1', T0+1.5)], (1800, 150), 52, MUTED, SANS, 500, align='right', tier='secondary', fade=oE, region=[1000, 54, 1824, 300], note='U4 series line'))
TXT.append({'type': 'gradient', 'box': [960, 0, 960, 300], 'radial': [1560, 120, 40, 1560, 120, 560], 'stops': [[0, 'rgba(5,6,10,0.6)'], [1, 'rgba(5,6,10,0)']],
            'time': [T0+1.0, END], 'tracks': {'opacity': [[T0+1.0, 0], [T0+1.4, 1, 'out'], [END-0.7, 1], [END, 0, 'in']]}})

root = {'type': 'group', 'children': STAGES + TXT}
write(U, {'unit': U, 'title': 'The road ahead', 'place': 'the 2017 desk with a ruler to today, then the night city', 'duration': round(END-START, 3),
          'start': START, 'assets': assets, 'root': root})
