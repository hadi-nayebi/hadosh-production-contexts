"""Assemble two independent Blender units, then reopen and audit the paired edit.

Python 3.10+, Blender 4.3.2, FFmpeg and NumPy. Run from any directory.
    python pair67.py build U6-root U7-root new-output.blend --render-join
    python pair67.py check path/to/output.blend --render-join
Link each full scene. The only timeline mix is packed. Never save either source.
"""
from pathlib import Path
import os, sys, argparse, subprocess, tempfile, json, hashlib, wave
if not __debug__:
    raise RuntimeError('Run without Python optimization so every check stays enabled')
SELF=Path(__file__).resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(SELF.parent))
from bridge67 import raw_sound, N6, N7
PINS=SELF.with_name('pins67.json')
RATE=48000
SPF=1600
FPS=30
BLENDER=[os.environ.get('BLENDER','blender'),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-t','2']
# The local comparison must finish before the camera leaves the neighborhood.
UNIT7_BEATS=(
    'B066','B066.1','B066.2','B067','B067.2','B067.1',
    'B068','B068.1','B068.2','B068.3','B070','B076','B071','B071.1',
    'B073','B074','B078','B078.1','B081','B081.1','B081.2','B081.3','B082','B079',
)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def picture(unit,n):
    return unit/'filmwork'/f'unit{n}-build'/f'Picture-{n:02d}-GEN.blend'
def checked_paths(u6,u7,output,building):
    if output.suffix!='.blend' or (building and (output.exists() or output.with_suffix('.checks.json').exists())):
        raise ValueError('Choose a fresh .blend file for build')
    if output.is_relative_to(u6) or output.is_relative_to(u7) or u6.is_relative_to(u7) or u7.is_relative_to(u6):
        raise ValueError('Keep both unit roots and the output separate')
    f6,f7=u6/'filmwork',u7/'filmwork'
    spec=f7/'unit7-build/spec'
    # The original incoming rig manifest remains evidence of the R6 source.
    # R8 uses the twelve new word drawings. The two new scenes, the
    # entrance data and both audio sources have their own immutable pins.
    pins=json.loads(PINS.read_text())
    assert (pins['unit6_revision'],pins['unit7_revision'])==('R8','R7')
    for label,root in [('six',u6),('seven',u7)]:
        for path,digest in pins[label].items():
            assert sha(root/path)==digest, f'Unexpected {label} source {path}'
    cfg=json.loads((spec/'pins.json').read_text())
    assert cfg['source']=='bacdf3fbc06d7433508af26175bf668b15b61261db2342b544bab4eb187c8ebb'
    assert cfg['entrance']==N6
    for k,v in {**cfg['filmwork'],**cfg['rig']}.items():
        expected=pins['six'].get('filmwork/'+k,v)
        assert sha(f6/k)==expected,k
        if k in cfg['filmwork'] or k in ['sources/fleet06.blend','hubgrid.py','fleet.py'] or (f7/k).is_file():
            assert sha(f7/k)==v,k
    entrance=json.loads((f6/'unit6-build/continuity.json').read_text())
    assert json.loads((spec/'entrance.json').read_text())==entrance
    assert entrance['next_entrance']['frame']==N6
    assert entrance['next_entrance']['axes']==['era','size']
    # Audit the ordered vocabulary, including the two words with a shared tip.
    homes=entrance['next_entrance']['homes']
    words=json.loads((spec/'homes.json').read_text())
    source=json.loads((f6/'unit6-build/spec/house-examples.json').read_text())
    assert source['axes'][:2]==words['axes'][:2]==['era','size']
    assert words['axes'][2:]==['wood']
    assert len(homes)==len(words['rows'])==len(source['rows'])==12
    # The former third axis was never displayed in Unit 6. Compare exactly
    # the data on the incoming plane and check the new choice independently.
    assert all(all(a[k]==b[k] for k in ('word','era','size'))
               for a,b in zip(source['rows'],words['rows']))
    assert all(0 <= row['wood'] <= 10 for row in words['rows'])
    # Replacing the two comparisons must retain all twelve IDs and wood scores.
    material=json.loads((spec/'material-examples.json').read_text())
    assert material['axes']==['brick','stone','wood']
    axes=material['axes']
    house_scores=material['words']
    assert set(house_scores)=={r['word'] for r in words['rows']}
    assert [sum(r['example']==k for r in house_scores.values()) for k in axes]==[4,4,4]
    for source_row in words['rows']:
        row=house_scores[source_row['word']]
        scores=row['scores']
        assert len(scores)==3 and all(0<=v<=10 for v in scores)
        assert source_row['wood']==scores[2]
        assert row['example']==axes[scores.index(max(scores))] and scores.count(max(scores))==1
    for j in range(3):
        mean=sum(row['scores'][j] for row in house_scores.values())/12
        assert abs(mean-material['mean'][j])<1e-8
    assert [house_scores[w]['scores'][2] for w in ['cabin','high-rise']]==[9,1]
    assert [house_scores[w]['example'] for w in ['cabin','hut']]==['wood','wood']
    assert len({h['word'] for h in homes})==len(homes)
    for i,(drawing,row) in enumerate(zip(homes,words['rows'])):
        assert drawing['word']==row['word'] and drawing['id']=='Home %02d'%i
        for j,key in enumerate(words['axes'][:2]):
            local=(row[key]-words['mean'][j])*words['scale'][j]
            assert abs(drawing['xy'][j]-local)<1e-8,(key,drawing['word'])
    assert homes[0]['word']=='castle' and homes[2]['word']=='palace'
    assert homes[0]['xy']==homes[2]['xy']
    assert len({row['wood'] for row in words['rows']})>1
    assert sha(f6/'sources/dwellings05.blend')==sha(f7/'sources/dwellings05.blend')
    assert sha(f6/'dwellings05.py')==sha(f7/'dwellings05.py')
    scene=json.loads((spec/'map.json').read_text())
    for material_name in axes:
        offsets=[q['delta'] for q in house_scores.values() if q['example']==material_name]
        assert len(offsets)==4
        mean=[sum(a[j] for a in offsets)/4 for j in range(3)]
        shown=scene['illustration'][material_name]
        assert len(shown)==3 and max(abs(a-b) for a,b in zip(shown,mean))<1e-8
        assert house_scores[scene['word_links'][material_name]]['example']==material_name
    cue_data=json.loads((u7/'audio-work/cues07.json').read_text())
    n7=int(scene['frames'])
    assert n7==cue_data['frames']==N7, f'Check the {N7}-frame Unit 7 picture and cue clock'
    assert cue_data['samples_per_channel']==n7*SPF
    assert cue_data['sha256']==pins['seven']['audio-work/Unit-07.wav']
    assert scene['cues']=={b['id']:b['start'] for b in cue_data['beats']}
    assert tuple(b['id'] for b in cue_data['beats'])==UNIT7_BEATS, 'Check the order of Unit 7 cues'
    assert len(scene['cues'])==len(UNIT7_BEATS)
    last=0
    for b in cue_data['beats']:
        assert last<=b['start_sample']<b['end_sample_exclusive']<=n7*SPF,b['id']
        last=b['end_sample_exclusive']
        assert b['start_sample']==round(b['start']*RATE),b['id']
        assert b['start_frame']==1+b['start_sample']//SPF,b['id']
    return n7
def save_wav(p,pcm):
    with wave.open(str(p),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(pcm)
def rel(a,b):
    return '//'+Path(os.path.relpath(a,b)).as_posix()
def unit7_track(scene,root):
    """A pickup can change the recording without moving a single cue."""
    assert scene['unit_revision']=='R7'
    track=json.loads((root/'audio-work/cues07.json').read_text())
    snd,=[s for s in scene.sequence_editor.sequences if s.type=='SOUND']
    assert (snd.frame_final_start,snd.frame_final_duration,snd.mute,snd.volume)==(1,track['frames'],False,1.)
    assert snd.sound.packed_file, 'Missing packed Unit 7 recording'
    assert hashlib.sha256(snd.sound.packed_file.data).hexdigest()==track['sha256'], 'Stale packed Unit 7 recording'
    return track
def build(six,seven,output,joined):
    import bpy
    n7=checked_paths(six,seven,output,True)
    sc=bpy.context.scene
    sc.name='Direction • Unit 6 into Unit 7'
    sc.frame_start,sc.frame_end,sc.frame_step=1,N6+n7,1
    r=sc.render
    r.resolution_x,r.resolution_y,r.resolution_percentage=1280,720,100
    r.fps,r.fps_base=FPS,1
    r.use_sequencer,r.use_compositing=True,False
    r.filepath='//renders/Direction-06-07'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format,r.ffmpeg.codec,r.ffmpeg.audio_codec='MPEG4','H264','AAC'
    r.ffmpeg.audio_mixrate,r.ffmpeg.audio_bitrate=RATE,320
    r.ffmpeg.audio_channels='STEREO'
    sc.view_settings.view_transform,sc.view_settings.look='Standard','None'
    sc.sequencer_colorspace_settings.name='sRGB'
    sc.use_audio,sc.audio_volume,sc.sync_mode=True,1,'AUDIO_SYNC'
    ed=sc.sequence_editor_create()
    ed.channels[1].name,ed.channels[2].name='Paired stereo','Linked cameras'
    mix=ed.sequences.new_sound('06 + 07 • stereo',str(joined),1,1)
    assert abs(mix.frame_duration-sc.frame_end)<=1
    mix.frame_final_duration=sc.frame_end
    mix.sound.pack()
    mix.sound.filepath='//Direction-06-07-packed.wav'
    mix.show_waveform,mix.select=True,False
    sc['source_06']=rel(six,output.parent)
    sc['source_07']=rel(seven,output.parent)
    for unit,root,start,length,tag in [(6,six,1,N6,'COLOR_04'),(7,seven,N6+1,n7,'COLOR_05')]:
        path=picture(root,unit)
        with bpy.data.libraries.load(str(path),link=True) as (src,dst):
            assert len(src.scenes)==1
            dst.scenes=list(src.scenes)
        part=dst.scenes[0]
        assert (part.frame_start,part.frame_end,part.render.fps,part.render.fps_base)==(1,length,FPS,1)
        if unit==7:
            unit7_track(part,root)
        strip=ed.sequences.new_scene(part.name,part,2,start)
        strip.scene_input='CAMERA'
        strip.color_tag,strip.select=tag,False
        assert (strip.frame_final_start,strip.frame_final_end)==(start,start+length)
        sc.timeline_markers.new('Unit '+str(unit),frame=start)
        for m in part.timeline_markers:
            if 1<m.frame<=length:
                sc.timeline_markers.new(m.name,frame=start+m.frame-1)
        sc[f'source_{unit:02d}_hash']=sha(path)
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith('//'):
            lib.filepath=rel(Path(lib.filepath).resolve(),output.parent)
    sc.frame_set(1)
    for a in bpy.context.screen.areas:
        if a.type=='SEQUENCE_EDITOR':
            sp=a.spaces.active
            sp.show_region_ui=False
            if sp.view_type=='SEQUENCER':
                sp.show_seconds,sp.show_markers=True,True
                region=next(r for r in a.regions if r.type=='WINDOW')
                with bpy.context.temp_override(area=a,region=region):
                    bpy.ops.sequencer.view_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
    print('PAIR CREATED',sc.frame_end)
def shape(c):
    """Fingerprint the actual editable strokes, independent of Blender names."""
    import hashlib,json
    assert c.splines
    z=[]
    for sp in c.splines:
        assert sp.type=='POLY' and sp.points
        z.append((sp.use_cyclic_u,[(tuple(pt.co),pt.radius,pt.tilt) for pt in sp.points]))
    state=[c.dimensions,c.bevel_depth,c.bevel_resolution,c.use_fill_caps,z]
    return hashlib.sha256(json.dumps(state,separators=(',',':')).encode()).hexdigest()

def reference_bank(path,entries):
    import bpy
    keys=[(h['word'],k) for h in entries for k in ('rim','line','detail','gold')]
    names=['Dwelling | '+word+' | '+k for word,k in keys]
    # Pull only the reference curves into this disposable check. The paired
    # timeline and linked scenes are never saved during the inspection.
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        assert set(names)<=set(src.curves)
        dst.curves=names
    table={(c['headword'],c['stroke']):shape(c) for c in dst.curves}
    assert set(table)==set(keys)
    return table

def inspect_words(part,anchor,bank,lines):
    """Prove each displayed word retained its intended illustration."""
    assert part['dwellings_source_sha256']==bank
    checks=[]
    for i,home in enumerate(anchor['homes']):
        for section in ('rim','line','detail','gold'):
            stroke=part.objects['Home %02d | %s'%(i,section)]
            assert stroke['headword']==stroke.data['headword']==home['word']
            assert stroke['stroke']==stroke.data['stroke']==section
            assert stroke.parent==part.objects['Home %02d | building'%i]
            key=home['word'],section
            observed=shape(stroke.data)
            assert observed==lines[key],key
            checks.append(observed)
    return hashlib.sha256(''.join(checks).encode()).hexdigest()


def inspect_opening(part,graph,anchor,track):
    """Checking only the two frames at the cut misses a camera reset just after it."""
    import numpy as np
    cues={cue['id']:cue for cue in track['beats']}
    stop=1+int((cues['B068.1']['start_sample']+RATE//2)//SPF)
    assert stop==974 and cues['B066']['start_frame']==16
    cam=anchor['camera']
    world=np.array(cam['world'])
    lens=np.array([cam['lens'],cam['sensor_width'],*cam['shift']])
    plane=np.array(anchor['world'])
    registered=np.array(anchor['grid']['world'])
    landing_grid=part.objects[anchor['grid']['name']]
    hub=part.objects['Hub | house map']
    drawings=[part.objects[h['id']+' | line'] for h in anchor['homes']]
    centers=np.array([h['tip'] for h in anchor['homes']])
    tips=[part.objects['Tip | '+h['id']] for h in anchor['homes']]
    heads=[part.objects['House %02d • head'%i] for i in range(len(tips))]
    labels=[ob for ob in part.objects if ob.type=='FONT' and
            ob.data.body.lower() in ('boatness','houseboat','houseness','canoe','kayak','cutter')]
    worst={k:0.0 for k in ('camera','lens','map','grid','tips')}
    fewest=len(drawings)
    weakest=1.
    for i in range(1,stop+1):
        part.frame_set(i)
        obj=part.camera.evaluated_get(graph)
        grid=landing_grid.evaluated_get(graph)
        at=np.array([obj.data.lens,obj.data.sensor_width,obj.data.shift_x,obj.data.shift_y])
        current={'camera':np.array(obj.matrix_world)-world,'lens':at-lens,
                 'grid':np.array(grid.matrix_world)-registered,
                 'tips':np.array([t.evaluated_get(graph).matrix_world.translation for t in tips])-centers,
                 'map':np.array(hub.evaluated_get(graph).matrix_world)-plane}
        for k,v in current.items():
            err=float(np.max(np.abs(v)))
            assert err<2e-6,('Incoming map moved before the tilt',k,i,err)
            worst[k]=max(worst[k],err)
        assert not grid.hide_render
        weakest=min(weakest,float(grid['grid_alpha']))
        assert weakest>.05,('Grid vanished during the opening',i)
        visible=[q.evaluated_get(graph) for q in drawings]
        fewest=min(fewest,sum(not q.hide_render and q.color[3]>.05 for q in visible))
        assert fewest==12,('Opening pictures disappeared',i)
        for head in heads:
            q=head.evaluated_get(graph)
            assert not q.hide_render and q.color[3]>.05, ('Arrow vanished',i,q.name)
        for label in labels:
            q=label.evaluated_get(graph)
            assert q.hide_render or q.color[3]<.05,('Replayed the prior directions',i,q.name)
    part.frame_set(1)
    return dict(verified_frames=[1,stop],max_abs_error=worst,min_grid_alpha=weakest,
                opening_illustrations_through=stop,min_visible_drawings=fewest,
                checked_arrow_heads=len(heads)*stop)


def inspect(output,folder):
    import bpy
    import numpy as np
    sc=bpy.context.scene
    assert Path(bpy.data.filepath).resolve()==output
    def resolved(relpath):
        assert relpath.startswith('//')
        return (output.parent/relpath[2:]).resolve()
    u6,u7=resolved(sc['source_06']),resolved(sc['source_07'])
    n7=checked_paths(u6,u7,output,False)
    length=N6+n7
    assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,length,FPS,1)
    assert sc.use_audio and sc.render.use_sequencer and sc.audio_volume==1
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1280,720,100)
    ed=sc.sequence_editor
    assert len(ed.sequences_all)==3 and not any(c.mute for c in ed.channels)
    assert not any(c.mute for c in ed.sequences_all)
    mix,=[s for s in ed.sequences if s.type=='SOUND']
    assert (mix.channel,mix.frame_final_start,mix.frame_final_end,mix.volume)==(1,1,length+1,1.)
    assert mix.sound.packed_file and (mix.sound.samplerate,mix.sound.channels)==(RATE,'STEREO')
    strips=sorted([s for s in ed.sequences if s.type=='SCENE'],key=lambda s:s.frame_final_start)
    assert len(strips)==2
    libraries=[]
    for lib in bpy.data.libraries:
        assert not lib.is_missing and lib.filepath.startswith('//'),lib.filepath
        libraries.append(lib.filepath)
    for f in bpy.data.fonts:
        if not f.packed_file and f.filepath!='<builtin>':
            assert Path(bpy.path.abspath(f.filepath, library=f.library)).is_file(),f.filepath
    anchor=json.loads((u6/'filmwork/unit6-build/continuity.json').read_text())['next_entrance']
    bank=sha(u7/'filmwork/sources/dwellings05.blend')
    geometry=reference_bank(u7/'filmwork/sources/dwellings05.blend',anchor['homes'])
    fingerprints=[]
    snaps=[]
    word_cues={}
    for strip,unit,root,start,count,frame in zip(strips,[6,7],[u6,u7],[1,N6+1],[N6,n7],[N6,1]):
        part=strip.scene
        path=picture(root,unit)
        assert strip.channel==2 and strip.scene_input=='CAMERA'
        assert part.camera and resolved(part.library.filepath)==path
        assert part.frame_start==1 and part.frame_end==count
        assert (strip.frame_final_start,strip.frame_final_end)==(start,start+count)
        assert strip.frame_start==start and strip.frame_duration==count
        assert strip.scene_camera is None or strip.scene_camera==part.camera
        assert sc.timeline_markers['Unit '+str(unit)].frame==start
        assert sc[f'source_{unit:02d}_hash']==sha(path)
        if unit==7:
            track=unit7_track(part,root)
            for cue in track['beats']:
                name=cue['id']
                # Include the first audible sample even halfway into a frame.
                f=cue['start_sample']//SPF+1
                assert f==cue['start_frame'],name
                assert part.timeline_markers[name].frame==f,name
                assert sc.timeline_markers[name].frame==f+N6,name
                word_cues[name]=dict(local_frame=f,paired_frame=f+N6,
                                     paired_sample=N6*SPF+cue['start_sample'],
                                     paired_end_sample_exclusive=N6*SPF+cue['end_sample_exclusive'])
        # An inactive linked scene can return identity transforms. Make it
        # active in this disposable verification session before evaluating.
        bpy.context.window.scene=part
        layer=part.view_layers[0]
        for child in layer.layer_collection.children:
            child.exclude=False
        with bpy.context.temp_override(scene=part, view_layer=layer):
            part.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            camera=part.camera.evaluated_get(graph)
            assert graph.scene==part
            def world(key):
                return part.objects[key].evaluated_get(graph).matrix_world.copy()
            name=anchor['grid']['name']
            fingerprints.append(inspect_words(part,anchor,bank,geometry))
            d=dict(cam=np.array(camera.matrix_world),lens=[camera.data.lens,camera.data.sensor_width,camera.data.shift_x,camera.data.shift_y],
                   plane=np.array(world('Hub | house map')),grid=np.array(world(name)),
                   tips=[list(world('Tip | Home %02d'%i).translation) for i in range(12)],
                   homes=[np.array(world('Home %02d | building'%i)) for i in range(12)])
            print('EVAL',unit,frame,d['cam'][0],d['tips'][0])
            if unit==7:
                opening=inspect_opening(part,graph,anchor,track)
        snaps.append(d)
    bpy.context.window.scene=sc
    c=anchor['camera']
    truth=dict(cam=c['world'],lens=[c['lens'],c['sensor_width'],*c['shift']],plane=anchor['world'],
               grid=anchor['grid']['world'],tips=[h['tip']for h in anchor['homes']],
               homes=[h['drawing']for h in anchor['homes']])
    for snap in snaps:
        for k,v in snap.items():
            assert np.max(np.abs(np.asarray(v)-np.asarray(truth[k])))<2e-6,k
    deltas={k:float(np.max(np.abs(np.asarray(snaps[0][k])-np.asarray(snaps[1][k])))) for k in snaps[0]}
    print('JOIN DELTAS',deltas,flush=True)
    assert max(deltas.values())<2e-6,deltas
    assert len(set(fingerprints))==1
    proof={}
    pcm=raw_sound(u6,u7,n7,proof)
    expected=folder/'expected.wav'
    save_wav(expected,pcm)
    assert sha(expected)==hashlib.sha256(mix.sound.packed_file.data).hexdigest()
    actual=folder/'playback.wav'
    bpy.ops.sound.mixdown(filepath=str(actual),container='WAV',codec='PCM',format='S16',accuracy=128)
    with wave.open(str(actual)) as w:
        print('PCM',w.getparams(),length*SPF,flush=True)
        assert w.getnchannels()==2 and w.getframerate()==RATE and w.getsampwidth()==2
        pad=w.getnframes()-length*SPF
        assert 0<=pad<=128,pad
        buf=w.readframes(length*SPF)
        # Blender 4.3 writes up to one silent mixdown block beyond the scene.
        if pad:assert abs(np.frombuffer(w.readframes(pad),'<i2')).max()<=1
    delta=np.frombuffer(buf,'<i2').astype(np.int32)-np.frombuffer(pcm,'<i2')
    error=int(np.max(np.abs(delta)))
    print('MAX PCM ERROR',error,flush=True)
    assert error<=2
    (folder/'sources.json').write_text(json.dumps([str(picture(u6,6)),str(picture(u7,7))]))
    report=dict(frames=length,fps=FPS,cut_frame=N6+1,cut_s=N6/FPS,sample_rate=RATE,stereo_samples=length*SPF,
                sources=[dict(unit=i,hash=sc[f'source_{i:02d}_hash'],start=s.frame_final_start,end=s.frame_final_end-1)
                         for i,s in zip([6,7],strips)],relative_libraries=libraries,
                sha256_pcm=hashlib.sha256(pcm).hexdigest(),max_error_s16=error,silent_padding_in_test_only=pad,
                join_abs_max=deltas,sha256_blend=sha(output),opening=opening,
                word_order=[h['word'] for h in anchor['homes']],drawing_bank_sha256=bank,cue_frames=word_cues,
                checked_curves_per_unit=len(geometry),word_geometry_sha256=fingerprints[0],
                packed_unit7_wav_sha256=track['sha256'],
                source_pins_sha256=sha(PINS),paired_mix=proof,paired_wav_sha256=sha(expected))
    (folder/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PAIR CHECK PASSED',length)
def render_frame(folder,role):
    """Render the requested seam frames without saving any project edits."""
    import bpy
    s=bpy.context.scene
    for scene in bpy.data.scenes:
        settings=scene.render
        settings.image_settings.file_format='PNG'
        settings.image_settings.color_mode='RGB'
        settings.dither_intensity=0
        settings.resolution_percentage=100
        settings.threads_mode='FIXED'
        settings.threads=2
    for frame in {'six':[N6],'seven':[1],'pair':[N6,N6+1]}[role]:
        s.frame_set(frame)
        s.render.filepath=str(folder/f'{role}-{frame}.png')
        bpy.ops.render.render(write_still=True,scene=s.name)

def rendered_join(output,folder):
    """Test the two freshly opened originals and the separate edited project."""
    import numpy as np
    six,seven=json.loads((folder/'sources.json').read_text())
    for role,source in [('pair',output),('six',six),('seven',seven)]:
        subprocess.run(BLENDER+[str(source),'-P',str(SELF),'--','render',str(folder),role],check=True)
    def pixels(prefix,frame):
        path=folder/f'{prefix}-{frame}.png'
        rgb=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(path),
                                     '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'])
        return np.frombuffer(rgb,'u1').astype(np.int16).reshape(720,1280,3)
    def diff(a,b):
        d=np.abs(a-b)
        return dict(mean=float(d.mean()),largest=int(d.max()),pixels=int(np.count_nonzero(d.max(axis=2))))
    report={}
    left,right=pixels('pair',N6),pixels('pair',N6+1)
    for role,frame,view in [('six',N6,left),('seven',1,right)]:
        d=diff(view,pixels(role,frame))
        print('FRAME CHECK',role,d,flush=True)
        assert view.std()>5 and d['largest']<=2 and d['mean']<.01,d
        report[role]=d
    seam=diff(left,right)
    # Small antialiasing differences between the two scene graphs are expected.
    # Thousands of changed pixels or a large mean error indicate a visible cut.
    print('SEAM',seam,flush=True)
    assert seam['mean']<.1 and seam['pixels']<5000,seam
    report['across_cut']=seam
    return report

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='mode',required=True)
    b=sub.add_parser('build')
    for arg in ['six','seven','output']:b.add_argument(arg,type=Path)
    v=sub.add_parser('check')
    v.add_argument('output',type=Path)
    for command in (b,v):
        command.add_argument('--render-join',action='store_true',
                             help='Render the end and start of each unit and compare them with the paired timeline')
    opt=cli.parse_args()
    out=opt.output.resolve()
    if opt.mode=='build':
        u6,u7=opt.six.resolve(),opt.seven.resolve()
        n7=checked_paths(u6,u7,out,True)
    elif not out.is_file():
        raise ValueError('Choose the existing paired Blender file')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t)
        if opt.mode=='build':
            wav=tmp/'Direction-06-07-packed.wav'
            save_wav(wav,raw_sound(u6,u7,n7))
            subprocess.run(BLENDER+['--app-template','Video_Editing','-P',str(SELF),'--','make',str(u6),str(u7),str(out),str(wav)],check=True)
            wav.unlink()
        subprocess.run(BLENDER+[str(out),'-P',str(SELF),'--','inspect',str(out),str(tmp)],check=True)
        if opt.render_join:
            report=json.loads((tmp/'results.json').read_text())
            report['compared_rgb8']=rendered_join(out,tmp)
            (tmp/'results.json').write_text(json.dumps(report,indent=2)+'\n')
        # Render checks can outlast a simultaneous revision of either unit.
        # Refuse to certify an edit if any pinned source changed meanwhile.
        paths=json.loads((tmp/'sources.json').read_text())
        left,right=(Path(p).parents[2] for p in paths)
        checked_paths(left,right,out,False)
        report=json.loads((tmp/'results.json').read_text())
        assert report['source_pins_sha256']==sha(PINS) and report['sha256_blend']==sha(out)
        assert [sha(Path(f)) for f in paths]==[r['hash'] for r in report['sources']]
        print((tmp/'results.json').read_text())
        if opt.mode=='build':
            with out.with_suffix('.checks.json').open('xb') as fp:
                fp.write((tmp/'results.json').read_bytes())
if __name__=='__main__':
    if '--' in sys.argv and '-P' in sys.argv:
        op,*args=sys.argv[sys.argv.index('--')+1:]
        if op=='make':build(*map(Path,args))
        elif op=='inspect':inspect(*map(Path,args))
        elif op=='render':render_frame(Path(args[0]),args[1])
        else:raise ValueError(op)
    else:main()
