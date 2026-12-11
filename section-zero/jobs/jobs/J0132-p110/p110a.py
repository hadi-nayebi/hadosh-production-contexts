#!/usr/bin/env python3
"""P110 (A): give every live voice line outside B011-B031 a real Ravi take, so "Ravi only" plays Ravi.
JSON + assets only. Clip asset/time untouched (mixed mode stays byte-identical), except B033-01 whose
only take IS Ravi's (it was wrongly declared as hadi)."""
import json, hashlib, subprocess, pathlib, sys
WT = pathlib.Path(sys.argv[1]); SC = WT / 'system/scenes'; FR = SC / 'section-zero'
SRC = pathlib.Path(__file__).resolve().parents[1] / 'J0084-voice-ravi-full'
man = {l['id']: l for l in json.load(open(SRC / 'MANIFEST.json'))['lines']}
DST = 'assets/audio/voice/placeholder-ravi/'
# clip id -> manifest line id
MAP = {'voice-01': 'B001', 'voice-02': 'B002', 'voice-03': 'B003', 'voice-04': 'B004', 'voice-05': 'B005',
       'voice-006': 'B006', 'voice-07': 'B007', 'voice-08': 'B008', 'voice-09': 'B009', 'voice-10': 'B010',
       'voice-b032-01': 'B032-01', 'voice-b032-02': 'B032-02', 'voice-b032-03': 'B032-03',
       'voice-b032-04': 'B032-04', 'voice-b032-05': 'B032-05', 'voice-b033-02': 'B033-02',
       'voice-033b': 'B033b', 'voice-034': 'B034', 'voice-035': 'B035'}

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

log = []
for fn in sorted(FR.glob('*.json')):
    raw = open(fn).read(); d = json.loads(raw); changed = False
    for run in (d.get('audio_runs') or {}).values():
        for c in run:
            if not isinstance(c, dict): continue
            cid = c.get('id'); v = c.get('voices')
            if cid == 'voice-b033-01' and v and v.get('hadi') == c['asset'] and 'ravi' in c['asset']:
                c['voices'] = {'hadi': None, 'ravi': c['asset'], 'previous': None}; changed = True
                log.append((cid, 'hadi->ravi (only take is Ravi)')); continue
            if cid in MAP and v is not None and v.get('ravi') is None:
                L = man[MAP[cid]]; src = SRC / 'wav' / L['file']
                win = c['time'][1] - c['time'][0]
                name = f"{MAP[cid]}_ravi.wav"; out = SC / DST / name; out.parent.mkdir(parents=True, exist_ok=True)
                dsrc = dur(src)
                if dsrc < win * 0.97:   # VOICE_MODES §2: pad with silence to the slot, never stretch
                    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', f'apad=whole_dur={win:.4f}',
                                           '-c:a', 'pcm_s24le', '-ar', '48000', '-ac', '1', str(out)])
                else:
                    out.write_bytes(src.read_bytes())
                aid = 'ravi-' + MAP[cid].lower()
                d.setdefault('assets', {})[aid] = {'src': DST + name, 'sha256': sha(out),
                    'note': f"Ravi TTS take (not Hadi's voice) for {MAP[cid]}: \"{L['text']}\" {dur(out):.3f} s"
                            f" (take {dsrc:.3f} s{', silence-padded to slot' if dsrc < win*0.97 else ''}). P064/J0084 MANIFEST; placed by P110/J0132 for Ravi-only mode."}
                v['ravi'] = aid; changed = True
                log.append((cid, aid, round(win, 3), round(dsrc, 3), round(dur(out), 3)))
            # P068 plain Ravi clips (B036+): declare voices so both modes are explicit
            if v is None and isinstance(c.get('asset'), str) and c['asset'].startswith('ravi-'):
                c['voices'] = {'hadi': None, 'ravi': c['asset'], 'previous': None}; changed = True
                log.append((cid, 'declared ravi-only', c['asset']))
    if changed:
        txt = json.dumps(d, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else '')
        open(fn, 'w').write(txt)
for l in log: print(fn.name if False else '', *l)
print(len(log), 'edits')
