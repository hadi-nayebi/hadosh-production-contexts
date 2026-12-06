"""Render one revised beat at a time and assemble the computer-only review."""
import argparse
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile
from difflib import SequenceMatcher

import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
from scipy.io import wavfile

from conceptual_scenes import Film,FPS,WIDTH,HEIGHT
from continue_direction import pcm,invoke,level,soften,underscore, RATE
import render as old

ROOT=Path(__file__).resolve().parent
BASE_FRAMES=8029
BASE_SOUND_FRAMES=8024
AUDIO_LEAD_SAMPLES=(BASE_FRAMES-BASE_SOUND_FRAMES)*1600
ALL=list(range(74,97))
VOICE_START={74:.42, 75:.47, 76:.58, 77:.52, 78:.44, 79:.38, 80:.42, 81:.48,
             82:.39, 83:.46, 84:.64, 85:.44, 86:.55, 87:.48, 88:.50, 89:.47,
             90:.43, 91:.49, 92:.56, 93:.48, 94:.52, 95:.72, 96:1.12}
HOLD_AFTER={76:1.2,77:1.10,83:.88,84:1.08,85:.78,86:1.02,92:1.00,95:1.5,96:2.1}



def normalize(w):
    return re.sub(r"[^a-z0-9]","",w.lower())


def align(script, heard):
    src=[normalize(w) for w in script.split()]
    dst=[normalize(w["word"]) for w in heard]
    # Identify the final script phrase wherever a recognizable final sequence ends.
    final=SequenceMatcher(None,src,dst,autojunk=False).get_matching_blocks()
    valid=[block for block in final if block.size and block.a+block.size>=len(src)-2]
    if not valid:
        raise ValueError(("Could not align final speech",script,dst))
    stop=valid[-1].b+valid[-1].size
    matches=SequenceMatcher(None,dst[:stop],src,autojunk=False)
    out=[]
    for tag,i,j,a,b in matches.get_opcodes():
        if tag=="equal":
            out.extend(dict(heard[i+k],word=script.split()[a+k]) for k in range(j-i))
        elif b>a:
            tail=heard[min(max(i,j-1),stop-1)]
            head=heard[min(i,stop-1)]
            times=np.linspace(head["start"],tail["end"],b-a+1)
            out.extend(dict(word=w,start=float(x),end=float(y)) for w,x,y in zip(script.split()[a:b],times[:-1],times[1:]))
    return out,heard[stop:]


def make_plan():
    plan=json.loads((ROOT/"story-timeline.json").read_text())
    timing=json.loads((ROOT/"voice-timing.json").read_text())
    ends=json.loads((ROOT/"voice-end-overrides.json").read_text())
    cursor=0.
    for beat,item in plan.items():
        identity=int(beat)
        words,extra=align(item["line"],timing[beat])
        origin=max(0.,words[0]["start"]-.125)
        delay=VOICE_START[identity]
        end=words[-1]["end"]+.24
        if extra and extra[0]["start"]>words[-1]["end"]+.06 and extra[0].get("conf",0)>.65:
            end=min(end,extra[0]["start"]+.010)
        if beat in ends:
            end=ends[beat]["end"]
        duration=max(item["seconds"],end-origin+delay+HOLD_AFTER.get(identity,.74))
        item["seconds"]=float(np.ceil(duration*FPS)/FPS)
        speed=1.
        item.update(offset=cursor,voice_start=delay,source_start=origin,source_end=end,speed=speed)
        item["words"]=[dict(w,start=delay+(w["start"]-origin)/speed,end=delay+(w["end"]-origin)/speed) for w in words]
        item["excluded_tail"]=[w["word"] for w in extra]
        cursor+=item["seconds"]
    return plan


def section_tail(base):
    raw=sp.check_output(["ffmpeg","-v","error","-ss",f"{(BASE_FRAMES-1)/FPS:.9f}",
                         "-i",str(base),"-frames:v","1","-pix_fmt","bgr24","-f","rawvideo","-"])
    assert len(raw)==WIDTH*HEIGHT*3
    # Match the preceding dark RGB reference through the additional YUV conversion.
    return np.uint8(np.clip(np.frombuffer(raw,np.uint8).reshape(HEIGHT,WIDTH,3).astype("i2")+2,0,255))


