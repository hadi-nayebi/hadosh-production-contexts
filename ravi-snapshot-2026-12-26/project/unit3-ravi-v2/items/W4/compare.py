import json, sys
b = json.load(open(sys.argv[1])); a = json.load(open(sys.argv[2]))
AM = (0.922, 0.521, 0.125); P = 0.36
res = {}
res['existing_fcurves_changed'] = [k for k in b['fc'] if a['fc'].get(k) != b['fc'][k]]
res['added_actions'] = sorted({k.split('|')[0] for k in a['fc'] if k not in b['fc']})
res['slot_changes'] = {o: [b['slots'][o], a['slots'][o]] for o in a['slots'] if b['slots'].get(o) != a['slots'][o]}
res['materials'] = [b['n_mats'], a['n_mats']]; res['actions'] = [b['n_actions'], a['n_actions']]
# shafts and pins evaluate identically
res['shafts_pins_identical'] = all(a['ev'][o] == b['ev'][o] for o in ['Shaft | canoe','Shaft | hovercraft','Porcelain pin.074','Porcelain pin.086'])
for o in ['Arrowhead.005', 'Arrowhead.011']:
    sf = {}; body_same = True; strength_same = True; alpha_same = True; err = 0
    for f in map(str, range(2880, 2971)):
        A, B = a['ev'][o][f], b['ev'][o][f]
        body_same &= A['body'] == B['body']; strength_same &= A['strength'] == B['strength']
        alpha_same &= abs(A['bounce'][3] - B['bounce'][3]) < 1e-7
        # extra emission per channel = 0.36*(new-old); infer s from each channel and check they agree (pure amber)
        ss = [P*(A['bounce'][i]-B['bounce'][i])/AM[i] for i in range(3)]
        err = max(err, max(ss)-min(ss)); sf[int(f)] = round(sum(ss)/3, 4)
    vals = list(sf.values()); nz = [f for f, v in sf.items() if abs(v) > 1e-5]
    # blink: after peak, drops to 0 then rises again within 15 f
    blink = any(sf[f] < 1e-5 and any(sf[g] > 1e-5 for g in range(f+1, min(f+16, 2971))) for f in range(2914, 2955))
    res[o] = {'s_at': {k: sf[k] for k in [2905, 2906, 2907, 2910, 2913, 2916, 2919, 2923, 2925, 2927, 2928, 2944, 2950]},
              'nonzero_frames': [min(nz), max(nz)] if nz else None, 'max': max(vals), 'min': min(vals),
              'overshoot': max(vals) > 1.0 + 1e-4 or min(vals) < -1e-4, 'blink': blink, 'pure_amber_max_channel_spread': round(err, 6),
              'body_identical': body_same, 'strength_identical': strength_same, 'alpha_identical': alpha_same,
              'ramp_2923_2944_outside_glow_identical': all(a['ev'][o][str(f)]['bounce'] == b['ev'][o][str(f)]['bounce'] for f in range(2928, 2971)),
              'raster_emit_peak_2913': [round(P*x, 4) for x in a['ev'][o]['2913']['bounce'][:3]]}
print(json.dumps(res, indent=1))
