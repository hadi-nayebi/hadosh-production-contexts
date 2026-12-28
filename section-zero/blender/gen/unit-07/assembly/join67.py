#!/usr/bin/env python3
"""Assemble the Direction standalone and the corrected Unit 6 → Unit 7 review.

    python3 join67.py solo Picture-07.mp4 Unit-07.m4a -o Unit-07-R7-review.mp4
    python3 join67.py join Unit-06-R8.mp4 Unit-07-R7-review.mp4 --pair-wav pair.wav -o Joined.mp4

Use Python 3.10+, NumPy, FFmpeg and ffprobe 7.1+. Use new output filenames. Each
successful run writes a verification report beside its MP4. Supply --report to
change this path. The solo command also accepts 48 kHz stereo WAV/FLAC and
can retain its encoded AAC track via --save-mix. A --frames argument checks
the expected length of the new unit against its picture stream.

Video is copied. The two H.264 tracks need identical AVC configuration. Encode
the new picture as 1280x720 square pixels, yuv420p, BT.709, 30 fps, libx264
preset fast, CRF 14, default B-frames, video_track_timescale 15360 and
movie_timescale 48000. For the joined track the first unit's complete AAC
packets are retained up to two blocks before the score edit. Supply the WAV
from bridge67.py. The bridge and following unit are encoded on the same
sample clock without sample padding. The MP4 sample-table routines follow the Unit 5 → 6 assembly tool.
"""
from pathlib import Path
from fractions import Fraction
from tempfile import TemporaryDirectory
import argparse, array, hashlib, json, math, os, struct, subprocess, sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge67 import N6, N7, check_edition
RATE, FPS, TICK, BLOCK = 48000, 30, 512, 1024
SPF=RATE//FPS
MOV=['-movie_timescale',RATE,'-movflags','+faststart','-map_metadata','-1']
VIDEO=['-video_track_timescale',TICK*FPS,*MOV]
FF=['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-n','-threads','2',
    '-filter_threads','1','-filter_complex_threads','1']
AAC=['-c:a','aac','-b:a','320k','-threads','1',*MOV]
def run(*args):return subprocess.check_output(list(map(str,args)))
def ff(*args):return run(*FF,*args)
def check(ok,why):
    if not ok:raise ValueError(why)
def digest(f):
    h=hashlib.sha256()
    with f.open('rb') as src:
        for b in iter(lambda:src.read(1048576),b''):h.update(b)
    return h.hexdigest()

def stream(file,kind):
    result=json.loads(run('ffprobe','-v','error','-select_streams',kind+':0','-show_streams',
                          '-show_data_hash','sha256','-of','json',file))['streams']
    check(len(result)==1,f'{file.name}: expected a {kind} stream')
    return result[0]

def picture(file,expected=None):
    v=stream(file,'v')
    n=int(v['nb_frames'])
    check(expected is None or n==expected,f'{file.name}: expected {expected} frames, found {n}')
    check(v['codec_name']=='h264' and v['width']==1280 and v['height']==720 and
          v['pix_fmt']=='yuv420p' and v['avg_frame_rate']=='30/1' and v['time_base']=='1/15360' and
          v['start_pts']==0 and v['duration_ts']==n*TICK and n>=3,
          f'{file.name}: need 1280x720 H.264 yuv420p, 30 fps on a 15360 Hz clock')
    return n,v['extradata_hash']

def audio(file,n,raw=False):
    a=stream(file,'a')
    check(a['channels']==2 and int(a['sample_rate'])==RATE and
          a.get('start_pts',0)==0 and int(a['duration_ts'])*Fraction(a['time_base'])==Fraction(n,FPS),
          f'{file.name}: need exactly {n*SPF} stereo sample frames at 48000 Hz')
    if raw and a['codec_name'] in ('flac','pcm_s16le','pcm_s24le','pcm_s32le','pcm_f32le','pcm_f64le'):
        return 'lossless'
    check(a['codec_name']=='aac' and a['profile']=='LC' and a['time_base']=='1/48000',
          f'{file.name}: need stereo AAC-LC or a lossless stereo mix')
    return a['extradata_hash']

def packets(file,kind):
    pix=json.loads(run('ffprobe','-v','error','-select_streams',kind+':0',
                       '-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash',
                       'sha256','-of','json',file))['packets']
    return [(int(p['pts']),int(p['dts']),int(p['duration']),p['data_hash']) for p in pix]
def u32(b,i):
    return struct.unpack_from('>I',b,i)[0]


def u32s(b,i,n):
    return list(struct.unpack_from(f'>{n}I',b,i))


