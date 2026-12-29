"""Linked chapter master. No unit list or absolute paths in the saved edit."""
import os
from pathlib import Path
import bpy

def create(p,job):
    s=bpy.context.scene
    s.name=p.data['name']+' • '+p.data['film']
    s['Chapter revision']=job['revision']
    s.frame_start=1
    s.frame_end=p.length
    s.frame_step=1
    r=s.render
    r.fps,r.fps_base=p.fps,1.
    r.resolution_x,r.resolution_y=p.data['dimensions']
    r.resolution_percentage=100
    r.use_sequencer=True
    r.use_compositing=False
    r.filepath='//out/Chapter-1'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format,r.ffmpeg.codec,r.ffmpeg.audio_codec='MPEG4','H264','AAC'
    r.ffmpeg.audio_mixrate=p.data['audio_hz']
    s.view_settings.view_transform,s.view_settings.look='Standard','None'
    s.sequencer_colorspace_settings.name='sRGB'
    s.use_audio=True
    s.sync_mode='AUDIO_SYNC'
    ed=s.sequence_editor_create()
    ed.channels[1].name='Stereo master'
    ed.channels[2].name='Linked cameras'
    ed.channels[3].name='Approved cadence'
    if p.data.get('mix'):
        sound=ed.sequences.new_sound('Continuous mix',str(p.root/p.data['mix']),1,1)
        if abs(sound.frame_duration-p.length)>1:raise ValueError('Audio length and chapter clock disagree')
        sound.frame_final_duration=p.length
        sound.show_waveform=True
        sound.select=False
    guide=bpy.data.texts.new('Edit Chapter 1')
    guide.write(s.name+'\n\n')
    for i,u in p.units.items():
        f=p.offset[i]+1
        name=f"{i:02d} • {u['title']}"
        with bpy.data.libraries.load(str(p.root/u['scene']),link=True) as (src,dst):
            if len(src.scenes)!=1:raise ValueError('Expected one generated scene')
            dst.scenes=list(src.scenes)
        unit=dst.scenes[0]
        if (unit.frame_start,unit.frame_end)!=(1,u['frames']):raise ValueError('Incorrect scene clock')
        shot=ed.sequences.new_scene(name,unit,2,f)
        shot.scene_input='CAMERA'
        shot.color_tag='COLOR_%02d'%(1+(i+2)%8)
        shot.select=False
        s.timeline_markers.new(name,frame=f)
        guide.write(f"{name}\n{f:,}–{f+u['frames']-1:,}    {u['scene']}\n\n")
    for c in p.cues:
        if c['unit'] in p.offset:
            s.timeline_markers.new(f"{c['unit']:02} • {c['cue']}",frame=p.offset[c['unit']]+c['local'])
    if job.get('conform'):
        strip=ed.sequences.new_movie('Chapter 1 • held and composited',str(p.root/job['conform']),3,1)
        if strip.frame_duration!=p.length:raise ValueError('Stale review duration')
        strip.filepath='//'+job['conform']
        strip.select=False
        s['Picture file sha256']=job['conform_sha']
        guide.write('Channel 3 shows the current export. Mute it to see the continuous cameras.\n')
    else:guide.write('Camera inspection only. Build the movie to add the approved cadence.\n')
    guide.write('Open a linked unit separately. For a durable change, use studio.py edit.\n'
                'To capture a supported custom property, save a copy and run studio.py capture.\n')
    guide.cursor_set(0,character=0)
    for area in bpy.context.screen.areas:
        if area.type=='FILE_BROWSER':
            area.type='TEXT_EDITOR'
            a=area.spaces.active
            a.text=guide
            a.show_word_wrap=True
            a.show_line_numbers=False
        elif area.type=='SEQUENCE_EDITOR':
            a=area.spaces.active
            a.show_region_ui=False
            if a.view_type=='SEQUENCER':
                a.show_seconds=True
                a.show_markers=True
                reg=next(x for x in area.regions if x.type=='WINDOW')
                with bpy.context.temp_override(area=area,region=reg):
                    bpy.ops.sequencer.view_all()
    s.frame_set(1)

def check(p,job):
    s=bpy.context.scene
    assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,p.length,p.fps,1)
    assert s['Chapter revision']==job['revision']
    all_strips=list(s.sequence_editor.sequences_all)
    shots=sorted([x for x in all_strips if x.type=='SCENE'],key=lambda x:x.frame_final_start)
    assert len(shots)==len(p.units)
    for strip,(i,u) in zip(shots,p.units.items(),strict=True):
        sc=strip.scene
        assert sc.camera and sc['Chapter unit']==i and strip.scene_input=='CAMERA'
        assert sc.library.filepath=='//'+u['scene'],sc.library.filepath
        assert not strip.mute and (strip.frame_final_start,strip.frame_final_end)==(p.offset[i]+1,p.offset[i]+u['frames']+1)
        for f in (1,u['frames']):
            sc.frame_set(f)
            assert sc.camera and not sc.camera.is_missing
    sounds=[x for x in all_strips if x.type=='SOUND']
    if p.data.get('mix'):
        sound,=sounds
        assert sound.sound.filepath=='//'+p.data['mix']
        assert sound.frame_final_duration==p.length and sound.frame_final_start==1
        assert sound.sound.samplerate==p.data['audio_hz'] and sound.sound.channels=='STEREO'
    else:assert not sounds
    for lib in bpy.data.libraries:
        assert not lib.is_missing and lib.filepath.startswith('//'),lib.filepath
        target=Path(bpy.path.abspath(lib.filepath)).resolve()
        assert target.is_file() and target.is_relative_to(p.root),target
    if job.get('conform'):
        movie,=[x for x in all_strips if x.type=='MOVIE']
        assert movie.frame_duration==p.length and movie.filepath=='//'+job['conform']
        assert s['Picture file sha256']==job['conform_sha']
    print('MASTER',len(shots),'linked scenes',len(bpy.data.libraries),'libraries',p.length,'frames',len(sounds),'mix')