def sheet(film,beat,row,output):
    samples=[0,.82]+[row["seconds"]*i/10 for i in range(2,10)]+[row["seconds"]-1/FPS]
    w,h=426,240
    canvas=Image.new("RGB",(w*3,((len(samples)+2)//3)*(h+22)))
    draw=ImageDraw.Draw(canvas)
    for i,t in enumerate(samples):
        f=film.view(beat,t)
        x,y=(i%3)*w,(i//3)*(h+22)
        canvas.paste(Image.fromarray(cv.cvtColor(cv.resize(f,(w,h),interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB)),(x,y))
        words=[q["word"] for q in row["words"] if q["start"]<=t<=q["end"]]
        draw.text((x+8,y+h+2),f"{beat}  {t:4.2f}  {' '.join(words)}",fill="white")
    canvas.save(output,quality=90)


def render(film,beat,row,out):
    process=sp.Popen(["ffmpeg","-v","error","-nostdin","-y","-f","rawvideo","-pix_fmt","bgr24",
                      "-s","1280x720","-framerate","30","-i","-","-an","-c:v","libx264",
                      "-crf","13" if beat in (74,78,95,96) else "16","-preset","veryfast","-threads","4",
                      "-bf","0","-x264-params","repeat-headers=1","-pix_fmt","yuv420p",
                      "-video_track_timescale","15360",str(out)],stdin=sp.PIPE)
    try:
        for idx in range(round(row["seconds"]*FPS)):
            process.stdin.write(film.view(beat,idx/FPS).tobytes())
    finally:
        process.stdin.close()
        assert process.wait()==0


def score_cut(master,n):
    intro=9069/FPS
    begin=9137/FPS-intro+BASE_SOUND_FRAMES/FPS
    samples=n*1600
    early=underscore(master,begin+12)
    beginning=early[round(begin*RATE):].copy()
    if len(beginning)==0:
        raise ValueError("Missing existing music handoff")
    eq="highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2"
    bed=pcm(old.D/"score.mp3",42.,249.,eq).copy()
    fade=2*RATE
    target=np.sqrt(np.mean(beginning[-fade:]**2))
    bed*=min(.34,target/max(.0001,np.sqrt(np.mean(bed[:fade]**2))))
    cross=np.linspace(0,1,fade)[:,None]
    work=np.concatenate((beginning[:-fade],beginning[-fade:]*(1-cross)+bed[:fade]*cross,bed[fade:]))
    while len(work)<samples:
        work=np.concatenate((work[:-fade],work[-fade:]*(1-cross)+bed[:fade]*cross,bed[fade:]))
    return work[:samples].copy()


def soundtrack(base,master,plan,out_frames):
    score=score_cut(master,out_frames+BASE_FRAMES-BASE_SOUND_FRAMES)
    old_sound=pcm(base)
    frame_sample=BASE_SOUND_FRAMES*1600
    window=round(.12*RATE)
    fade=np.linspace(0,1,window)[:,None]
    score[:window]=old_sound[frame_sample-window:frame_sample]*(1-fade)+score[:window]*fade
    opening=AUDIO_LEAD_SAMPLES+round(plan["96"]["offset"]*RATE)
    last=np.arange(len(score)-opening)/RATE
    factor=np.interp(last,[0.,1.,3.4,6.8,9.],[1.,.85,.43,.25,.10])
    score[opening:]*=factor[:,None]
    river=pcm(ROOT/"assets/river-ambience.mp3")[:len(last)]
    assert len(river)==len(last)
    water_gain=.025/max(.001,np.sqrt(np.mean(river**2)))
    entry=np.interp(last,[0,.87,3.63,6.0,9.0],[.12,.23,.76,1,1])
    score[opening:]+=river*water_gain*entry[:,None]
    reference=level(pcm(master,297.9,300.9))
    for beat,item in plan.items():
        af=f'atempo={item["speed"]:.8f}' if item["speed"]>1.0001 else "anull"
        dry=pcm(ROOT/f"takes/voice{beat}.wav",item["source_start"],item["source_end"],af).copy()
        soften(dry,round(.021*RATE))
        dry*=min(.77/max(.001,abs(dry).max()),reference/max(.001,level(dry)))
        k=AUDIO_LEAD_SAMPLES+round((item["offset"]+item["voice_start"])*RATE)
        score[k:k+len(dry)]+=dry
    assert float(abs(score).max())<.97
    return score


def assemble(base,master,plan,directory,output):
    add_frames=round(sum(row["seconds"]*FPS for row in plan.values()))
    sound=soundtrack(base,master,plan,add_frames)
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        invoke("-i",base,"-map","0:v:0","-frames:v",BASE_FRAMES,"-c","copy",d/"prefix.mp4")
        cuts=f"file '{d/'prefix.mp4'}'\nduration {BASE_FRAMES/FPS:.9f}\n"
        for k,row in plan.items():
            p=directory/f"beat-{k}.mp4"
            if not p.is_file():
                raise FileNotFoundError(p)
            cuts+=f"file '{p}'\nduration {row['seconds']:.9f}\n"
        (d/"parts.txt").write_text(cuts)
        invoke("-f","concat","-auto_convert","0","-safe","0","-i",d/"parts.txt","-c","copy",
               "-bsf:v","setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512",d/"video.mp4")
        invoke("-i",base,"-map","0:a:0","-c","copy","-f","adts",d/"prefix.aac")
        original_audio=(d/"prefix.aac").read_bytes()
        cut_at=(BASE_SOUND_FRAMES*1600+1023)//1024+1
        i=packets=0
        while packets<cut_at:
            size=((original_audio[i+3]&3)<<11)+(original_audio[i+4]<<3)+(original_audio[i+5]>>5)
            assert original_audio[i]==255 and size>7
            i+=size
            packets+=1
        body=original_audio[:i]
        skip=(packets-1)*1024-BASE_SOUND_FRAMES*1600
        assert 0<=skip<=1024
        wavfile.write(d/"new.wav",RATE,sound[skip:])
        invoke("-i",d/"new.wav","-c:a","aac","-b:a","192k","-f","adts",d/"new.aac")
        tail=(d/"new.aac").read_bytes()
        head=((tail[3]&3)<<11)+(tail[4]<<3)+(tail[5]>>5)
        (d/"full.aac").write_bytes(body+tail[head:])
        limit=(BASE_FRAMES+add_frames)*1600
        clock=f"aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{limit}-(N-1)*1024)"
        invoke("-i",d/"video.mp4","-f","aac","-i",d/"full.aac","-map","0:v:0","-map","1:a:0",
               "-c","copy","-bsf:a",clock,"-movflags","+faststart",output)
    output.with_suffix(".timing.json").write_text(json.dumps(plan,indent=2,ensure_ascii=False))


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("section",type=Path)
    cli.add_argument("--beat",type=int,choices=ALL)
    cli.add_argument("--sheet",action="store_true")
    cli.add_argument("--master",type=Path)
    cli.add_argument("--output",type=Path)
    cli.add_argument("--directory",type=Path,default=ROOT/"renders")
    args=cli.parse_args()
    plan=make_plan()
    directory=args.directory.resolve()
    directory.mkdir(exist_ok=True,parents=True)
    if args.beat is not None:
        b=args.beat
        film=Film(section_tail(args.section),plan)
        if args.sheet:
            sheet(film,b,plan[str(b)],directory/f"beat-{b}-review.jpg")
        else:
            render(film,b,plan[str(b)],directory/f"beat-{b}.mp4")
    else:
        if not args.master or not args.output:
            cli.error("assembly uses --master and --output")
        assemble(args.section,args.master,plan,directory,args.output)


if __name__=="__main__":
    main()
