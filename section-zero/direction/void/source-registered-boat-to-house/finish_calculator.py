"""Render or inspect one calculator beat. Assemble the reviewed beats after the computer cut."""
import argparse
from pathlib import Path
import json
import subprocess as sp
import tempfile

import cv2 as cv
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw

from continue_direction import invoke, pcm, level, soften, underscore, RATE, r
from calculator_scenes import FPS, W, H, Scenes

HERE=Path(__file__).resolve().parent
BASE_FRAMES=8962


def sources(base, plan_path, voice_alignment):
    if not base.is_file():
        raise FileNotFoundError(base)
    plan=json.loads(plan_path.read_text())
    alignment=json.loads(voice_alignment.read_text())
    tail = sp.check_output(["ffmpeg","-v","error","-ss",f"{(BASE_FRAMES-1)/FPS:.9f}",
                             "-i",str(base),"-frames:v","1","-pix_fmt","bgr24","-f","rawvideo","-"])
    assert len(tail)==W*H*3
    ending=np.frombuffer(tail,np.uint8).reshape(H,W,3)
    # Counter the measured two-level RGB drop when decoding the original dark
    # reference and converting it back through limited-range YUV at this join.
    ending=np.uint8(np.clip(ending.astype("int16")+2,0,255))
    for key,row in plan.items():
        raw=alignment[key]
        remove=row.get("trim_words",0)
        words=raw[:-remove] if remove else raw
        delay=row.get("voice_start",.39)
        offset=max(0,words[0]["start"]-.11)
        finish=words[-1]["end"]+row.get("tail",.075)
        rate=max(1.,(finish-offset)/(row["seconds"]-delay-.89))
        assert rate<1.23,(key,rate)
        row["seconds"]=round(row["seconds"]*FPS)/FPS
        row["source_start"]=offset
        row["source_end"]=finish
        row["speed"]=rate
        row["voice_start"]=delay
        row["words"]=[dict(w,start=delay+(w["start"]-offset)/rate,
                          end=delay+(w["end"]-offset)/rate) for w in words]
    return Scenes(ending,plan),plan


