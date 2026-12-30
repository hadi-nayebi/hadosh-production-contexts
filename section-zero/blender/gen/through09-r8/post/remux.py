"""Mux the two revised audio streams and check the original video packet by packet."""
from splice import *
TITLES=['Direction · 9 · Language space','Direction · Units 1–9 · R8','Direction · Units 1–9 · R8 master']
def video(p,n):
    data=json.loads(out(FP+['-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt,color_range,color_space,color_primaries,color_transfer,sample_aspect_ratio,time_base,r_frame_rate,duration_ts,start_pts,extradata_hash:packet=pts,dts,duration,size,flags,data_hash','-show_data_hash','sha256','-of','json',p]))
    pp,s=data['packets'],data['streams'][0]
    check([s[k] for k in ('codec_name','width','height','pix_fmt','color_range','color_space','color_primaries','color_transfer','sample_aspect_ratio','time_base','r_frame_rate','duration_ts','start_pts')]==['h264',1280,720,'yuv420p','tv','bt709','bt709','bt709','1:1','1/90000','30/1',n*3000,0],str(p)+' picture format or duration')
    check(len(pp)==n and sorted(p['pts'] for p in pp)==list(range(0,n*3000,3000)),str(p)+' picture clock')
    check(all(p['duration']==3000 and p['dts']==pp[0]['dts']+i*3000 for i,p in enumerate(pp)),str(p)+' decoding clock')
    return dict(video_header=s['extradata_hash'],video_packet_bytes=digest(b''.join(bytes.fromhex(p['data_hash'].split(':')[1]) for p in pp)),video_packets=n,packet_timing_and_bytes=digest(json.dumps(pp,sort_keys=True).encode()))
def film(i,source,track,dest):
    n=2394 if i==0 else 24152
    check(sha(source)==EXPECTED[i],'Unexpected R7 film '+str(source))
    check(not dest.exists(),'Destination already exists '+str(dest))
    run('-copyts','-i',source,'-i',track,'-map','0:v:0','-map','1:a:0','-c','copy','-metadata','title='+TITLES[i],'-video_track_timescale','90000',*MUX,dest)
    check(out(FP+['-show_entries','format_tags=title','-of','default=nw=1:nk=1',dest])==TITLES[i],'Title mismatch')
    v=video(source,n)
    check(v==video(dest,n),'Encoded video, clock or header changed')
    aa,head=audio(dest,n*1600)
    old,before=audio(source,n*1600)
    check(head==before and len(aa)==len(old),'AAC decoder settings changed')
    split=(CUTS[int(i>0)]+(OFFSET if i>0 else 0))//1024+1
    check(signature(aa[:split])==signature(old[:split]),'Preceding audio changed')
    check(signature(aa)==signature(audio(track,n*1600)[0]),'Audio packet copy failed')
    check(aac_sha(track)==aac_sha(dest),'Audio digest')
    print('Verified',dest,flush=True)
    return dict(**info(dest),**v,aac_payload=aac_sha(dest),audio_samples=n*1600,prior_audio_packets_unchanged=split,first_changed_audio_sample=aa[split]['pts'])
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('base',type=Path)
    cli.add_argument('tracks',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--masters',type=Path,help='Directory for both full-quality masters')
    args=cli.parse_args()
    report=dict(fps=30,frames=24152,audio_samples=38643200,starts=[0,1356,4104,8188,10150,12958,15304,18464,21758],standalone_frames=2394,standalone_samples=3830400)
    args.output.mkdir(exist_ok=True,parents=True)
    for i in range(3):
        base=args.masters if i==2 and args.masters else args.base
        folder=args.masters if i==2 and args.masters else args.output
        p=base/NAMES[i];target=folder/NAMES[i].replace('R7','R8')
        result=film(i,p,args.tracks/TRACKS[int(i>0)],target)
        report[KEYS[i]]=result
        print(result,flush=True)
    report['audio_track']=report['master']['aac_payload']
    report['source_audio']=report['solo']['aac_payload']
    check(report['audio_track']==report['review']['aac_payload'],'Cumulative audio differs')
    (args.output/'R8-Assembly.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__': main()
