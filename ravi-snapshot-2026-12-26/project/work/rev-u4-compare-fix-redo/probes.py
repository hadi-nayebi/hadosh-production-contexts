#!/usr/bin/env python3
"""REV-U4-COMPARE-FIX-REDO independent plants: unseen malformed placement/
overlap shapes + honest judged + counts slice. From PROJ:
python3 work/rev-u4-compare-fix-redo/probes.py"""
import copy, json, os, shutil, subprocess, sys
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE=os.path.dirname(os.path.abspath(__file__)); REF=os.path.join(ROOT,'unit4-build','dump','v3')
CMP=os.path.join(ROOT,'unit4-build','compare_gen_u4.py'); KB=os.path.join(HERE,'kb')
h=json.load(open(REF+'.json')); NF,NO,NC=h['n_frames'],len(h['keys']),len(h['channels'])
D={'mw':np.fromfile(REF+'.mw.f32','<f4').reshape(NF,NO,3,4),'col':np.fromfile(REF+'.col.f32','<f4').reshape(NF,NO,4),
   'pres':np.fromfile(REF+'.pres.u8','u1').reshape(NF,NO),'ch':np.fromfile(REF+'.ch.f32','<f4').reshape(NF,NC)}
BOAT={'history_axis':[],'history_axis_placement':{},'map_arrows':{'items':[{'id':'galleon','shaft_d':0.018,'length':1.355,'surface_z':0.083}]}}
ROD={'history_axis':[{'id':'B023 EARLIER','shaft_d':0.018,'length':0.852,'surface_z':0.083}],'history_axis_placement':{},'map_arrows':{'items':[]}}
ROD_RENAME={'Arrowhead':'Arrowhead | B023 EARLIER','Scale notch':'Rod | B023 EARLIER'}
BOAT_RENAME={'Arrowhead':'Arrowhead | galleon'}
def write_case(tag,built,arrows,boats,rename):
 dst=os.path.join(KB,tag); shutil.rmtree(dst,ignore_errors=True); os.makedirs(os.path.join(dst,'spec'))
 decl={'built_names':built,'replaced_by':{},'differences':[{'id':'arrow-world-size','objects':['Arrowhead'],'span':'1-1962'}]}
 for fn,v in {'intended-differences.json':decl,'leaders.json':{'items':[],'more_items':[]},'arrows.json':arrows,
   'boats_map.json':{'boats':boats},'sets.json':{'grid':{'instance':{'origin':[0.,0.,0.]}}},'look.json':{'params':[]}}.items():
  json.dump(v,open(os.path.join(dst,'spec',fn),'w'))
 gh=dict(h); gh['frames']=[58,70]; gh['n_frames']=13
 keys=[rename.get(k,k) for k in h['keys']]; gh['keys']=keys
 gh['types']={k:h['types'][o] for k,o in zip(keys,h['keys'])}
 json.dump(gh,open(os.path.join(dst,'gen.json'),'w'))
 sl=slice(58-h['frames'][0],70-h['frames'][0]+1)
 for key,suf in (('mw','.mw.f32'),('col','.col.f32'),('pres','.pres.u8'),('ch','.ch.f32')):
  np.ascontiguousarray(np.array(D[key][sl])).tofile(os.path.join(dst,'gen'+suf))
 return dst
def run(dst):
 out=os.path.join(dst,'proof.json')
 r=subprocess.run([sys.executable,CMP,dst,'--gen','gen','--ref',REF,'--out',out,'--spec',os.path.join(dst,'spec')],capture_output=True,text=True)
 p=json.load(open(out)) if os.path.exists(out) else None
 shutil.rmtree(dst,ignore_errors=True)
 return r.returncode,p,'Traceback' in r.stderr,r.stderr[-200:]
res=[]
def refused(tag,built,arrows,boats,rename,word):
 rc,p,crash,err=run(write_case(tag,built,arrows,boats,rename))
 hit=[f for f in p['fails'] if f[2]=='head-geometry-refused' and word in str(f[3])] if p else []
 ok=rc==1 and not crash and p is not None and bool(hit); res.append(ok)
 print(('OK  ' if ok else 'BAD '),tag,'rc=%s crash=%s proof=%s'%(rc,crash,p is not None),hit[:1],err if crash else '',flush=True)
def judged(tag,built,arrows,boats,rename):
 rc,p,crash,err=run(write_case(tag,built,arrows,boats,rename))
 hit=[f for f in p['fails'] if f[2]=='head-geometry-refused'] if p else [1]
 ok=not crash and p is not None and not hit and p['judged']['head_geometry']==13; res.append(ok)
 print(('OK  ' if ok else 'BAD '),tag,'rc=%s crash=%s judged=%s refusal=%s'%(rc,crash,p['judged']['head_geometry'] if p else None,hit[:1]),flush=True)
