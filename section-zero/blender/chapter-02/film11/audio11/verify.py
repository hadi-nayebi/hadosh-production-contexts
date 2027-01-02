"""Inspect the delivered PCM, source clock, decoded AAC, cue boundaries and narration.

  python audio11/verify.py [--movie FILE] [--out QA_JSON]
  python audio11/verify.py --rebuild    # also compare a separate fresh render

No network needed. Requires the private audio package, FFmpeg and FFprobe.
"""
from pathlib import Path
import json
import re
import subprocess as sp
import argparse
import tempfile
import sys
sys.dont_write_bytecode = True
import numpy as np
from rebuild import (HERE, RATE, SPF, END_SAMPLE, U7_START, U8_IN, R6_FRAMES, audio_sources,
                     db, digest, hash_pcm, decode, put_json, correlation, require, sample,
                     sec, read_wav, ROOT, level, sound_folder)

def loudness(path):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner","-threads","1","-xerror","-i",str(path),
           "-map","0:a:0","-vn","-af","ebur128=peak=true:framelog=verbose","-f","null","-"]
    s = sp.run(cmd, check=True, capture_output=True,text=True).stderr.split("Summary:")[-1]
    return dict(lufs=float(re.search(r"I:\s+(-?[.\d]+)",s)[1]),
                range_lu=float(re.search(r"LRA:\s+([.\d]+)",s)[1]),
                true_peak_dbtp=float(re.search(r"Peak:\s+(-?[.\d]+)",s)[1]))

