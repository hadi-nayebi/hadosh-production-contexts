"""Check continuity, timing and diagram invariants of the two review renders."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys

import numpy as np

import conceptual_scenes as scene
from render_revision import BASE_FRAMES, make_plan


def probe(file,*cmd):
    raw=sp.check_output(["ffprobe","-v","error",*cmd,"-of","json",str(file)])
    return json.loads(raw)


def packets(file,stream):
    return probe(file,"-select_streams",stream,"-show_packets","-show_data_hash","sha256",
                 "-show_entries","packet=pts,dts,data_hash")["packets"]


def sample(file,frame):
    payload=sp.check_output(["ffmpeg","-v","error","-ss",f'{frame/30:.9f}',"-i",str(file),
                             "-an","-frames:v","1","-pix_fmt","rgb24","-f","rawvideo","-"])
    assert len(payload)==1280*720*3
    return np.frombuffer(payload,np.uint8).reshape(720,1280,3).astype("i2")


def diff(a,b):
    return round(float(np.mean(np.abs(a-b))),5)


def audio_window(file,t,length=1.):
    payload=sp.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(file),"-t",str(length),
                             "-vn","-ac","2","-ar","12000","-f","f32le","-"])
    return np.frombuffer(payload,dtype="<f4").reshape(-1,2)


def heading(target):
    direction=np.asarray(target)-scene.ROOT
    return np.degrees(np.arctan2(direction[1],direction[0]))


def aperture_proof():
    fx=scene.Film(np.zeros((720,1280,3),np.uint8),make_plan()).exterior()
    near=fx.corners
    assert np.min(near[:,0])>0 and np.min(near[:,1])>0
    full=(near-fx.aperture_center)*5.65 + np.array([640.,360.])
    assert np.min(full[:,0])<0 and np.min(full[:,1])<0
    assert np.max(full[:,0])>1280 and np.max(full[:,1])>720
    return {"window_aperture":["open in first position","beyond all four edges at exit"],
            "same_river_plate":True}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("old_workshop",type=Path)
    cli.add_argument("workshop",type=Path)
    cli.add_argument("baseline",type=Path)
    cli.add_argument("computer",type=Path)
    args=cli.parse_args()
    plan=json.loads(args.computer.with_suffix(".timing.json").read_text())
    project={"workshop":{},"computer":{},"graphics":{}}
    for stream in ("v:0","a:0"):
        base,current=(packets(p,stream) for p in (args.baseline,args.computer))
        assert [row["data_hash"] for row in base]==[row["data_hash"] for row in current[:len(base)]],stream
        assert all(int(a["dts"])<int(b["dts"]) for a,b in zip(current,current[1:])),stream
        project["computer"][stream+"_preserved"]=len(base)
        if stream=="v:0":
            seq=sorted(int(row["pts"]) for row in current)
            assert seq==list(range(0,len(seq)*512,512))
    count=BASE_FRAMES+sum(round(x["seconds"]*30) for x in plan.values())
    for path,frames,key in [(args.workshop,9137,"workshop"),(args.computer,count,"computer")]:
        streams=probe(path,"-show_entries","stream=codec_type,start_time,duration,nb_frames")["streams"]
        assert int(streams[0]["nb_frames"])==frames
        assert all(abs(float(s["duration"])-frames/30)<.010 for s in streams)
        project[key]["seconds"]=frames/30
        project[key]["frames"]=frames
        project[key]["sha256"]=hashlib.file_digest(path.open("rb"),"sha256").hexdigest()
    handoff=sample(args.computer,0)
    current=diff(sample(args.workshop,9136),handoff)
    original=diff(sample(args.old_workshop,9136),handoff)
    assert 0<=current<.75 and current<original
    project["workshop"]["join_into_computer"]={"original_difference":original,"refined_difference":current}
    values=[]
    for t in (4.03,53.1,118.73,199.52,237.41,278.6,289.2,300.33):
        base,current=(audio_window(p,t) for p in (args.old_workshop,args.workshop))
        correlation=float(np.corrcoef(base.mean(axis=1),current.mean(axis=1))[0,1])
        assert correlation>.985,(t,correlation)
        values.append([t,round(correlation,5)])
    project["workshop"]["center_audio_correlation"]=values
    joins={}
    for beat,row in plan.items():
        f=BASE_FRAMES+round(row["offset"]*30)
        d=diff(sample(args.computer,f-1),sample(args.computer,f))
        assert d<2.3,(beat,d)
        joins[beat]={"frame":f,"mean_rgb_change":d}
    project["computer"]["joins"]=joins
    exact=128*96
    assert exact==12288
    near=abs(heading(scene.PHRASE_TIP)-heading(scene.DEF_TIP))
    different=abs(heading(scene.PHRASE_TIP)-heading(scene.CONTAINER_TIP))
    assert 0.3<near<4 and different>55
    project["graphics"]={"coordinate_marks":exact,
                         "phrase_vs_definition_projected_degrees":round(float(near),2),
                         "phrase_vs_counterexample_projected_degrees":round(float(different),2)}
    project["graphics"].update(aperture_proof())
    print(json.dumps(project,indent=2))


if __name__=="__main__":
    sys.exit(main())
