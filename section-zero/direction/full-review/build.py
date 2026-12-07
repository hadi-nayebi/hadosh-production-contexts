"""Build the Section Zero review from the approved plates and revised beat reads."""
from pathlib import Path
import sys,json,math,subprocess as sp
import cv2 as cv
import numpy as np
from audio_pass import D,SOURCE,B,N,SEL
import priority_picture as priority
from vector_art import GOLD, MINT, INK, ease, glow, text
from functools import lru_cache

cv.setNumThreads(1)
CLOCK=json.loads((D/'mix_clock.json').read_text())
BECOME={a:k for k,(a,end) in B.items()}
FULL_SHIFT=9137+4539-4551
FRAME_SIZE=(720,1280,3)
CHAPTERS={1:'Workshop',49:'Inside the computer',83:'Across languages',87:'The dictionary test',90:'From a word to tokens',94:'Text calculator',106:'Back to the workshop'}

def range_alpha(t,a,b,in_=0.28,out=.28):
    return ease(t,a,a+in_)*(1-ease(t,b-out,b))

class Read:
    def __init__(self,name):
        self.name=name
        self.cap=cv.VideoCapture(str(D/'in'/(name+'.mp4')))
        if not self.cap.isOpened():raise ValueError(name)
        self.at=-1
    def frame(self,i):
        if i<self.at or i-self.at>50:
            self.cap.set(cv.CAP_PROP_POS_FRAMES,i)
            self.at=i-1
        while self.at<i:
            previous=getattr(self,"value",None)
            ok,self.value=self.cap.read()
            self.at+=1
            if not ok:
                if self.name=='prior' and i==13194 and self.at==i:
                    # This source's final declared presentation frame can be
                    # omitted by the OpenCV decoder. Read it through FFmpeg.
                    got=sp.check_output(['ffmpeg','-v','error','-ss','439.800000',
                        '-i',str(D/'in/prior.mp4'),'-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','-'])
                    if len(got)==720*1280*3:
                        self.value=np.frombuffer(got,np.uint8).reshape(FRAME_SIZE)
                    else:
                        self.value=previous
                    continue
                raise ValueError((self.name,i,self.at))
        return self.value
    def close(self):self.cap.release()

@lru_cache(16)
def opening_sample(t):
    reader=Read('opening')
    f=reader.frame(round(30*t)).copy()
    reader.close()
    return f

def accent(im,p,r,color,a):
    glow(im,np.asarray(p),r,np.asarray(color),a)

def section_time(j):
    for a,b,scale in ((36.67,39.50,.205),(121.43,126.97,.11),(235.3,240.48,.23)):
        t=j/30
        if a<t<b:
            f=(t-a)/(b-a)
            return round(j+scale*30*np.sin(2*np.pi*f)*np.sin(np.pi*f)**2)
    return j

def plaque(im,t):
    # Read the original moving label from its embossed glyphs. Restore the
    # corresponding rail pixels from the clean hold in the same locked shot.
    a=range_alpha(t,97.48,103.34,.40,.38)
    if a<.005:return
    frame=opening_sample(99.)
    template=frame[427:458,524:649]
    result=cv.matchTemplate(im[418:466,295:1090],template,cv.TM_CCOEFF_NORMED)
    _,strength,_,(x,y)=cv.minMaxLoc(result)
    if strength<.82:return
    x+=295-21
    y+=418-14
    if not (407<=y<=418 and 310<=x and x+173<=1091):return
    h,w=59,173
    src=im[y:y+h,x:x+w].copy()
    clean=opening_sample(95.5)[y:y+h,x:x+w]
    y2=y+126
    cv.addWeighted(clean,a,im[y:y+h,x:x+w],1-a,0,im[y:y+h,x:x+w])
    layer=im[y2:y2+h,x:x+w]
    mask=np.ones((h,w),np.float32)
    cv.rectangle(mask,(1,1),(w-2,h-2),1,-1)
    taper=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None,:],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None])
    alpha=(np.clip(taper/5,0,1)*a)[:,:,None]
    layer[:]=layer*(1-alpha)+src*alpha

