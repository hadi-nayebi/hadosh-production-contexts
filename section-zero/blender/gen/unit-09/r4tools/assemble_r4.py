#!/usr/bin/env python3
"""Direction Unit 9 R4. Insert verified Blender reels into pinned R3 masters.

Run from the project root. Each --ranges pair is a one-based inclusive full-reel span.
  python3 -B r4tools/assemble_r4.py r4/cache r4/scene r4/out --prod prod \
      --ranges 406:1755,2161:2565 --master

Read-only sources in PROD:
  out/Direction-Unit-09-R3.mp4
  phone/Direction-Units-01-09-R3-Review.mp4
  out/Direction-Units-01-09-R3.mp4  (only with --master)
Use a new destination, Python 3.11+ and matching FFmpeg/ffprobe 7.1.6 with libx264.
The optional --reuse flag validates a previous assembly and returns without
writing if all inputs, helper, delivered files and ranges still match. An all-R3
control run reports no change and leaves its requested destination absent.

For each interval, keep its .mp4 and .interval.json beside render-inputs.json.
Render from the same frozen scene in 135-frame units with batch09.py. Settings
GLOW=1, SIZE=100, SAMPLES=4, 1280x720, 30 fps, 48 kHz must stay fixed. The
new source path is the root containing filmwork/ and run.py. Keep assets
private, and reserve 2 GB for a full run or 400 MB without --master.

A full-range example for a cache held beside the unpacked R4 source:
  cd path/to/R4
  python3 -B batch09.py /absolute/path/to/cache 406 1755
  python3 -B batch09.py /absolute/path/to/cache 2161 2565
  python3 -B assemble_r4.py /absolute/path/to/cache . /new/destination \
      --prod /absolute/path/to/prod --ranges 406:1755,2161:2565 --master
Use the actual replacement_intervals_1based from the signed-off receipt.
For byte-exact replay use the archived reels. New renders require fresh tests.

The chosen ranges must cover all edited dependencies. Geometry and timing need
separate Blender checks. No upstream audio is rendered, spliced or re-encoded.

Verification model
------------------
The standalone copies complete independent reels. A matching R3 reel is kept
when all inter packets match and an independent decode confirms the full reel.
The joined picture changes are expanded to complete keyframe neighborhoods.
The optional lossless master preserves every decoded Unit 9 frame from that
standalone. The phone uses native 720p30 BT.709 x264 slow High 3.1, with CRF
21 and a local rate cap. The R3 whole-film two-pass method can change the PPS
when run on a short excerpt. The cap keeps the original parameter set and a
100 MiB budget. Phone pixels inside a re-encoded neighborhood can differ even
outside the authored changes. Inspect the reported weakest frames at phone
size. Only packets outside those windows, plus all AAC, are bit-preserved.
Windows named joined_interval_0based have exclusive end indices.
"""
from pathlib import Path
from typing import NamedTuple
import argparse
import hashlib
import json
import math
import re
import subprocess as sp
import tempfile

UNIT = 2700
LEAD = 22106
ALL = UNIT + LEAD
REEL = 135
LIMIT = 100 * 1024**2
INPUTS = {
    "unit": ("out/Direction-Unit-09-R3.mp4", "776ad7824c3bc4e3ced0f76bc73466eef559a00b3480a6cfc91a22eec1114b14"),
    "master": ("out/Direction-Units-01-09-R3.mp4", "511749ce7a8e26cc796560d3553c3f4620da464f6064e74d0ea1cdf85e3e9000"),
    "phone": ("phone/Direction-Units-01-09-R3-Review.mp4", "71a03a278c90d8caad90411e564101104cd07d009d0c058bc01e5bbfbe245e1a"),
}
SOUND = {
    "filmwork/audio/Unit-09.wav": "d0d9b7225f6cf9bb283c387a1d2e94a0d6e2928421659d4b95ec3aa12684f844",
    "filmwork/unit9-build/spec/timing.json": "3dcff6c0f28a94c0c45a978bf210044d8350f795af99d8769e6e522062e807ec",
    "filmwork/unit9-build/spec/approved.json": "e9e3d36e607845f67ce119e81b74b17fcf33f39ca7db3e913a924f5873a5e999",
}
PROFILE = dict(GLOW=1, SIZE=100, SAMPLES=4)
FF = ["ffmpeg","-nostdin","-n","-v","error","-xerror","-threads","2",
      "-filter_threads","1","-filter_complex_threads","1"]
