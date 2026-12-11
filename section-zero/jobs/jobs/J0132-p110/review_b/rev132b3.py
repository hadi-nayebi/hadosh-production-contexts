import json,sys,subprocess,os
sys.path.insert(0,'system/capture')
import scene_include as si
d=si.load('system/scenes/section-zero-b001-035.final.json')
A=d['assets'];beats=sorted(d['beats'],key=lambda b:b['start'])
v=[c for c in d['audio'] if 'voices' in c]; o=[c for c in d['audio'] if 'voices' not in c]
print('voice',len(v),'other',[(c['id'],c['time']) for c in o])
v.sort(key=lambda c:c['time'][0])
def beat_at(t):
    for b in beats:
        if b['start']<=t<b['end']: return b['id']
ov=[];gaps=[]
for a,b in zip(v,v[1:]):
    g=b['time'][0]-a['time'][1]
    if g<-0.05: ov.append((a['id'],b['id'],round(g,3)))
    if g>3: gaps.append((a['id'],b['id'],round(a['time'][1],2),round(b['time'][0],2),round(g,2),beat_at(a['time'][1]+0.1)))
print('overlaps',ov);print('gaps>3s');[print(' ',x) for x in gaps]
print('last voice end',v[-1]['id'],v[-1]['time'])
# slate voice clips vs asset duration and beat window
def dur(p):
    r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True);return float(r.stdout.strip() or 'nan')
for c in v:
    if c['id'].startswith('slate-voice'):
        ap=A[c['asset']]; ap=ap if isinstance(ap,str) else ap.get('src') or ap.get('path')
        bid='B'+c['id'][-3:]; b=next(x for x in beats if x['id']==bid)
        print(c['id'],c['time'],'len %.3f asset %.3f'%(c['time'][1]-c['time'][0],dur(ap)),'beat',b['start'],b['end'],os.path.exists(ap))
