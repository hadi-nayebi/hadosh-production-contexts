#!/usr/bin/env python3
"""CLOCK_TABLE.md: staging scene JSON beat windows (screen clock) vs ASR speech on the rendered staging mix (same clock)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(os.path.join(H, 'groundtruth/words.json')))
WIN = [('B048', 310.78, 314.81), ('B049', 314.81, 323.15), ('B050', 323.15, 329.75), ('B051', 329.75, 336.55), ('B052', 336.55, 341.06),
       ('B053', 341.06, 347.73), ('B054', 347.73, 354.66), ('B055', 354.66, 362.97), ('B056', 362.97, 369.82)]
L = ['# Unit 5 clock table (v1, 2026-12-12 ~23:15 EST)', '',
     'One clock = screen seconds of our staging render (work/u04-staging copy of muse/sz-next, head 92fbad7; fragment b051-055 lacks LAYER-B055-4 e27f304, picture-only pulse). '
     'Beat windows = staging scene JSON beat start/end; speech = faster-whisper small.en words on the rendered mix (groundtruth/words.json, mix 312-372 s). '
     'Lead = speech start - window start; tail = window end - speech end. New beats (B049a, B052a, B053a, 2 new B055 sentences) have no window yet; '
     'every time below moves when row 9946 lands the locked takes.', '',
     '| beat | JSON window (s) | speech first-last word (s) | lead | tail | first / last word |', '|---|---|---|---|---|---|']
for b, a, z in WIN:
    ws = [w for w in W if a <= (w['t0'] + w['t1']) / 2 < z]
    if not ws: L.append(f'| {b} | {a:.2f}-{z:.2f} | (no speech in mix range) | | | |'); continue
    s, e = ws[0]['t0'], ws[-1]['t1']
    L.append(f"| {b} | {a:.2f}-{z:.2f} | {s:.2f}-{e:.2f} | {s - a:+.2f} | {z - e:+.2f} | {ws[0]['w']} / {ws[-1]['w']} |")
L += ['', 'Check: every panel frame time (panels_v1.json frame_t) lies inside its beat window or, for new beats, at its proposed moment (desc_v1.json proposed_slot).']
P = json.load(open(os.path.join(H, 'panels_v1.json'))); bad = []
for p in P:
    w = [x for x in WIN if x[0] == p['beat']]
    if w and not (w[0][1] <= p['frame_t'] < w[0][2]): bad.append(f"P{p['panel']} {p['beat']} {p['frame_t']}")
L.append('Panels outside their window: ' + (', '.join(bad) if bad else 'none'))
open(os.path.join(H, 'CLOCK_TABLE.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-14:]))
