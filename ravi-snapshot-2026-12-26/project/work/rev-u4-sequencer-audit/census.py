import json, sys
sys.path.insert(0, "/home/hatch/workspace/projects/section-zero-blender/work/u4-sequencer-audit")
import audit
P="/home/hatch/workspace/projects/section-zero-blender"
for unit, files in [("u4",[("dump-v3","unit4-build/dump/dump-v3.json",None),("sdna-v3","unit4-build/dump/sdna-v3.json","strips"),("geom-v3","unit4-build/dump/geom-v3.json","strips")]),
                    ("u3",[("dump-v9","unit3-build/dump/dump-v9.json",None),("sdna-v6","unit3-build/dump/sdna-v6.json","strips"),("geom-v6","unit3-build/dump/geom-v6.json","strips")])]:
    for label,path,key in files:
        d=json.load(open(f"{P}/{path}")); s=d["sequencer"]
        strips=s["strips"] if isinstance(s,dict) else s
        types=sorted({str(x.get("type")) for x in strips})
        outside=[t for t in types if t not in audit.KNOWN_TYPES]
        print(unit,label,"strips",len(strips),"types",types,"count_outside",len(outside),
              "seq_keys",sorted(s.keys()) if isinstance(s,dict) else "list")
d=json.load(open(f"{P}/unit4-build/dump/sdna-v3.json"))
print("u4 scene frame",d["scene"]["frame_start"],d["scene"]["frame_end"],"fps",d["scene"]["fps"],
      "seq_present",d["scene"]["sequencer_present"],"sound_db",d["scene"]["sound_datablocks"])
g=json.load(open(f"{P}/unit4-build/dump/geom-v3.json"))
print("geom seq_present",g["scene"]["sequencer_present"],"sound_db",g["scene"]["sound_datablocks"])
dv=json.load(open(f"{P}/unit4-build/dump/dump-v3.json"))
print("use_sequencer",dv["scene"]["render_post"]["use_sequencer"])
spec=json.load(open(f"{P}/unit3-build/spec/sound.json"))
print("u3 spec strips",len(spec["strips"]),"layer",spec["layer"],"mix_frames",spec["mix"]["frames"],"takes",len(spec["mix"]["takes"]),spec["mix"]["kit"])
# unseen plants builder did not contain
base=dict(name="Voice B036",type="SOUND",channel=1,final_start=1,final_end=100,volume=1.0,volume_keys=[],volume_animated=False,mute=False)
def m(**kw): r=dict(base); r.update(kw); return r
plants=[("type AUDIO",m(type="AUDIO")),("type MULTICAM",m(type="MULTICAM")),("type SOUND trailing space",m(type="SOUND ")),
 ("type list",m(type=["SOUND"])),("volume huge",m(volume=1e9)),("volume key negative value",m(volume_keys=[[10,-2.0]],volume_animated=True)),
 ("volume key outside range",m(volume_keys=[[5000,0.5]],volume_animated=True)),("channel huge",m(channel=10**6)),
 ("fractional start",m(final_start=1.5)),("whitespace name",m(name=" ")),("mute int 1",m(mute=1)),
 ("duplicate peer not incl self",None),("overlap peer nan range",None),("role audio name",m(name="Audio narration take"))]
for label,rec in plants:
    try:
        if label=="duplicate peer not incl self": got=audit.judge(m(),[m(channel=2)])
        elif label=="overlap peer nan range": got=audit.judge(m(),[m(),m(name="Music",final_start=float("nan"))])
        else: got=audit.judge(rec,[rec])
    except Exception as e: got=f"RAISES {type(e).__name__}"
    print("plant",label,"->",got)
print("classify audio-name role",audit.classify(m(name="Audio narration take")))
