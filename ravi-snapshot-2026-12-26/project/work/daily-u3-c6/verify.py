"""DAILY-U3-C6 verify: delivered joined film + frozen delivered files + chunk checks."""
import hashlib, json, subprocess, os, collections
Y = os.path.expanduser('~/workspace/your_files/')
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
def probe(p):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,nb_read_frames,duration', '-of', 'json', p])
    s = json.loads(o)['streams'][0]
    a = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
        '-show_entries', 'stream=duration', '-of', 'csv=p=0', p]).decode().strip()
    return s, float(a)

rows, problems = [], []
joined = Y + 'unit3-c6/Units-01-02-03-joined-draft.mp4'
report = json.load(open(P + 'work/daily-u3-c6/Units-01-02-03-joined-draft.mp4.report.json'))
s, a = probe(joined)
rows.append(dict(file=joined, sha256=sha(joined), report_sha256=report['out_sha256'],
                 width=s['width'], height=s['height'], frames=int(s['nb_read_frames']),
                 expected_frames=8188, video_s=float(s['duration']), audio_s=a,
                 part_sha256=report['part_sha256']))
if sha(joined) != report['out_sha256']:
    problems.append('joined sha != report sha')
if int(s['nb_read_frames']) != 8188:
    problems.append('joined frames != 8188 (1356+2748+4084)')
if abs(float(s['duration']) - a) > 0.05:
    problems.append('audio_s != video_s')

# delivered files already with Hadi stay frozen
frozen = {
    'unit3-c6/Unit-03-C6-draft.mp4': '2093c8fb83426b5134a9fad195a5d3e8b97bf4306f6578ac43ec47e17cd05ea3',
    'unit3-c6/Unit-03-C6-still-f3960.png': 'c19ebb42b7c707d4a0fe82a2d7fbb21590336dae5dbfa1917ddfb38b5abaa631',
    'unit3-c5/Unit-03-C5-draft.mp4': 'b31cc73c7bb68694d71bc195da8362eadf235b7ce49381ee0154b36e81461127',
    'unit3-c5/Units-01-02-03C1C2C3C4C5-joined-draft.mp4': 'e3131006f2a956ea5bfd6b9612ee7165dd054d3817d261bc1491b55702df3f03',
    'unit3-c5/Unit-03-C5-still-f2968.png': 'bd0e7da995e092240e92e0db630ec076c4b3eba39fca0561f6179812b415ac86',
}
for rel, want in frozen.items():
    got = sha(Y + rel)
    rows.append(dict(file=Y + rel, sha256=got, frozen=got == want))
    if got != want:
        problems.append(f'frozen delivered file changed: {rel}')

# rebound chunk assemblies byte-identical to the delivered chunk assemblies
for n, want in [(1, 'ccc32ec1'), (2, '21ca62df'), (3, 'f51ef021'), (4, '1c7c1053'), (5, 'b31cc73c')]:
    got = sha(P + f'work/daily-u3-c6/Unit-03-C{n}-draft.mp4')
    rows.append(dict(file=f'work/daily-u3-c6/Unit-03-C{n}-draft.mp4', sha256=got,
                     matches_delivered=got.startswith(want)))
    if not got.startswith(want):
        problems.append(f'C{n} rebound assembly differs from delivered')

# chunk film checks on current manifests; c04 classified fail carried openly
for c in ['c01', 'c02', 'c03', 'c04', 'c05', 'c06']:
    fc = json.load(open(P + f'draft/u3/{c}/film-checks.json'))
    verdicts = {k: v['verdict'] for k, v in fc['checks'].items()}
    rows.append(dict(chunk=c, checks=verdicts))
    for req in ('draft-frames', 'every-frame-compare'):
        if verdicts.get(req) != 'PASS':
            problems.append(f'{c} {req} not PASS: {verdicts.get(req)}')
cls = json.load(open(P + 'draft/u3/c04/gate-classification.json'))
counts = dict(collections.Counter(p['class'] for p in cls['pairs']))
rows.append(dict(c04_classification=counts, judgment=cls.get('judgment')))
if counts.get('B') != 19 or counts.get('C') != 5 or counts.get('A', 0) != 0:
    problems.append(f'c04 classification not 19B+5C+0A: {counts}')

print(json.dumps(rows, indent=1))
print('PROBLEMS:', problems if problems else 'none')
print('VERIFY', 'FAIL' if problems else 'PASS')
raise SystemExit(1 if problems else 0)
