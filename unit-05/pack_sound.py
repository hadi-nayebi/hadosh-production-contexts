"""Pack an existing silent Unit 5 project in Blender 4.3.2.

Place this helper beside a stems directory with the private recordings, then run
blender -b Direction-05.blend --python-exit-code 1 -P pack_sound.py
Optional environment variables are UNIT_SOUND (path to the stems directory),
SAVED (path to the new project) and MIXCHECK (a fresh WAV path for verification).
"""
import os, json, wave
from pathlib import Path
import bpy

def add_sound(sc, folder):
    root=Path(folder).resolve()
    manifest=json.loads((root/'u5-strips.json').read_text())
    cue_sheet=json.loads((root/'u5.json').read_text())
    assert sc.get('unit')==5 and sc.camera
    assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,manifest['frames'],30,1)
    assert not (sc.sequence_editor and sc.sequence_editor.sequences), 'Use a silent picture scene.'
    assert not bpy.data.sounds, 'A silent copy without audio datablocks is required.'
    assert all(sc.timeline_markers[b['id']].frame==b['start'] for b in cue_sheet['beats'])
    assert [b['id'] for b in cue_sheet['beats'] if b['text']]==[b['id'] for b in manifest['strips']]
    ed=sc.sequence_editor_create()
    def add(name,path,channel,first,last):
        file=(root/path).resolve()
        assert file.parent==root
        with wave.open(str(file),'rb') as src:
            assert (src.getframerate(),src.getsampwidth(),src.getnchannels(),src.getnframes())==(48000,3,3-channel,(last-first+1)*1600),path
        strip=ed.sequences.new_sound(name,str(file),channel,first)
        assert (strip.frame_final_start,strip.frame_final_end)==(first,last+1)
        strip.volume=1 if channel==1 else 2**.5
        if channel==2:strip.sound_offset=-.5/48000
        strip.color_tag='COLOR_05' if channel==1 else 'COLOR_03'
        strip.show_waveform=True
        strip.select=False
        return strip
    add('Music','u5-score.wav',1,1,sc.frame_end)
    prev=0
    for row in manifest['strips']:
        assert row['start']>prev
        strip=add(row['id']+'  /  Voice',row['file'],2,row['start'],row['end'])
        strip['beat_id']=row['id']
        prev=row['end']
    ed.channels[1].name='Music'
    ed.channels[2].name='Narration'
    sc.sync_mode='AUDIO_SYNC'
    sc.use_audio=sc.use_audio_scrub=True
    sc.render.use_sequencer=True
    sc.render.image_settings.file_format='FFMPEG'
    ff=sc.render.ffmpeg
    ff.format,ff.codec,ff.constant_rate_factor='MPEG4','H264','HIGH'
    ff.audio_codec,ff.audio_mixrate,ff.audio_bitrate='AAC',48000,256
    ff.audio_channels='STEREO'
    sc.render.filepath='//exports/Direction-Unit-05-'
    guide=next((t for t in bpy.data.texts if t.name.startswith('START HERE')),None)
    if guide:
        guide.write('\nSOUND\nIn the Video Sequencer, press Home to see all tracks. Channel 1 carries music. Channel 2 carries ten separate voice cues. The lift in B049.1 has no speech. The pause after Look closer is in B052.1. The audio travels inside this file.\n')
        guide.cursor_set(0,character=0)
    bpy.ops.file.pack_all()
    assert len(bpy.data.sounds)==11
    for snd in bpy.data.sounds:
        assert snd.packed_file and snd.packed_file.size>44
        snd.filepath='//stems/'+Path(snd.filepath).name
    sc.frame_set(1)
    return ed

def main():
    root=Path(os.getenv('UNIT_SOUND',str(Path(__file__).resolve().parent/'stems')))
    src=Path(bpy.data.filepath).resolve()
    target=Path(os.getenv('SAVED',str(src.with_name('Direction-05-Audio.blend')))).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise FileExistsError(target)
    sc=bpy.context.scene
    add_sound(sc,root)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('PACKED',target.name,'frames',sc.frame_end,'stereo music plus ten speech strips')
    if os.environ.get('MIXCHECK'):
        path=Path(os.environ['MIXCHECK']).resolve()
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists():raise FileExistsError(path)
        bpy.ops.wm.open_mainfile(filepath=str(target))
        assert len(bpy.data.sounds)==11 and all(s.packed_file for s in bpy.data.sounds)
        bpy.ops.sound.mixdown(filepath=str(path),container='WAV',codec='PCM',format='S24',accuracy=800,mixrate=48000,channels='STEREO',split_channels=False)
        # Blender can append the remainder of the last mixer buffer even when its
        # strip is silent. Keep exactly the frame range for the verification WAV.
        count=bpy.context.scene.frame_end*1600
        with wave.open(str(path),'rb') as f:
            assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,3,48000)
            assert count<=f.getnframes()<=count+800
            body=f.readframes(count)
            tail=f.readframes(800)
        if tail:
            residual=max(abs(int.from_bytes(tail[i:i+3],'little',signed=True)) for i in range(0,len(tail),3))
            assert residual<=128,'Check the last audible sample before truncation'
            print('Mixer post-roll outside the picture',len(tail)//6,'sample frames. Final residual',residual)
            with wave.open(str(path),'wb') as f:
                f.setnchannels(2)
                f.setsampwidth(3)
                f.setframerate(48000)
                f.writeframes(body)
if __name__=='__main__':main()
