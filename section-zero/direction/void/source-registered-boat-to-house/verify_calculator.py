"""Verify the preserved section and the encoded joins into the new beats."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess as sp

import numpy as np

FPS=30
BASE_FRAMES=8962


def probe(file, *args):
    out=sp.check_output(["ffprobe","-v","error",*args,"-of","json",str(file)])
    return json.loads(out)


def packets(file, stream):
    args=("-select_streams",stream,"-show_packets","-show_data_hash","sha256",
          "-show_entries","packet=pts,dts,data_hash")
    return probe(file,*args)["packets"]


def sampled_frame(file, frame):
    cmd=["ffmpeg","-v","error","-ss",f"{frame/FPS:.9f}","-i",str(file),"-frames:v","1",
         "-pix_fmt","rgb24","-f","rawvideo","-"]
    b=sp.check_output(cmd)
    assert len(b)==1280*720*3, frame
    return np.frombuffer(b,dtype="uint8").astype("int16")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("baseline",type=Path)
    cli.add_argument("film",type=Path)
    args=cli.parse_args()
    clock=json.loads(args.film.with_suffix(".timing.json").read_text())
    proof={"prefix":{},"joins":{}}
    for stream in ("v:0","a:0"):
        old,new=(packets(x,stream) for x in (args.baseline,args.film))
        assert [p["data_hash"] for p in old]==[p["data_hash"] for p in new[:len(old)]],stream
        assert all(int(a["dts"])<int(b["dts"]) for a,b in zip(new,new[1:])),stream
        if stream=="v:0":
            assert sorted(int(p["pts"]) for p in new)==list(range(0,len(new)*512,512))
        proof["prefix"][stream]=len(old)
    count=BASE_FRAMES+sum(round(row["seconds"]*FPS) for row in clock.values())
    media=probe(args.film,"-show_entries","stream=codec_type,start_time,duration,nb_frames")
    assert int(media["streams"][0]["nb_frames"])==count
    assert all(abs(float(s["duration"])-count/FPS)<.01 for s in media["streams"])
    for beat,row in clock.items():
        join=BASE_FRAMES+round(row["offset"]*FPS)
        last,first=(sampled_frame(args.film,i) for i in (join-1,join))
        difference=float(np.mean(abs(last-first)))
        assert difference<1.35,(beat,difference)
        proof["joins"][beat]={"first_frame":join,"mean_rgb_difference":round(difference,5)}
    proof["seconds"]=count/FPS
    proof["sha256"]=hashlib.file_digest(args.film.open("rb"),"sha256").hexdigest()
    print(json.dumps(proof,indent=2))


if __name__=="__main__":
    main()
