"""Retain the workshop lesson and polish its visible objects and handoff rhythm."""
import argparse
import json
from pathlib import Path
import subprocess as sp
from collections import deque

import cv2 as cv
import numpy as np

from vector_art import WIDTH,HEIGHT,ease

FPS=30
BASE=Path(__file__).resolve().parent
N=9137
# Coupled color adjustments follow the existing physical lighting, not a new overlay vocabulary.
STYLE={
    "lift":(1.06,.94,.74),
    "definition":(.86,1.,1.12),
    "warm":(.65,.94,1.47),
    "quiet":(-.48,-.59,-.63),
    "screen":(.91,1.10,.97),
}


def grade(im,t):
    # Gentle midtone protection in the wide opening and on the cream tray.
    if t<4.5:
        a=ease(t,0.,.68)*(1-ease(t,3.55,4.5))
        im=cv.convertScaleAbs(im,alpha=1+.012*a,beta=0)
    # Preserve the two shutters; temper the large near-white bounce on the speed photograph.
    for cue in (205.30,261.77):
        if abs(t-cue)<.8:
            # Leaving the actual white flash edges intact avoids a doubled shutter peak.
            g=ease(t,cue-.30,cue+.06)*(1-ease(t,cue+.28,cue+.61))
            if g>.01:
                k=np.max(im,axis=2)
                lift=np.maximum(k.astype('f4')-196,0)*g*.090
                im=np.uint8(np.clip(im-lift[...,None],0,255))
    return im


def overlay(im,row,t,cache):
    t0=row["peak"]
    strength=ease(t,t0-row["rise"],t0)*(1-ease(t,t0+row["hold"],t0+row["hold"]+row["release"]))
    if strength<.003:
        return
    ident=row["id"]
    if ident not in cache:
        x,y=row["center"]
        rx,ry=row["radius"]
        l,r=max(0,x-rx),min(WIDTH,x+rx+1)
        a,b=max(0,y-ry),min(HEIGHT,y+ry+1)
        xx=(np.arange(l,r)[None,:]-x)/(rx*.52)
        yy=(np.arange(a,b)[:,None]-y)/(ry*.52)
        field=np.maximum(0,np.exp(-(xx*xx+yy*yy)*1.5)-.022)
        cache[ident]=(l,r,a,b,field.astype('f4'))
    l,r,a,b,field=cache[ident]
    cut=im[a:b,l:r]
    power=field*(row["intensity"]*strength)
    m=np.max(cut,axis=2).astype('f4')
    # A luminance rolloff prevents the ivory props and CRT labels from bleaching.
    protection=np.clip((263-m)/103,.25,1)
    color=np.asarray(STYLE[row["treatment"]],dtype='f4')
    lift=power*protection
    cut[:]=np.uint8(np.clip(cut+lift[...,None]*color,0,255))
    if row["treatment"] in ("definition","screen"):
        soft=cv.GaussianBlur(cut,(3,3),.65)
        sharpen=(cut.astype('f4')-soft)*((field*strength*.18)[...,None])
        cut[:]=np.uint8(np.clip(cut+sharpen,0,255))


class SourceFrames:
    """Read the existing moving camera pose, with a bounded adjacent-frame hold."""
    def __init__(self,path):
        self.cap=cv.VideoCapture(str(path))
        self.cache=deque(maxlen=64)
        self.last=-1

    def at(self,frame):
        left=int(frame)
        right=min(N-1,left+1)
        while self.last<right:
            ok,rgb=self.cap.read()
            assert ok,self.last+1
            self.cache.append(rgb)
            self.last+=1
        low=self.cache[len(self.cache)-1-(self.last-left)]
        if right==left or frame-left<.001:
            return low.copy()
        high=self.cache[len(self.cache)-1-(self.last-right)]
        alpha=float(frame-left)
        return cv.addWeighted(low,1-alpha,high,alpha,0)


def time_map(poses):
    # Smoothly match fixed times on either side. The audio and the scene boundary never move.
    from scipy.interpolate import PchipInterpolator
    result=[]
    for row in poses:
        knots=np.array(row["anchors"])
        result.append((row["id"],knots[0,0],knots[-1,0],PchipInterpolator(knots[:,0],knots[:,1])))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    cfg=json.loads((BASE/"opening-cues.json").read_text())
    reader=SourceFrames(args.master)
    camera=time_map(json.loads((BASE/"opening-camera-cues.json").read_text()))
    process=sp.Popen(["ffmpeg","-nostdin","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24",
                      "-r","30","-s","1280x720","-i","-","-i",str(args.master),"-map","0:v","-map","1:a",
                      "-frames:v",str(N),"-c:v","libx264","-preset","veryfast","-threads","4","-crf","16",
                      "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(args.output)],stdin=sp.PIPE)
    seen=set()
    cache={}
    for n in range(N):
        t=n/FPS
        source=t
        for camera_id,a,b,spline in camera:
            if a<t<b:
                source=float(spline(t))
                seen.add(camera_id)
                break
        im=grade(reader.at(source*FPS),t)
        for row in cfg:
            if row["peak"]-row["rise"]<t<row["peak"]+row["hold"]+row["release"]:
                overlay(im,row,t,cache)
                seen.add(row["id"])
        process.stdin.write(im.tobytes())
    process.stdin.close()
    assert process.wait()==0
    assert len(seen)==len(cfg)+len(camera),(len(seen),len(cfg),len(camera))
    print(len(seen),"workshop lighting and camera cues; audio and boundary retained")


if __name__=="__main__":
    main()
