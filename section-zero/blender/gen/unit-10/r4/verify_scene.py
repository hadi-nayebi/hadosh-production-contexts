"""Verify a relocated, linked Unit 10 scene in Blender 4.3.2.

blender -b --factory-startup --disable-autoexec filmwork/r3/Direction-10-R4.blend \
 -t 3 --python-exit-code 1 -P verify_scene.py -- --edit-test --receipt Check.json

Run from a new package copy. The edit test renders in memory and never saves
a change to the scene. Use --extract-mix PATH to recover the packed stereo WAV.
"""
from pathlib import Path
import argparse, hashlib, json, sys, wave, io, re
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.dont_write_bytecode=True
LOCK='b90c27c0f6ad69bd83305180d5096703aaddfdc8'
SCENE='filmwork/r3/Direction-10-R4.blend'
REL_MIX='//../../conform/mix.wav'


def need(ok,why):
    if not ok:raise ValueError(why)


def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def options(bind=False):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--conform',type=Path)
    p.add_argument('--exit',type=Path)
    p.add_argument('--prior-revision',choices=['R4','R5'])
    p.add_argument('--receipt',type=Path)
    if bind:
        p.add_argument('--mix',type=Path)
        p.add_argument('--output',type=Path)
    else:
        p.add_argument('--extract-mix',type=Path)
        p.add_argument('--edit-test',action='store_true')
        p.add_argument('--proofs',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    a.root=a.root.resolve(strict=True)
    a.conform=(a.conform or a.root/'conform').resolve(strict=True)
    a.exit=(a.exit or a.root/('Unit-09-R5-exit.json' if (a.root/'Unit-09-R5-exit.json').exists() else 'Unit-09-R4-exit.json')).resolve(strict=True)
    if bind:
        a.mix=(a.mix or a.conform/'mix.wav').resolve(strict=True)
        a.output=(a.output or a.root/SCENE).resolve()
        need(not a.output.exists(),'Choose a fresh scene path')
    need(__debug__,'Run Blender with assertions enabled')
    return a


def inputs(a):
    speech=read(a.conform/'speech.json')
    clock=read(a.conform/'clock.json')
    prev=read(a.exit)
    revision=re.search(r'\bR[45]\b',prev.get('state',''))
    version=a.prior_revision or (revision.group() if revision else None)
    need(version in ('R4','R5') and (not revision or revision.group()==version),'Check prior revision')
    need(speech['mode']=='scored' and speech['rawLockBlob']==LOCK,'Expected the scored performance')
    need(speech['sampleRate']==48000 and clock['fps']==speech['fps']==30,'Wrong sample or frame rate')
    need(speech['totalFrames']==clock['totalFrames']==7654,'Recheck the timing map')
    length,position={'R4':(2700,26427462),'R5':(2394,25937862)}[version]
    need(prev['frames']==speech['scoreClock']['priorFrames']==length and prev['fps']==30
         and prev['score_sample_next']==speech['scoreClock']['musicStart']==position
         and prev['audio_rate']==48000 and prev['schema']=='direction.language-exit.v1',
         'Preceding audio clock mismatch')
    score_exit=speech['scoreClock']['priorExitSHA256']
    if digest(a.exit)!=score_exit:
        # A paired R4 camera can reuse the R3 sound only when both departures
        # agree and the same verified timing is present beside the package.
        base=a.root/'Unit-09-R3-exit.json'
        need(version=='R4' and base.is_file() and digest(base)==score_exit,
             'Supply the matching sound conform and exit')
        before=read(base)
        for k in ['camera','english_mean','boat_step_world','score_sample_next']:
            need(prev[k]==before[k],'Prior departure changed at '+k)
        need({k:v['tip'] for k,v in prev['active'].items()}==
             {k:v['tip'] for k,v in before['active'].items()},'Prior tips changed')
        need(digest(a.root/'prior/R4/timing.json')==speech['scoreClock']['priorTimingSHA256'],
             'Use matching timing for the R4 join')
    need(digest(a.root/'prior'/version/'timing.json')==speech['scoreClock']['priorTimingSHA256'],'Timing provenance')
    return speech,clock,prev,version


def timeline(s,speech,clock):
    need(s.frame_start==1 and s.frame_end==clock['totalFrames'] and s.frame_step==1,
         'Wrong timeline extent')
    need((s.render.fps,s.render.fps_base)==(30,1.) and
         (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100),
         'Wrong production format')
    need(json.loads(s['source_clock'])==clock['knots'] and len(clock['map'])==5701,
         'This scene was retimed on a different map')
    need(len(clock['paragraphs'])==len(speech['paragraphs'])==83,'Paragraph count')
    for i,(c,p) in enumerate(zip(clock['paragraphs'],speech['paragraphs']),1):
        need(c['id']==f'D10.{i:03}' and all(c[k]==speech.get('pictureCues',{}).get(p['id'],p)[k] for k in ('id','start','end'))
             and s.timeline_markers[c['id']].frame==1+round(30*p['start']),'Marker '+str(i))
    need(sum(len(p['words']) for p in speech['paragraphs'])==711 and all(p['text'].split()==[w['word'] for w in p['words']] for p in speech['paragraphs']),'Unexpected performance')
    cam=s.camera
    need(len([o for o in s.objects if o.type=='CAMERA'])==1,'Camera count')
    tracks=[c for c in cam.animation_data.action.fcurves if c.data_path in ('location','rotation_quaternion')]
    need(len(tracks)==7 and all(len(c.keyframe_points)>=5400 for c in tracks),'Camera controls '+str([len(c.keyframe_points) for c in tracks]))
    # The leading and final rail samples do not land on the same integer
    # frame grid as the performance. Compare their continuous positions.
    return len(tracks)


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


def verify(a):
    speech,clock,prev,version=inputs(a)
    path=Path(bpy.data.filepath).resolve(strict=True)
    work=path.parent.parent
    sys.path.insert(0,str(path.parent))
    import portable_scene
    deps=portable_scene.verify(path,work)
    pinned=read(work/'unit10-build/dependencies.json')
    need(len(deps)==4 and all(pinned.get(k)==v for k,v in deps.items()),'Linked asset mismatch')
    s=bpy.context.scene
    tracks=timeline(s,speech,clock)
    opt=opening(s,prev)
    need(s['alignment']=='scored • 83 paragraphs' and not s['review_only'] and
         s['clock']=='R4 conformed' and s['mix_sha256']==speech['mixSHA256'],'Scored scene metadata')
    need(s['prior_exit_sha256']==digest(a.exit) and s['speech_sha256']==digest(a.conform/'speech.json')
         and s['clock_sha256']==digest(a.conform/'clock.json'),'Stale timing or camera manifest')
    need(s.camera['source'].startswith('09 '+version+' • ') and
         s.timeline_markers['09 '+version+' + 1 frame'].frame==1,'Preceding camera provenance')
    sound,=bpy.data.sounds
    strip,=s.sequence_editor.sequences
    need(sound.filepath==REL_MIX and not strip.mute and strip.volume==1. and strip.sound_offset==0. and strip.pan==0.
         and strip.frame_start==strip.frame_final_start==1 and strip.frame_final_duration==s.frame_end,
         'Packed audio timing, gain or path')
    packed=sound.packed_file.data
    need(hashlib.sha256(packed).hexdigest()==speech['mixSHA256'],'Packed sound differs from mix')
    with wave.open(io.BytesIO(packed)) as f:
        need(f.getparams()[:4]==(2,3,48000,s.frame_end*1600),'Wrong sound format')
    sphere=bpy.data.objects['Word Sphere | Common origin']
    need(sphere['word_count']==500 and sphere['featured_word_count']==313,'Sphere contents')
    sys.path.insert(0,str(a.root/'gen'))
    from root_geometry import verify_fibres
    strands=verify_fibres(sphere,json.loads(sphere['reference'].as_string()))
    need(sum(strands.values())==500,'Wrong terminal count')
    need(sum(len(o.data.splines) for o in s.objects if o.name.startswith('Core • '))==500,'Interior core')
    drive=[o for o in s.objects if o.name.startswith('Traveller • drive')]
    need(len(drive)==2 and all(len(ob.animation_data.action.fcurves.find('rotation_quaternion',index=0).keyframe_points)>1100 for ob in drive),'Wheel travel')
    return dict(rootStrands=strands,scene=path.name,sceneSHA256=digest(path),blender=bpy.app.version_string,
                revision=s['local_revision'],dependencies=deps,frameCount=s.frame_end,
                cueMarkers=len(clock['paragraphs']),wordCount=sphere['word_count'],
                featuredWords=sphere['featured_word_count'],cameraChannels=tracks,
                cameraSource=s.camera['source'],priorExitSHA256=s['prior_exit_sha256'],
                clockSHA256=s['clock_sha256'],speechSHA256=s['speech_sha256'],
                packedMixSHA256=s['mix_sha256'],sampleFrames=s.frame_end*1600,opening=opt)


def edit_test(proofs=None):
    import numpy as np
    s=bpy.context.scene
    o=bpy.data.objects['Text | Form house']
    need(o.data==bpy.data.objects['Shade | Form house'].data and o.data.users==2,'Unexpected text link')
    before=o.data.body
    need(before=='houseness','Expected unchanged house label')
    frames=(1132,1274,1396)
    if proofs:proofs.mkdir(parents=True,exist_ok=False)
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED'
    s.render.threads=1
    s.render.resolution_percentage=40
    s.render.use_persistent_data=True
    s.render.use_sequencer=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.use_stamp=False
    s.cycles.samples=2
    s.cycles.use_animated_seed=False
    s.cycles.seed=133
    s.cycles.device='CPU'
    with TemporaryDirectory() as tmp:
        def render(label,n):
            s.frame_set(n)
            need(o.hide_render==(n!=frames[1]),'Wrong test handles')
            path=(proofs or Path(tmp))/f'{label}-{n}.png'
            s.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            image=bpy.data.images.load(str(path),check_existing=False)
            buf=np.empty(len(image.pixels),dtype='f')
            image.pixels.foreach_get(buf)
            bpy.data.images.remove(image)
            return np.rint(np.clip(buf.reshape(-1,4)[:,:3],0,1)*255).astype('u1')
        try:
            ref=[render('before',n) for n in frames]
            o.data.body='house'
            changed=[render('changed',n) for n in frames]
        finally:
            o.data.body=before
        restored=render('restored',frames[1])
    s.frame_set(1)
    counts=[int(np.any(a!=b,axis=1).sum()) for a,b in zip(ref,changed)]
    need(counts[0]==counts[2]==0 and counts[1]>15 and np.array_equal(restored,ref[1]),
         'Text edit scope or restoration failed '+str(counts))
    def sha(x):return hashlib.sha256(x.tobytes()).hexdigest()
    return dict(frames=frames,size=[512,288],engine='Cycles CPU',samples=2,
                changedPixels=counts,baselineRGB=[sha(x) for x in ref],
                editedRGB=[sha(x) for x in changed],restoredRGB=sha(restored))


def report(a,data):
    if a.receipt:
        with a.receipt.open('x',encoding='utf8') as out:
            json.dump(data,out,indent=2,ensure_ascii=False)
            out.write('\n')
    print('VERIFIED',json.dumps(data,ensure_ascii=False),flush=True)


if __name__=='__main__':
    a=options()
    result=verify(a)
    if a.extract_mix:
        with a.extract_mix.open('xb') as f:f.write(bpy.data.sounds[0].packed_file.data)
        need(digest(a.extract_mix)==result['packedMixSHA256'],'Unpack mismatch')
    if a.edit_test:
        result['edit']=edit_test(a.proofs)
        need(digest(Path(bpy.data.filepath))==result['sceneSHA256'],'Scene changed on disk')
    report(a,result)