def boxes(b):
    # The entrypoint remuxes to single-track, nonfragmented M4A files with a
    # terminal mdat. Reject unexpected layouts before writing anything.
    top={}
    i=0
    while i<len(b):
        size=u32(b,i)
        check(size>=8 and i+size<=len(b),'Unexpected M4A box size')
        tag=b[i+4:i+8]
        check(tag not in top,'Repeated outer M4A box')
        top[tag]=(i,i+size)
        i+=size
    check(top[b'mdat'][1]==len(b) and b'moov' in top,'Expected fast-start M4A')
    s,e=top[b'moov']
    for name in (b'stsz',b'stco'):
        at=b.index(name,s,e)-4
        check(b.find(name,at+8,e)<0 and at+u32(b,at)<=e,'Invalid AAC sample table')
        top[name]=(at,at+u32(b,at))
    return top


def packet_sizes(b,t):
    a,z=t[b'stsz']
    check(u32(b,a+12)==0,'AAC table has a fixed packet size')
    sizes=u32s(b,a+20,u32(b,a+16))
    check(a+20+4*len(sizes)==z,'AAC size table mismatch')
    check(t[b'mdat'][0]+8+sum(sizes)==len(b),'AAC sample totals differ')
    return sizes


def preserve_prefix(first,combined,output,full,total,keep):
    src=first.read_bytes()
    tem=combined.read_bytes()
    sa,sb=boxes(src),boxes(tem)
    a,b=packet_sizes(src,sa),packet_sizes(tem,sb)
    check(len(a)==full+2 and len(b)==math.ceil(total/BLOCK)+1,'Unexpected access unit count')
    new=a[:keep]+b[keep:]
    start=sb[b'mdat'][0]+8
    head=bytearray(tem[:start])
    struct.pack_into(f'>{len(new)}I',head,sb[b'stsz'][0]+20,*new)
    off,end=sb[b'stco']
    chunks=u32s(tem,off+16,u32(tem,off+12))
    check(off+16+4*len(chunks)==end and chunks[0]==start,'Unexpected AAC chunk locations')
    lookup={}
    oldpos=newpos=start
    for before,after in zip(b,new):
        lookup[oldpos]=newpos
        oldpos+=before
        newpos+=after
    struct.pack_into(f'>{len(chunks)}I',head,off+16,*(lookup[c] for c in chunks))
    struct.pack_into('>I',head,start-8,8+sum(new))
    srcstart=sa[b'mdat'][0]+8
    with output.open('xb') as dest:
        dest.write(head)
        dest.write(src[srcstart:srcstart+sum(a[:keep])])
        dest.write(tem[start+sum(b[:keep]):])


