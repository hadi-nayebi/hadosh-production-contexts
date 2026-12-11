import subprocess,re,sys
def run(a): return subprocess.run(a,capture_output=True,text=True)
def lufs(f):
    o=run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-']).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
tr,out=sys.argv[1],sys.argv[2]; T=-20.1; I,_=lufs(tr); g=T-I
for _ in range(5):
    subprocess.run(['ffmpeg','-y','-v','error','-i',tr,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000,adelay=50,apad=pad_dur=0.05','-ar','48000','-ac','1','-c:a','pcm_s24le',out],check=True)
    I2,P2=lufs(out)
    if abs(I2-T)<=0.12: break
    g+=T-I2
d=float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out]).stdout)
print('lufs',I2,'peak',P2,'dur',round(d,3))
