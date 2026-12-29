"""Native Unit 10 source survey. Always create a new disposable working tree.

Run from the checked-out r3 folder after the tree and motion steps:
    python3 stage_check.py --dest "$RUNNER_TEMP/Direction10-ci" --blender "$bin"

The public Unit 5 scene supplies the six actual profiles and the four wire
curves for this integration test. The survey uses the GEN grid generator
and the archived FA-J32 ruler implementation. Production requires a separate
check against the editable delivery's original linked files.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
UNIT = HERE.parents[1]
GEN = UNIT.parent
ROOT = GEN.parent
ORIGINAL = ROOT / 'unit-05' / 'Direction-05.blend'
HISTORICAL = 'cd70ebd663e3c771d1b02ddbcd3e04c66c93de97f5f10f7230ea3bfc0cef8a48'
PROFILES = {
    'Boat shaft': 'Shaft | canoe', 'Boat head': 'Head | canoe',
    'Boat pin': 'Pin | canoe', 'Shared shaft': 'Mean • shaft',
    'Shared head': 'Mean • head', 'Origin': 'Distant | hearth',
}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def prepare(dest, blender):
    if dest.exists() or dest.is_symlink():
        raise FileExistsError('This survey requires a fresh directory')
    if ROOT == dest or ROOT in dest.parents:
        raise ValueError('Stage outside the Blender source tree')
    manifest = json.loads((HERE.parent / 'unit10-build/dependencies.json').read_text())
    old = {p: sha for sha, p in (line.split(maxsplit=1)
           for line in (ROOT / 'SHA256SUMS').read_text().splitlines() if line.strip())}
    for path in (ORIGINAL, *(ORIGINAL.parent / 'actions' / ('Arcs-%02d.blend' % i)
                            for i in (1, 2))):
        if digest(path) != old[path.relative_to(ROOT).as_posix()]:
            raise ValueError('Unexpected original ' + path.name)
    if digest(ORIGINAL) != HISTORICAL:
        raise ValueError('Unexpected public Unit 5 master')
    dest.mkdir()
    work = dest / 'filmwork'
    kit = work / 'kit'
    sources = work / 'sources'
    sources.mkdir(parents=True)
    provenance = {'purpose': 'Public source survey only',
                  'unit05': HISTORICAL, 'unit05_frame': 2110,
                  'grid': 'GEN mesh, width nodes and material, CI Z ruler nodes',
                  'copies': {}, 'manifest_matches': [], 'manifest_differences': []}

    def copy(src, dst):
        if src.is_symlink() or not src.is_file() or dst.exists():
            raise ValueError(str(src))
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        provenance['copies'][dst.relative_to(dest).as_posix()] = src.relative_to(ROOT).as_posix()

    for src in sorted((GEN / 'kit').glob('*.py')):
        copy(src, kit / src.name)
    copy(ROOT / 'unit-01-gen/kit/film_frame.py', kit / 'film_frame.py')
    # Copy the reviewed sources and the current run's generated data.
    # Never copy Blender itself, renders, cached modules or user libraries.
    for base in (HERE.parent, HERE.parent / 'kit', HERE.parent / 'r2', HERE,
                 HERE.parent / 'unit10-build', HERE.parent / 'unit10-build/spec'):
        for src in sorted(base.iterdir()):
            if src.is_file() and src.suffix in {'.py', '.json', '.cjs', '.txt'}:
                copy(src, work / src.relative_to(HERE.parent))
    for font in ('Lora_700Bold.ttf', 'Fraunces_700Bold.ttf', 'Oswald_700Bold.ttf'):
        file = kit / 'fonts' / font
        copy(ROOT / 'opening/fonts' / font, file)
        if digest(file) != manifest['kit/fonts/' + font]:
            raise ValueError('Font differs from Unit 10 source ' + font)
    target=work / 'origin-grid/stability/dashes/gn_screen_dash.py'
    if os.getenv('D10_RULER'):
        ruler=Path(os.environ['D10_RULER'])
        if ruler.is_symlink() or digest(ruler)!='ca10d0be74c0d4f755e4eb33015f2206165f2b2f2feced011184315d5efe82b2':
            raise ValueError('Unverified archived ruler')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ruler,target)
        provenance['grid']='GEN grid with archived FA-J32 lens-aware rulers'
        provenance['ruler_sha256']=digest(target)
        print('Restored FA-J32 ruler',digest(target),flush=True)
    else:
        copy(HERE / 'stage_dash.py',target)
        provenance['grid']='Development fallback only, no archived ruler supplied'

    # The extractor checks the input SHA and the reader checks the curve SHA.
    # Bind both to the verified older master only in this temporary survey.
    yacht = kit / 'yacht09.py'
    code = yacht.read_text(encoding='utf-8')
    r5 = '7fcacf25950fef663d159832be0d0c0c3819caed7bfa069836a99e53307efb38'
    if code.count(r5) != 1 or 'Unit 5 R5' not in code:
        raise ValueError('Review changes to the yacht extractor before staging')
    code = code.replace(r5, HISTORICAL).replace('Unit 5 R5', 'Public Unit 5 survey')
    code = code.replace('Picture-05-GEN.blend', 'Direction-05.blend')
    yacht.write_text(code, encoding='utf-8')
    for name, sha in manifest.items():
        path = work / name
        if path.is_file():
            group = 'manifest_matches' if digest(path) == sha else 'manifest_differences'
            provenance[group].append(name)
    for file in ('tree_data.json', 'blocking.json'):
        if not (work / 'r3' / file).is_file():
            raise FileNotFoundError('Run node tree_r3.cjs --write and node motion.cjs before staging')
    binary = shutil.which(blender)
    if not binary:
        raise FileNotFoundError(blender)
    print('Survey • exact manifest matches', provenance['manifest_matches'], flush=True)
    print('Survey • other source versions', provenance['manifest_differences'], flush=True)
    subprocess.run([str(Path(binary).resolve()), '-b', '--factory-startup',
                    '--disable-autoexec', '--python-exit-code', '1',
                    '-P', str(HERE / 'stage_check.py'), '--', '--native', str(dest)],
                   cwd=dest, check=True)
    libs = ['sources/Concepts.blend', 'sources/Yacht05.blend', 'kit/assets/grid.blend']
    provenance['generated'] = {name: digest(work / name) for name in libs}
    (dest / 'public-survey.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print('Survey ready', work / 'r3', flush=True)


def native(dest):
    import bpy
    if bpy.app.version != (4, 3, 2) or not bpy.app.background or bpy.data.filepath:
        raise ValueError('Use a clean Blender 4.3.2 background process')
    work = dest / 'filmwork'
    kit = work / 'kit'
    sys.path[:0] = [str(kit), str(work)]
    import yacht09
    if yacht09.SRC.resolve() != work / 'sources/Yacht05.blend':
        raise ValueError('Wrong survey package')
    yacht09.extract(ORIGINAL)
    meshes = set()
    for label, name in PROFILES.items():
        obj = bpy.context.scene.objects[name]
        data = obj.data.copy()
        if obj.type != 'MESH' or not data.vertices or not data.materials:
            raise ValueError(name)
        data.name = 'Concept | ' + label
        data['ci_source_sha256'] = HISTORICAL
        data['ci_source_object'] = name
        meshes.add(data)
    bpy.data.libraries.write(str(work / 'sources/Concepts.blend'), meshes,
                             compress=True, fake_user=True)
    import grid_asset as ga
    ga.build_library()
    # Check the linked files after discarding all source datablocks.
    import space10 as s
    import hubgrid
    linked = ga.link_asset()
    if not all(obj.library for obj in linked.values()):
        raise ValueError('Expected an external grid library')
    curves = yacht09._curves()
    if len(curves) != 4 or not all(c.library and c.splines for c in curves):
        raise ValueError('Missing public yacht splines')
    # Check the local geometry independently of object colors and parent transforms.
    import importlib.util
    path=ORIGINAL.parent / 'wireboats.py'
    spec=importlib.util.spec_from_file_location('wireboats_u5',path)
    wb=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wb)
    count=0
    for curve in curves:
        role=curve['source_object'].split(' | ')[-1]
        expected=[line for label,line in wb.paths('yacht') if label==role]
        assert len(expected)==len(curve.splines)>0,(role,len(expected),len(curve.splines))
        for line,poly in zip(expected,curve.splines):
            assert poly.type=='POLY' and len(poly.points)==len(line)
            for (x,y,z),point in zip(line,poly.points):
                assert max(abs(a-b) for a,b in zip(point.co[:3],(-x,y,z)))<1.e-4,(role,count)
                count+=1
    print('Verified original yacht coordinates',count,flush=True)
    if set(s.profiles) != set(PROFILES):
        raise ValueError('Incomplete profile library')
    print('Survey libraries •', len(s.profiles), 'profiles,', len(curves),
          'yacht curves,', len(linked), 'linked grid resources')


if __name__ == '__main__':
    if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:][:1] == ['--native']:
        native(Path(sys.argv[-1]).resolve())
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('--dest', type=Path, required=True)
        parser.add_argument('--blender', default='blender')
        opts = parser.parse_args()
        prepare(opts.dest.resolve(), opts.blender)
