import json, os, copy, collections, math, sys
P=os.path.expanduser("~/workspace/projects/section-zero-blender"); U=P+"/unit4-build"; S=U+"/spec"; B=P+"/work/u4-spec-merge/spec-before"; C=U+"/spec-chunk-0001-0680"
def J(p): return json.load(open(p))
def spec(d): return {f:J(os.path.join(d,f)) for f in os.listdir(d) if f.endswith('.json')}
sp,bf,ch=spec(S),spec(B),spec(C)
fails=[]; counts=collections.Counter()
def ck(cond,label,detail=""):
 counts[label.split(':')[0]]+=1
 if not cond: fails.append(f"{label} {detail}")
 return cond
def key(e): return (e.get('owner'),e.get('path'),e.get('index'))
def find(lst,k): return [e for e in lst if key(e)==k]

# camera fill
fill=J(U+"/spec-camera-fill.json"); RIG=('controller','prop','start','end','look','target','track','constraint','rail_resolution','camera_rail','aim_rail','dolly_keys','aim_remap_keys')
for k in RIG: ck(sp['camera.json']['rig'].get(k)==fill['rig'][k],f"camera:{k}")
ck(sp['camera.json']['rig'].get('reframe_for_map_true_xy') is False,"camera:reframe")
# hub + boats: shared = U3 GEN (coordinator override of boats fill), cutter REFV5-1
hub=J(U+"/spec-hub-fill.json"); bf_fill=J(U+"/spec-boats-map-fill.json")
ck(sp['sets.json']['grid']['instance']['origin']==hub['hub']['point'],"hub:point",str(sp['sets.json']['grid']['instance']['origin']))
u3={b['boat']:b for b in J(P+"/unit3-build/spec/boats_map.json")['boats']}
rows={b['boat']:b for b in sp['boats_map.json']['boats']}
for b,r in rows.items():
 if b!='cutter': ck(r==u3[b],f"boats:shared-{b}")
ck(rows['cutter']['angle_deg']==-60.5202 and rows['cutter']['length']==0.709,"boats:cutter-REFV5-1",str(rows['cutter']))
items={i['id']:i for i in sp['arrows.json']['map_arrows']['items']}
ck(items['cutter']['length']==0.709,"boats:cutter-arrow-len")
ck(items['cutter'].get('overlap')==items['speedboat'].get('overlap') and items['cutter'].get('clearance')==items['speedboat'].get('clearance'),"boats:cutter-shrink")
# sound
sf=J(U+"/spec-sound-fill.json")['mix']; mix=sp['sound.json']['mix']
for k in ('frames','shutter','pauses'): ck(mix.get(k)==sf[k],f"sound:{k}")
ck(sf['proof'] in str(mix.get('proof')),"sound:proof")
ck(sp['sound.json'].get('post_compare_retime',{}).get('pauses')==[[119,-9],[1290,-3]],"sound:retime-declared-not-applied")
# rows A census
fa=J(U+"/spec-rows-A-fill.json")
for e in fa['rows']:
 rid,op,tgt=e['row'],e['op'],e['target']; lab=f"rowsA:{rid}-{op}"
 if op=='replace_keys':
  hit=find(sp[tgt][e['list']],key(e['match'])); ck(len(hit)==1 and hit[0].get('keys')==e['keys'],lab,str(e['match']))
 elif op=='add_param':
  want={**copy.deepcopy(e['template']),**e['match'],'keys':e['keys']}; hit=find(sp[tgt]['params'],key(e['match'])); ck(hit==[want],lab,str(e['match']))
 elif op=='add_static':
  want={**copy.deepcopy(e['template']),**e['match'],'value':e['value']}; hit=find(sp[tgt]['static'],key(e['match'])); ck(hit==[want],lab,str(e['match']))
 elif op=='channel_to_static':
  want={**copy.deepcopy(e['template']),**e['match'],'value':e['value']}
  ck(find(sp[tgt]['static'],key(e['match']))==[want] and not find(sp[tgt]['channels'],key(e['match'])),lab)
 elif op=='replace_runs':
  # coordinator override for Focus rings checked separately; others == fill
  if e['match']['object'] in ('Focus ring','Focus ring.001'): counts['rowsA:replace_runs-coord-override']+=1
  else: ck(sp[tgt]['objects'][e['match']['object']]['runs']==e['value'],lab,e['match']['object'])
 elif op=='set':
  m=e['match']; ck(sp[tgt]['objects'][m['object']][m['field']][m['index']]==e['value'],lab)
 elif op in ('note_same_keys_as_BC-1','owned_elsewhere'): counts['rowsA:noop-declared']+=1
 else: ck(False,lab,"unknown op")
