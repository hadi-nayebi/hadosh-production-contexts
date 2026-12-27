#!/usr/bin/env python3
"""Cut 17 rollout dry run: hash + ffprobe + WAV-header checks only. No encode, no Blender.
Usage: python3 rollout/dryrun_inputs.py inputs-rollout-dryrun.json [out.json]
Checks per unit: every file exists; SHA-256 + bytes; video = 1280x720, 30 fps, frame count == 'frames'
(packet count), audio 48 kHz stereo; mix/bed/effects WAV length == frames*1600 samples (effects list
entries: offset + length fits inside the unit); scene_src exists; plan.json frames/pauses == inputs frames.
Placeholders/TBD are reported as PENDING, not failures."""
import json, sys, hashlib, subprocess, wave, struct
from pathlib import Path

P = Path(__file__).resolve().parents[2]          # projects/section-zero-blender
SPF = 1600

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def wav_frames(p):
    # WAV may be float32 (format 3) or WAVE_FORMAT_EXTENSIBLE; read the header by hand
    with open(p, 'rb') as f:
        d = f.read(12); assert d[:4] == b'RIFF' and d[8:12] == b'WAVE'
        ch = rate = bits = None
        while True:
            hdr = f.read(8)
            if len(hdr) < 8: raise ValueError('no data chunk')
            cid, size = hdr[:4], struct.unpack('<I', hdr[4:])[0]
            if cid == b'fmt ':
                fmt = f.read(size); _, ch, rate, _, _, bits = struct.unpack('<HHIIHH', fmt[:16])
            elif cid == b'data':
                n = size // (ch * bits // 8); return dict(rate=rate, channels=ch, bits=bits, samples=n)
            else:
                f.seek(size + (size & 1), 1)

def probe(p):
    o = subprocess.run(['nice', 'ffprobe', '-v', 'error', '-count_packets', '-show_entries',
                        'stream=codec_type,width,height,r_frame_rate,nb_read_packets,sample_rate,channels',
                        '-of', 'json', str(p)], capture_output=True, text=True, timeout=120)
    return json.loads(o.stdout)['streams']

def pending(v): return isinstance(v, str) and 'TBD' in v

cfg = json.load(open(sys.argv[1] if Path(sys.argv[1]).is_absolute() else Path(__file__).resolve().parents[1] / sys.argv[1]))
plan = json.load(open(P / 'clean-music/logs/plan.json'))['units']
rep = dict(inputs=sys.argv[1], units=[], fails=[], pending=[])
for u in cfg['units']:
    n = u['number']; r = dict(number=n, frames=u['frames'], files={})
    if u.get('placeholder'): rep['pending'].append(f'Unit {n}: placeholder')
    for k in ('video', 'mix', 'bed', 'scene_src', 'effects'):
        v = u.get(k)
        if v is None: continue
        items = [e['wav'] for e in v] if isinstance(v, list) else [v]
        for i, rel in enumerate(items):
            key = k if len(items) == 1 else f'{k}[{i}]'
            if pending(rel) or pending(u.get('frames')):
                r['files'][key] = 'PENDING'; rep['pending'].append(f'Unit {n} {key}: {rel}'); continue
            p = P / rel
            if not p.is_file():
                r['files'][key] = 'MISSING'; rep['fails'].append(f'Unit {n} {key} missing: {rel}'); continue
            e = dict(path=rel, bytes=p.stat().st_size, sha256=sha(p))
            if k == 'video':
                st = probe(p); vs = [s for s in st if s['codec_type'] == 'video'][0]
                aus = [s for s in st if s['codec_type'] == 'audio']
                e.update(width=vs['width'], height=vs['height'], fps=vs['r_frame_rate'], packets=int(vs['nb_read_packets']),
                         audio=[dict(rate=a.get('sample_rate'), ch=a.get('channels')) for a in aus])
                if (vs['width'], vs['height'], vs['r_frame_rate']) != (1280, 720, '30/1'): rep['fails'].append(f'Unit {n} video format {vs}')
                if e['packets'] != u['frames']: rep['fails'].append(f"Unit {n} video {e['packets']} frames != {u['frames']}")
            elif k in ('mix', 'bed', 'effects'):
                w = wav_frames(p); e.update(w)
                if (w['rate'], w['channels']) != (48000, 2): rep['fails'].append(f'Unit {n} {key} not 48k stereo: {w}')
                if isinstance(v, list):
                    end = v[i]['sample_offset'] + w['samples']
                    e['ends_at_sample'] = end
                    if end > u['frames'] * SPF: rep['fails'].append(f'Unit {n} {key} runs past unit end')
                elif w['samples'] != u['frames'] * SPF:
                    rep['fails'].append(f"Unit {n} {key} {w['samples']} samples != {u['frames']}*{SPF}")
            r['files'][key] = e
    if u.get('pause_map') == 'plan' and not pending(u.get('frames')):
        pf = plan[str(n)]['frames']; r['plan_frames'] = pf
        if pf != u['frames']: rep['fails'].append(f'Unit {n}: plan.json frames {pf} != inputs {u["frames"]}')
    rep['units'].append(r)
tot = [u['frames'] for u in cfg['units'] if isinstance(u['frames'], int)]
rep['film_frames'] = sum(tot); rep['film_seconds'] = round(sum(tot) / 30, 3)
rep['result'] = 'FAIL' if rep['fails'] else ('PASS (with pending placeholders)' if rep['pending'] else 'PASS')
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name('dryrun-report.json')
json.dump(rep, open(out, 'w'), indent=1)
print(rep['result'], 'film', rep['film_frames'], 'frames', rep['film_seconds'], 's')
for f in rep['fails']: print('FAIL', f)
for f in rep['pending']: print('PENDING', f)
