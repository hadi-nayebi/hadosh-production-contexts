"""Cold-open integrity and edit test. Operate on a relocated copy."""
import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
def need(t,msg):
 if not t:raise ValueError(msg)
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

def opening(s,prev):
    s.frame_set(1)
    c=s.camera
    p=prev['camera']
    sample=p['next_sample']
    need(sample['frame']==prev['frames']+1 and c.data.lens==sample['lens']==35,
         'Lens or handoff frame mismatch')
    need(c.data.sensor_fit==p['sensor_fit'] and c.data.sensor_width==p['sensor_width'],
         'Sensor mismatch')
    delta=max(abs(c.matrix_world[i][j]-sample['optical_world'][i][j])
              for i in range(4) for j in range(4))
    need(delta<.00025 and len(prev['active'])==13,'Wrong optical frame or English set')
    tips=[(bpy.data.objects['Tip | '+name].matrix_world.translation-Vector(row['tip'])).length
          for name,row in prev['active'].items()]
    need(max(tips)<.0002,'Prior English geometry mismatch')
    target=Vector(prev['english_mean'])+Vector(prev['boat_step_world'])
    q=world_to_camera_view(s,c,target)
    gap=(Vector((q.x*1280,(1-q.y)*720))-Vector(sample['boat_pixel'])).length
    need(q.z>0 and gap<.08,'Boat projection mismatch')
    need([x['frame'] for x in p['last_three']]==list(range(prev['frames']-2,prev['frames']+1)),'Prior camera samples')
    positions=[Vector(x['position']) for x in p['last_three']]
    positions.append(c.matrix_world.translation.copy())
    s.frame_set(2)
    positions.append(c.matrix_world.translation.copy())
    s.frame_set(1)
    d=[y-x for x,y in zip(positions,positions[1:])]
    err=(d[2]-Vector(p['next_velocity'])).length
    need(err<.00025 and min(x.normalized().dot(y.normalized()) for x,y in zip(d,d[1:]))>.999
         and max(x.length/y.length for x,y in zip(d,d[1:]))<1.1,'Camera velocity discontinuity')
    return dict(sample=sample['frame'],lensMM=c.data.lens,tipCount=len(tips),maxTipError=max(tips),
                maxOpticalError=delta,boatGapPixels=gap,velocityError=err,
                fiveFrameTravel=[x.length for x in d])
p=Path(bpy.data.filepath).resolve()
prev,check=map(Path,sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
deps=verify(p,p.parent.parent)
assert s.frame_end==7578 and s.render.fps==30
assert len(deps)==4 and s.sequence_editor.sequences[0].frame_final_duration==7578
assert len(s.timeline_markers)==16
d=opening(s,json.loads(prev.read_text()))
result=dict(deps=deps,pose=d,mix=s['mix_sha256'],sheets=len(s.timeline_markers))
labels=[o for o in s.objects if o.type=='FONT']
assert not any('houseness' in o.data.body.lower() and not o.hide_render for o in labels)
result['cables']=sum(o.get('filament_count',0) for o in s.objects if o.name.startswith('Core • '))
assert result['cables']==500
s.frame_set(3640)
a=bpy.data.objects['Text | Quality • clever']
assert not a.hide_render and a.data.body=='clever'
assert a.data==bpy.data.objects['Shade | Quality • clever'].data
prior={o.name:o.data.body for o in labels}
a.data.body='inventive'
affected=[o.name for o in labels if o.data.body!=prior[o.name]]
assert sorted(affected)==['Shade | Quality • clever','Text | Quality • clever']
a.data.body='clever'
result['localChange']=affected
result['blender']=bpy.app.version_string
check.write_text(json.dumps(result,indent=2))
print('Audit passed',result)
