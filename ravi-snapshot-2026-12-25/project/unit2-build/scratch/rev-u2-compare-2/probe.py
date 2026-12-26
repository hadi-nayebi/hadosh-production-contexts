import copy, os, sys, traceback
import numpy as np
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0,os.path.join(ROOT,'unit2-build'))
import compare_gen_fix1 as C
DD=os.path.join(ROOT,'unit2-build/dump')
base={}
for lab in ('gen','fix1'):
 h,A=C.load(DD,lab); base[lab]=(h,{k:np.array(v) for k,v in A.items()})
state={}
def fake_load(dd,label):
 h,A=state[label]; return h,A
C.load=fake_load
def run(name,mutate):
 # fresh headers (deepcopy), arrays shared; mutate returns undo()
 state.clear()
 for lab,(h,A) in base.items(): state[lab]=(copy.deepcopy(h),A)
 undo=None
 try:
  undo=mutate(state)
  r=C.compare(DD)
  print(name,r['verdict'],'n_fails',r['n_fails'],
        [(x.get('kind'),x.get('key'),x.get('frames'),(x.get('why') or x.get('detail') or '')[:70]) for x in r['fails'][:2]],flush=True)
 except Exception as e:
  print(name,'CRASH',type(e).__name__,str(e)[:160],flush=True)
 finally:
  if undo: undo()
def ki(s,lab,k): return s[lab][0]['keys'].index(k)
def ci(s,lab,c): return s[lab][0]['channels'].index(c)
def cell(lab,arr,idx,val):
 def m(s):
  a=s[lab][1][arr]; old=a[idx].copy() if hasattr(a[idx],'copy') else a[idx]
  a[idx]=val
  return lambda: a.__setitem__(idx,old)
 return m
def addcell(lab,arr,frame,key,comp,delta):
 def m(s):
  a=s[lab][1][arr]; i=ki(s,lab,key); old=a[frame-1,i,comp].copy(); a[frame-1,i,comp]=old+delta
  return lambda: a.__setitem__((frame-1,i,comp),old)
 return m
def hdr(lab,field,val,pop=False):
 def m(s):
  h=s[lab][0]; old=h.get(field,'<absent>')
  if pop: h.pop(field,None)
  else: h[field]=val
  def undo():
   if old=='<absent>': h.pop(field,None)
   else: h[field]=old
  return undo
 return m
def append_chan(lab,name,val=0.0):
 def m(s):
  h,A=s[lab]; old=A['ch']; h['channels'].append(name)
  A['ch']=np.column_stack([old,np.full(old.shape[0],val,np.float32)])
  def undo(): A['ch']=old
  return undo
 return m
def both_chan(name,vg,vf):
 def m(s):
  u1=append_chan('gen',name,vg)(s); u2=append_chan('fix1',name,vf)(s)
  return lambda:(u1(),u2())
 return m

run('clean',lambda s:None)
# pacing: unshifted members, EMPTY members, exit tail, presence end
run('PACING pin +0.5 f100',addcell('gen','mw',100,'Porcelain pin',3,0.5))
run('PACING inlaid magenta f100',lambda s:cell('gen','col',(99,ki(s,'gen','Line | Inlaid ink')),[1,0,1,1])(s))
run('PACING Datum +0.5 exit-tail f1500',addcell('gen','mw',1500,'Line | Datum',3,0.5))
run('PACING Registration EMPTY +0.5 f100',addcell('gen','mw',100,'Registration | 2',3,0.5))
run('PACING root B009 +0.5 f100',addcell('gen','mw',100,'B009 | Traced baseline',3,0.5))
def pres_extend(s):
 a=s['gen'][1]['pres']; i=ki(s,'gen','Line | Datum'); old=a[1511,i].copy()
 mw=s['gen'][1]['mw']; oldmw=mw[1511,i].copy(); mw[1511,i]=mw[1510,i]; a[1511,i]=1
 return lambda:(a.__setitem__((1511,i),old),mw.__setitem__((1511,i),oldmw))
run('PACING Datum present f1512 (end extended)',pres_extend)
# dissolve
run('FADE member RGB magenta f1460',lambda s:cell('gen','col',(1459,ki(s,'gen','Walnut | roll')),[1,0,1,1])(s))
run('FADE member alpha 0.5 f2000',lambda s:cell('gen','col',(1999,ki(s,'gen','Walnut | roll'),3),0.5)(s))
def pres_off(s):
 a=s['gen'][1]['pres']; i=ki(s,'gen','Walnut | roll'); old=a[1452,i].copy(); a[1452,i]=0
 return lambda:a.__setitem__((1452,i),old)
