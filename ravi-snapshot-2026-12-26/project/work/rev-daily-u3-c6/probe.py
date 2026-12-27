"""REV-DAILY-U3-C6 own probe: live binding + hostile plants on scratch copies.
Read-only on live files; plants only in work/rev-daily-u3-c6/probe/ (real copies)."""
import collections, copy, hashlib, json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
Y = os.path.expanduser('~/workspace/your_files/')
sys.path.insert(0, P + 'draft')
import film_gate as fg

fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' | ' + str(detail) if detail else ''))
    if not ok:
        fails.append(name)
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
def nb_frames(p):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=nb_frames,width,height', '-of', 'json', p])
    s = json.loads(o)['streams'][0]
    return int(s['nb_frames']), s['width'], s['height']

report = json.load(open(P + 'work/daily-u3-c6/Units-01-02-03-joined-draft.mp4.report.json'))
delivered = Y + 'unit3-c6/Units-01-02-03-joined-draft.mp4'
check('delivered sha == report out_sha256 == work copy',
      sha(delivered) == report['out_sha256'] == sha(P + 'work/daily-u3-c6/Units-01-02-03-joined-draft.mp4'),
      report['out_sha256'][:12])
check('report frames/audio', report['frames'] == 8188 and report['audio_s'] == report['video_s'],
      (report['frames'], report['video_s']))

expect_frames = [1356, 2748, 842, 460, 886, 760, 513, 623]
delivered_chunks = [None, None,
    Y + 'unit3-c2/Unit-03-C1-draft.mp4',   # corrected C1 delivered with C2
    Y + 'unit3-c2/Unit-03-C2-draft.mp4',
    Y + 'unit3-c3/Unit-03-C3-draft.mp4',
    Y + 'unit3-c4/Unit-03-C4-draft.mp4',
    Y + 'unit3-c5/Unit-03-C5-draft.mp4',
    Y + 'unit3-c6/Unit-03-C6-draft.mp4']
locked = {r['sha256']: r['name'] for r in json.load(open(P + 'draft/locked-parts.json'))['parts']}
total = 0
for i, (part, want_sha, want_f) in enumerate(zip(report['parts'], report['part_sha256'], expect_frames)):
    got = sha(part)
    nf, w, h = nb_frames(part)
    total += nf
    check(f'part{i} live sha == report, frames {want_f}', got == want_sha and nf == want_f,
          f'{os.path.basename(part)} {got[:12]} {nf}f {w}x{h}')
    if i < 2:
        check(f'part{i} is locked part by SHA', got in locked, locked.get(got))
    else:
        check(f'part{i} byte-identical to delivered chunk file', got == sha(delivered_chunks[i]),
              delivered_chunks[i].replace(Y, 'your_files/'))
check('part frames sum 8188', total == 8188, total)
print('NOTE pre-fix C1 in unit3-c1/ sha', sha(Y + 'unit3-c1/Unit-03-C1-draft.mp4')[:12],
      '(superseded by corrected C1 in unit3-c2/, not a part)')

# film checks binding, live
only_fail = []
for c in ['c01', 'c02', 'c03', 'c04', 'c05', 'c06']:
    folder = P + f'draft/u3/{c}'
    bind, why = fg.manifest_binding(folder)
    fc = json.load(open(folder + '/film-checks.json'))['checks']
    for name, rec in sorted(fc.items()):
        bound = rec.get('blend_sha256') == bind[0] and rec.get('manifest_sha256') == bind[1]
        if rec['verdict'] != 'PASS':
            only_fail.append((c, name, rec['verdict'], bound))
        check(f'{c} {name} {rec["verdict"]} bound to current manifest/blend', bound,
              f"blend {bind[0][:12]} manifest {bind[1][:12]}")
    for req in ('draft-frames', 'every-frame-compare'):
        check(f'{c} required {req} PASS + film_gate own run',
              fc[req]['verdict'] == 'PASS' and fg.required_problem(req, fc[req], 'u3', c) is None)
check('only recorded FAIL anywhere is c04 unit-gate, bound current',
      only_fail == [('c04', 'unit-gate', 'FAIL', True)], only_fail)

# c04 classification live + fresh gate re-judgement
bind, _ = fg.manifest_binding(P + 'draft/u3/c04')
rec = json.load(open(P + 'draft/u3/c04/gate-classification.json'))
counts = collections.Counter(p['class'] for p in rec['pairs'])
check('classification record well-formed, 19B+5C+0A, pending-hadi',
      fg.classification_record_problems(rec, 'u3', 'c04', bind) == []
      and counts == {'B': 19, 'C': 5} and rec['judgment'] == 'pending-hadi',
      (dict(counts), rec['classified_by'], rec['reviewed_by']))