# unseen rod shapes
for tag,place in [('rod-container-none',None),('rod-container-string','B023 EARLIER'),('rod-container-false',False),
  ('rod-start-dict',{'B023 EARLIER':{'start':{'x':0,'y':0},'end':[0,1]}}),
  ('rod-start-none-elem',{'B023 EARLIER':{'start':[None,0],'end':[0,1]}}),
  ('rod-end-nested',{'B023 EARLIER':{'start':[0,0],'end':[[0],1]}}),
  ('rod-start-len1',{'B023 EARLIER':{'start':[0],'end':[0,1]}}),
  ('rod-end-inf',{'B023 EARLIER':{'start':[0,0],'end':[0,float('inf')]}}),
  ('rod-entry-empty-dict',{'B023 EARLIER':{}})]:
 a=copy.deepcopy(ROD); a['history_axis_placement']=place
 refused(tag,{'Arrowhead':'Arrowhead | B023 EARLIER'},a,[],ROD_RENAME,'history_axis_placement')
a=copy.deepcopy(ROD); a['history_axis_placement']={'B023 RECENT':{'start':[0,0],'end':[0,1]}}
judged('rod-other-entry-only-judged',{'Arrowhead':'Arrowhead | B023 EARLIER'},a,[],ROD_RENAME)
a=copy.deepcopy(ROD); a['history_axis_placement']={'B023 EARLIER':{'start':[0,0],'end':[0,1],'note':'x'}}
judged('rod-extra-key-judged',{'Arrowhead':'Arrowhead | B023 EARLIER'},a,[],ROD_RENAME)
# unseen boat shapes
for tag,mut,word in [('boat-overlap-true',{'overlap':True},'overlap'),('boat-overlap-string',{'overlap':'static'},'overlap'),
  ('boat-timing-list',{'overlap':{'timing':['static'],'factor':0.8}},'timing'),
  ('boat-timing-none',{'overlap':{'timing':None,'factor':0.8}},'timing'),
  ('boat-factor-none',{'overlap':{'timing':'static','factor':None}},'factor'),
  ('boat-factor-list',{'overlap':{'timing':'static','factor':[0.8]}},'factor'),
  ('boat-clearance-none',{'clearance':None},'clearance'),('boat-clearance-bool',{'clearance':True},'clearance'),
  ('boat-clearance-huge',{'clearance':10**400},'clearance'),('boat-clearance-nan',{'clearance':float('nan')},'clearance')]:
 a=copy.deepcopy(BOAT); a['map_arrows']['items'][0].update(mut)
 refused(tag,{'Arrowhead':'Arrowhead | galleon'},a,[{'boat':'galleon','angle_deg':0.0}],BOAT_RENAME,word)
a=copy.deepcopy(BOAT); a['map_arrows']['items'][0]['overlap']={'timing':'static','factor':0.826,'mode':'shrink'}
judged('boat-static-live-shape-judged',{'Arrowhead':'Arrowhead | galleon'},a,[{'boat':'galleon','angle_deg':0.0}],BOAT_RENAME)
a=copy.deepcopy(BOAT); a['map_arrows']['items'][0]['overlap']={'timing':'episode','factor':'ignored'}
judged('boat-episode-factor-ignored-judged',{'Arrowhead':'Arrowhead | galleon'},a,[{'boat':'galleon','angle_deg':0.0}],BOAT_RENAME)
# observe-only: finite but non-positive factor (outside finite claim)
for tag,f in [('boat-factor-zero',0),('boat-factor-negative',-0.5)]:
 a=copy.deepcopy(BOAT); a['map_arrows']['items'][0]['overlap']={'timing':'static','factor':f}
 rc,p,crash,err=run(write_case(tag,{'Arrowhead':'Arrowhead | galleon'},a,[{'boat':'galleon','angle_deg':0.0}],BOAT_RENAME))
 print('OBS ',tag,'rc=%s crash=%s verdict=%s fails_by_kind=%s'%(rc,crash,p and p['verdict'],p and p.get('fails_by_kind')),flush=True)
# counts slice + live census re-derived
p=json.load(open(os.path.join(ROOT,'work/u4-compare-fix-redo/compare-c01-680.json')))
ar=json.load(open(os.path.join(ROOT,'unit4-build/spec/arrows.json')))
timings=[x['overlap']['timing'] for x in ar['map_arrows']['items'] if isinstance(x.get('overlap'),dict)]
print('CENSUS placement_rods=%d static=%d timings=%s count_outside_static_episode=%d'%(
 len(ar['history_axis_placement']),timings.count('static'),timings,sum(t not in ('static','episode') for t in timings)))
print('C1 verdict=%s n_fails=%d frames=%s fails_by_kind=%s refused_drawn457=%s'%(p['verdict'],p['n_fails'],p['frames'],p['fails_by_kind'],
 any('457 frame' in str(f[3]) for f in p['fails'] if f[2]=='head-geometry-refused')))
ok=p['fails_by_kind'].get('head-geometry')==5185 and p['fails_by_kind'].get('boat-shaft-geometry')==8275 and p['n_fails']==55222
res.append(ok); print(('OK  ' if ok else 'BAD '),'c1-counts-slice')
print('SUMMARY %d / %d as expected'%(sum(res),len(res)))
