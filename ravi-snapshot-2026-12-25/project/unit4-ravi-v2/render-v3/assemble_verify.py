"""Assemble Unit-04-Ravi-v3.mp4 from rendered segments + u4-v2-mix.wav, kit encode; verify."""
import sys, os, json, subprocess as sp
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); import encode as ENC
W = P + 'unit4-ravi-v2/'
segs = [('s1',1,400),('s2',401,900),('s3',901,1400),('s4',1401,1841),('s5',1842,1962)]
FS = 1280*720*3//2
out = W + 'deliver/Unit-04-Ravi-v3.mp4'
os.makedirs(W+'deliver', exist_ok=True)
enc = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','30','-i','-',
       '-i', W+'work/audio/u4-v2-mix.wav','-map','0:v','-map','1:a',*ENC.VIDEO,'-threads','2',*ENC.AUDIO,*ENC.MUX,out]
pe = sp.Popen(enc, stdin=sp.PIPE); tot = 0
for name,a,b in segs:
    f = W+'render-v3/seg/%s.mp4' % name; n = b-a+1
    raw = sp.run(['ffmpeg','-v','error','-threads','2','-i',f,'-f','rawvideo','-pix_fmt','yuv420p','-'],
                 stdout=sp.PIPE, check=True).stdout
    assert len(raw) == n*FS, (name, len(raw)/FS, n)
    pe.stdin.write(raw); tot += n; print(name, n, 'ok', flush=True)
pe.stdin.close(); assert pe.wait() == 0; assert tot == 1962
print('assembled', tot, out, round(os.path.getsize(out)/1e6,1), 'MB')
