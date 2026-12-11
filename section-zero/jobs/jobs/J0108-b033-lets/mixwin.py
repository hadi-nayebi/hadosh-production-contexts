import json,subprocess,sys
W=sys.argv[1]; out=sys.argv[2]
f=json.load(open(W+'section-zero/b031-035.json')); root=json.load(open(W+'section-zero-b001-035.final.json'))
A={**root.get('assets',{}),**f['assets']}
T0,T1=206.0,222.5
ins=[];flt=[]
for r in f['audio_runs']['audio-7']:
    s,e=r['time']
    if s<T0 or s>T1: continue
    i=len(ins)//2; ins+=['-i',W+A[r['asset']]['src']]
    flt.append(f"[{i}]aresample=48000,aformat=channel_layouts=mono,volume={r['gain']},adelay={int(round((s-T0)*1000))}[a{i}]")
n=len(flt)
fc=';'.join(flt)+';'+''.join(f'[a{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,atrim=0:{T1-T0}[o]'
subprocess.run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',fc,'-map','[o]','-ar','48000',out],check=True)