c04gate = json.load(open(P + 'draft/u3/c04/film-checks.json'))['checks']['unit-gate']
probs, note = fg.classified_unit_gate('u3', 'c04', c04gate, bind, rec=copy.deepcopy(rec))
check('classified_unit_gate fresh re-judgement admits with note', probs == [] and note is not None, note)

# delivered audio vs joined wav (AAC: correlation, not sample-exact)
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', delivered,
    '-map', '0:a:0', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'])
dec = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
wav, sr = sf.read(P + 'unit3-build/audio/units-01-03-joined.wav', dtype='float64')
mono = wav.mean(axis=1)
n = min(len(dec), len(mono))
seg_d, seg_w = dec[48000 * 60:48000 * 60 + n // 4], mono[48000 * 60:48000 * 60 + n // 4]
corr = float(np.corrcoef(seg_d, seg_w)[0, 1])
check('delivered audio length ~ wav, correlation at lag 0 > 0.999',
      abs(len(dec) - len(mono)) <= 4096 and corr > 0.999,
      f'decoded {len(dec)} wav {len(mono)} corr {corr:.6f}')

# hostile plants on scratch copies (real copies, inode differs)
S = P + 'work/rev-daily-u3-c6/probe'
shutil.rmtree(S, ignore_errors=True)
os.makedirs(S)
def plant_deliver(name, mutate):
    d = os.path.join(S, name)
    os.makedirs(d)
    src = P + 'work/daily-u3-c6/Units-01-02-03-joined-draft.mp4'
    dst = os.path.join(d, 'joined.mp4')
    shutil.copyfile(src, dst)
    assert os.stat(src).st_ino != os.stat(dst).st_ino
    rep = copy.deepcopy(report)
    rep['out'] = dst
    mutate(rep, d)
    rp = dst + '.report.json'
    json.dump(rep, open(rp, 'w'), indent=1)
    dest = os.path.join(d, 'dest.mp4')
    r = subprocess.run(['python3', P + 'draft/film_gate.py', 'deliver', rp, dest],
                       capture_output=True, text=True, cwd=P)
    check(f'plant {name} refused by name, nothing copied',
          r.returncode != 0 and not os.path.exists(dest),
          f"rc {r.returncode} {(r.stdout + r.stderr).strip().splitlines()[-1][:160] if (r.stdout + r.stderr).strip() else ''}")
plant_deliver('wrong-out-sha', lambda rep, d: rep.update(out_sha256='0' * 64))
def tamper_part(rep, d):
    src = rep['parts'][2]
    dst = os.path.join(d, 'tampered-c1.mp4')
    shutil.copyfile(src, dst)
    assert os.stat(src).st_ino != os.stat(dst).st_ino
    with open(dst, 'r+b') as f:
        f.seek(100000); b = f.read(1); f.seek(100000); f.write(bytes([b[0] ^ 0xFF]))
    rep['parts'][2] = dst
plant_deliver('tampered-part', tamper_part)

for name, mutate in [
    ('class-A pair', lambda r: r['pairs'][0].update(**{'class': 'A'})),
    ('judgment approved', lambda r: r.update(judgment='approved')),
    ('stale blend sha', lambda r: r.update(blend_sha256='0' * 64)),
    ('stale manifest sha', lambda r: r.update(manifest_sha256='0' * 64)),
]:
    r2 = copy.deepcopy(rec); mutate(r2)
    probs = fg.classification_record_problems(r2, 'u3', 'c04', bind)
    check(f'plant classification {name} refused by name', bool(probs), probs[:1])
r3 = copy.deepcopy(rec); dropped = r3['pairs'].pop()
probs, note = fg.classified_unit_gate('u3', 'c04', c04gate, bind, rec=r3)
check('plant classification dropped pair refused on fresh gate coverage',
      any('unclassified pair' in p for p in probs), (dropped['card'], dropped['point'], probs[:1]))
# stale pin record plant (pure): recorded pin_sha256 zeroed
fc1 = json.load(open(P + 'draft/u3/c01/film-checks.json'))['checks']['every-frame-compare']
bad = dict(fc1, pin_sha256='0' * 64)
check('plant stale pin record refused by name',
      fg.required_problem('every-frame-compare', bad, 'u3', 'c01') is not None,
      fg.required_problem('every-frame-compare', bad, 'u3', 'c01'))

shutil.rmtree(S, ignore_errors=True)
print('PROBE', 'FAIL ' + str(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
