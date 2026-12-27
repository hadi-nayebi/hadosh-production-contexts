#!/usr/bin/env python3
"""KIT-TMP-HYGIENE proof: every listed scratch site leaves its private TMPDIR
empty, on success and on a planted error inside the scratch scope.
Run from PROJ under cpulock: python3 work/kit-tmp-hygiene/proof.py"""
import glob, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'work', 'kit-tmp-hygiene')
AUDIO_PY = os.path.expanduser('~/workspace/tools/audioenv/bin/python3')
RES = []

def case(name, argv, want_rc=0, cwd=ROOT):
    td = os.path.join(HERE, 'proof-tmp', name)
    shutil.rmtree(td, ignore_errors=True); os.makedirs(td)
    env = dict(os.environ, TMPDIR=td)
    r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=600)
    left = sorted(os.listdir(td))
    ok = (r.returncode == want_rc) and not left
    RES.append(ok)
    print('%-28s rc=%s want=%s leftover=%s %s' % (name, r.returncode, want_rc, left, 'PASS' if ok else 'FAIL'))
    if not ok:
        print((r.stdout + r.stderr)[-1500:])
    return r

def plant(src, dst, old, new):
    s = open(src).read(); assert s.count(old) == 1, (src, old)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w').write(s.replace(old, new))

# success paths (arrow test's 149 cases include refusals raised inside the with)
case('arrow-layer', [sys.executable, 'kit/test_arrow_layer.py'])
case('film-frame', [sys.executable, 'kit/film_frame.py'])
case('loudness', [AUDIO_PY, 'kit/selftest_loudness.py'])
case('audio-selftest', [AUDIO_PY, 'kit/audio.py'])
case('photo-reexpose', [sys.executable, 'unit3-build/check_photo_reexpose.py', '--selftest'])
# check_skeleton live rc=1 is pre-existing (photo.json not in INDEX order; leaders
# more_items emptied by the story-order removal breaks a mutant): the pre-edit copy
# in an identical spec copy must fail the same way, both leaving TMPDIR empty.
case('check-skeleton-live', [sys.executable, 'unit3-build/spec/check_skeleton.py'], want_rc=1)
pre = os.path.join(ROOT, 'unit3-build', 'spec-pre-plant-tmp-hygiene')
shutil.rmtree(pre, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, 'unit3-build/spec'), pre,
                ignore=shutil.ignore_patterns('__pycache__', '*.log'))
shutil.copy(os.path.join(HERE, 'pre', 'unit3-build_spec_check_skeleton.py'),
            os.path.join(pre, 'check_skeleton.py'))
case('check-skeleton-preedit', [sys.executable, os.path.join(pre, 'check_skeleton.py')], want_rc=1)
shutil.rmtree(pre, ignore_errors=True)

# pin_compare error path: honest run PASSes but for the wrong job -> die() inside the with
fake = os.path.join(HERE, 'fake_compare.py')
open(fake, 'w').write("import json,sys\nout=sys.argv[sys.argv.index('--out')+1]\n"
                      "json.dump({'verdict':'PASS','n_fails':0,'job':'OTHER','frames':1},open(out,'w'))\n")
case('pin-compare-die', [sys.executable, 'draft/pin_compare.py', 'u3',
                         'work/kit-tmp-hygiene/fake_compare.py', 'unit3-build/dump-gen-c04',
                         'gen', 'v6', 'PROOF-JOB', '--by', 'KIT-TMP-HYGIENE'], want_rc=4)

# builder-verify: scratch is under work/ by design; the leaked-dir set must not grow
before = set(glob.glob(os.path.join(ROOT, 'work', 'builder-verify-*')))
case('builder-verify', [sys.executable, 'kit/selftest_builder_verify.py'])
after = set(glob.glob(os.path.join(ROOT, 'work', 'builder-verify-*')))
ok = after <= before
RES.append(ok); print('%-28s new=%s %s' % ('builder-verify-noworkleak', sorted(after - before), 'PASS' if ok else 'FAIL'))
# builder-verify error path: mutate raises after the dir is created; atexit must remove it
case('builder-verify-err', [sys.executable, '-c',
     "import sys; sys.path.insert(0,'kit'); import selftest_builder_verify as M; "
     "M.spec_copy(lambda f: 1/0)"], want_rc=1)
after2 = set(glob.glob(os.path.join(ROOT, 'work', 'builder-verify-*')))
ok = after2 <= before
RES.append(ok); print('%-28s new=%s %s' % ('builder-verify-err-noworkleak', sorted(after2 - before), 'PASS' if ok else 'FAIL'))

# planted-error copies (own scratch, removed after)
err = os.path.join(HERE, 'err'); shutil.rmtree(err, ignore_errors=True)
plant(os.path.join(ROOT, 'kit/film_frame.py'), os.path.join(err, 'film_frame.py'),
      "assert len(no_camera_basis([bad])) == 2", "raise RuntimeError('plant')")
case('film-frame-err', [sys.executable, os.path.join(err, 'film_frame.py')], want_rc=1)
plant(os.path.join(ROOT, 'kit/selftest_loudness.py'), os.path.join(err, 'selftest_loudness.py'),
      "a = A.loudness_span(same, 0, 10)", "raise RuntimeError('plant')")
# loudness copy imports audio from its own dir: link the real one
os.symlink(os.path.join(ROOT, 'kit/audio.py'), os.path.join(err, 'audio.py'))
case('loudness-err', [AUDIO_PY, os.path.join(err, 'selftest_loudness.py')], want_rc=1)
plant(os.path.join(ROOT, 'kit/audio.py'), os.path.join(err, 'audio-err.py'),
      "v = np.zeros(R // 2)", "raise RuntimeError('plant')")
case('audio-err', [AUDIO_PY, os.path.join(err, 'audio-err.py')], want_rc=1)
# photo: copy inside unit3-build so HERE-relative dump paths resolve via symlinks
perr = os.path.join(ROOT, 'unit3-build', 'err-plant-tmp-hygiene')
shutil.rmtree(perr, ignore_errors=True); os.makedirs(perr)
plant(os.path.join(ROOT, 'unit3-build/check_photo_reexpose.py'), os.path.join(perr, 'check_photo_reexpose.py'),
      "open(img, 'wb').write(b'planted')", "raise RuntimeError('plant')")
for n in ('dump', 'dump-gen'):
    os.symlink(os.path.join(ROOT, 'unit3-build', n), os.path.join(perr, n))
case('photo-err', [sys.executable, os.path.join(perr, 'check_photo_reexpose.py'), '--selftest'], want_rc=1)
shutil.rmtree(perr, ignore_errors=True)
# check_skeleton: copy of spec inside unit3-build, consumer_problems planted to raise
serr = os.path.join(ROOT, 'unit3-build', 'spec-err-plant-tmp-hygiene')
shutil.rmtree(serr, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, 'unit3-build/spec'), serr,
                ignore=shutil.ignore_patterns('__pycache__', '*.log'))
plant(os.path.join(serr, 'check_skeleton.py'), os.path.join(serr, 'check_skeleton.py'),
      "r = consumer_problems(spec)", "r = (_ for _ in ()).throw(RuntimeError('plant'))")
case('check-skeleton-err', [sys.executable, os.path.join(serr, 'check_skeleton.py')], want_rc=1)
shutil.rmtree(serr, ignore_errors=True)
shutil.rmtree(err, ignore_errors=True)

print('PROOF', 'ALL PASS' if all(RES) else 'FAIL', '%d/%d' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