def contact_sheet(scenes,beat,row,target):
    duration=row["seconds"]
    stamps=sorted(set([0,.52]+[duration*i/10 for i in range(1,10)]+[duration-1/FPS]))
    cols=3
    small=(426,240)
    out=Image.new("RGB",(cols*small[0],((len(stamps)+cols-1)//cols)*266))
    draw=ImageDraw.Draw(out)
    for i,t in enumerate(stamps):
        x,y=(i%cols)*small[0],(i//cols)*266
        frame=scenes.view(beat,t)
        out.paste(Image.fromarray(cv.cvtColor(cv.resize(frame,small),cv.COLOR_BGR2RGB)),(x,y))
        active=[w["word"] for w in row["words"] if w["start"]<=t<=w["end"]]
        draw.text((x+7,y+243),f"{beat} | {t:4.2f}  {' '.join(active)}",fill="white")
    out.save(target,quality=91)


def render(scenes,beat,row,target):
    encoder=sp.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pixel_format","bgr24",
        "-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-","-an","-c:v","libx264",
        "-crf","12" if beat in (78,86,87) else "16","-preset","veryfast","-threads","4","-bf","0","-x264-params","repeat-headers=1",
        "-pix_fmt","yuv420p","-video_track_timescale","15360",str(target)],stdin=sp.PIPE)
    try:
        for idx in range(round(row["seconds"]*FPS)):
            image=scenes.view(beat,idx/FPS)
            encoder.stdin.write(image.tobytes())
    finally:
        encoder.stdin.close()
        assert encoder.wait()==0


def continuation_score(master,seconds):
    first_src=9069/FPS
    offset=9137/FPS-first_src+BASE_FRAMES/FPS
    entire=underscore(master,offset+seconds)
    head=entire[round(offset*RATE):round((offset+seconds)*RATE)].copy()
    count=round(seconds*RATE)
    if len(head)<count:
        overlap=2*RATE
        need=count-len(head)+overlap
        eq="highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2"
        head_tail=head[-overlap:]
        extra=pcm(r.D/"score.mp3",42.,42.+(need+.04*RATE)/RATE,eq)[:need]
        slope=np.linspace(0,1,overlap)[:,None]
        below=.018/max(.0001,np.sqrt(np.mean(extra[:overlap]**2)))
        gain=np.sqrt(np.mean(head_tail**2))/max(.0001,np.sqrt(np.mean(extra[:overlap]**2)))
        extra=extra*min(max(gain,.25*below),4*below)
        return np.concatenate((head[:-overlap],head_tail*(1-slope)+extra[:overlap]*slope,
                               extra[overlap:]))
    return head


def assembly(base, master, plan, render_directory, audio_sources, output):
    items=list(plan.items())
    assert [int(b) for b,_ in items]==list(range(78,88))
    count=round(sum(row["seconds"]*FPS for _,row in items))
    samples=count*1600
    mix=continuation_score(master,count/FPS)
    assert len(mix)==samples
    existing=pcm(base)
    old_samples=BASE_FRAMES*1600
    assert len(existing)>=old_samples
    # Continue the music from the exported section, matching its quiet tail.
    fade=round(.14*RATE)
    bridge=existing[old_samples-fade:old_samples].copy()
    weights=np.linspace(0,1,fade)[:,None]
    mix[:fade]=bridge*(1-weights)+mix[:fade]*weights
    river_start=round(plan["87"]["offset"]*RATE)
    river_time=np.arange(samples-river_start)/RATE
    music_level=np.interp(river_time,[0.,2.1,4.9,6.8,9.3],[1.,.94,.44,.31,.12])
    mix[river_start:]*=music_level[:,None]
    ambience=pcm(audio_sources/"river-ambience.mp3")[:samples-river_start]
    assert len(ambience)==samples-river_start
    gain=.024/np.sqrt(np.mean(ambience**2))
    room_tone=np.interp(river_time,[0.,1.15,3.,5.1,9.5],[0.,0.,.68,1.,1.])
    mix[river_start:]+=ambience*gain*room_tone[:,None]
    ref=level(pcm(master,297.9,300.9))
    for key,row in items:
        tempo=f'atempo={row["speed"]:.8f}' if row["speed"]>1.0001 else "anull"
        dry=pcm(audio_sources/f"voice{key}.wav",row["source_start"],row["source_end"],tempo).copy()
        soften(dry,round(.014*RATE))
        dry*=min(.8/abs(dry).max(),ref/level(dry))
        first=round((row["offset"]+row["voice_start"])*RATE)
        mix[first:first+len(dry)]+=dry
        row["peak"]=float(abs(dry).max())
    assert abs(mix).max()<.98
    with tempfile.TemporaryDirectory() as d:
        td=Path(d)
        # Preserve the prior AAC packet payloads. Extend at the next frame boundary.
        invoke("-i",base,"-map","0:a:0","-c","copy","-f","adts",td/"prefix.aac")
        prefix=(td/"prefix.aac").read_bytes()
        packet_count=0
        i=0
        while i<len(prefix):
            packet_length=((prefix[i+3]&3)<<11)+(prefix[i+4]<<3)+(prefix[i+5]>>5)
            assert packet_length>7 and prefix[i]==255
            i+=packet_length
            packet_count+=1
        skip=(packet_count-1)*1024-old_samples
        assert 0<=skip<=1024,(packet_count,skip)
        wavfile.write(td/"continuation.wav",RATE,mix[skip:])
        invoke("-i",td/"continuation.wav","-c:a","aac","-b:a","192k",
               "-f","adts",td/"new.aac")
        tail=(td/"new.aac").read_bytes()
        prime=((tail[3]&3)<<11)+(tail[4]<<3)+(tail[5]>>5)
        (td/"sound.aac").write_bytes(prefix+tail[prime:])
        invoke("-i",base,"-map","0:v:0","-c","copy",td/"prefix.mp4")
        file_list=f"file '{td/'prefix.mp4'}'\nduration {BASE_FRAMES/FPS:.9f}\n"
        for key,row in items:
            file_list+=f"file '{render_directory/f'beat-{key}.mp4'}'\nduration {row['seconds']:.9f}\n"
        (td/"parts.txt").write_text(file_list)
        # Correct the concat demuxer's per-file millisecond quantization back to 30 fps.
        invoke("-f","concat","-auto_convert","0","-safe","0","-i",td/"parts.txt",
               "-c","copy","-bsf:v","setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512",
               td/"image.mp4")
        limit=old_samples+samples
        timestamp=f"aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{limit}-(N-1)*1024)"
        invoke("-i",td/"image.mp4","-f","aac","-i",td/"sound.aac",
               "-map","0:v:0","-map","1:a:0","-c","copy","-bsf:a",timestamp,
               "-movflags","+faststart",output)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--section",type=Path,required=True)
    cli.add_argument("--beat",type=int,choices=range(78,88))
    cli.add_argument("--sheet",action="store_true")
    cli.add_argument("--directory",type=Path,default=HERE/"renders")
    cli.add_argument("--sources",type=Path,default=HERE)
    cli.add_argument("--master",type=Path)
    cli.add_argument("--output",type=Path)
    args=cli.parse_args()
    directory=args.directory.resolve()
    directory.mkdir(parents=True,exist_ok=True)
    scenes,plan=sources(args.section,HERE/"calculator-timeline.json",args.sources/"voice-alignment.json")
    cursor=0.
    for row in plan.values():
        row["offset"]=cursor
        cursor+=row["seconds"]
    if args.beat:
        row=plan[str(args.beat)]
        if args.sheet:
            contact_sheet(scenes,args.beat,row,directory/f"beat-{args.beat}-review.jpg")
        else:
            render(scenes,args.beat,row,directory/f"beat-{args.beat}.mp4")
    else:
        if not args.master or not args.output:
            cli.error("assembly requires --master and --output")
        assembly(args.section,args.master,plan,directory,args.sources,args.output)
        args.output.with_suffix(".timing.json").write_text(json.dumps(plan,indent=2))


if __name__=="__main__":
    main()
