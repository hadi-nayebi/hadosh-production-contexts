"""Unit 2 FINAL picture re-assembled in the yuv420p domain (fixes the rgb24 round-trip darkening, ~1.17/255).
Same pieces/priorities as unit2-final/scripts/assemble_final.py; video only (audio muxed at film level)."""
import sys, os, json, subprocess as sp
P=os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0,P+'kit'); import encode as ENC
runs=json.load(open(P+'unit2-final/logs/assemble.json'))['runs']; W=P+'unit2-ravi-v1/'
out=P+'cut16-build/out/Unit-02-FINAL-video.mp4'; FS=1280*720*3//2
# runs are [file(rel to unit2-ravi-v1), g0, g1]; need piece first-frame 'a' -> recompute from assemble_final pieces
sys.argv=['x']; src=open(P+'unit2-final/scripts/assemble_final.py').read()
ns={}; exec(src.split("src = {}")[0].replace("import encode as ENC","import encode as ENC"),ns)
pieces=ns['pieces']; N=2748
srcmap={}
for f,a,b in pieces:
    for g in range(a,b+1): srcmap[g]=(f,a)
R=[]
for g in range(1,N+1):
    f,a=srcmap[g]
    if R and R[-1][0]==f and R[-1][2]==g-1: R[-1][2]=g
    else: R.append([f,g,g,a])
enc=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','30','-i','-',*ENC.VIDEO,'-threads','2','-an',out]
pe=sp.Popen(enc,stdin=sp.PIPE); tot=0
for f,g0,g1,a in R:
    i0=g0-a; n=g1-g0+1
    raw=sp.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf','select=between(n\\,%d\\,%d)'%(i0,i0+n-1),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE,check=True).stdout
    assert len(raw)==n*FS,(f,g0,g1); pe.stdin.write(raw); tot+=n
pe.stdin.close(); assert pe.wait()==0
json.dump(dict(runs=[[os.path.relpath(f,P),g0,g1] for f,g0,g1,_ in R],frames=tot),open(P+'cut16-build/logs/assemble_u2_yuv.json','w'),indent=1)
print('OK',tot,out)
