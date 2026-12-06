#!/usr/bin/env python3
"""Pre-render and pre-delivery check of everything the film is compiled from: the compiler, the JSON, the assets.
Nothing is rendered for delivery, and nothing is sent to Hadi, unless this passes (R4).

    python3 tools/preflight.py [--stems DIR]     # --stems: also check effect levels against the narration in a mix
    python3 tools/preflight.py --stems DIR --audit [STEP]   # delivery check: also the whole-film picture audit (R2)

Fails when:
  - a unit in video.json is a retired round-2 file (plan/retired.json);
  - any referenced image, sound or font is missing, is still a placeholder (assets-placeholders.json), or is a file
    that was rejected (plan/rejected.json, by SHA-256);
  - a narration line plays from the old master although an approved retake exists (assets/audio/narration/<id>.wav);
  - a locked item changed (plan/locked/*.json: the builders' and renderer's own guards are run);
  - tools/validate.mjs reports an error;
  - with --stems: any effect rises within 16 dB of the narration (Hadi, 2026-11-29: effects at half volume or less);
  - with --stems: any effect sounds over a black screen (STANDARDS A10, Hadi S9; tools/fx_black.mjs).
  - with --audit: tools/audit.mjs --contrast fails anywhere in the film (T1-T6, L1-L3, I3, I13; default step 0.25 s), or
    tools/cut_colour.py fails a same-light unit join (I14, video.json qa.sameLightJoins).
    Gate 4l (2026-11-30): a film was declared final with Unit 2 failing T1, T5, L2 and I13, because nothing in the
    delivery checks ran the picture audit. Only a run with --stems and --audit is a delivery check; without both it
    says so.
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np, wave

root = Path(__file__).resolve().parent.parent
video = json.loads((root / 'video.json').read_text())
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fails, notes = [], []
retired = json.loads((root / 'plan/retired.json').read_text()) if (root / 'plan/retired.json').exists() else {'units': []}
rejected = json.loads((root / 'plan/rejected.json').read_text()) if (root / 'plan/rejected.json').exists() else {'files': []}
rej_sha = {r['sha256']: r for r in rejected['files']}
man = json.loads((root / 'assets-placeholders.json').read_text())
ph_sha = {v['sha'] for v in man.values() if v.get('sha')}
retakes = {p.stem for p in (root / 'assets/audio/narration').glob('*.wav') if p.stem != 'master'}

def check_file(p, what):
    if not p.exists(): fails.append(f'missing {what}: {p.relative_to(root)}'); return
    h = sha(p)
    if h in ph_sha: fails.append(f'placeholder still in use: {p.relative_to(root)} ({what})')
    if h in rej_sha: fails.append(f'rejected file in use: {p.relative_to(root)} ({rej_sha[h]["why"]})')

for u in video['units']:
    src = root / u['src']
    if u['src'] in retired['units']: fails.append(f'retired round-2 unit in the film: {u["src"]}')
    U = json.loads(src.read_text()); base = src.parent
    for k, a in U.get('assets', {}).items():
        if a.get('kind') in ('copy',): continue
        check_file((base / a['src']).resolve(), f'{u["id"]} asset {k}')
    for c in U.get('audio', []):
        p = (base / c['asset']).resolve(); check_file(p, f'{u["id"]} audio {c["id"]}')
        if p.name == 'master.wav' and c['id'] in retakes: fails.append(f'{u["id"]}: {c["id"]} plays the old master; the approved retake is assets/audio/narration/{c["id"]}.wav')
for k, f in video.get('fonts', {}).items(): check_file(root / f if not isinstance(f, dict) else root / f['src'], f'font {k}')

# locks: the guards live in the builder and the renderer; run them
for cmd in (['python3', 'plan/build/build_u1.py'], ['python3', 'tools/synth_audio.py', 'units/01-scale/radio.json']):
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if r.returncode: fails.append(f'lock or build check failed: {" ".join(cmd)}: {(r.stderr or r.stdout).strip().splitlines()[-1]}')
r = subprocess.run(['node', 'tools/validate.mjs'], cwd=root, capture_output=True, text=True)
last = (r.stdout.strip().splitlines() or [''])[-1]
if not last.startswith('0 error'): fails.append(f'validate.mjs: {last}')
notes.append(f'validate.mjs: {last}')

if '--stems' in sys.argv:
    d = Path(sys.argv[sys.argv.index('--stems') + 1])
    def rd(p):
        with wave.open(str(p)) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int32).astype(float) / 2147483648, w.getframerate()
    (f, sr), (v, _) = rd(d / 'fx.wav'), rd(d / 'voice.wav'); L = int(0.4 * sr)
    st = lambda x: 10 * np.log10(np.maximum((np.cumsum(np.r_[0, x * x])[L:] - np.cumsum(np.r_[0, x * x])[:-L]) / L, 1e-12))
    sf, sv = st(f), st(v); ref = np.percentile(sv[sv > -50], 90); worst = sf.max() - ref
    notes.append(f'loudest effect: {worst:+.1f} dB re narration (limit -16)')
    if worst > -16: fails.append(f'an effect at {np.argmax(sf) / sr:.2f} s is only {-worst:.1f} dB under the narration (limit 16)')
    # S9 / A10: no effect over a black screen (tools/fx_black.mjs draws the frame wherever the fx stem sounds)
    r = subprocess.run(['node', 'tools/fx_black.mjs', '--stems', str(d.resolve())], cwd=root, capture_output=True, text=True)
    out = r.stdout.strip().splitlines(); notes.append('fx_black.mjs: ' + (out[-1] if out else (r.stderr.strip().splitlines() or ['no output'])[-1]) + ''.join(' (' + l.split(': ', 1)[1] + ')' for l in out if l.startswith('A10 ')))
    if r.returncode: fails.append('effects over a black screen (A10): ' + ('; '.join(l.strip() for l in out if 'FAIL ' in l) or r.stderr.strip() or 'fx_black.mjs failed'))

if '--audit' in sys.argv:
    i = sys.argv.index('--audit'); step = sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('-') else '0.25'
    r = subprocess.run(['node', 'tools/audit.mjs', '--step', step, '--contrast'], cwd=root, capture_output=True, text=True)
    out = [l for l in r.stdout.strip().splitlines() if l.strip()]
    (root / 'build').mkdir(exist_ok=True); (root / 'build/preflight-audit.txt').write_text(r.stdout + r.stderr)   # every finding, for the gate
    notes.append('audit findings: build/preflight-audit.txt')
    summ = next((l for l in reversed(out) if 'samples' in l), (out or (r.stderr.strip().splitlines() or ['no output']))[-1])
    notes.append(f'audit.mjs --step {step} --contrast: {summ.strip()}')
    if r.returncode: fails.append(f'picture audit (R2): {summ.strip()}; first: ' + '; '.join(' '.join(l.split()) for l in out[:5]))
    # I14: the colour step across every same-light unit join (video.json qa.sameLightJoins; tools/cut_colour.py)
    r = subprocess.run([sys.executable, 'tools/cut_colour.py', '--out', str(root / 'build/cut-colour')], cwd=root, capture_output=True, text=True)
    out = r.stdout.strip().splitlines(); (root / 'build/preflight-cut-colour.txt').write_text(r.stdout + r.stderr)
    notes.append('cut_colour.py: ' + (out[-1] if out else 'no output') + ' (build/preflight-cut-colour.txt)')
    if r.returncode: fails.append('colour step across a same-light join (I14): ' + ('; '.join(' '.join(l.split()) for l in out if (l.rstrip().endswith('FAIL') and not l.startswith('I14')) or l.startswith('not a join')) or r.stderr.strip()[-300:]))
delivery = '--stems' in sys.argv and '--audit' in sys.argv
notes.append('delivery check: ' + ('yes (stems and picture audit)' if delivery else 'NO: a delivery check needs --stems DIR and --audit'))
print('\n'.join(notes))
print(('PREFLIGHT FAILED:\n- ' + '\n- '.join(fails)) if fails else 'PREFLIGHT PASSED')
sys.exit(1 if fails else 0)