def independently_check_bed(source, n, bed, score):
    # Deliberately decode from sample zero, with no atrim. Align according to
    # exact sample position, and check quarter-second windows and known seams.
    first = END_SAMPLE - n
    require(score["source_interval"] == [first,END_SAMPLE], "Source clock mismatch")
    cmd = ["ffmpeg", "-nostdin","-xerror","-threads","1","-v","error","-i",str(source),
           "-t",str(END_SAMPLE//RATE + 1),"-map","0:a:0","-f","f32le","-"]
    data = np.frombuffer(sp.check_output(cmd), "<f4").reshape(-1,2)
    ref = data[first:END_SAMPLE]
    lo, hi = score["room_return"]
    fits = []
    # Opening gain, inherited room return and final gain ramp are verified by
    # the complete PCM rebuild. The phase check applies to all plain windows.
    for a in range(sample(.25),n-2*RATE,RATE//4):
        b = min(a+RATE//4,n-2*RATE)
        if a < hi and b > lo:
            continue
        y, x = bed[a:b].astype("d"), ref[a:b].astype("d")
        fits.append([a,correlation(x,y),float((x*y).sum()/(x*x).sum())])
    least = min(fits,key=lambda z:z[1])
    step = max(abs(20*np.log10(v[2]/u[2])) for u,v in zip(fits,fits[1:]) if v[0]-u[0] == RATE//4)
    require(least[1]>.998, ("Source phase discontinuity",least))
    require(step<1, ("Abrupt change in level",step))
    levels = [(i,level(bed[i:i+2400])) for i in range(RATE//4,n,2400)]
    low = min(levels,key=lambda p:p[1])
    require(low[1]>-65, ("Quiet section or dropout",low))
    return dict(source_sample_interval=[first, END_SAMPLE], source_correlation_windows=len(fits),
                lowest_correlation=least[1], minimum_at_sample=least[0],
                largest_adjacent_gain_step_db=step, quietest_50ms_after_attack_dbfs=low[1],
                quietest_start_seconds=sec(low[0]))

def check_encoded(path, n, mix, bed, voice, points):
    cmd = ["ffprobe","-v","error","-select_streams","a","-show_entries",
           "stream=sample_rate,channels,codec_name,start_pts,duration_ts,time_base:packet=pts,duration",
           "-of","json",str(path)]
    b = json.loads(sp.check_output(cmd))
    stream, = b["streams"]
    require(stream["sample_rate"]=="48000" and stream["channels"]==2 and
            stream["time_base"]=="1/48000" and stream["start_pts"]==0 and
            stream["duration_ts"]==n, ("Audio clock",stream,n))
    packs = b["packets"]
    require(all(a["pts"]+a["duration"]==k["pts"] for a,k in zip(packs,packs[1:])),
            "Packet timestamps have gaps or duplicates")
    require(packs[-1]["pts"]+packs[-1]["duration"]==n,"Audio end")
    decoded = decode(path, 0, n, 2)
    measures = []
    for i in range(0,n,RATE):
        j=min(n,i+RATE)
        measures.append([i,correlation(mix[i:j],decoded[i:j])])
    least = min(measures,key=lambda z:z[1])
    require(least[1]>.993, ("Degraded one-second output",least))
    for mark in points:
        i=mark["sample"]
        s=slice(i-RATE//3,i+RATE//3)
        def side(x):
            return x[s,0].astype("f")-x[s,1]
        mark["encoded_correlation"]=correlation(mix[s],decoded[s])
        mark["encoded_music_side_correlation"]=correlation(side(bed),side(decoded))
        require(mark["encoded_correlation"]>.995, mark)
        require(mark["encoded_music_side_correlation"]>.95, mark)
    meters = loudness(path)
    require(meters["true_peak_dbtp"] <= -1, meters)
    return dict(file=path.name, source_sha256=digest(path), stream=stream, packets=len(packs),
                worst_second=least, integrated=meters)

def validate(args):
    folder = sound_folder()
    src = audio_sources()
    read = lambda p: json.loads((HERE/p).read_text())
    score = read("qa/score.json")
    report = read("qa/mix.json")
    conform = read("qa/conform.json")
    cues=read("cues.json")
    require(digest(HERE/"cues.json")==report["cues_sha256"], "Stale cue sheet")
    require(digest(ROOT/"voice11/takes.json")==conform["voice_manifest_sha256"], "Stale voice take list")
    n=report["frames"]*SPF
    master=folder/"Chapter.flac"
    music_file=folder/"Bed.flac"
    voice_file=folder/"Voice.flac"
    x, bed, v = decode(master,0,n,2), decode(music_file,0,n,2), decode(voice_file,0,n)
    for srcfile, arr, mixkey in [(master,x,"master"),(music_file,bed,"bed"),(voice_file,v,"voice")]:
        require(hash_pcm(arr)==report[mixkey]["pcm_sha256"] and digest(srcfile)==report[mixkey]["sha256"],
                ("File mismatch",srcfile.name))
        stream=json.loads(sp.check_output(["ffprobe","-v","error","-show_entries",
                        "stream=sample_rate,duration_ts,channels,codec_name","-of","json",str(srcfile)]))["streams"][0]
        require(stream["duration_ts"]==n and stream["channels"]==arr.shape[1] and
                stream["sample_rate"]=="48000" and stream["codec_name"]=="flac",stream)
    for a in range(0,n,RATE):
        b=min(a+RATE,n)
        require(np.array_equal(x[a:b], bed[a:b].astype("i4")+v[a:b]),("Sum mismatch",a))
    u7 = [c for c in cues if c["name"].startswith("U7.")]
    require(len(u7)==len(conform["takes"])==22 and len(cues)==91, "Unexpected cues")
    full=" ".join(c["text"] for c in cues)
    for text in ["Chapter-2.txt","Narration.txt"]:
        require(" ".join((HERE/text).read_text().split())==full, text)
    require(" ".join(src["read.txt"].read_text().split()) in full, "Reading failed")
    require(" ".join(src["words.txt"].read_text().split())==" ".join(z["text"] for z in u7), "U7 failed")
    for take,row in zip(conform["takes"],u7,strict=True):
        p=ROOT/take["source"]
        require(digest(p)==take["file_sha256"] and take["name"]==row["name"],p)
        a,b=take["start_sample"],take["stop_sample"]
        w=read_wav(p)
        require(correlation(v[a:b,0],w)>.99999,("Incorrect take",p))
        require(sample(row["start"])==a+take["header_samples"] and
                sample(row["end"])==b-take["tail_samples"],("Incorrect onset",p))
    orig=decode(src["Narration.flac"],0,sample(171.8))
    original_scores=[]
    for c in cues:
        if c["name"].startswith(("B059","B060","B061","B062","B063","B064","B065")):
            i,j=sample(c["start"]),sample(c["end"])
            original_scores.append(correlation(orig[i:j],v[i:j]))
    require(len(original_scores)==22 and min(original_scores)>.9995,"Unit 6 restoration")
    late=decode(src["Voice.flac"],U8_IN, R6_FRAMES*SPF)
    require(correlation(v[-len(late):],late)>.99999,"Unit 8 restoration")
    if report["levels"]=={"voice":0,"bed":0,"cues":{}}:
        require(np.array_equal(v[-len(late):],late), "Unit 8 waveform differs")
    clock = independently_check_bed(src["Workshop.mp3"],n,bed,score)
    marks=[8.365,33.8,56.,84.432,86.,93.6,107.,113.25,118.4,124.3,130.9,139.4,161.6,171.8,172.3,
           206.,213.75,238.30,253.3,301.8,sec(U8_IN+n-R6_FRAMES*SPF),u7[-1]["end"]]
    marks.append(cues[-15]["start"])
    points=[]
    for i in sorted(set(map(sample,marks))):
        s=slice(i-12000,i+12000)
        points.append(dict(seconds=sec(i),sample=i,bed_dbfs=level(bed[s])))
    meters={k:loudness(p) for k,p in [("music",music_file),("master",master)]}
    require(meters["master"]["true_peak_dbtp"] <= -1 and -17.5 < meters["master"]["lufs"] < -13.0,meters)
    windows=[]
    for c in cues:
        i,j = sample(c["start"]), sample(c["end"])
        vv,bb=v[i:j],bed[i:j]
        z=vv[:len(vv)//480*480].reshape(-1,480).astype("d")
        w=(z*z).mean(axis=1)/32768.**2
        active=w[w>10**(-42/10)]
        require(len(active) >= 8,c)
        windows.append(dict(cue=c["name"],active_dbfs=db(active.mean()),
               bed_dbfs=level(bb), active_margin_db=db(active.mean())-level(bb)))
    worst=min(windows,key=lambda e:e["active_margin_db"])
    require(worst["active_margin_db"] >= 20, worst)
    summary=dict(samples=n, frames=n//SPF, rate=RATE, exact_stem_sum=True,
         u6_original_cues=22, u6_minimum_correlation=min(original_scores),
         u7_correct_takes=22, cues=len(cues), u8_exact=np.array_equal(v[-len(late):],late),
         loudness=meters, clock=clock, minimum_active_margin=worst,
         transition_windows=points, full_script_match=True)
    if args.movie:
        summary["encoded"] = check_encoded(args.movie,n,x,bed,v,points)
    if args.rebuild:
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)
            sp.run([sys.executable,str(HERE/"rebuild.py"),"--out",temp,
                    "--frames",str(n//SPF)],check=True)
            files = ["sound/Chapter.flac","sound/Bed.flac","sound/Voice.flac",
                     "cues.json","Narration.txt","Chapter-2.txt"]
            for path in files:
                original=folder/Path(path).name if path.startswith("sound/") else HERE/path
                require(digest(original)==digest(dest/path),path)
            summary["exact_rebuild"]=files
    if args.out:
        put_json(args.out,summary)
    print(json.dumps({k:t for k,t in summary.items() if k!="transition_windows"},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--movie",type=Path)
    p.add_argument("--out",type=Path,help="Optional receipt file. Omit for read-only verification.")
    p.add_argument("--rebuild",action="store_true")
    validate(p.parse_args())
