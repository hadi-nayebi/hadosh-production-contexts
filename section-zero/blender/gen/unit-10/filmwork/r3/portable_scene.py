"""Make a portable Blender edit with its actual links and packed cut.

Run in the freshly built scene. This file never uploads anything. For example
blender -b Direction-10-R3.blend --python-exit-code 1 -P portable_scene.py -- /tmp/Unit10.zip
"""
import argparse, hashlib, json, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy

def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()

def verify(scene,work):
    active=Path(bpy.data.filepath).resolve(strict=True)
    assert active==scene and active.is_relative_to(work)
    s=bpy.context.scene
    assert s.frame_start==1 and len([o for o in s.objects if o.type=='CAMERA'])==1
    assert bpy.data.objects['Word Sphere | Common origin']['word_count']==500
    assert len(bpy.data.sounds)==1 and len(s.sequence_editor.sequences)==1
    sound,=bpy.data.sounds
    assert sound.packed_file and s.sequence_editor.sequences[0].sound==sound
    assert hashlib.sha256(sound.packed_file.data).hexdigest()==s['mix_sha256']
    files=set()
    for lib in bpy.data.libraries:
        assert not lib.is_missing and lib.filepath.startswith('//'),lib.name
        files.add(Path(bpy.path.abspath(lib.filepath)).resolve(strict=True))
    for f in bpy.data.fonts:
        if f.packed_file or f.filepath=='<builtin>' or not f.filepath:continue
        assert f.filepath.startswith('//'),f.name
        files.add(Path(bpy.path.abspath(f.filepath,library=f.library)).resolve(strict=True))
    # The strip can still report the source directory or WAV path when
    # its sound datablock is packed. The byte comparison above is required.
    packed=Path(bpy.path.abspath(sound.filepath)).resolve()
    assert s.sequence_editor.sequences[0].type=='SOUND'
    assert all(not len(getattr(bpy.data,k,())) for k in ('movieclips','volumes','cache_files'))
    for image in bpy.data.images:
        if image.source in {'GENERATED','VIEWER'} or image.packed_file:continue
        assert image.source=='FILE' and image.filepath.startswith('//'),image.name
        files.add(Path(bpy.path.abspath(image.filepath,library=image.library)).resolve(strict=True))
    for path in bpy.utils.blend_paths(absolute=True,packed=False):
        if not path or path=='<builtin>':continue
        target=Path(path).resolve()
        if target in {packed,packed.parent}:continue
        if target.is_dir() and target not in files:continue
        assert target.is_relative_to(work) and target.is_file(),('External asset',target.name)
        files.add(target)
    assert files and all(p.is_relative_to(work) and p.is_file() for p in files),[p.name for p in files]
    return {p.relative_to(work).as_posix():digest(p) for p in files}

def package(dest,test):
    if dest.exists() or dest.suffix!='.zip':raise ValueError('Supply a fresh ZIP path')
    scene=Path(bpy.data.filepath).resolve(strict=True)
    work=scene.parent.parent
    s=bpy.context.scene
    assert scene.parent.name=='r3' and work.name=='filmwork'
    survey=(work.parent/'public-survey.json').exists()
    if test:
        assert survey and scene.name=='Synthetic-check.blend' and s['review_only']
    else:
        assert not survey and scene.name=='Direction-10-R3.blend' and not s['review_only']
    links=verify(scene,work)
    manifest=json.loads((work/'unit10-build/dependencies.json').read_text())
    assert set(links)<=set(manifest),sorted(set(links)-set(manifest))
    if not test:
        for name,expected in manifest.items():
            path=work/name
            assert path.resolve(strict=True).is_relative_to(work) and digest(path)==expected,name
    rel='r3/'+scene.name
    files={rel:digest(scene),**links}
    receipt=dict(open=rel,mode=s['alignment'],frames=s.frame_end,mix=s['mix_sha256'],
                 source='test' if test else 'linked production',files=files)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        out=Path(tmp)/'edit.zip'
        with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            z.writestr('Edit.json',json.dumps(receipt,indent=2)+'\n')
            for name in sorted(files):z.write(work/name,name)
        moved=Path(tmp)/'moved'
        with zipfile.ZipFile(out) as z:
            assert set(z.namelist())==set(files)|{'Edit.json'}
            z.extractall(moved)
        for name,expected in files.items():assert digest(moved/name)==expected
        bpy.ops.wm.open_mainfile(filepath=str(moved/rel),load_ui=False)
        assert verify(moved/rel,moved)==links
        assert bpy.context.scene.frame_end==receipt['frames']
        # Restore the original before the temporary relocated copy disappears.
        bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
        if dest.exists():raise FileExistsError(dest)
        out.rename(dest)
    print('Portable scene reopened with',len(links),'relative dependencies and verified packed audio',dest.stat().st_size)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    parser.add_argument('--fixture',action='store_true')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    package(a.file.resolve(),a.fixture)