FP = ["ffprobe","-v","error"]
MUX = ["-video_track_timescale","90000","-movie_timescale","48000",
       "-avoid_negative_ts","disabled","-movflags","+faststart"]

def need(ok,reason):
    if not ok: raise ValueError(reason)

def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()

def load(path):
    return json.loads(path.read_text())

def run(*args):
    return sp.check_output(list(map(str,args)))

def clock(n):
    return f"{n / 30:.6f}"

def ranges(s):
    pairs = []
    for token in s.split(","):
        start,last = map(int,token.split(":"))
        need(1 <= start <= last <= UNIT and (start - 1) % REEL == last % REEL == 0,
             f"Expected complete {REEL}-frame reels at {token}")
        need(not pairs or pairs[-1][1] < start,"Overlapping or out of order")
        pairs.append((start,last))
    return pairs

def source(cache,scene,spans):
    """Check both the selected receipt and every producer it depends on."""
    stamp = cache / "render-inputs.json"
    body = load(stamp)
    need(body["settings"] == PROFILE,"Full 720p, four samples and glow required")
    files = body["inputs"]["files"]
    shared = body["inputs"]["shared"]
    for filename,pin in SOUND.items():
        need(files.get(filename) == pin,"Audio or timing differs from R3")
    need("filmwork/unit9-final/Picture-09-GEN.blend" in files,"Unstamped scene")
    need(shared and shared == load(scene/"filmwork/unit9-build/dependencies.json"),"Missing dependencies")
    for base,dependencies in [(scene,files),(scene/"filmwork",shared)]:
        for name,pin in dependencies.items():
            target=(base/name).resolve()
            need(target.is_relative_to(scene) and sha(target)==pin,f"Stale source {name}")
    work=scene/"filmwork"
    current={scene/"render_stamp09.py",scene/"batch09.py",scene/"run.py",
             work/"unit9-final/Picture-09-GEN.blend",work/"audio/Unit-09.wav",
             *work.glob("*.py"), *(work/"unit9-build/spec").glob("*.json"), *(work/"kit").glob("*09.py")}
    need({p.relative_to(scene).as_posix() for p in current} <= set(files), "Unstamped source files")
    reels = {}
    fingerprint = sha(stamp)
    for first,last in spans:
        for a in range(first,last+1,REEL):
            p=cache/f"{a:05}.mp4"
            proof=dict(first=a,last=a+REEL-1,sha256=sha(p),render_inputs_sha256=fingerprint)
            need(load(p.with_suffix(".interval.json")) == proof,"Stale interval "+p.name)
            reels[a-1] = (p,proof)
    return body,reels

def streams(path):
    cmd = [*FP,"-show_streams","-show_entries",
           "stream=codec_name,profile,level,codec_type,channels,time_base,start_pts,duration_ts,nb_frames,extradata_hash,has_b_frames,pix_fmt,width,height,r_frame_rate,color_space,color_transfer,color_primaries,sample_rate",
           "-show_data_hash","sha256","-of","json",path]
    return json.loads(run(*cmd))["streams"]

class Row(NamedTuple):
    pts:int
    dts:int
    duration:int
    flags:str
    size:int
    sha256:str

def packets(path,which):
    cmd = [*FP,"-select_streams",which,"-show_packets","-show_entries",
           "packet=pts,dts,duration,flags,size,data_hash","-show_data_hash","sha256","-of","json",path]
    rows=json.loads(run(*cmd))["packets"]
    return [Row(r["pts"],r["dts"],r["duration"],r["flags"],int(r["size"]),r["data_hash"]) for r in rows]

def video(path,count,b):
    v = streams(path)[0]
    props=dict(codec_type="video",codec_name="h264",width=1280,height=720,pix_fmt="yuv420p",
               color_space="bt709",time_base="1/90000",start_pts=0,duration_ts=count*3000,
               nb_frames=str(count),r_frame_rate="30/1",has_b_frames=b)
    need(all(v.get(k)==val for k,val in props.items()),f"Unexpected video {path.name}: {v}")
    rows = packets(path,"v:0")
    need(len(rows)==count and rows[0].flags.startswith("K") and
         sorted(r.pts for r in rows)==list(range(0,3000*count,3000)) and
         all(r.dts == 3000*(i-b) and r.duration==3000 for i,r in enumerate(rows)),
         "Frame clock changed in "+path.name)
    return rows,v["extradata_hash"]

