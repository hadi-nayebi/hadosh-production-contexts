import sys, bpy, json
from mathutils import Vector
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
HERE='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W14'
sys.path.insert(0,HERE); import w14_core
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; cam=s.camera
N=w14_core.N; A0=440
P,T,Ld=[bpy.data.objects[n] for n in N]
sig0=L.all_curves_signature(skip=N); before=L.dump(N,A0,550)
def px(p):
    c=world_to_camera_view(s,cam,p); return Vector((c.x*1280,(1-c.y)*720))
# BEFORE screen positions of plate centre (baked) for hop measurement
bpos={}
for f in range(450,512):
    s.frame_set(f); bpos[f]=px(P.matrix_world.translation.copy())
pr=w14_core.apply()
sig1=L.all_curves_signature(skip=N); after=L.dump(N,A0,550)
out=[]; ok=True
def chk(name,cond,detail=''):
    global ok; ok&=bool(cond); out.append('%s  %s  %s'%('PASS' if cond else 'FAIL',name,detail))
chk('other objects untouched (signature)', sig0==sig1, sig1[:16])
diff_out=[(n,ch,i+A0) for n in N for ch in before[n] for i,(a,b) in enumerate(zip(before[n][ch],after[n][ch])) if abs(a-b)>1e-7 and not 458<=i+A0<=485]
chk('no change outside F458-485 (drop 485-510 path, exit 531-540 intact)', not diff_out, str(diff_out[:5]))
s.frame_set(484); full_ps=P.scale[0]; full_ts=T.scale[0]
s.frame_set(500); full_ps2=P.scale[0]
rows=[]; maxk=0; vis=[]; pivot=[]; gap=[]
for f in range(450,512):
    s.frame_set(f)
    k=P.scale[0]/full_ps; kt=T.scale[0]/full_ts; maxk=max(maxk,k,kt)
    pc=P.matrix_world.translation.copy(); tc=T.matrix_world.translation.copy()
    a=Ld.matrix_world@Vector((0,0,0)); b=Ld.matrix_world@Vector((0,0,1))
    rows.append((f,round(k,5),round(kt,4),round(P.color[3],3),round(T.color[3],3),round(Ld.color[3],3),tuple(round(x,1) for x in px(pc)),tuple(round(x,1) for x in px(b)),tuple(round(x,1) for x in px(a))))
    if k>1e-3: vis.append((f,k,P.color[3],T.color[3],Ld.color[3])); pivot.append((f,tc,pc,k)); gap.append((f,b,pc,k))
s.frame_set(484); d_full=(Ld.matrix_world@Vector((0,0,1)))-P.matrix_world.translation
offF=T.matrix_world.translation-P.matrix_world.translation
gaps=[(f,(px(b)-px(pc+d_full*k)).length) for f,b,pc,k in gap if f<=485]
R={r[0]:r for r in rows}
chk('100 % at F466 exactly ("above" 466.5)', abs(R[466][1]-1)<1e-5 and abs(R[466][2]-1)<1e-5, str(R[466]))
chk('no overshoot above 100 %', maxk<=1+1e-6, 'max k=%.6f'%maxk)
chk('first visible frame is the 3 %% dot (F%d)'%vis[0][0], vis[0][0]==458 and abs(vis[0][1]-0.03)<1e-5, '%.4f'%vis[0][1])
chk('nothing visible before F458', all(r[1]<1e-3 for r in rows if r[0]<458))
chk('grow monotonic F458-466', all(R[f][1]<R[f+1][1] for f in range(458,466)))
chk('full opacity from first visible frame, no blink to F511', all(abs(v[2]-1)<1e-6 and abs(v[3]-1)<1e-6 and abs(v[4]-0.78)<1e-4 for v in vis) and vis[-1][0]-vis[0][0]+1==len(vis) and vis[-1][0]==511, 'visible F%d..F%d continuous'%(vis[0][0],vis[-1][0]))
pv=[(px(tc)-px(pc+offF*k)).length for f,tc,pc,k in pivot if f<=485]
chk('lettering offset from plate centre = k x full offset (one unit, no drift)', max(pv)<0.02, 'max error %.4f px'%max(pv))
chk('leader tag end on plate attach point every frame F458-485', max(g for _,g in gaps)<0.02, 'max gap %.4f px'%max(g for _,g in gaps))
hop=[]
for f in range(466,490):
    s.frame_set(f); d=bpos[f]-px(P.matrix_world.translation); hop.append((f,round(d.y,2),round(d.x,3)))
chk('first hop peak = 22.9 px on screen', abs(max(h for f,h,_ in hop if f<=475)-22.9)<0.3, str(hop))
chk('contacts on 466/475/481/485, no sideways drift', all(abs(h)<0.05 for f,h,_ in hop if f in (466,475,481,485)) and all(abs(x)<0.05 for f,h,x in hop), 'sideways max %.3f px'%max(abs(x) for f,h,x in hop))
chk('from F485 on the tag is exactly on the old (dropping) path', all(abs(h)<1e-3 and abs(x)<1e-3 for f,h,x in hop if f>=485))
# drop timing (unchanged): first frame the baked plate moves
mv=[f for f in range(451,512) if (bpos[f]-bpos[f-1]).length>0.01]
open(HERE+'/verify.txt','w').write(
 'W14 U5-14 HOUSEBOAT tag grow-in-place + 3 kit bounces (W12 mechanism) — verify in code on a copy of Direction-05-Ravi-v1.blend\n'+('ALL PASS' if ok else 'SOME FAIL')+'\n'+'\n'.join(out)+
 '\n\nWord frames (clock.json x30): "arrows" 454.8, "above" 466.5, "the" 478.2, "plane" 480.6, "and" 492.3, "sent" 498.3, "others" 506.7, "below" 516.3.'
 '\nDrop (baked, unchanged) first moves at F%d (%.2f px), F486 %.2f px. Landing 100%% F466 on "above"; last contact F485 = the drop\'s first, sub-pixel frame (same relation as SPEEDBOAT: settle 436, lift 437 at 0.04 px). P=484 (old full frame) would put all 19 hop frames inside the drop.\n'%(mv[0],(bpos[mv[0]]-bpos[mv[0]-1]).length,(bpos[486]-bpos[485]).length)+
 '\nframe | plate k | lettering k | alpha plate/letter/leader | plate centre px | leader tag end px | leader arrow end px   (BEFORE: hidden until 466, scale 1 from F467, alpha fades 0.005->1 over 467-484)\n'+
 '\n'.join(' | '.join(map(str,r)) for r in rows)+
 '\n\nBEFORE alpha plate 456-486: '+str([round(x,3) for x in before[N[0]]['color[3]'][16:47]])+'\nAFTER  alpha plate 456-486: '+str([round(x,3) for x in after[N[0]]['color[3]'][16:47]])+'\n')
print('\n'.join(out)); print(pr)