run('FADE member absent f1453',pres_off)
run('FADE extra sz_fade owner',append_chan('gen','look|obj-prop|Ghost|["sz_fade"]|0',0.0))
run('FADE sz_fade in FIX1',append_chan('fix1','look|obj-prop|Walnut | roll|["sz_fade"]|0',0.0))
def remove_chan(s):
 h,A=s['gen']; i=ci(s,'gen','look|obj-prop|Walnut | roll|["sz_fade"]|0')
 old=A['ch']; h['channels'].pop(i); A['ch']=np.delete(old,i,axis=1)
 return lambda:A.__setitem__('ch',old)
run('FADE member sz_fade channel removed',remove_chan)
def all_sz(frame,val):
 def m(s):
  h,A=s['gen']; idx=[i for i,n in enumerate(h['channels']) if 'sz_fade' in n]
  old=A['ch'][frame-1,idx].copy(); A['ch'][frame-1,idx]=val
  return lambda:A['ch'].__setitem__((frame-1,idx),old)
 return m
run('FADE control+members sz_fade=0.5 f2000 (after span)',all_sz(2000,0.5))
run('FADE control+members sz_fade=0.5 f1000 (before span)',all_sz(1000,0.5))
run('FADE control only sz_fade=0.5 f2000',lambda s:cell('gen','ch',(1999,ci(s,'gen','look|obj-prop|B016 | Walnut cover|["sz_fade"]|0')),0.5)(s))
# identity
run('ID unknown channel both sides',both_chan('probe|extra',np.nan,np.nan))
run('ID unknown look|ng both sides diff values',both_chan('look|ng|Ghost|nodes["X"].inputs[0].default_value|0',1.0,2.0))
run('ID unknown look|ng both sides same values',both_chan('look|ng|Ghost|nodes["X"].inputs[0].default_value|0',1.0,1.0))
run('ID duplicate camera|lens GEN wrong copy',append_chan('gen','camera|lens',99.0))
def dup_key_fix1(s):
 h,A=s['fix1']; i=ki(s,'fix1','Line | Datum'); h['keys'].insert(i,'Line | Datum')
 olds={k:A[k] for k in ('mw','col','pres')}
 A['mw']=np.insert(A['mw'],i,A['mw'][:,i],axis=1); A['mw'][99,i,3]+=0.5
 A['col']=np.insert(A['col'],i,A['col'][:,i],axis=1)
 A['pres']=np.insert(A['pres'],i,A['pres'][:,i],axis=1)
 return lambda:A.update(olds)
run('ID duplicate key FIX1 wrong-first',dup_key_fix1)
run('ID types GEN Datum bogus',lambda s:(s['gen'][0]['types'].__setitem__('Line | Datum','WIDGET'),lambda:None)[1])
run('ID types GEN extra ghost',lambda s:(s['gen'][0]['types'].__setitem__('Ghost','MESH'),lambda:None)[1])
run('ID channel ghost bevel pair',both_chan('Ghost|bevel_start',0,0))
run('ID partial bevel group GEN',append_chan('gen','Line | Datum|bevel_start',0.5))
run('ID non-string key GEN',hdr('gen','keys',None))
# provenance
run('PROV late_keys nonempty',hdr('gen','late_keys',{'Line | Datum':100}))
run('PROV unreadable nonempty',hdr('fix1','unreadable',{'camera|lens':'boom'}))
run('PROV sha mismatch',hdr('gen','sha256_after','a'*64))
run('PROV sha garbage',hdr('gen','sha256_before','xyz'))
run('PROV eval_mode fcurve',hdr('gen','eval_mode','fcurve'))
run('PROV not_evaluated rendered object',hdr('gen','not_evaluated',['Line | Datum']))
run('PROV not_evaluated deleted FIX1',hdr('fix1','not_evaluated',None,pop=True))
run('PROV frames float',hdr('gen','frames',[1.0,2748.0]))
run('PROV channels not list',hdr('gen','channels',5))
run('PROV types not dict',hdr('gen','types',['MESH']))
print('probe done')
