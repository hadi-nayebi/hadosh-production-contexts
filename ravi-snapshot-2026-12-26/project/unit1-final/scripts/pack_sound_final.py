"""Add the rule-compliant sound to the FINAL Unit 1 blend: channel 1 = the untouched Unit 1 score from frame 1
(one strip, no cuts, volume only); channel 2 = nine voice strips at the FINAL frames. All packed."""
import bpy, json, os
U=os.path.expanduser('~/workspace/projects/section-zero-blender/work/u1src/u1audio')
log=json.load(open(os.environ['LOG']))
sc=bpy.context.scene; ed=sc.sequence_editor_create()
for s in list(ed.sequences_all):
    if s.type=='SOUND': ed.sequences.remove(s)
m=ed.sequences.new_sound('Music (one continuous score, volume only)',os.path.join(U,'score.wav'),1,1); m.volume=1.0
for t in log['takes']:
    v=ed.sequences.new_sound(t['beat'],os.path.join(U,'takes',t['beat']+'.wav'),2,t['final_frame'])
ed.channels[1].name='Music'; ed.channels[2].name='Voice'
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
sc.render.ffmpeg.audio_mixrate=48000
bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUTB'],compress=True)
print('PACKED',[(s.name,s.frame_final_start,s.frame_final_end) for s in sorted(ed.sequences_all,key=lambda s:(s.channel,s.frame_final_start))])