def audio(path,count):
    pairs = streams(path)
    need(len(pairs)==2,"Unexpected streams")
    info=pairs[1]
    props=dict(codec_name="aac",channels=2,sample_rate="48000",time_base="1/48000",start_pts=0,duration_ts=count*1600)
    need(all(info.get(k)==v for k,v in props.items()),"Unexpected audio format")
    rows=packets(path,"a:0")
    need(len(rows)==1+math.ceil(count*1600/1024),"Missing AAC packet")
    return info,rows

def decode_hash(path,start,count):
    return run(*FF,"-ss",clock(start),"-i",path,"-map","0:v:0","-an","-frames:v",count,
               "-pix_fmt","yuv420p","-threads","1","-f","hash","-hash","sha256","-").decode().strip()

def phone_quality(source,test,start,end):
    count=end-start
    # Score every displayed frame of the encoded neighborhood, including both edges.
    vf=("[0:v]trim=end_frame="+str(count)+",settb=1/30,setpts=N[a];"
        "[1:v]trim=end_frame="+str(count)+",settb=1/30,setpts=N[b];"
        "[a][b]ssim=stats_file=-:shortest=1[o]")
    data = run(*FF,"-ss",clock(start),"-i",source,"-threads","2","-i",test,
               "-filter_complex",vf,"-map","[o]","-an","-threads","1","-f","null","-")
    scored=[]
    for line in data.splitlines():
        entry=re.search(rb"n:\s*(\d+)\s+Y:\s*([0-9.-]+)",line)
        if not entry: continue
        i,value=int(entry[1]),float(entry[2])
        need(i==len(scored)+1 and math.isfinite(value),"Invalid SSIM data")
        scored.append((start+i,value))
    need(len(scored)==count,"Short phone comparison")
    return dict(mean_y_ssim=round(sum(v for _,v in scored)/count,7),
                lowest_unit_frames_1based=sorted(scored,key=lambda q:q[1])[:8])

def covering(old,spans,b):
    """Expand non-overlapping source ranges to complete independently decodable GOPs."""
    keys=[]
    for i,row in enumerate(old):
        if row.flags.startswith("K"):
            need(row.pts==i*3000 and row.dts==(i-b)*3000,"Open GOP")
            keys.append(i)
    keys.append(len(old))
    out=[]
    for lo,hi in spans:
        first=max(x for x in keys if x<=lo-1+LEAD)
        end=min(x for x in keys if x>=hi+LEAD)
        need(first>=LEAD,"Join window crosses into Unit 8")
        if out and out[-1][1]>=first:
            out[-1]=(out[-1][0],end)
        else:
            out.append((first,end))
    return out

def shifted(rows,first):
    return [r._replace(pts=r.pts+first*3000,dts=r.dts+first*3000) for r in rows]

def write_list(segments,listing,b):
    spec=[]
    for path,lo,hi,total in segments:
        name=str(path.resolve()).replace("'","'\\''")
        need("\n" not in name and "\r" not in name,"Invalid filename")
        spec.append(f"file '{name}'")
        if lo:
            spec.append("inpoint "+clock(lo))
        if hi<total:
            # FFmpeg outpoint is a DTS, not PTS. Stay strictly between ticks.
            spec.append("outpoint "+clock(hi-b-0.25))
        spec.append("duration "+clock(hi-lo))
    listing.write_text("\n".join(spec)+"\n")

