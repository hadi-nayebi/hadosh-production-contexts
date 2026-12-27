import bpy, os, sys, json
out=os.environ['OUT']; os.makedirs(out,exist_ok=True)
info=[]
for sc in bpy.data.scenes:
    if sc.sequence_editor:
        for s in sc.sequence_editor.sequences_all:
            if s.type=='SOUND':
                info.append(dict(scene=sc.name,name=s.name,ch=s.channel,start=s.frame_final_start,end=s.frame_final_end,vol=s.volume,file=s.sound.filepath))
for snd in bpy.data.sounds:
    if snd.packed_file:
        fn=os.path.basename(snd.filepath) or snd.name
        open(os.path.join(out,fn),'wb').write(snd.packed_file.data)
json.dump(info,open(os.path.join(out,'strips.json'),'w'),indent=1)
print('EXTRACTED',len(bpy.data.sounds))