def workshop(im,t,b):
    if b==7:
        vis=range_alpha(t,27.94,31.09,.31,.26)
        accent(im,(1042,267),36,(59,165,255),.28*vis)
        # Warm the actual engraved lettering while keeping its material and pose.
        part=im[251:292,690:1000]
        bgr=part.astype('f4')
        cool=(bgr[:,:,0]>.84*bgr[:,:,2])&(bgr.mean(2)>126)
        bgr[cool]=bgr[cool]*(1-.16*vis)+np.array([144,203,238])*(.16*vis)
        part[:]=np.clip(bgr,0,255)
    elif b==18:
        plaque(im,t)
    elif b==31:
        # Preserve the actual additions. Follow the first new selected direction
        # with light localized at the original left cluster instead of adding plaques.
        a=range_alpha(t,190.42,191.42,.18,.42)
        accent(im,(420,389),61,(36,93,122),a*.14)
    elif b==37:
        # A one-time ripple follows the original reference sheet, before the lift.
        a=range_alpha(t,240.92,243.62,.15,.41)
        if a>.005:
            center=490.
            y,x=np.mgrid[90:279,40:1240]
            span=45+550*ease(t,241.05,243.36)
            mask=np.exp(-((np.abs(x-center)-span)/68)**2)*np.exp(-((y-202)/41)**2)*a
            roi=im[90:279,40:1240]
            # Restrict the cue to the high-frequency bluish strokes already drawn.
            diff=roi.astype('f4')-cv.GaussianBlur(roi,(5,5),1.1).astype('f4')
            mask*=np.clip((diff[:,:,0]-diff[:,:,2]-.4)/12,0,1)
            roi[:]=np.clip(roi+mask[:,:,None]*np.array([58,47,27]),0,255)
    elif b==38:
        # The warm point is the speedboat footprint already rendered at this
        # registered position. A flat ring marks it with no new projected line.
        a=range_alpha(t,247.45,252.83,.21,.5)
        if a>.005:
            lay=im.copy()
            cv.ellipse(lay,(477,601),(14,7),0,0,360,(33,100,174),2,cv.LINE_AA)
            cv.addWeighted(lay,a*.95,im,1-a*.95,0,dst=im)
    elif b==43:
        a=range_alpha(t,271.35,275.55,.32,.53)
        if a:
            # The scene's original bracket and ceramic nameplates carry the pair.
            # Apply only a small luminance lift to the existing label region.
            r=im[522:584,343:649]
            l=cv.GaussianBlur(r,(0,0),7)
            r[:]=np.clip(r+(r.astype('f4')-l.astype('f4'))*.18*a,0,255)
    return im

def computer(im,b,t,source_t):
    if b==70:
        # The visible tier labels remain material categories. The alternative
        # price comparison is spoken while retaining this established graph.
        x1,y1,x2,y2=81,599,570,675
        clean=im.copy()
        clean[y1:y2,x1:x2]=priority.old.void[y1:y2,x1:x2]
        # Apply only during the original optional-properties callout.
        a=range_alpha(t,.12,6.85,.46,.47)
        cv.addWeighted(clean,a,im,1-a,0,dst=im)
    if b==79:
        a=range_alpha(t,.19,max(2.,B[79][1]/30-B[79][0]/30-.16),.42,.50)
        if a>0:text(im,'Concept space',640,70,29,a*.87,INK)
    return im

def suite():
    readers={k:Read(k) for k,_,_ in SOURCE}
    target=D/(sys.argv[1] if len(sys.argv)>1 else 'Section-Zero-Full-Review.mp4')
    proc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y',
                   '-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','pipe:0','-i',str(D/'mix.wav'),
                   '-map','0:v','-map','1:a','-c:v','libx264','-threads:v','7','-preset','veryfast','-crf','16',
                   '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                   '-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(target)],stdin=sp.PIPE)
    beat=1
    changed_frames={k:q['frames_added'] for k,q in ((int(j),o) for j,o in CLOCK.items())}
    base=readers['prior'].frame(B[83][0]-FULL_SHIFT).copy()
    carry=None
    output=0
    try:
        row=0
        for key,a,bound in SOURCE:
            reader=readers[key]
            for index in range(a,bound):
                if row in BECOME:beat=BECOME[row]
                start,end=B[beat]
                clock=CLOCK.get(str(beat),{})
                extra=changed_frames.get(beat,0)
                d=(end-start+extra)/30
                t=max(0.,(row-start)/30)
                base_index=section_time(index) if key=='opening' else index
                im=reader.frame(base_index).copy()
                if key=='opening':
                    im=workshop(im,row/30,beat)
                elif 83<=beat<=91:
                    im=priority.priority(beat,t,d,clock,base)
                    if beat==91:carry=im.copy()
                elif beat==92 and carry is not None:
                    k=ease(t,.02,.45)
                    if k<1:im=cv.addWeighted(carry,1-k,im,k,0)
                else:
                    im=computer(im,beat,t,row/30)
                proc.stdin.write(im.tobytes())
                output+=1
                if row+1==end and extra:
                    for e in range(extra):
                        extra_t=(end-start+e)/30
                        still=priority.priority(beat,extra_t,d,clock,base) if 83<=beat<=91 else im
                        proc.stdin.write(still.tobytes())
                        output+=1
                        if beat==91:carry=still.copy()
                if row%1800==0:print('processed',row,flush=True)
                row+=1
    finally:
        proc.stdin.close()
        for r in readers.values():r.close()
        status=proc.wait()
    if status or output!=N+sum(changed_frames.values()):
        raise ValueError((status,output,N,changed_frames))
    expected={}; shift=0
    for n,(a,b) in B.items():
        add=changed_frames.get(n,0)
        expected[n]=dict(start=(a+shift)/30,end=(b+shift+add)/30,line=SEL.get(n))
        shift+=add
    (D/'final_clock.json').write_text(json.dumps(expected,indent=2))
    return target

if __name__=='__main__':
    suite()
