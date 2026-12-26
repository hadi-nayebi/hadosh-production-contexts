#!/usr/bin/env python3
"""Independent review probe REV-DRAFT-DEFAULT-40. Not builder's selftest."""
import glob, json, os, re, subprocess, sys, tempfile
DRAFT = os.path.expanduser('~/workspace/projects/section-zero-blender/draft')
sys.path.insert(0, DRAFT)
import draft_core as D

fails = []
def chk(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond: fails.append(name)

# 1 defaults everywhere (values)
chk('core overrides', D.DRAFT_OVERRIDES == {'percent': 40, 'samples': 1}, repr(D.DRAFT_OVERRIDES))
chk('core step', D.DEFAULT_STEP == 3)
chk('no-arg resolvers', (D._step(None), D._pct(None), D._samples(None)) == (3, 40, 1))
chk('draft_size default', D.draft_size() == (512, 288), repr(D.draft_size()))
chk('want_manifest default', {k: D.want_manifest('u3',{'id':'c01','start':1,'end':30},'/x.blend','a'*64)[k] for k in ('step','percent','samples')} == {'step':3,'percent':40,'samples':1})
# render_chunk.sh default line exactly as shell computes it
out = subprocess.check_output(['python3','-c',"import draft_core as D; print(D.DEFAULT_STEP, D.DRAFT_OVERRIDES['percent'], D._samples(None))"], cwd=DRAFT, text=True).strip()
chk('render_chunk default line', out == '3 40 1', out)
sh = open(os.path.join(DRAFT,'render_chunk.sh')).read()
chk('shell reads draft_core', 'import draft_core as D' in sh and 'STEP=${5:-$DSTEP}; PCT=${6:-$DPCT}; SMP=${7:-$DSMP}' in sh)
chk('shell no numeric default fallback', not re.search(r'\$\{[567]:-[0-9]', sh))
# no second copy: literal assignments of defaults outside draft_core (comments/examples in md/preset allowed as documentation, checked separately)
for f in ('render_chunk.sh','draft_preset.py','assemble_draft.py'):
    src = open(os.path.join(DRAFT,f)).read()
    bad = [l for l in src.splitlines() if re.search(r"(percent|samples|STEP|PCT|SMP)\s*=\s*(40|50|1|3)\b", l) and not l.strip().startswith('#')]
    chk(f'no second copy {f}', not bad, repr(bad))
preset = open(os.path.join(DRAFT,'draft_preset.py')).read()
chk('preset example 40/1', '--percent 40 --samples 1' in preset)
chk('preset derives via D._pct/_samples', 'D._pct(percent)' in preset and 'D._samples(samples)' in preset)
md = open(os.path.join(DRAFT,'DRAFT-METHOD.md')).read()
for s in ('**40%** = 512x288', 'step 3, `DRAFT_OVERRIDES` percent 40 / samples 1', '0.74 s/frame', 'default 40/1'):
    chk(f'method mentions {s!r}', s in md)
chk('method no stale half default', '50%' not in md.replace('old 50%/3','').replace('old 50/3','') and '640x360' not in md)

# 2 explicit 50/3 honoured
chk('explicit resolvers', (D._pct(50), D._samples(3), D.draft_size(50)) == (50, 3, (640,360)))
def rows(pct, smp):
    base = [('engine',True,'CYCLES'),('resolution',True,(1280,720)),('fps',True,30),
            ('filter type',True,'BLACKMAN_HARRIS'),('filter width',True,1.5),('view',True,'Standard'),
            ('motion blur off',True,False),('denoise off',True,False)]
    return base + [('percent', pct==100, pct), ('samples', smp==3, smp)]
chk('preset_diff default 40/1 clean', D.preset_diff(rows(40,1)) == [], repr(D.preset_diff(rows(40,1))))
chk('preset_diff explicit 50/3 clean', D.preset_diff(rows(50,3), 50, 3) == [])
chk('preset_diff 50/3 at default refused naming both',
    any('percent' in p for p in D.preset_diff(rows(50,3))) and any('samples' in p for p in D.preset_diff(rows(50,3))),
    repr(D.preset_diff(rows(50,3))))

# 3 samples above kit refused (and other bad shapes)
top = D.render_preset.PRESET['samples']
chk('kit samples top', top == 3, repr(top))
for bad in (4, 100, 0, -1, True, 1.0, '1'):
    try:
        D._samples(bad); chk(f'samples {bad!r} refused', False)
    except ValueError as e:
        chk(f'samples {bad!r} refused', 'samples' in str(e), str(e))

# 4 old 50/3 manifest: trusted at explicit 50/3, re-drawn under no-arg default naming percent+samples
with tempfile.TemporaryDirectory() as td:
    blend = os.path.join(td, 'shot.blend'); open(blend,'wb').write(b'fake blend bytes')
    sha = D.sha256_file(blend)
    chunk = {'id':'c01','start':1,'end':30}
    folder = os.path.join(td,'u3','c01'); os.makedirs(folder)
    # old manifest at old default values; script inputs hashed as of now to isolate percent/samples logic
    # (a real pre-change manifest also names the old draft_core hash, so WHY would add 'input script changed')
    inputs = [{'kind':'script','path':p,'sha256':D.sha256_file(p)} for p in sorted(D.SCRIPT_INPUTS)]
    m = D.want_manifest('u3', chunk, blend, sha, inputs=inputs, step=3, percent=50, samples=3)
    D._write_manifest(folder, m)
    open(os.path.join(folder,'f_0001.png'),'wb').write(b'old frame')
    chk('old manifest trusted explicit 50/3', D.manifest_problems(folder,'u3',chunk,sha,3,50,3) == [],
        repr(D.manifest_problems(folder,'u3',chunk,sha,3,50,3)))
    probs = D.manifest_problems(folder,'u3',chunk,sha)  # no-arg = new default
    chk('old manifest problems at default name percent+samples',
        any('percent' in p for p in probs) and any('samples' in p for p in probs), repr(probs))
    rep = D.prep_chunk(folder,'u3',chunk,blend)  # no-arg prep = render_chunk.sh no-arg path
    chk('prep report new default', (rep['step'],rep['percent'],rep['samples']) == (3,40,1), repr(rep))
    chk('old frame superseded (re-draw)', not os.path.exists(os.path.join(folder,'f_0001.png')))
    whys = glob.glob(os.path.join(folder,'_superseded','*','WHY.txt'))
    why = open(whys[0]).read() if whys else ''
    chk('WHY names percent and samples', 'percent' in why and 'samples' in why, why.strip())
    nm, err = D.read_manifest(folder)
    chk('new manifest 3/40/1', err is None and (nm['step'],nm['percent'],nm['samples']) == (3,40,1), repr(nm))
    # explicit 50/3 prep on a fresh old chunk keeps frames (honoured, no re-draw)
    folder2 = os.path.join(td,'u3','c02'); os.makedirs(folder2)
    chunk2 = {'id':'c02','start':31,'end':60}
    D._write_manifest(folder2, D.want_manifest('u3',chunk2,blend,sha,inputs=inputs,step=3,percent=50,samples=3))
    open(os.path.join(folder2,'f_0031.png'),'wb').write(b'x')
    # frame is not a valid PNG so quarantine may move it as damaged; check manifest stays 50/3 and no _superseded WHY
    rep2 = D.prep_chunk(folder2,'u3',chunk2,blend,3,50,3)
    nm2,_ = D.read_manifest(folder2)
    chk('explicit 50/3 prep keeps manifest', (nm2['percent'],nm2['samples']) == (50,3) and not glob.glob(os.path.join(folder2,'_superseded','*','WHY.txt')))

print('RESULT', 'ALL PASS' if not fails else f'{len(fails)} FAILS {fails}')
sys.exit(1 if fails else 0)
