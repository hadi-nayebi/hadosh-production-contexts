"""Pair a finished linked picture with a measured incoming Unit 9 and the corresponding stereo mix."""
from pathlib import Path
import json,sys,hashlib,bpy,wave
here=Path(__file__).resolve().parent
W=here.parent
sys.path.insert(0,str(W));sys.dont_write_bytecode=True
import verify_scene as q

def attach(scene,exit_file,version):
    incoming=q.read(exit_file);speech=q.read(W/'conform/speech.json');clock=q.read(W/'conform/clock.json')
    ctx=speech['scoreClock']
    assert ctx['musicStart']==incoming['score_sample_next']
    assert ctx['priorFrames']==incoming['frames'] and ctx['priorExitSHA256']==q.digest(exit_file)
    assert ctx['priorTimingSHA256']==q.digest(W/'prior'/version/'timing.json')
    assert len(speech['paragraphs'])==83 and scene.frame_end==speech['totalFrames']==7654
    assert q.read(W/'conform/clock.json')['knots']==json.loads(scene['source_clock'])
    test=q.opening(scene,incoming)
    print('Joined pose and motion',test,flush=True)
    a=W/'conform/mix.wav'
    with wave.open(str(a)) as f:assert f.getparams()[:4]==(2,3,48000,7654*1600)
    assert q.digest(a)==speech['mixSHA256']
    strip,=scene.sequence_editor.sequences
    prev=strip.sound
    scene.sequence_editor.sequences.remove(strip);bpy.data.sounds.remove(prev,do_unlink=True)
    st=scene.sequence_editor.sequences.new_sound('Unit 10 • Boat plus ness',q.REL_MIX,1,1)
    st.sound.pack();st.sound.filepath=q.REL_MIX
    assert hashlib.sha256(st.sound.packed_file.data).hexdigest()==speech['mixSHA256']
    assert st.frame_final_duration==scene.frame_end
    for p in speech['paragraphs']:scene.timeline_markers[p['id']].frame=round(p['start']*30)+1
    marker,=[m for m in scene.timeline_markers if m.name.startswith('09 R') and m.frame==1]
    marker.name=f'09 {version} + 1 frame'
    scene['prior_exit_sha256']=q.digest(exit_file)
    scene['score_sample_start']=incoming['score_sample_next']
    scene['mix_sha256']=speech['mixSHA256']
    scene['speech_sha256']=q.digest(W/'conform/speech.json')
    scene['clock_sha256']=q.digest(W/'conform/clock.json')
    scene.camera['source']=f"09 {version} • sample {incoming['frames']+1} • 35 mm"
    scene.name='10 • Boat plus ness • R4'
    scene['handoff']='Unit 9 '+version
    scene['release_guide']='README.md'
    scene.frame_set(1)
    q.timeline(scene,speech,clock)

if __name__=='__main__':
    output=W/q.SCENE
    assert not output.exists() and output.parent==Path(bpy.data.filepath).resolve().parent
    version='R5'
    attach(bpy.context.scene,W/('Unit-09-'+version+'-exit.json'),version)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