def splice(old_path,old,headers,b,patches,dest,tmp):
    expected=old.copy()
    segments=[]
    last=0
    n=len(old)
    for lo,hi,path in patches:
        need(last<=lo<hi<=n and old[lo].flags.startswith("K") and
             (hi==n or old[hi].flags.startswith("K")),"Change is not closed")
        rows,ex=video(path,hi-lo,b)
        need(ex==headers,"AVC parameter mismatch for "+path.name)
        expected[lo:hi] = shifted(rows,lo)
        if last<lo:segments.append((old_path,last,lo,n))
        segments.append((path,0,hi-lo,hi-lo))
        last=hi
    if last<n:
        segments.append((old_path,last,n,n))
    listing=tmp/"cut.ffconcat"
    write_list(segments,listing,b)
    run(*FF,"-copyts","-f","concat","-safe","0","-auto_convert","0","-i",listing,
        "-threads","1","-i",old_path,"-map","0:v:0","-map","1:a:0","-c","copy",*MUX,dest)
    after,ex=video(dest,n,b)
    need(ex==headers and after==expected,"Video packet or timestamp mismatch")
    before=audio(old_path,n)
    need(audio(dest,n)==before,"AAC packet or timestamp mismatch")
    return dict(verified_video_packets=n,protected_video_packets=n-sum(hi-lo for lo,hi,_ in patches),
                changed_packet_rows=sum(x!=y for x,y in zip(old,after)),
                matched_aac_packets=len(before[1]),bytes=dest.stat().st_size)

def encode_patch(unit,lo,hi,path,kind,budget,headers):
    first,count=lo-LEAD,hi-lo
    base=[*FF,"-ss",clock(first),"-i",unit,"-map","0:v:0","-frames:v",count,"-an",
          "-vf","setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
          "-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-color_primaries","bt709",
          "-color_trc","bt709","-colorspace","bt709","-video_track_timescale","90000"]
    report=dict(joined_interval_0based=[lo,hi],unit_inclusive_1based=[first+1,hi-LEAD])
    if kind=="master":
        run(*base,"-preset","veryfast","-qp","0",path)
        need(decode_hash(unit,first,count)==decode_hash(path,0,count),"Lossless patch changed pixels")
        report["decoded_match"]=True
    else:
        # The original two-pass phone stream uses PPS initial QP 21. A fixed CRF
        # plus a bounded VBV preserves that header across changes of source content.
        # Reserve the initially full VBV buffer. This avoids optimistic short
        # segment budgets that need several attempts to fit the review limit.
        initial = count / (count+38)
        for factor in [initial,0.91*initial,0.8*initial]:
            rate=int((budget-28000)*240/count*factor)
            need(rate>180000 and count>24,"Unsupported rate or window")
            candidate=path.with_name(f"{path.stem}-{rate}.mp4")
            run(*base,"-preset","slow","-profile:v","high","-level:v","3.1","-crf","21",
                "-maxrate:v",rate,"-bufsize:v",int(rate*1.5),candidate)
            need(streams(candidate)[0]["extradata_hash"]==headers,"Unexpected phone parameters")
            if candidate.stat().st_size<=budget:
                candidate.rename(path)
                break
            candidate.unlink()
        need(path.is_file(),"Phone patch exceeds budget")
        report.update(maxrate=rate,**phone_quality(unit,path,first,hi-LEAD))
    return report

def active_reels(unit,reels):
    # Some R3 reels have an extra in-band SPS/PPS on their first IDR due to
    # their original concat pass. A byte comparison of the headers alone can
    # falsely report an edit. Compare decoded pixels before skipping a reel.
    old,headers=video(unit,UNIT,2)
    active={}
    for start,(path,receipt) in reels.items():
        rows,new_headers=video(path,REEL,2)
        need(headers==new_headers,"Unexpected reel codec headers")
        if shifted(rows,start)[1:]==old[start+1:start+REEL]:
            if decode_hash(unit,start,REEL)==decode_hash(path,0,REEL):
                continue
        active[start]=(path,receipt)
    return active

def warm(destination,basis,filenames):
    prior=load(destination/"assembly.json")
    need(all(prior.get(key)==value for key,value in basis.items()),"Prior receipt no longer matches")
    need(set(prior.get("films",{}))==set(filenames),"Wrong output list")
    for name in filenames:
        need(sha(destination/name)==prior["films"][name],"Check cached film "+name)
    print("No changes. Verified existing assembly without re-encoding.",flush=True)
    return prior

