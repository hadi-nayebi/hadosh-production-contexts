#!/usr/bin/env python3
"""Direction Unit 9 and cumulative assembly from R6 and the R7 interval package.
Requires Python 3.11+, FFmpeg with libx264, and ffprobe. See README.md."""
import volumes09

import argparse, hashlib, json, subprocess, tempfile
from pathlib import Path

TOTAL, FIRST, COUNT = 24152, 21758, 2394
R6SHA = 'f907ae25d299382aade889a73cfd2f227646972f8888c2b36ca7dfd69f35b8d4'
AUDIOSHA = '3b803fb4ad4075115eb145c1249ece5b55fbeb378980b34995c650be2eb654cb'
COLOR = ['-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
TIMES = ['-video_track_timescale','90000','-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart']
FF = ['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin']
PROBE = ['ffprobe','-v','error']
HEAD = ['-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate,time_base,duration_ts,nb_frames,start_pts,pix_fmt,color_space,color_transfer,color_primaries,color_range,sample_aspect_ratio,field_order,has_b_frames,extradata_hash:packet=pts,dts,duration,size,pos,flags,data_hash','-show_data_hash','sha256','-of','json']
def check(ok,why):
    if not ok: raise ValueError(why)
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()
def output(args): return subprocess.check_output(list(map(str,args))).decode().strip()
def probe(path):
    return json.loads(output(PROBE+HEAD+[path]))
def audit(d,n,bframes):
    st=d['streams'][0]
    req={'codec_name':'h264','width':1280,'height':720,'r_frame_rate':'30/1','time_base':'1/90000','duration_ts':n*3000,'nb_frames':str(n),'start_pts':0,'pix_fmt':'yuv420p','color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709','color_range':'tv','sample_aspect_ratio':'1:1','field_order':'progressive','has_b_frames':bframes}
    diff={k:(v,st.get(k)) for k,v in req.items() if st.get(k)!=v}
    check(not diff,'Video headers differ (expected, actual) '+str(diff))
    pts=[]
    pp=d['packets']
    check(len(pp)==n, f'Expected {n} frames, read {len(pp)}')
    for i,p in enumerate(pp):
        pts.append(int(p['pts']))
        check(int(p['dts'])==(i-bframes)*3000 and int(p['duration'])==3000,f'DTS or duration at video packet {i}')
    check(sorted(pts)==list(range(0,n*3000,3000)),'PTS gap or duplicate')
    return st['extradata_hash']
def yuv_sha(path):
    return output(FF+['-threads','2','-i',path,'-map','0:v','-an','-pix_fmt','yuv420p','-threads','1','-f','hash','-hash','sha256','-']).split('=')[-1]
def info(p):
    return {'name':p.name,'size':p.stat().st_size,'sha256':sha(p)}
def audio(p,n):
    d=json.loads(output(PROBE+['-select_streams','a:0','-show_entries','stream=sample_rate,channels,start_pts,duration_ts','-of','json',p]))['streams'][0]
    check((d['sample_rate'],d['channels'],d['start_pts'],d['duration_ts'])==('48000',2,0,n),str(p)+' audio clock')
    # Verify the encoder-delay packet, every intervening timestamp and the trimmed end.
    data=output(PROBE+['-select_streams','a:0','-show_entries','packet=pts,dts,duration','-of','csv=p=0',p])
    pts=[tuple(map(int,row.split(',')[:3])) for row in data.splitlines() if row.strip()]
    check(pts==[(i,i,min(1024,n-i)) for i in range(-1024,n,1024)],str(p)+' audio packet timeline')
    return output(FF+['-i',p,'-map','0:a','-c','copy','-f','hash','-hash','sha256','-']).split('=')[-1]
def mux(tmp,paths,sound,dst,title):
    text='ffconcat version 1.0\n'
    for path,n,b,cut in paths:
        p=path.resolve()
        text+="file '"+p.as_posix().replace("'", "'\\''")+"'\n"
        if cut is True: text+=f'outpoint {(n-b-.25)/30:.9f}\n'
        if type(cut) is int and cut>0: text+=f'inpoint {cut/30:.9f}\n'
        text+=f'duration {n/30:.9f}\n'
    plan=tmp/'timeline.ffconcat'
    plan.write_text(text,encoding='utf-8')
    subprocess.run(FF+['-copyts','-f','concat','-safe','0','-auto_convert','0','-i',plan,'-i',sound,'-map','0:v:0','-map','1:a:0','-c','copy','-metadata','title='+title]+TIMES+[dst],check=True)
    check(output(PROBE+['-show_entries','format_tags=title','-of','default=nw=1:nk=1',dst])==title,'Unexpected title')
def ids(data):
    return [(p['data_hash'],p['flags']) for p in data['packets']]
def verified(p,n,b=2):
    data=probe(p)
    return audit(data,n,b),ids(data)
def solo_mux(tmp,old,keep,new,solo):
    head,prev=verified(old,COUNT)
    plans=[];expect=[];manifest=[]
    changes={676,811,946,1081,1216,1351,1486}
    for a in range(1,COUNT+1,135):
        n=min(135,2395-a)
        p=(new if a in changes else keep)/f'{a:05}.mp4'
        j=json.loads(p.with_suffix('.json').read_text())
        check(j[1:]==[a,a+n-1,sha(p)],f'Invalid source receipt {p}')
        h,block=verified(p,n)
        check(h==head and 'K' in block[0][1],str(p)+' header or keyframe')
        if a not in changes: check(block==prev[a-1:a-1+n],str(p)+' altered retained pictures')
        else: check(block!=prev[a-1:a-1+n],str(p)+' replacement is unchanged')
        plans.append((p,n,2,False)); expect+=block
        manifest.append(dict(start=a,stop=a+n-1,sha256=j[-1],revision=7 if a in changes else 6,render_source=j[0]))
    if not solo.exists(): mux(tmp,plans,old,solo,'Direction · 9 · Language space')
    check(verified(solo,2394)==(head,expect) and audio(solo,3830400)==audio(old,3830400),'Standalone packet mismatch')
    return manifest

def conform(solo,source,target,label):
    full=label=='master'
    rate=2180
    cut,back,b=(22258,23508,0) if full else (22386,23386,2)
    n=back-cut
    h,orig=verified(source,TOTAL,b)
    check('K' in orig[cut][1] and 'K' in orig[back][1],'The splice points must be sync samples.')
    check(audio(source,38643200)==AUDIOSHA,'Unexpected source soundtrack')
    with tempfile.TemporaryDirectory(dir=target.parent) as name:
        tmp=Path(name)
        clip=tmp/'replacement.mp4'
        for attempt in range(3):
            args=FF+['-threads','2','-ss',f'{(cut-FIRST)/30:.9f}','-i',solo,'-map','0:v','-an','-frames:v',str(n),'-vf','setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-threads','3']+COLOR
            if full:
                subprocess.run(args+['-preset','veryfast','-qp','0']+TIMES+[clip],check=True)
            else:
                # R6 viewing copy uses pic_init_qp=21. Constrain local peaks and preserve its PPS.
                args+=['-preset','fast','-crf','21','-maxrate',f'{rate}k','-bufsize','3300k']
                subprocess.run(args+TIMES+[clip],check=True)
            e,pp=verified(clip,n,b)
            check(e==h,'Replacement header mismatch. Expected '+h+' read '+e)
            dst=tmp/'provisional.mp4'
            mux(tmp,[(source,cut,b,True),(clip,n,b,False),(source,TOTAL-back,b,back)],source,dst,'Direction · Units 1–9 · R7'+(' master' if full else ''))
            size=dst.stat().st_size
            if not full and size>104857600:
                rate-=int((size-103800000)*8*30/n/1000)+8
                dst.unlink();clip.unlink();continue
            check(verified(dst,TOTAL,b)==(h,orig[:cut]+pp+orig[back:]),label+' full video packet mismatch')
            check(audio(dst,38643200)==AUDIOSHA,label+' soundtrack mismatch')
            result=dict(first_frame_zero_based=cut,stop_exclusive=back,source_frames_preserved=TOTAL-n,source_packets_verified=TOTAL-n,replacement_packets_verified=n,qp=0 if full else None,maxrate_kbps=None if full else rate,crf=None if full else 21)
            if full:
                print('Comparing every decoded Unit 9 frame with the standalone',flush=True)
                raw=yuv_sha(solo)
                tail=output(FF+['-threads','3','-i',dst,'-map','0:v','-an','-vf',f'trim=start_frame={FIRST}','-pix_fmt','yuv420p','-threads','1','-f','hash','-hash','sha256','-']).split('=')[-1]
                check(raw==tail,'Standalone and master differ')
                result['unit09_yuv420p_sha256']=raw
            else:
                print('Checking cumulative playback and text passage',flush=True)
                subprocess.run(FF+['-threads','3','-i',dst,'-map','0:v','-map','0:a','-f','null','-'],check=True)
                stats=tmp/'ssim.txt'
                subprocess.run(FF+['-threads','2','-ss',f'{(cut-FIRST)/30:.9f}','-i',solo,'-threads','2','-ss',f'{cut/30:.9f}','-i',dst,'-filter_complex_threads','1','-filter_complex',f'[0:v]trim=end_frame={n},setpts=PTS-STARTPTS[a];[1:v]trim=end_frame={n},setpts=PTS-STARTPTS[b];[a][b]ssim=stats_file=ssim.txt[q]','-map','[q]','-an','-f','null','-'],cwd=tmp,check=True)
                values=[float(row.split('All:')[1].split()[0]) for row in stats.read_text().splitlines()]
                check(len(values)==n,'SSIM sample count')
                result.update(ssim_min=min(values),ssim_mean=sum(values)/n,ssim_min_unit_frame=cut-FIRST+values.index(min(values))+1)
            check(not target.exists(),'Output exists. Choose a new directory.')
            dst.rename(target)
            return result
    raise ValueError('Viewing copy exceeds 100 MiB')
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('base',type=Path,help='The three R6 MP4s')
    cli.add_argument('pictures09',type=Path,help='The eighteen intervals with sidecars')
    cli.add_argument('output',type=Path,help='New destination')
    cli.add_argument('--retained',type=Path,help='Optional separate source for eleven unchanged intervals')
    cli.add_argument('--split',action='store_true',help='Also create and verify numbered master transport archives')
    args=cli.parse_args()
    base=args.base.resolve();new=args.pictures09.resolve();out=args.output.resolve()
    keep=(args.retained or new).resolve()
    out.mkdir(exist_ok=True,parents=True)
    old,src,view=[base/x for x in ('Direction-Unit-09-R6.mp4','Direction-Units-01-09-R6.mp4','Direction-Units-01-09-R6-Review.mp4')]
    solo,master,review=[out/x.name.replace('R6','R7') for x in (old,src,view)]
    for p,h in zip([old,src,view],['60db58ca8c78d25628d50cebdf594bd4be13fff069e0c86d79ef5540a73e5c2d',R6SHA,'264a398e136db41ff6a8263267558ec0e84746b11807510f6883a0c35488b801']): check(sha(p)==h,str(p)+' source SHA')
    with tempfile.TemporaryDirectory(dir=out) as td:
        manifest=solo_mux(Path(td),old,keep,new,solo)
    print('Verified standalone',info(solo),flush=True)
    checks={}
    for label,reference,target in [('review',view,review),('master',src,master)]:
        checks[label]=conform(solo,reference,target,label)
        print('Verified '+label,info(target),checks[label],flush=True)
    receipt=dict(fps=30,frames=24152,audio_samples=38643200,starts=[0,1356,4104,8188,10150,12958,15304,18464,21758],standalone_frames=2394,standalone_samples=3830400,solo=info(solo),master=info(master),review=info(review),audio_track='SHA256='+AUDIOSHA,source_audio='SHA256='+audio(solo,3830400),intervals=manifest,conform=checks,ffmpeg=output(['ffmpeg','-version']).splitlines()[0])
    (out/'R7-Assembly.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if args.split:
        pack=volumes09.split(master,out/'volumes',99)
        check(pack['sha256']==receipt['master']['sha256'],'Master archive mismatch')
if __name__=='__main__': main()

