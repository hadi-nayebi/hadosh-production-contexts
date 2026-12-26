import json, os, sys
import numpy as np
PROJ=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, PROJ+'/draft')
import chunk_stills as cs

# --- independent recount on real U2 GEN dump ---
head=json.load(open(PROJ+'/unit2-build/dump/gen.json'))
print('frames',head['frames'],'eval',head.get('eval_mode'),'camkey',head.get('camera_key_exact'),head.get('camera_key'))
keys,types=head['keys'],head['types']
cols=[i for i,k in enumerate(keys) if types.get(k) in ('FONT','CURVE')]
print('FONT/CURVE cols',len(cols),'of',len(keys))
pres=np.memmap(PROJ+'/unit2-build/dump/gen.pres.u8',dtype=np.uint8,mode='r').reshape(head['shapes']['pres.u8'])
mw=np.memmap(PROJ+'/unit2-build/dump/gen.mw.f32',dtype=np.float32,mode='r').reshape(head['shapes']['mw.f32'])
col=np.memmap(PROJ+'/unit2-build/dump/gen.col.f32',dtype=np.float32,mode='r').reshape(head['shapes']['col.f32'])
ch=np.memmap(PROJ+'/unit2-build/dump/gen.ch.f32',dtype=np.float32,mode='r').reshape(head['shapes']['ch.f32'])
chnames=head.get('channels') or []
n=mw.shape[0]; first=head['frames'][0]
counts=np.zeros(n,dtype=int)
for i in cols:
    p=pres[:,i]==1
    m=np.asarray(mw[:,i,:],dtype=np.float64).reshape(n,3,4)
    sc=np.sqrt((m[:,:,:3]**2).sum(axis=1)).max(axis=1)  # column norms, own derivation
    mx=sc[p].max() if p.any() else 0
    ok=p&(mx>0)&(sc>=0.75*mx)&(np.asarray(col[:,i,3])>=0.99)
    for nm in ('look|obj-prop|%s|["sz_fade"]|0'%keys[i], '%s|bevel_end'%keys[i]):
        if nm in chnames: ok&=np.asarray(ch[:,chnames.index(nm)])>=0.99
    settled=np.ones(n,bool)
    for d in (1,2):
        diff=np.abs(np.asarray(mw[d:,i,:],dtype=np.float64)-np.asarray(mw[:-d,i,:],dtype=np.float64)).max(axis=1)>1e-5
        settled[d:]&=~diff; settled[:-d]&=~diff
    counts+= (ok&settled)
cam=head.get('camera_key_exact') or head.get('camera_key')
ci=keys.index(cam); cm=np.asarray(mw[:,ci,:],dtype=np.float64)
camstill=np.ones(n,bool)
for d in (1,2):
    diff=np.abs(cm[d:]-cm[:-d]).max(axis=1)>1e-5
    camstill[d:]&=~diff; camstill[:-d]&=~diff
chunks=[u for u in json.load(open(PROJ+'/draft/CHUNKS.json'))['units'] if u['unit']==2][0]['chunks']
expect={'U2-C1':(402,114),'U2-C2':(1015,106),'U2-C3':(1852,108),'U2-C4':(2227,118)}
for c in chunks:
    lo,hi=c['frame_start']-first,c['frame_end']-first
    seg=counts[lo:hi+1]; best=seg.max()
    cand=[lo+i for i in range(len(seg)) if seg[i]==best and camstill[lo+i]] or [lo+i for i in range(len(seg)) if seg[i]==best]
    runs=[];run=[cand[0]]
    for r in cand[1:]:
        if r==run[-1]+1: run.append(r)
        else: runs.append(run);run=[r]
    runs.append(run); longest=max(runs,key=len); pick=first+longest[len(longest)//2]
    print(c['chunk'],c['frame_start'],c['frame_end'],'my pick',pick,'count',best,'camstill',bool(camstill[pick-first]),'expect',expect[c['chunk']],'MATCH' if (pick,best)==expect[c['chunk']] else 'DIFF')

# --- synthetic edge shapes via choose_frame / settled_counts ---
def synth(name, counts, camstill, lo=1, hi=None):
    hi=hi or len(counts)
    try:
        print(name, cs.choose_frame(np.array(counts),np.array(camstill,bool),1,lo,hi))
    except Exception as e:
        print(name,'REFUSED',e)
synth('all-fading best=0',[0]*20,[True]*20)
synth('camera never still',[1,3,3,3,1],[False]*5)
synth('tie two runs',[2,2,2,0,2,2,2],[True]*7)
synth('tie still-cam second run',[2,2,2,0,2,2,2],[False,False,False,True,True,True,True])
synth('single frame chunk',[5],[True])
# settled_counts shapes: build tiny dump dict
def tiny(alpha=1.0, scale=1.0, fade_chan=True, cam=True, nan=False):
    n=7
    mw=np.zeros((n,2,12)); mw[:,:,0]=scale; mw[:,:,5]=scale; mw[:,:,10]=scale
    if nan: mw[3,0,3]=np.nan
    head2={'keys':['L','Cam'],'types':{'L':'FONT','Cam':'CAMERA'},'frames':[1,n],
           'channels':['look|obj-prop|L|["sz_fade"]|0'] if fade_chan else []}
    if cam: head2['camera_key']='Cam'
    dump={'pres.u8':np.ones((n,2),np.uint8),'mw.f32':mw,
          'col.f32':np.dstack([np.zeros((n,2,3)),np.full((n,2,1),alpha)]),
          'ch.f32':np.full((n,1),0.5) if fade_chan else None}
    return cs.settled_counts(head2,dump)
print('sz_fade=0.5 present ->',tiny()[0])
print('no sz_fade chan, alpha=1 ->',tiny(fade_chan=False)[0],'(material fade invisible to tool)')
print('no camera key -> cam_still',tiny(cam=False)[1])
print('NaN matrix mid ->',tiny(nan=True)[0])
# scale exactly 75% of max: object grows 0.75 -> 1.0 then rests; frames at 0.75 settled?
n=9; mw=np.zeros((n,1,12)); s=np.array([.75,.75,.75,.75,1,1,1,1,1.]); mw[:,0,0]=s;mw[:,0,5]=s;mw[:,0,10]=s
h={'keys':['L'],'types':{'L':'FONT'},'frames':[1,n],'channels':[]}
d={'pres.u8':np.ones((n,1),np.uint8),'mw.f32':mw,'col.f32':np.ones((n,1,4)),'ch.f32':None}
print('scale exactly 75% frames -> counts',cs.settled_counts(h,d)[0])
# render command
still,cmd=cs.render_command(3,'U3-C1',402,'unit3-build/Picture-03-GEN.blend')
print('still',still); print('cmd',cmd)
