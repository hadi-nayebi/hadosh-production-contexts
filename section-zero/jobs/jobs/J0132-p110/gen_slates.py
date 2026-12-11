#!/usr/bin/env python3
"""P110 (B): rough moving slates for every beat after B035 whose stretch has no built picture yet.
Writes ONE fragment, system/scenes/section-zero/slates.json (nodes/slates, tracks, assets, audio_runs/slate-voice),
typeset card PNGs under assets/slates/, and hooks it into the root (top layer + audio include). Re-runnable:
it skips any stretch fragment that has real nodes, so it can be re-run after a stretch build lands
(or use tools/slate_drop.py)."""
import json, math, pathlib, sys, hashlib, shutil
from PIL import Image, ImageDraw, ImageFont
WT = pathlib.Path(sys.argv[1]); SC = WT / 'system/scenes'; FR = SC / 'section-zero'
ROOT = SC / 'section-zero-b001-035.final.json'
J0084 = pathlib.Path(__file__).resolve().parents[1] / 'J0084-voice-ravi-full'
J0107 = pathlib.Path(__file__).resolve().parents[1] / 'J0107-voice-timeline/timeline.json'
FONT = '/usr/share/fonts/truetype/noto/NotoSans-'
F_TITLE = ImageFont.truetype(FONT + 'SemiBold.ttf', 48)
F_TEXT = ImageFont.truetype(FONT + 'Regular.ttf', 48)
F_TAG = ImageFont.truetype(FONT + 'SemiBold.ttf', 48)
PANEL = (31, 24, 18, 232); TITLE = (240, 194, 116); TEXT = (246, 237, 220); TAG = (214, 196, 168)
ADIR = SC / 'assets/slates'; ADIR.mkdir(parents=True, exist_ok=True)
FADE = 0.35
W_PANEL = 1200

