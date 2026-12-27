"""Equal estimates on two different homes. Keep their geometry, hues, and names."""
for ix,cx,a in [(5,193,36.09),(2,1087,36.14)]:
 row=rows[ix]
 price=row['materials_usd_per_m2']
 assert price==rows[2]['materials_usd_per_m2']==680
 key=row['material']
 col=palette[key]
 end_at=37.15
 name='Home %02d'%ix
 parts=[ob(name+' | '+p) for p in ('rim','line','gold','detail')]
 src=parts[0]
 pts=[V(v) for v in src.bound_box]
 center0=sum(pts,V())/len(pts)
 span=max(max(v[i]for v in pts)-min(v[i]for v in pts)for i in (0,1))
 plate=empty('Same estimate | '+key,g='02 • Fleet');plate.parent=cam
 pp=.0000124; k=169/span
 poses=[];rots=[];zz=[]
 for t in sample(a-.21,end_at,1):
  _,_,l,(dx,dy)=samples[idx(t)]
  poses.append((F(t),((cx-640+dx*1280)*pp,(360-338+dy*1280)*pp,-1280*l/36*pp)))
  rots.append((F(t),rot('Y',interp(-11,12,ease(t,a-.19,end_at)))))
  zz.append((F(t),(pp*k*(.84+.16*ease(t,a-.21,a)),)*3))
 plate.rotation_mode='QUATERNION'
 vec(plate,'location',poses,'LINEAR');vec(plate,'rotation_quaternion',rots,'LINEAR');vec(plate,'scale',zz,'LINEAR')
 for p0 in parts:
  p=dup(p0.name,'Same price | '+p0.name,(1,.74,.36) if p0.name.endswith('gold') else mix(col,ink,.18),'02 • Fleet')
  p.parent=plate;p.location=-center0
  fade(p,[(a-.21,0),(a,.97),(end_at-.19,.97),(end_at,0)])
 label('same estimate '+key,'$'+str(price)+'/m²',(cx,181),31,ink,a,end_at,enter=.19,leave=.18)
 label('priced '+key,key,(cx,485),29,mix(col,milk,.26),a+.26,end_at,enter=.19,leave=.18)
