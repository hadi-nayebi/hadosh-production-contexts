import subprocess,re,sys
T=-20.1
TRIM="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse"
def run(a): return subprocess.run(a,capture_output=True,text=True)
def lufs(f):
    o=run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-']).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
src,out=sys.argv[1],sys.argv[2]
tr=out+'.trim.wav'
subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-af',TRIM,'-ar','48000','-ac','1','-c:a','pcm_s24le',tr],check=True)
I,_=lufs(tr); g=T-I; norm=out+'.n.wav'
for _ in range(4):
    subprocess.run(['ffmpeg','-y','-v','error','-i',tr,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000','-ar','48000','-ac','1','-c:a','pcm_s24le',norm],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',norm,'-af','adelay=50,apad=pad_dur=0.050','-ar','48000','-ac','1','-c:a','pcm_s24le',out],check=True)
    I2,P2=lufs(out)
    if abs(I2-T)<=0.15: break
    g+=T-I2
print(out,'lufs',I2,'peak',P2)