# rows B census minus RD-J28
fb=J(U+"/spec-rows-B-fill.json")
for e in fb['entries']:
 lab=f"rowsB:{e['row']}-{e['op']}"
 if e['row']=='RD-J28': counts['rowsB:RD-J28-skipped']+=1; continue
 if e['op']=='replace_channel':
  hit=find(sp['anim.json']['channels'],key(e['value']))+find(sp['anim.json']['static'],key(e['value']))
  norm=[{**h,'action':e['value'].get('action')} for h in hit]
  ck(norm==[e['value']],lab+'-keys',str(e['select']))
  if hit and hit[0].get('action')!=e['value'].get('action'): print('ACTION-NORMALIZED',e['row'],key(e['value']),e['value'].get('action'),'->',hit[0].get('action')); counts['rowsB:action-normalized']+=1
 elif e['op']=='requires_kit': counts['rowsB:SO-5-requires-kit']+=1
 else: ck(False,lab,"unknown")
# RD-J28 absent: delta == spec-before exactly, != fill sparse
for idx in range(3):
 cur=find(sp['anim.json']['channels'],('Word | speedboat','delta_location',idx))
 old=find(bf['anim.json']['channels'],('Word | speedboat','delta_location',idx))
 rd=[e['value'] for e in fb['entries'] if e['row']=='RD-J28' and e['value'].get('index')==idx]
 ck(cur==old and cur!=rd,f"RD-J28:delta{idx}-dense-restored",f"keys {len(cur[0]['keys']) if cur else 0} vs before {len(old[0]['keys']) if old else 0} vs fill {len(rd[0]['keys']) if rd else 0}")
# REFV5-3 print world
lay=sp['layout.json']['objects']; pr=lay['B040 | Photograph']
ck(pr.get('parent') is None,"REFV5-3:print-world",str(pr.get('parent')))
ck(all(abs(a-b)<1e-6 for a,b in zip(pr['loc'],[-4.477055549621582,5.294462203979492,3.042742967605591])),"REFV5-3:print-loc",str(pr['loc']))
cam_kids=sorted(n for n,v in lay.items() if v.get('parent')==sp['camera.json']['object'])
print("camera_children",cam_kids)
# coordinator fixes
hide=sp['u4-hide-render.json']
ck(hide['objects']['Focus ring']['runs']==[[182,235]],"coord:focus-ring",str(hide['objects']['Focus ring']['runs']))
ck(hide['objects']['Focus ring.001']['runs']==[[440,492]],"coord:focus-ring001",str(hide['objects']['Focus ring.001']['runs']))
leaders={i['id']:i for i in sp['leaders.json']['items']}
for lid in ('B035 | Copper line','Leader thread | houseboat','Leader thread | carrack'):
 it=leaders.get(lid,{}); ck(it.get('enter',{}).get('frame')==0 and it.get('enter',{}).get('frames')==1,f"coord:leader-enter-{lid}",str(it.get('enter')))
 ck(it.get('exit')=={'frame':3,'frames':14,'mode':'fade'},f"coord:leader-exit-{lid}",str(it.get('exit')))
b023=[n for n in hide['always_hidden'] if 'B023' in n]
ck(len(b023)==10,"coord:B023-always-hidden-10",str(b023))
# pending NOT applied: NE-1 / C2 entries where spec==fill but spec-before!=fill would be applied
def pending_check(fname):
 d=J(U+"/"+fname); applied=[]; equal_pre=0; absent=0
 for e in d.get('entries',[]):
  v=e.get('value'); op=e.get('op')
  if op=='replace_channel' and isinstance(v,dict) and 'owner' in v:
   cur=find(sp['anim.json']['channels'],key(v))+find(sp['anim.json']['static'],key(v))
   old=find(bf['anim.json']['channels'],key(v))+find(bf['anim.json']['static'],key(v))
   if cur==[v] and old!=[v]: applied.append((e.get('row'),key(v)))
   elif cur==[v]: equal_pre+=1
   else: absent+=1
  elif op in ('replace_runs',):
   obj=(e.get('select') or e.get('match') or {}).get('object')
   if obj and hide['objects'].get(obj,{}).get('runs')==v and bf['u4-hide-render.json']['objects'].get(obj,{}).get('runs')!=v: applied.append((e.get('row'),obj))
   else: absent+=1
  else: absent+=1
 print(fname,"applied",applied,"equal_preexisting",equal_pre,"not_applied/other",absent,"entries",len(d.get('entries',[])))
 ck(not applied,f"pending:{fname}-not-applied",str(applied[:5]))
