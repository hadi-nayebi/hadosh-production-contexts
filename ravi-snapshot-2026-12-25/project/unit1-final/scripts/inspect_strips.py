import bpy
sc=bpy.context.scene; print('SCENE',sc.name,sc.frame_start,sc.frame_end)
for s in sorted(sc.sequence_editor.sequences_all,key=lambda s:(s.channel,s.frame_final_start)) if sc.sequence_editor else []:
    print('STRIP',s.type,s.channel,s.name,s.frame_final_start,s.frame_final_end,getattr(s,'sound',None) and s.sound.filepath, getattr(s,'sound',None) and bool(s.sound.packed_file), round(getattr(s,'volume',0),3))
