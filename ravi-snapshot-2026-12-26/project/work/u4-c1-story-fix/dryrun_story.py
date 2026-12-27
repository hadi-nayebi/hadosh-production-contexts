"""Rule 11: builder dry run on filled vs unfilled spec copies (mirror of unit4-build,
siblings symlinked, spec/ a real copy), so refusals attribute fill vs pre-existing.
cwd PROJ: render-slot/cpulock --job U4-C1-STORY-FIX -- nice -n 15 python3 work/u4-c1-story-fix/dryrun_story.py"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_lib as S


def mirror(name, filled):
    root = os.path.join(S.HERE, name)
    if os.path.exists(root):
        shutil.rmtree(root)
    os.makedirs(root)
    for n in os.listdir(S.U4):
        if n != 'spec' and not n.startswith('spec-chunk-'):
            os.symlink(os.path.join(S.U4, n), os.path.join(root, n))
    shutil.copytree(S.SPEC, os.path.join(root, 'spec'))
    if filled:
        fill = S.J(S.FILL)
        live = {n: S.J(os.path.join(S.SPEC, n)) for n in os.listdir(S.SPEC) if n.endswith('.json')}
        for fn, doc in S.apply_fill(live, fill).items():
            with open(os.path.join(root, 'spec', fn), 'w') as fh:
                json.dump(doc, fh, indent=1)
        print('overlaid', len(fill['entries']), 'entries', flush=True)
    return os.path.join(root, 'spec')


for name, filled in (('dry', True), ('dry-base', False)):
    sp = mirror(name, filled)
    cmd = [sys.executable, 'kit/dryrun_build.py', sp, '--range', '1-680']
    print('RUN', name, ' '.join(cmd[1:]), flush=True)
    r = subprocess.run(cmd, cwd=S.PROJ, capture_output=True, text=True)
    print(r.stdout[-4000:])
    print(r.stderr[-2000:])
    print('rc', r.returncode, flush=True)
