import json,subprocess,re,sys,os,hashlib,time
from pace import pace,syl
J=os.path.dirname(os.path.abspath(__file__)); os.chdir(J)
T=-20.1
def run(a): return subprocess.run(a,capture_output=True,text=True)
def dur(f): return float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).stdout)
def lufs(f):
    o=run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-']).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
TRIM="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse"
def trim(src,out,seg=None):
    a=['ffmpeg','-y','-v','error']
    if seg: a+=['-ss',str(seg[0]),'-to',str(seg[1])]
    a+=['-i',src,'-af',TRIM,'-ar','48000','-ac','1','-c:a','pcm_s24le',out]; subprocess.run(a,check=True); return dur(out)
def lead(src):
    o=run(['ffmpeg','-hide_banner','-nostats','-i',src,'-af','silencedetect=n=-50dB:d=0.02','-f','null','-']).stderr
    st=re.findall(r'silence_start: (-?[\d.]+)',o); en=re.findall(r'silence_end: ([\d.]+)',o)
    return float(en[0]) if st and abs(float(st[0]))<0.01 and en else 0.0
r=next(x for x in json.load(open('lines.json')) if x['id']==sys.argv[1]); i=r['id']
t0=time.time(); log=[]
syls=sum(syl(w) for w in r['text'].split())
if r['mode']=='match':
    ct=f'tmp/{i}_clone.wav'; Sc=trim(r['clone'],ct,r['clone_seg'])
    if r['clone_seg']: hc,Tc=0.05,None
    else: hc,Tc=lead(r['clone']),dur(r['clone'])
    sp=max(90,min(190,round(130*(syls/5.0)/Sc)))
    if len(sys.argv)>2: sp=int(sys.argv[2])
else:
    Sc=None; sp=130
    if len(sys.argv)>2: sp=int(sys.argv[2])
best=None
for k in range(4):
    mp=f'raw/{i}_s{sp}.mp3'
    if not os.path.exists(mp):
        for a in range(3):
            p=run(['/opt/hatch/bin/tts','speak','--speed',str(sp),'--text',r.get('tts',r['text']),'--output',os.path.abspath(mp)])
            if p.returncode==0 and os.path.exists(mp): break
            time.sleep(3)
    tr=f'tmp/{i}_s{sp}.wav'; Sr=trim(mp,tr)
    s,st,d,pc=pace(tr,r['text'])
    err=(Sr/Sc-1) if Sc else (pc-5.1)/5.1
    log.append(dict(speed=sp,speech=round(Sr,3),pace=pc,err=round(err,4)))
    sc=(abs(err) if err<=0.015 else 10+err) if Sc else abs(err)
    if best is None or sc<best[5]: best=(sp,err,tr,Sr,pc,sc)
    ok=(-0.03<=err<=0.015) if Sc else 4.8<=pc<=5.4
    if ok: break
    nsp=round(sp*(Sr/Sc)*(1.01 if err>0 else 1)) if Sc else round(sp*5.1/pc)
    nsp=max(60,min(200,nsp))
    if nsp==sp: break
    sp=nsp
sp,err,tr,Sr,pc,_=best
# loudness
I,_=lufs(tr); g=T-I; norm=f'tmp/{i}_n.wav'
for _ in range(3):
    subprocess.run(['ffmpeg','-y','-v','error','-i',tr,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000','-ar','48000','-ac','1','-c:a','pcm_s24le',norm],check=True)
    Ic,_=lufs(norm)
    if abs(Ic-T)<=0.12: break
    g+=T-Ic
if r['mode']=='match' and Tc: head=max(0.05,hc); tail=max(0.05,Tc-hc-Sr)
else: head=tail=0.05
out='wav/'+r['file']
subprocess.run(['ffmpeg','-y','-v','error','-i',norm,'-af',f'adelay={int(round(head*1000))},apad=pad_dur={tail:.3f}','-ar','48000','-ac','1','-c:a','pcm_s24le',out],check=True)
I2,P2=lufs(out)
for _ in range(3):
    if abs(I2-T)<=0.15: break
    g+=T-I2
    subprocess.run(['ffmpeg','-y','-v','error','-i',tr,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000','-ar','48000','-ac','1','-c:a','pcm_s24le',norm],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',norm,'-af',f'adelay={int(round(head*1000))},apad=pad_dur={tail:.3f}','-ar','48000','-ac','1','-c:a','pcm_s24le',out],check=True)
    I2,P2=lufs(out)
D=dur(out)
res=dict(id=i,file=r['file'],text=r['text'],mode=r['mode'],speed=sp,duration=round(D,3),speech=round(Sr,3),pace_syl_s=pc,syllables=syls,
  matched_to=(os.path.relpath(r['clone'],os.path.expanduser('~/workspace/section-zero'))+(f" [{r['clone_seg'][0]}-{r['clone_seg'][1]}]" if r['clone_seg'] else '')) if r['clone'] else None,
  clone_speech=round(Sc,3) if Sc else None,clone_duration=round(Tc,3) if (r['mode']=='match' and Tc) else None,
  length_err=round(err,4) if Sc else None,head=round(head,3),tail=round(tail,3),lufs=I2,peak_dbfs=P2,
  sha256=hashlib.sha256(open(out,'rb').read()).hexdigest(),tries=log,secs=round(time.time()-t0,1),why=r['why'])
json.dump(res,open(f'tmp/{i}.res.json','w'),indent=1)
print(i,r['mode'],sp,round(D,2),'err' ,res['length_err'],'pace',pc,I2,P2,flush=True)