def join_audio(first,second,n,m,work,pair_wav):
    import numpy as np
    from bridge67 import LEAD, TAIL, CUT, inspect_seam
    check(pair_wav and audio(pair_wav,n+m,raw=True)=='lossless','Build the paired WAV with bridge67.py')
    check(stream(pair_wav,'a')['codec_name']=='pcm_s16le','Supply a PCM16 stereo WAV')
    check(n*SPF==CUT,'Unexpected lead-in duration')
    def stereo(p,samples):
        raw=ff('-i',p,'-map','0:a:0','-af',f'atrim=end_sample={samples}',
               '-ac','2','-ar',str(RATE),'-f','s16le','-')
        return np.frombuffer(raw, dtype='<i2').reshape(samples,2)
    planned=stereo(pair_wav,(n+m)*SPF)
    prior=stereo(first,n*SPF)
    check(np.array_equal(planned[:CUT-LEAD],prior[:CUT-LEAD]),'Wrong Unit 6 track before score bridge')
    following=stereo(second,m*SPF)
    # The incoming standalone is AAC. Compare each half-second to the PCM mix
    # across the untouched range. An old take with the same clock must fail.
    for pos in range(TAIL,len(following),RATE//2):
        ref=planned[CUT+pos:CUT+pos+RATE//2].astype(float)
        err=ref-following[pos:pos+len(ref)]
        check(np.sqrt(np.mean(err**2))<=max(18,0.22*np.sqrt(np.mean(ref**2))),
              f'Wrong Unit 7 audio at sample {pos}')
    inspect_seam(planned[CUT-LEAD:CUT+TAIL])
    del planned,prior,following
    cut=n*SPF
    full=cut//BLOCK
    keep=(cut-LEAD)//BLOCK+1-2
    check(cut%BLOCK!=0 and keep>0,'Expected the Unit 6 partial closing AAC block')
    original=work/'prefix.m4a'
    continuous=work/'continuous.m4a'
    result=work/'joined.m4a'
    ff('-i',first,'-map','0:a:0','-c:a','copy',*MOV,original)
    ff('-i',pair_wav,'-map','0:a:0',*AAC,continuous)
    preserve_prefix(original,continuous,result,full,(n+m)*SPF,keep)
    audio(result,n+m)
    return result,keep

def join_video(first,second,n,m,mix,work,target):
    for i,file in enumerate([first,second]):
        ff('-i',file,'-map','0:v:0','-c:v','copy',*VIDEO,work/f'{i}.mp4')
    manifest=work/'pair.ffconcat'
    manifest.write_text('ffconcat version 1.0\n'+''.join(
        f'file {i}.mp4\nduration {k/FPS:.9f}\n' for i,k in enumerate([n,m])))
    ff('-f','concat','-safe','1','-auto_convert','0','-i',manifest,'-i',mix,
       '-map','0:v:0','-map','1:a:0','-c','copy',*VIDEO,target)

def video_checks(source,n,second,m,output,header):
    count=n+m
    check(picture(output,count)[1]==header,'AVC configuration changed')
    actual=packets(output,'v')
    wanted=packets(source,'v')
    if second:
        wanted.extend([(p+n*TICK,d+n*TICK,t,h) for p,d,t,h in packets(second,'v')])
    check(actual==wanted and len(actual)==count,'H.264 payloads or timestamps changed')
    check(sorted(x[0] for x in actual)==list(range(0,count*TICK,TICK)) and
          all(t==TICK for p,d,t,h in actual) and
          all(x[1]<y[1] for x,y in zip(actual,actual[1:])),'Video presentation clock gap')
    # Force a full decode. Compare selected RGB-independent 4:2:0 pictures to
    # independently sought source pictures, including all five at the cut.
    chosen={0,n//2,n-1}
    if second:chosen.update([n-2,n,n+1,n+2,n+m//2,n+m-1])
    chosen=sorted(chosen)
    sel='select='+'+'.join(f'eq(n\\,{k})' for k in chosen)
    raw=['-map','0:v:0','-pix_fmt','yuv420p','-threads','1','-fps_mode','passthrough','-f','rawvideo','-']
    samples=ff('-i',output,'-vf',sel,*raw)
    size=1280*720*3//2
    check(len(samples)==len(chosen)*size,'Incomplete video decode')
    def at(file,index):
        return ff('-ss',f'{max(0,index-.05)/FPS:.9f}','-i',file,'-frames:v','1',*raw)
    for i,f in enumerate(chosen):
        got=samples[i*size:(i+1)*size]
        check(got==at(source,f) if f<n else got==at(second,f-n),f'Source frame mismatch at {f+1}')
        if f in [n-1,n,count-1]:check(got==at(output,f),f'Joined seek failed at {f+1}')
    info=dict(h264_packets_unchanged=len(actual),clock_hz=TICK*FPS,packet_ticks=TICK,
              packet_sha256=hashlib.sha256(json.dumps(actual).encode()).hexdigest(),
              full_decode=True,compared_source_frames_one_based=[x+1 for x in chosen])
    if second:info.update(join_frames_one_based=list(range(n-1,n+4)))
    return info

def wave(file,start,length):
    data=ff('-ss',f'{start/RATE:.9f}','-i',file,'-map','0:a:0','-af',f'atrim=end_sample={length}',
            '-threads','1','-c:a','pcm_s16le','-f','s16le','-')
    a=array.array('h',data)
    if sys.byteorder!='little':a.byteswap()
    check(len(a)==2*length,'Short audio window')
    return a

def audio_checks(mix,output,total,first=None,second=None,n=0,keep=0,pair_wav=None):
    n_samples=total*SPF
    check(audio(output,total)==audio(mix,total),'AAC stream configuration changed')
    all_packets=packets(output,'a')
    check(all_packets==packets(mix,'a'),'AAC changed during remux')
    check(len(all_packets)==math.ceil(n_samples/BLOCK)+1,'Unexpected AAC packet count')
    for i,(p,d,t,h) in enumerate(all_packets):
        check(p==d==(i-1)*BLOCK and t==min(BLOCK,n_samples-p),'AAC sample clock drift')
    raw=ff('-i',output,'-map','0:a:0','-af',f'atrim=end_sample={n_samples}',
           '-threads','1','-c:a','pcm_s16le','-f','framecrc','-')
    samples=sum(int(l.split(',')[3]) for l in raw.decode().splitlines() if not l.startswith('#'))
    check(samples==n_samples,'Incomplete audio decode')
    info=dict(unchanged_remux_packets=len(all_packets),full_stereo_decode=True,
              samples_per_channel=samples,samples_per_frame=SPF,sample_rate=RATE)
    if first:
        check(all_packets[:keep]==packets(first,'a')[:keep],'Prefix AAC payload or timestamp changed')
        cut=n*SPF
        import numpy as np
        from bridge67 import LEAD, TAIL, inspect_seam
        side=min(RATE*2,cut,n_samples-cut)
        want=wave(pair_wav,cut-side,side*2)
        actual=wave(output,cut-side,side*2)
        center=side*2
        click=max(abs(actual[center+j]-actual[center+j-2]) for j in range(2))
        expect=max(abs(want[center+j]-want[center+j-2]) for j in range(2))
        # The paired WAV is the reference. Silence here would be a regression.
        seam=np.asarray(actual).reshape(-1,2)[side-LEAD:side+TAIL]
        info['decoded_score_bridge']=inspect_seam(seam)
        info['pair_wav_sha256']=digest(pair_wav)
        info['score_edit_sample_range']=[cut-LEAD,cut+TAIL]
        def rms(values):
            return math.sqrt(sum(x*x for x in values)/len(values))
        def compare(part):
            a=actual[part];b=want[part]
            signal=rms(b)
            error=math.sqrt(sum((x-y)**2 for x,y in zip(a,b))/len(a))
            check(error<=max(10,signal*.12),f'Check the audio alignment ({error:.2f}, {signal:.2f})')
            return dict(rms_s16=round(signal,3),error_s16=round(error,3))
        switch=(keep-1)*BLOCK
        guard=center+2*(switch-cut)
        info['aac_changeover']=compare(slice(guard-4096,guard+4096))
        info['bridge']=compare(slice(center-LEAD*2,center+TAIL*2))
        check(click<=max(30,expect+24),f'Check the audio boundary at {n/FPS:.3f}s')
        info.update(prefix_aac_packets_unchanged=keep,prefix_tail_reencoded_samples=cut-(keep-1)*BLOCK,
                    seam_max_jump_s16=click,seam=compare(slice(center-2048,center+2048)),
                    new_opening=compare(slice(center,None)))
    return info

def build(opt,work):
    first,second=opt.first,opt.second
    tmp=work/'review.mp4'
    joining=opt.mode=='join'
    n,header=picture(first,N6 if joining else opt.frames)
    if not joining:check(n==N7,f'Expected a {N7}-frame Unit 7 R7')
    pins=json.loads(Path(__file__).with_name('pins67.json').read_text())
    check(pins['unit7_revision']=='R7','Check the Unit 7 R7 pins')
    if joining:
        check_edition(second,second)
        m,header2=picture(second,opt.frames)
        check(m==N7,f'Expected a {N7}-frame Unit 7 R7')
        check(header2==header,'AVC settings differ. Match the Unit 6 libx264 fast preset and BT.709 settings.')
        check(audio(first,n)==audio(second,m),'AAC headers differ')
        mix,keep=join_audio(first,second,n,m,work,opt.pair_wav)
        join_video(first,second,n,m,mix,work,tmp)
    else:
        m=keep=0
        mix=second
        lossless=audio(second,n,raw=True)=='lossless'
        check_edition(first,second,lossless)
        if lossless:
            mix=work/'stereo.m4a'
            ff('-i',second,'-map','0:a:0',*AAC,mix)
            audio(mix,n)
        ff('-i',first,'-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy',*VIDEO,tmp)
    info=dict(mode=opt.mode,sources=[dict(file=f.name,sha256=digest(f)) for f in (first,second)],
              file=opt.output.name,sha256=digest(tmp),frames=n+m,fps=FPS,duration_seconds=(n+m)/FPS,
              video=video_checks(first,n,second if joining else None,m,tmp,header),
              audio=audio_checks(mix,tmp,n+m,first if joining else None,second,n,keep,getattr(opt,"pair_wav",None)))
    if joining:info.update(join_seconds=n/FPS,unit7_start_frame=n+1)
    if opt.save_mix:
        with opt.save_mix.open('xb') as f:f.write(mix.read_bytes())
        info['aac_copy']=dict(file=opt.save_mix.name,sha256=digest(opt.save_mix))
    tmp.replace(opt.output)
    return info

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=('solo','join'))
    ap.add_argument('first',type=Path,help='silent Unit 7 picture, or Unit 6 review')
    ap.add_argument('second',type=Path,help='Unit 7 stereo mix, or Unit 7 standalone review')
    ap.add_argument('-o','--output',type=Path,required=True)
    ap.add_argument('--frames',type=int)
    ap.add_argument('--report',type=Path)
    ap.add_argument('--pair-wav',type=Path,help='required for join, use the stereo WAV from bridge67.py')
    ap.add_argument('--save-mix',type=Path,help='optional copy of the exact AAC track, .m4a')
    args=ap.parse_args()
    check((args.mode=='join') == (args.pair_wav is not None), 'Use --pair-wav only and always when joining')
    args.report=args.report or args.output.with_suffix('.check.json')
    check(args.output.suffix=='.mp4' and args.report.suffix=='.json','Require .mp4 and .json outputs')
    if args.save_mix: check(args.save_mix.suffix=='.m4a','Require an .m4a mix path')
    for x in (args.output,args.report,args.save_mix):
        if not x:continue
        check(not x.exists(),f'Choose a new output path: {x}')
        x.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as d:
        proof=build(args,Path(d))
    args.report.write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':main()