pending_check("spec-rows-NE1-fill.json"); pending_check("spec-c2-fill.json")
dec=sp['DECISIONS-APPLIED.json']['rows']
for rid in ('NE-1','CC-2','CO-6','PA-1'): ck(dec[rid]['disposition']=='pending',f"pending:DEC-{rid}",dec[rid]['disposition'])
print("SO-5 disposition",dec['SO-5']['disposition'],"(leaders exit applied by coordinator; row text pending)")
# chunk scope: diff chunk vs full
for f in sorted(set(sp)|set(ch)):
 if f=='SCOPE.json': continue
 if sp.get(f)==ch.get(f): counts['chunk:identical-file']+=1; continue
 # list diffs for anim/look
 if f in ('anim.json','look.json'):
  for lst in sp[f]:
   if isinstance(sp[f][lst],list) and isinstance(ch[f].get(lst),list):
    a=[json.dumps(x,sort_keys=True) for x in sp[f][lst]]; b=[json.dumps(x,sort_keys=True) for x in ch[f][lst]]
    removed=collections.Counter(a)-collections.Counter(b); added=collections.Counter(b)-collections.Counter(a)
    print("chunk diff",f,lst,"removed",sum(removed.values()),"added",sum(added.values()))
    for r in removed: print("  removed owner",json.loads(r).get('owner'))
    ck(not added,f"chunk:{f}-{lst}-no-added")
    ck(all(json.loads(r).get('owner')=='Map | houseboat | line | glow C6' for r in removed),f"chunk:{f}-{lst}-only-glowC6-removed")
   elif sp[f][lst]!=ch[f].get(lst): ck(False,f"chunk:{f}-{lst}-diff")
 else:
  ck(False,f"chunk:{f}-differs-from-full")
# glow has no user: search full spec strings outside anim/look for glow name
glow='Map | houseboat | line | glow C6'
users=[]
for f,d in sp.items():
 if f in ('anim.json','look.json'): continue
 if glow in json.dumps(d): users.append(f)
print("glow users outside anim/look",users); ck(not users,"chunk:glow-no-user")
# diff before->merged census by file / owner
def owners_diff(f):
 a,b=bf[f],sp[f]; out=collections.Counter()
 for lst in ('channels','static','params'):
  if lst in a and lst in b:
   ka={key(e):e for e in a[lst]}; kb={key(e):e for e in b[lst]}
   for k in set(ka)|set(kb):
    if ka.get(k)!=kb.get(k): out[(lst,k[0],'added' if k not in ka else 'removed' if k not in kb else 'changed')]+=1
 return out
for f in ('anim.json','look.json'):
 d=owners_diff(f); print("DIFF",f,"entries changed",sum(d.values()),"owners",len(set(k[1] for k in d)))
 for k,v in sorted(d.items()): print("  ",k,v)
lay_a,lay_b=bf['layout.json']['objects'],lay
moved=[n for n in set(lay_a)|set(lay_b) if lay_a.get(n)!=lay_b.get(n)]
print("DIFF layout objects",len(moved),sorted(moved))
hide_a=bf['u4-hide-render.json']
print("DIFF hide objects",[n for n in set(hide_a['objects'])|set(hide['objects']) if hide_a['objects'].get(n)!=hide['objects'].get(n)])
print("DIFF hide always_hidden removed",sorted(set(hide_a['always_hidden'])-set(hide['always_hidden'])),"added",sorted(set(hide['always_hidden'])-set(hide_a['always_hidden'])))
for f in ('arrows.json','assets.json','boats_map.json','camera.json','leaders.json','render.json','sound.json','INDEX.json','DECISIONS-APPLIED.json'):
 if bf[f]!=sp[f]:
  ka=set(bf[f]) if isinstance(bf[f],dict) else set(); kb=set(sp[f]) if isinstance(sp[f],dict) else set()
  print("DIFF",f,"top keys changed",[k for k in ka|kb if bf[f].get(k)!=sp[f].get(k)])
print("counts",dict(counts)); print("FAILS",len(fails))
for x in fails: print("FAIL",x)
sys.exit(1 if fails else 0)
