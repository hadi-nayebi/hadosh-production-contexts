"""Make a lossless review join, using the real final five seconds of Unit 9 R2.
Run with python3 join_r2.py prior.mp4 png_directory preview.mkv [guide.wav]
The earlier movie is read only. A different Unit 9 must be re-registered first.
"""
from pathlib import Path
import hashlib, json, subprocess as sp, sys, wave

PIN='bc93c5d790836fa77c6ed25e17ff9a7b4d9f794950e7954d3071595e1858436c'
def run(*args):
    return sp.check_output(list(map(str,args)))
def ff(*args):
    return run('ffmpeg','-v','error','-xerror','-nostdin','-n',*args)
def verify(cond,why):
    if not cond:raise ValueError(why)
def fingerprint(movie,start):
    # Canonical decoded YUV and stereo PCM, avoiding AAC edge padding.
    a=48000*start
    v=ff('-i',movie,'-map','0:v:0','-vf',f'trim=start_frame={30*start}:end_frame={30*start+150}',
         '-an','-pix_fmt','yuv420p','-vsync','0','-f','rawvideo','-')
    s=ff('-i',movie,'-map','0:a:0','-af',f'atrim=start_sample={a}:end_sample={a+240000}',
         '-vn','-ac','2','-ar','48000','-f','s16le','-')
    verify(len(v)==150*1280*720*3//2 and len(s)==240000*4,'Wrong prefix length')
    return [hashlib.sha256(x).hexdigest() for x in (v,s)]
def make(prior,pictures,output,guide=None):
    verify(output.suffix=='.mkv' and not output.exists(),'Use a new MKV proof path')
    with prior.open('rb') as r:
        verify(hashlib.sha256(r.read()).hexdigest()==PIN,'Expect exact R2. Do not use a provisional substitute.')
    files=sorted(pictures.glob('[0-9][0-9][0-9][0-9][0-9].png'))
    n=len(files)
    verify(5<=n<=5280 and [int(p.stem) for p in files]==list(range(1,n+1)),'Missing pictures')
    sources=['-i',prior,'-framerate','30','-start_number','1','-i',pictures/'%05d.png']
    if guide:
        with wave.open(str(guide),'rb') as mix:
            verify((mix.getframerate(),mix.getnchannels(),mix.getnframes())==(48000,2,n*1600),'Wrong clock')
        sources+=['-i',guide]
    else:
        sources+=['-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000']
    graph=(
        '[0:v]trim=start_frame=2550:end_frame=2700,setpts=PTS-STARTPTS,setsar=1,format=yuv420p[u9];'
        '[1:v]trim=end_frame='+str(n)+',setpts=PTS-STARTPTS,setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[u10];'
        '[u9][u10]concat=n=2:v=1:a=0[v];'
        '[0:a]atrim=start_sample=4080000:end_sample=4320000,asetpts=PTS-STARTPTS,aformat=sample_fmts=s16:channel_layouts=stereo[a9];'
        '[2:a]atrim=end_sample='+str(n*1600)+',asetpts=PTS-STARTPTS,aformat=sample_fmts=s16:channel_layouts=stereo[a10];'
        '[a9][a10]concat=n=2:v=0:a=1[a]')
    ff(*sources,'-filter_complex_threads','1','-filter_complex',graph,'-map','[v]','-map','[a]',
       '-c:v','ffv1','-level','3','-r','30','-colorspace','bt709','-color_primaries','bt709',
       '-color_trc','bt709','-c:a','pcm_s16le','-ar','48000','-ac','2',output)
    before=fingerprint(prior,85)
    verify(before==fingerprint(output,0),'Earlier picture or sound changed')
    m=json.loads(run('ffprobe','-v','error','-select_streams','v:0','-count_frames',
                     '-show_entries','stream=nb_read_frames,r_frame_rate','-of','json',output))['streams'][0]
    verify(int(m['nb_read_frames'])==n+150 and m['r_frame_rate']=='30/1','Wrong join clock')
    print('Verified prefix',before,'frames',n+150,'U10 sound',guide or 'silent layout')
if __name__=='__main__':
    make(*map(Path,sys.argv[1:]))