def wrap(txt, font, width, d):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def card(bid, title, narration):
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    pad = 44; inner = W_PANEL - 2 * pad
    tl = wrap(f'Beat {bid[1:].lstrip("0")} \u00b7 {title}', F_TITLE, inner - 0, tmp)
    nl = wrap(narration, F_TEXT, inner, tmp)
    h = pad + 64 + 10 + len(tl) * 64 + 14 + len(nl) * 64 + pad
    im = Image.new('RGBA', (W_PANEL, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_PANEL - 1, h - 1], radius=22, fill=PANEL)
    y = pad - 6
    d.text((pad, y), 'ROUGH \u2014 PICTURE COMING', font=F_TAG, fill=TAG); y += 64 + 10
    for l in tl: d.text((pad, y), l, font=F_TITLE, fill=TITLE); y += 64
    y += 14
    for l in nl: d.text((pad, y), l, font=F_TEXT, fill=TEXT); y += 64
    out = ADIR / f'slate-{bid}.png'; im.save(out, optimize=True)
    return out, h

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def main():
    root = json.loads(ROOT.read_text())
    frags = {}
    for f in sorted(FR.glob('b*.json')):
        frags[f.stem] = json.loads(f.read_text())
    beats = []
    for stem, d in frags.items():
        if d.get('nodes'): continue                     # stretch built: no slate
        for b in d.get('beats', []):
            if b['start'] < 240.1 or b['end'] - b['start'] < 1e-6: continue
            beats.append((stem, b))
    beats.sort(key=lambda x: x[1]['start'])
    # J0167: the slates sit under the root film clock, so node times are FILM-LOCAL. Beat windows are scene (voice) time;
    # past the clock's last key local = T - OFF (player mapClock), so every time below is shifted by OFF.
    ck = root['root'].get('clock'); OFF = (ck[-1][0] - ck[-1][1]) if ck else 0.0
    L_ = lambda t: round(t - OFF, 6)
    t0 = L_(beats[0][1]['start']); t1 = L_(beats[-1][1]['end'])
    # one continuous drift for the back plate (no still > 3 s, no stop-start): sines sampled every 0.5 s, linear between
    def keys(fn):
        out, t = [], t0 - 1
        while t <= t1 + 2: out.append([round(t, 3), round(fn(t), 3), 'linear']); t += 0.5
        return out
    tracks = {'slate-drift-x': keys(lambda t: 26 * math.sin(2 * math.pi * t / 23.0)),
              'slate-drift-y': keys(lambda t: 9 * math.sin(2 * math.pi * t / 31.0 + 1.1)),
              'slate-drift-scale': keys(lambda t: 1.075 + 0.03 * math.sin(2 * math.pi * t / 41.0 + 0.4))}
    # built stretches' film groups (film-local cue times): a slate must end before the next built picture starts
    starts = []
    for stem, d in frags.items():
        if not d.get('nodes'): continue
        cues = d.get('cues') or {}
        for v in (d['nodes'].values() if isinstance(d['nodes'], dict) else [d['nodes']]):
            for g in v:
                t = (g.get('time') or [None])[0]; t = cues.get(t, t) if isinstance(t, str) else t
                if isinstance(t, (int, float)): starts.append(t)
    assets, kids = {}, []
    for stem, b in beats:
        bid = b['id']; out, h = card(bid, b.get('title', ''), b['written']['narration'])
        aid = f'slate-card-{bid.lower()}'
        assets[aid] = {'src': f'assets/slates/{out.name}', 'sha256': sha(out),
                       'note': f'P110 rough slate card for {bid} (typeset NotoSans, panel #1F1812 at 91%, text cream/amber, 48 px (cap ~34 px at 720p, STANDARDS §6); times film-local under root clock; replaced when stretch {stem} is built).'}
        s, e = L_(b['start']), L_(b['end'])
        e = min([e] + [t + 0.5 for t in starts if s < t < e + FADE])   # +0.5: built stretches fade their bg in over 0.5 s from their start (J0182)   # cut at the beat end, or earlier where a built stretch's picture begins
        y = max(20, round((720 - h) / 2))
        kids.append({'id': f'slate-{bid}', 'type': 'group', 'time': [s, e], 'stretch': stem,
                     'why': f'Rough placeholder so the whole film plays: {bid} has narration but its picture is not built yet (stretch {stem}). Remove with tools/slate_drop.py {stem} when that build lands.',
                     'children': [
                         {'id': f'slate-{bid}-plate', 'type': 'image', 'asset': 'room', 'box': [0, 0, 1280, 720], 'origin': [0.5, 0.5],
                          'tracks': {'x': {'use': 'slate-drift-x'}, 'y': {'use': 'slate-drift-y'}, 'scale': {'use': 'slate-drift-scale'}}},
                         {'id': f'slate-{bid}-card', 'type': 'image', 'asset': aid, 'box': [round((1280 - W_PANEL) / 2), y, W_PANEL, h],
                          'tracks': {'opacity': [[s, 0, 'smooth'], [s + FADE, 1, 'smooth'], [e - FADE, 1, 'smooth'], [e, 0, 'smooth']]}}]})
    # voice for slate beats that have no clip yet (B036-B045: builders P069/P070 not merged)
    have = set()
    for stem, d in frags.items():
        for run in (d.get('audio_runs') or {}).values():
            for c in run: have.add(c.get('id'))
    tl = json.loads(J0107.read_text()); man = {l['id']: l for l in json.load(open(J0084 / 'MANIFEST.json'))['lines']}
    clips = []
    beat_ids = {b['id'] for _, b in beats}
    for L in tl['locked']:
        bid = L['id']
        if bid not in beat_ids or not L.get('suggested_line') or bid.startswith('B082'): continue   # B082a-d: P086-V082 inserts time + places them
        if f'voice-{bid.lower()}' in have: continue
        src = J0084 / 'wav' / L['take']; dst = SC / 'assets/audio/voice/placeholder-ravi' / L['take']
        if not dst.exists(): shutil.copyfile(src, dst)
        aid = f'slate-ravi-{bid.lower()}'
        assets[aid] = {'src': f'assets/audio/voice/placeholder-ravi/{L["take"]}', 'sha256': sha(dst),
                       'note': f'Ravi TTS take (not Hadi\'s voice) for {bid}: "{man[bid]["text"]}" {L["duration"]:.3f} s. P064/J0084; placed by P110 at P068/J0107 suggested position; drop when stretch build places its own voice.'}
        clips.append({'id': f'slate-voice-{bid.lower()}', 'asset': aid, 'time': [L['suggested_line'][0], round(L['suggested_line'][0] + L['duration'], 3)],
                      'gain': tl.get('gain', 0.861), 'voices': {'hadi': None, 'ravi': aid, 'previous': None}})
    frag = {'_readme': ['P110 rough slates (2026-12-11, Hadi 05:06: the live film must play to the end). One group per unbuilt beat after B035: the workshop back plate drifting continuously + a typeset card (beat title + narration, tag "rough \u2014 picture coming").',
                        'Top layer of the film, so it covers the B035 stage. When a stretch build lands, run tools/slate_drop.py <stretch> (removes that stretch\u2019s slate groups and slate voice); the validator errors if a built stretch still has slates.'],
            'nodes': {'slates': [{'id': 'slates', 'type': 'group', 'time': [t0, 1e9], 'children': kids}]},
            'tracks': tracks, 'assets': assets, 'audio_runs': {'slate-voice': clips}}
    (FR / 'slates.json').write_text(json.dumps(frag, ensure_ascii=False, indent=1) + '\n')
    # root hooks (idempotent)
    film = root['root']; inc = {'$include': 'section-zero/slates.json#/nodes/slates'}
    if inc not in film['children']: film['children'].append(inc)
    ainc = {'$include': 'section-zero/slates.json#/audio_runs/slate-voice'}
    if ainc not in root['audio']: root['audio'].append(ainc)
    for key, ref in (('assets', 'section-zero/slates.json#/assets'), ('tracks', 'section-zero/slates.json#/tracks')):
        cur = root[key].get('$include', [])
        cur = cur if isinstance(cur, list) else [cur]
        if ref not in cur: root[key]['$include'] = cur + [ref]
    print('beats', len(kids), 'from', t0, 'to', t1, 'voice clips', len(clips))
    ROOT.write_text(json.dumps(root, ensure_ascii=False, indent=1) + ('\n' if ROOT.read_text().endswith('\n') else ''))

main()