def build(cache,scene,destination,prod,spans,master=False,reuse=False):
    need(not destination.exists() or reuse,"Choose an unused destination or verify with --reuse")
    settings,reels=source(cache,scene,spans)
    jobs=["unit","phone"] + (["master"] if master else [])
    inputs={kind:prod/INPUTS[kind][0] for kind in jobs}
    for kind,path in inputs.items():
        need(sha(path)==INPUTS[kind][1],"Wrong R3 master "+path.name)
    names={k:p.name.replace("-R3","-R4") for k,p in inputs.items()}
    basis=dict(**settings,frames=UNIT,source_r3={k:INPUTS[k][1] for k in jobs},
               replacement_intervals_1based=[list(v) for v in spans],reels=[r for p,r in reels.values()],
               assembler_sha256=sha(Path(__file__)),ffmpeg=run("ffmpeg","-version").decode().splitlines()[0])
    if destination.exists():return warm(destination,basis,names.values())
    active=active_reels(inputs["unit"],reels)
    if not active:
        print("No picture change. Retain pinned R3 movies. No R4 output created.",flush=True)
        return dict(**basis,unchanged_r3=True)
    actual=[(start+1,start+REEL) for start in active]
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as workspace:
        tmp=Path(workspace)
        out=tmp/"verified"
        out.mkdir()
        files={k:out/name for k,name in names.items()}
        result=dict(**basis,films={},methods={},actual_reels_1based=actual)
        for kind,path in inputs.items():
            print("Preparing",kind,flush=True)
            b=0 if kind=="master" else 2
            total=UNIT if kind=="unit" else ALL
            old,headers=video(path,total,b)
            reports=[]
            if kind=="unit":
                patches=[(i,i+REEL,p) for i,(p,r) in active.items()]
            else:
                windows=covering(old,actual,b)
                size=sum(end-start for start,end in windows)
                surplus=LIMIT-path.stat().st_size-120000
                patches=[]
                for i,(lo,hi) in enumerate(windows):
                    print(kind,"frame span",lo+1,hi,flush=True)
                    patch=tmp/f"{kind}-{i}.mp4"
                    budget=sum(r.size for r in old[lo:hi])+int(surplus*(hi-lo)/size)
                    reports.append(encode_patch(files["unit"],lo,hi,patch,kind,budget,headers))
                    patches.append((lo,hi,patch))
            dest=files[kind]
            report=splice(path,old,headers,b,patches,dest,tmp)
            report["encoded_windows"]=reports
            if kind=="phone":
                need(dest.stat().st_size<=LIMIT,"Phone exceeds limit")
                profile=streams(dest)[0]
                need((profile["profile"],profile["level"])==("High",31),"Wrong phone profile")
            if kind=="master":
                need(decode_hash(dest,LEAD,UNIT)==decode_hash(files["unit"],0,UNIT),"Master tail differs")
                need(audio(dest,ALL)==audio(files["phone"],ALL),"Joined sound mismatch")
                report["unit_9_decoded_yuv_frames_verified"]=UNIT
            if kind=="unit":
                # Decode each edited unit range independently, including all reel joins.
                for start,stop,source_path in patches:
                    need(decode_hash(dest,start,stop-start)==decode_hash(source_path,0,stop-start),
                         "Decoded interval differs in assembled movie "+source_path.name)
            else:
                for lo,hi,patch in patches:
                    need(decode_hash(dest,lo,hi-lo)==decode_hash(patch,0,hi-lo),"Joined decode mismatch")
            result["films"][dest.name]=sha(dest)
            result["methods"][kind]=report
            print("Checked",kind,json.dumps(report),flush=True)
        need((settings,reels)==source(cache,scene,spans),"Source changed during assembly")
        for kind,path in inputs.items():
            need(sha(path)==INPUTS[kind][1],"Input changed during assembly")
        (out/"assembly.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        need(not destination.exists(),"Destination changed during assembly")
        out.rename(destination)
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("cache","scene","destination"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--prod",type=Path,default=Path("prod"))
    parser.add_argument("--ranges",type=ranges,required=True)
    parser.add_argument("--master",action="store_true")
    parser.add_argument("--reuse",action="store_true",help="Verify and reuse a matching destination")
    args=parser.parse_args()
    build(args.cache.resolve(),args.scene.resolve(),args.destination.resolve(),
          args.prod.resolve(),args.ranges,args.master,args.reuse)
