"""Inspect the actual generated Blender resources. The receipt at exit is for the next chapter."""
import bpy as b,json,sys,hashlib,random
from pathlib import Path
from mathutils import Vector
from collections import Counter
scene=b.context.scene
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def vec(x):return list(map(float,x))
def matrix(m):return [vec(r) for r in m]
def snap(frame):
    s=scene
    s.frame_set(int(frame),subframe=frame-int(frame))
    dg=b.context.evaluated_depsgraph_get()
    c=s.camera.evaluated_get(dg)
    visible=sorted(o.name for o in s.objects if o.type not in ('EMPTY','CAMERA') and not o.hide_render)
    stamps=[]
    for n in visible:
        o=s.objects[n].evaluated_get(dg)
        stamps.append([n,matrix(o.matrix_world),vec(o.color)])
    raw=json.dumps([matrix(c.matrix_world),c.data.lens,c.data.shift_x,c.data.shift_y,stamps])
    return hashlib.sha256(raw.encode()).hexdigest()

def inspect(path):
    s=scene
    assert len(b.data.scenes)==len(b.data.cameras)==1 and len(b.data.libraries)==0
    assert len(s.sequence_editor.sequences_all)==1 and s.sequence_editor.sequences[0].type=='SOUND'
    a=s.sequence_editor.sequences[0]
    assert a.frame_start==1 and a.frame_final_end==13025 and s.frame_start==1 and s.frame_end==13024
    assert s['audio_pcm_sha256']==json.loads((Path(b.data.filepath).parent/'qa/mix.json').read_text())['pcm']
    assert len(s.timeline_markers)==s['audio_cue_count']==len(json.loads((Path(b.data.filepath).parent/'cues.json').read_text()))
    assert not any(t.camera for t in s.timeline_markers)
    assert all(not o.animation_data or not o.animation_data.nla_tracks for o in s.objects)
    assert len({o.data.as_pointer() for o in s.objects if o.get('part')=='head'})==1
    assert len([o for o in s.objects if o.get('part')=='head'])==46
    assert sum(len(o.data.vertices)//16 for o in s.objects if o.name.startswith('Crowns • wave'))==576
    dots=s.objects['ATLAS • Surface dots']
    assert len(dots.data.vertices)==6*11520
    missing=b.utils.blend_paths(absolute=True,packed=False)
    unresolved=[p for p in missing if p and not Path(p).exists()]
    assert not unresolved, sorted(set(unresolved))
    images={}
    for img in b.data.images:
        if img.type in ('RENDER_RESULT','COMPOSITING'):continue
        assert img.packed_file and tuple(img.size)==(1280,720)
        images[img.name]=hashlib.sha256(img.packed_file.data).hexdigest()
    assert len(images)==5
    fonts={f.name:hashlib.sha256(f.packed_file.data).hexdigest() for f in b.data.fonts if f.filepath!='<builtin>'}
    sequence=sorted(set([1,120,400,625,760,980,1798,2400,2510,2808,2808.25,2808.5,2808.75,2809,
        3018,3558,3610,3666,4189,4460,4658,5154,5154.25,5154.5,5154.75,5155,5240,5940,6781,6782,
        1710,1716,1780,1899,6402,6918,7000,7334,7808,8313,8314,8314.25,8314.5,8314.75,8315,8316,8520,8881,9135,9467,9630,9900,9996,10084,10240,10467,
        10310,10734,11162,11439,11883,11939,11939.5,12223,12722,12986,13024]+random.Random(208).sample(range(1,13025),28)))
    observations={f:snap(f) for f in sequence}
    random.Random(211).shuffle(sequence)
    for f in sequence:assert snap(f)==observations[f],f
    s.frame_set(13024)
    invalid=[]
    for data in [*s.objects,*b.data.shape_keys,*[m.node_tree for m in b.data.materials if m.node_tree],*b.data.curves]:
        if data.animation_data:
            invalid +=[(data.name,d.data_path)for d in data.animation_data.drivers if not d.is_valid or not d.driver.is_valid]
    assert not invalid,invalid
    def pos(n):return s.objects[n].matrix_world.translation
    c=s.camera
    directions={o['identity'].split('.')[1]:vec(o.matrix_world.translation) for o in s.objects if o.get('part')=='head' and o['identity'].startswith('concept.')}
    average=sum(map(Vector,directions.values()),Vector())/13
    english=pos('arrow/english/head')
    assert (average-english).length<1.e-5
    exit=dict(scene_sha256=sha(Path(b.data.filepath)),chapter_frame=13024,program_frame=23174,next_program_frame=23175,
              pose='evaluated world XYZ, Z up, camera normalized',active=directions,english=vec(english),mean=vec(average),
              boat_offset=vec(Vector(directions['boat'])-english),distant_origin=vec(pos('Origin | apparent to distant')),
              local_origin=vec(pos('Hub | common')),camera=matrix(c.matrix_world.normalized()),
              lens=c.data.lens,shift=[c.data.shift_x,c.data.shift_y],markers={k:None for k in directions})
    report=dict(objects=len(s.objects),scenes=len(b.data.scenes),collections=len(s.collection.children),
                cameras=len(b.data.cameras),marker_count=len(s.timeline_markers),picture_strips=0,
                clip=[c.data.clip_start,c.data.clip_end],images=images,fonts=fonts,bad_drivers=invalid,
                missing=unresolved,seek_count=len(sequence),seek_hash=hashlib.sha256(json.dumps(observations).encode()).hexdigest(),
                object_types=dict(Counter(o.type for o in s.objects)),exit=exit)
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print('VERIFIED',report['seek_hash'],flush=True)
if __name__=='__main__':inspect(Path(sys.argv[sys.argv.index('--')+1]))
