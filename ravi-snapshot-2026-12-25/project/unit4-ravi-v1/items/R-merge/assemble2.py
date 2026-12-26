"""Assemble review-fixed candidate GOP-wise: re-encode only GOPs containing changes
(1-250, 501-945, 1196-1445), stream-copy the rest (decoded-identical).
Replacements (out): 4-16 from seg/c1 (rendered3-17), 675-718 seg/flash, 1393-1414 seg/hist."""
import os, subprocess as sp, sys, tempfile
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P+'kit'); import encode as ENC
W = P+'unit4-ravi-v1/'
SRC = W+'deliver/Unit-04-Ravi-v1-pre-reviewfix.mp4'
OUT = W+'items/R-merge/candidate.mp4'
# enc parts: list of (src, start0, count) concatenated raw then one CRF15 encode
ENC_PARTS = [
    [(SRC,0,3),(W+'items/R-merge/seg/c1.mp4',1,13),(SRC,16,234)],            # out1-250
    [(SRC,500,174),(W+'items/R-merge/seg/flash.mp4',0,44),(SRC,718,227)],    # out501-945
    [(SRC,1195,197),(W+'items/R-merge/seg/hist.mp4',0,22),(SRC,1414,31)],    # out1196-1445
]
COPY_PARTS = [(250,250),(945,250),(1445,483)]  # start0,count; keyframe-aligned
order = [('enc',0),('copy',0),('enc',1),('copy',1),('enc',2),('copy',2)]
FS = 1280*720*3//2
def count(f):
    return int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames',
        '-show_entries','stream=nb_read_frames','-of','csv=p=0',f], text=True).strip())
with tempfile.TemporaryDirectory(dir=W+'items/R-merge') as td:
    files = []
    for kind, idx in order:
        f = f'{td}/{kind}{idx}.mp4'; files.append(f)
        if kind == 'copy':
            a, n = COPY_PARTS[idx]
            sp.run(['ffmpeg','-v','error','-y','-ss',str(a/30),'-i',SRC,'-map','0:v','-frames:v',str(n),
                    '-c:v','copy','-an',f], check=True)
            assert count(f) == n, (f, count(f), n)
        else:
            segs = ENC_PARTS[idx]; n = sum(c for *_, c in segs)
            pe = sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720',
                           '-r','30','-i','-','-an',*ENC.VIDEO,'-threads','2',f], stdin=sp.PIPE)
            for src, a, c in segs:
                raw = sp.run(['ffmpeg','-v','error','-threads','2','-i',src,
                              '-vf',f'select=between(n\\,{a}\\,{a+c-1})','-fps_mode','passthrough',
                              '-f','rawvideo','-pix_fmt','yuv420p','-'], stdout=sp.PIPE, check=True).stdout
                assert len(raw) == c*FS, (src, a, c, len(raw)//FS)
                pe.stdin.write(raw)
            pe.stdin.close(); assert pe.wait() == 0
            assert count(f) == n, (f, count(f), n)
    lst = f'{td}/list.txt'; open(lst,'w').write(''.join(f"file '{f}'\n" for f in files))
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',W+'work/audio/u4-v1-reviewfix.wav',
            '-map','0:v','-map','1:a','-c:v','copy',*ENC.AUDIO,*ENC.MUX,OUT], check=True)
assert count(OUT) == 1928
print('candidate', OUT, os.path.getsize(OUT))
