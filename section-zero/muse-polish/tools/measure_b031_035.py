#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): gather every number measured on the review cut for
Beats 031-035 into tools/data_b031_035_measured.json. Frames at 30 fps (frame N = N/30 s).
The per-element measurements were made by the small scripts in tools/b031_035_measure/ (run in polish/scratch-b7
on cut frames 5790-7149 decoded from review-cut-2e35928.mp4):
  m1.py  chip opacities (least squares between a frame before and frame 6520)      -> m/chip_opacity_a.json
  m6.py  pins, old-layer fade, label step, capsule draws/fades, flash, glazes, guides, ring pulses -> m/m6.json
  m5.py  the print's rectangle per frame (largest changed region vs. frame 6258/6600) -> m/print_cc.json
  m7.py  label glide and the speedboat chip's slide (template tracking)             -> m/m7.json
  ev.py  frame-to-frame change boxes (event times; e.g. the canoe capsule's growing tip) -> m/events.txt
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
S7 = ROOT.parent.parent.parent / 'scratch-b7'
J = lambda p: json.loads((S7 / p).read_text())
ch = J('m/chip_opacity_a.json'); m6 = J('m/m6.json'); m7 = J('m/m7.json'); pc = J('m/print_cc.json')
clamp = lambda v: max(0.0, min(1.0, v))
def norm(series, f0, f1, ref):
    return [[f, round(clamp(a / ref), 3)] for f, a in series if f0 <= f <= f1]
D = {'_about': 'Beats 031-035 measured on review-cut-2e35928.mp4; see measure_b031_035.py for the scripts.',
     'origin': [687.95, 489.2], 'pins': m6['pins']}
# --- B031 lead-in: the ceramic boats, thick arrows and rings fade while the chip map fades in (5812-5840)
D['crossfade'] = [[f, round(clamp(a), 3)] for f, a in m6['old_galleon'] if f <= 5840] + [[5841, 1.0]]
# --- the half-plane names return to full strength on one frame and glide to their new places
D['labels_full_frame'] = 5813
D['label_glide'] = {k: [[f, x, y] for f, x, y, s in m7[k] if 5812 <= f <= 5839] for k in ('label-longer-history', 'label-more-recent')}
# --- the seven new chips (and their rays/leaders/pins) fade in one by one
late = {'coracle': (5843, 5853), 'longship': (5853, 5862), 'trireme': (5862, 5872), 'carrack': (5870, 5880),
        'speedboat': (5881, 5890), 'houseboat': (5889, 5899), 'hovercraft': (5899, 5909)}
D['chip_in'] = {}
for k, (f0, f1) in late.items():
    s = ch[k]; ref = max(a for f, a in s if f1 <= f <= f1 + 8)
    D['chip_in'][k] = norm(s, f0, f1, ref)
# --- capsule highlights (B032): draws (fraction of origin->pin), fades
ev = {}
for line in (S7 / 'm/events.txt').read_text().split('\n'):
    if line.strip():
        f, n, x0, y0, x1, y1 = map(int, line.split()); ev[f] = (x0, y0, x1, y1)
O = D['origin']; cn = m6['pins']['canoe']
L = O[0] - (cn[0] - 4)
can1 = [[5912, 0.0]] + [[f, round(clamp((O[0] - ev[f][0]) / L), 3)] for f in range(5913, 5926) if f in ev and f != 5916] + [[5926, 1.0]]
D['cap_draw'] = {'canoe1': can1,
                 'kayak1': [[f, e] for f, e, m in m6['cap_kayak1'] if 5932 <= f <= 5945],
                 'canoe2': [[f, e] for f, e, m in m6['cap_canoe2'] if 6086 <= f <= 6098],
                 'hover': [[f, e] for f, e, m in m6['cap_hover'] if 6104 <= f <= 6116]}
D['cap_fade1'] = [[f, round(clamp(1 - a), 3)] for f, a in m6['cap_fade1_canoe'] if 6046 <= f <= 6066]
D['cap_fade1_kayak_tail'] = {'hold': 0.13, 'hold_until': 6080, 'gone': 6092, '_about': 'the kayak capsule leaves a faint trace (median 0.13 on its line, m3.py) until ~6080, gone by 6092'}
D['cap_fade2'] = [[f, round(clamp(1 - a), 3)] for f, a in m6['cap_fade2_canoe'] if 6241 <= f <= 6257]
# --- B033 snapshot: white flash (per-frame mix toward white, fitted on rows 690-719 outside the print)
D['flash'] = {'rgb': [255, 252, 246], 'alpha': [[6259, 0], [6260, 0.88], [6261, 0.916], [6262, 0.861], [6263, 0.735], [6264, 0.615], [6265, 0.474],
              [6266, 0.352], [6267, 0.247], [6268, 0.163], [6269, 0.095], [6270, 0.046], [6271, 0.021], [6272, 0.004], [6273, 0]]}
# the print: content = the picture inside [86,145,1134,532] at 6258; outer frame 3 px on screen
D['print'] = {'src_rect': [86, 145, 1134, 532], 'border_px': 3, 'first_frame': 6260,
              'boxes': [[6260, 83, 142, 1140, 538]] + [[int(f)] + pc[f][:4] for f in map(str, range(6268, 6296))],
              'exit': [[6555, 20, 14]] + [[f, 20, pc[str(f)][1] + pc[str(f)][3] - 107] for f in range(6557, 6576)] + [[6576, 20, -110]],
              'gone_frame': 6577, 'tone': [[1.0731, -0.0365], [1.0396, -0.0155], [1.0606, -0.0223]],
              '_tone_about': 'per-channel gain/offset (R,G,B; offset in 0..1) so the print matches the cut: mean/std matched on the print (frame 6400, then refined on 6280/6290/6400 after the snapshot was re-made, scratch-b7)'}
# --- B034 glazes and coloured rays
D['glaze_house'] = norm(m6['house_teal'], 6540, 6552, 1.0) + [[6553, 1.0]]
D['glaze_speed'] = norm(m6['speed_amber'], 6558, 6575, 0.94) + [[6576, 1.0]]
house_draw = {6556: 708, 6557: 716, 6558: 720, 6559: 728, 6560: 736, 6561: 744, 6562: 752, 6563: 756, 6564: 764, 6565: 772, 6566: 772, 6567: 784, 6568: 788}
hp = m6['pins']['houseboat']
D['ray_house_draw'] = [[6555, 0.0]] + [[f, round(clamp((x - O[0]) / (hp[0] + 6 - O[0])), 3)] for f, x in house_draw.items()] + [[6569, 1.0]]
D['chevron_house'] = [6578, 6594]
D['ray_speed_draw'] = [[6580, 0.0], [6590, 1.0]]
D['ring_speed_in'] = [[6592, 0.0], [6594, 1.0]]
D['chevron_speed'] = [6596, 6614]
D['halo_fade'] = [[f, round(clamp(1 - a / 0.96), 3)] for f, a in m6['rings_fade'] if 6650 <= f <= 6668] + [[6669, 0.0]]
# --- B035 guides and ring pulses
D['guides'] = {'vertical_in': [[f, round(clamp(a), 3)] for f, a in m6['guides'] if 6778 <= f <= 6788],
               'horizontal_in': [[f, round(clamp(a), 3)] for f, a in m6['guide_h'] if 6795 <= f <= 6799],
               'out': [[f, round(clamp(a), 3)] for f, a in m6['guide_h'] if 6818 <= f <= 6827],
               'v': [[762, 494, 762, 567], [783, 494, 783, 569]], 'h': [694, 569, 785, 569]}
rs = [[f, round(clamp(a), 3)] for f, a in m6['ring_speed'] if 6775 <= f <= 6862]
D['ring_speed_pulse'] = rs
D['speed_slide'] = [[f, x, y] for f, x, y, s in m7['speed_chip'] if 7005 <= f <= 7127]
D['speed_chip_home'] = [558, 531]
D['speed_pin_from_chip'] = [m6['pins']['speedboat'][0] - 558, m6['pins']['speedboat'][1] - 531]
(ROOT / 'tools' / 'data_b031_035_measured.json').write_text(json.dumps(D, indent=1))
print('ok', list(D))
