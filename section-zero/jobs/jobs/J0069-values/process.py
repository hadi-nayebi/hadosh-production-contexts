import json,subprocess,re,hashlib,os,sys
ONLY=sys.argv[sys.argv.index('--only')+1] if '--only' in sys.argv else None
T=-20.1
def lufs(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1]); return I,P
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
res=[]
for r in json.load(open('lines.json')):
    b=r['beat']
    if ONLY and b!=ONLY: continue
    src=f'raw/{b}.mp3'; tmp=f'wav/{b}_trim.wav'; out="wav/"+r["file"]
    # trim leading/trailing silence (-50 dB), then pad 50 ms each side
    af="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse"
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-af',af,'-ar','48000','-ac','1','-c:a','pcm_s24le',tmp],check=True)
    I,_=lufs(tmp); g=T-I
    for _ in range(3):
        subprocess.run(['ffmpeg','-y','-v','error','-i',tmp,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000','-ar','48000','-ac','1','-c:a','pcm_s24le',out],check=True)
        Ic,_=lufs(out)
        if abs(Ic-T)<=0.2: break
        g+=T-Ic
    os.remove(tmp)
    I2,P2=lufs(out); d=dur(out)
    res.append(dict(beat=b,file=r["file"],duration=round(d,3),lufs=I2,true_peak_dbtp=P2,gain_db=round(g,2),sha256=hashlib.sha256(open(out,'rb').read()).hexdigest()))
    print(b,round(d,2),I2,P2,flush=True)
if not ONLY: json.dump(res,open('measure.json','w'),indent=1)
