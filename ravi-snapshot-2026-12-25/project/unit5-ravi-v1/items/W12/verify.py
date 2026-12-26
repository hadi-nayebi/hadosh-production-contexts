import sys, bpy, json
from mathutils import Vector, Quaternion
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12'); import tag_grow
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; cam=s.camera
N=['Tag | speedboat • porcelain','Tag | speedboat • lettering','Tag | speedboat • leader']
P,T,Ld=[bpy.data.objects[n] for n in N]
sig0=L.all_curves_signature(skip=N); before=L.dump(N,395,545)
pr=tag_grow.grow_tag_in_place(P,T,Ld,P=417,first_visible=401)
sig1=L.all_curves_signature(skip=N); after=L.dump(N,395,545)
out=[]; ok=True
def chk(name,cond,detail=''):
    global ok; ok&=bool(cond); out.append('%s  %s  %s'%('PASS' if cond else 'FAIL',name,detail))
def px(p):
    c=world_to_camera_view(s,cam,p); return Vector((c.x*1280,(1-c.y)*720))
chk('other objects untouched (signature)', sig0==sig1, sig1[:16])
# frames outside 401..437 identical
diff_out=[(n,ch,i+395) for n in N for ch in before[n] for i,(a,b) in enumerate(zip(before[n][ch],after[n][ch])) if abs(a-b)>1e-7 and not 401<=i+395<=437]
chk('no change outside F401-437 (lift 437-471, exit 531-540 intact)', not diff_out, str(diff_out[:5]))
FS=P_s=None
s.frame_set(417)
s.frame_set(438); full_ps=P.scale[0]; full_ts=T.scale[0]
import copy
from bpy_extras.object_utils import world_to_camera_view as w2c
rows=[]; maxk=0; vis=[]; pivot=[]; gap=[]
for f in range(400,442):
    s.frame_set(f)
    k=P.scale[0]/full_ps; kt=T.scale[0]/full_ts
    maxk=max(maxk,k,kt)
    pc=P.matrix_world.translation.copy(); tc=T.matrix_world.translation.copy()
    a=Ld.matrix_world@Vector((0,0,0)); b=Ld.matrix_world@Vector((0,0,1))
    rows.append((f,round(k,5),round(kt,4),round(P.color[3],3),round(T.color[3],3),round(Ld.color[3],3),tuple(round(x,1) for x in px(pc)),tuple(round(x,1) for x in px(b)),tuple(round(x,1) for x in px(a))))
    if k>1e-3: vis.append((f,k,P.color[3],T.color[3],Ld.color[3])); pivot.append((f,tc,pc,k))
    if k>1e-3 and f<=437:
        # tag end of leader vs attach point on plate (plate-local attach scaled by k)
        gap.append((f,b,pc,k))
# reference attach offset at full size F417 (before = after at 417 by construction)
s.frame_set(417); d_full=(Ld.matrix_world@Vector((0,0,1)))-P.matrix_world.translation
gaps=[(f,(px(b)-px(pc+d_full*k)).length) for f,b,pc,k in gap if f<=437]
chk('100 % at F417 exactly', abs(rows[17][1]-1)<1e-5 and abs(rows[17][2]-1)<1e-5, str(rows[17]))
chk('no overshoot above 100 %', maxk<=1+1e-6, 'max k=%.6f'%maxk)
chk('first visible frame is the 3 %% dot (F%d)'%vis[0][0], abs(vis[0][1]-0.03)<1e-5, '%.4f'%vis[0][1])
chk('grow monotonic F409-417', all(rows[i][1]<rows[i+1][1] for i in range(9,17)))
chk('full opacity from first visible frame, no blink', all(abs(v[2]-1)<1e-6 and abs(v[3]-1)<1e-6 and abs(v[4]-0.78)<1e-4 for v in vis) and vis[-1][0]-vis[0][0]+1==len(vis), 'visible F%d..F%d continuous'%(vis[0][0],vis[-1][0]))
s.frame_set(417); offF=T.matrix_world.translation-P.matrix_world.translation
pv=[(px(tc)-px(pc+offF*k)).length for f,tc,pc,k in pivot if f<=437]
chk('lettering offset from plate centre = k x full offset (one unit, no drift)', max(pv)<0.02, 'max error %.4f px (float32 noise)'%max(pv))
chk('leader tag end on plate attach point every frame F409-437', max(g for _,g in gaps)<0.02, 'max gap %.4f px'%max(g for _,g in gaps))
hop=[]
for f in range(417,441):
    s.frame_set(f); o=Vector([before[N[0]]['location[%d]'%i][f-395] for i in range(3)])
    d=px(o)-px(P.matrix_world.translation); hop.append((f,round(d.y,2),round(d.x,3)))
chk('first hop peak = 22.9 px on screen', abs(max(h for f,h,_ in hop if f<=426)-22.9)<0.3, str(hop))
chk('contacts on 417/426/432/436', all(abs(h)<0.05 for f,h,_ in hop if f in (417,426,432,436)) and all(abs(x)<0.05 for f,h,x in hop), 'sideways drift max %.3f px'%max(abs(x) for f,h,x in hop))
open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12/verify.txt','w').write(
 'W12 U5-12 SPEEDBOAT tag grow-in-place + 3 kit bounces — verify (run on fresh copy, in code)\n'+('ALL PASS' if ok else 'SOME FAIL')+'\n'+'\n'.join(out)+
 '\n\nWord frames: "That" 415.2, "third" 420.0 (clock.json x30). Landing 100%% F417 = old fade-full frame; bounce settles F436, before lift starts (437).\n'
 '\nframe | plate k | lettering k | alpha plate/letter/leader | plate centre px | leader tag end px | leader arrow end px   (BEFORE: k=1 from F401, alpha fades 0.005->1 over 401-417)\n'+
 '\n'.join(' | '.join(map(str,r)) for r in rows)+
 '\n\nBEFORE alpha plate 401-417: '+str([round(x,3) for x in before[N[0]]['color[3]'][6:23]])+'\nAFTER  alpha plate 401-417: '+str([round(x,3) for x in after[N[0]]['color[3]'][6:23]])+'\n')
print('\n'.join(out))
