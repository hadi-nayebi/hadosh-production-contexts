"""Ground address → raised origin → local directions → comparison.

Each start tip and its partner are children of the same unscaled anchor.
The second local spoke is deliberately revealed just after the translation.
"""
from view08 import *
def window(o,ps):
 vis(o,[(at(a),at(d)) for a,b,c,d,m in ps])
 opacity(o,[(at(t),v) for a,b,c,d,m in ps for t,v in ((a,0),(b,m),(c,m),(d,0))])
def windows(s,begin,full,level=1.):
 fam=s['family']
 if fam=='plurality':return [(begin,full,69.61,70.41,level)]
 hold=moment(s['end'])
 if s['word']=='king':return [(begin,full,61.44,62.17,level)]
 return [(begin,full,hold-.24,hold+.10,level),(57.94 if s['word']=='man' else 57.59,58.55,61.44,62.17,level)]
def flower(s):
 w=s['word'];other=s['other'];fam=s['family'];cg=fam=='gender'
 t,hit,land,leave=[moment(s[k]) for k in ('lift','hit','land','end')]
 g='06 • '+fam+' | '+w
 u,v=s['u'],s['v'];p=sphere(u,v);normal=p;right=norm(V((cos(u),0,-sin(u))))
 site=obj('Local origin | '+w,None,g,patch,p);site['word']=w;site['group']=fam;site['u']=u;site['v']=v
 rise=.74 if w=='man' else .49
 lifted=t+rise;opened=hit-(.51 if w=='man' else .19)
 stem=normal*(.050 if cg else .046)
 k=normal*.0009
 # A fixed position stays lit below the copy as it rises. Both the
 # point and tether sample the identical lift interval.
 hub=obj('Raised hub | '+w,None,g,site,k)
 keys(hub,'location',[(at(t),k),(at(lifted),stem)])
 lent=stick('Registration | '+w,g,site,k,stem,lit(tones['house']),.00020)
 width=lent.scale.x
 keys(lent,'scale',[(at(t),(width,width,.00001)),(at(lifted),(width,width,lent.scale.z))])
 window(lent,windows(s,t,t+.19,.64))
 pin=dot('Location | '+w,g,site,k,tones['boat'],.00116)
 window(pin,windows(s,t-.025,t+.16,.90))
 for i,(scale,alpha) in enumerate([(.00132,1),(.00191,.32),(.00260,.14),(.0035,.069),(.0045,.036)]):
  amber=dot(('Map origin | ' if not i else 'Lift glow %s | '%i)+w,g,hub,zero,lit(tones['house'],.26),scale)
  window(amber,windows(s,t-.015,t+.10,alpha))
 off=V(spec[fam]['step']);a=normal*(.081 if cg else .088)-off*.5;b=a+off
 tint=tuple(spec[fam]['color'])
 # Controlled opening. All the local arrows share one point but face
 # different directions. The faint depth spokes stay below the comparison.
 for j,(q,hue) in enumerate([(a,tones['boat']),
                            (stem-right*.040+normal*.004+Y*.014,tones['speed'] if cg else tones['transport']),
                            (stem+right*.041-normal*.006+Y*.011,tones['wood']),
                            (stem+right*.014-normal*.023+Y*.019,tones['patrol']),(b,lit(tint,.22))]):
  start=lifted-.06 if j==0 else (land-.18 if j==4 else lifted-.09+(j-1)*.047)
  finish=opened if j==0 else (land+.20 if j==4 else max(start+.32,opened+.025*j))
  strength=[1,.64,.58,.58,.79][j]
  # Shared conic mesh. Reserve at least one full stem width at comparison scale.
  radius=.00037 if j in (0,4) else .00027
  pair=arrow(w+' | local '+str(j),g,hub,zero,q-stem,hue,radius,radius*10.95,radius*3.78)
  draw(pair,at(start),at(finish))
  for l in pair:window(l,windows(s,start,start+.13,strength))
 # Use the same screen-aware gauges and native cone profiles as the family
 # scene. No light pulse, sphere at the cone, bent shaft or separate flare.
 radius=.00053 if cg else .00064
 pair=arrow('Step | '+w,g,site,a,b,tint,radius,radius*10.96,radius*3.83)
 draw(pair,at(hit-.15),at(land+.02))
 for o in pair:
  window(o,windows(s,hit-.15,hit+.03))
  o['step_family']=fam;o['world_displacement']=list((W@off)*R)
 # Secondary spokes withdraw in the wide view, the relation stays bright.
 for i,(word,point) in enumerate([(w,a),(other,b)]):
  end=land-.04 if i else t+.26
  start=land-.32 if i else t+.045
  if cg:
   show=(at(start),at(end),at(leave-.27),at(leave+.085))
   w2=tuple(at(x) for x in (58.57,58.96,60.02,60.47))
   xshift=0 if i else -2
  else:
   show=tuple(at(x) for x in (start,end,68.36,68.72));w2=None
   xshift=(-49,8)[i]
  mark=title(word,word,site,point,*show,(xshift,32 if cg else (32 if i else 9)),g,lit(tint,.45) if i else lit(tones['boat']),px=38,window2=w2)
  if not i:
   # The type rides the copy and the leading spoke. The printed site,
   # moving name, and lifted tip have one uninterrupted spatial lineage.
   keys(mark,'location',[(at(t),k),(at(lifted),stem),(at(opened),a)])
   # The third key of the traveling name changes the auto handles of
   # its first leg. Copy that leg exactly from the two-key hub track.
   # Let the word leave the point only when its own spoke opens.
   for fc in mark.animation_data.action.fcurves:
    ref=hub.animation_data.action.fcurves.find('location',index=fc.array_index)
    a0,a1=fc.keyframe_points[:2]
    a0.handle_right_type=a1.handle_left_type=a1.handle_right_type='FREE'
    a0.handle_right=ref.keyframe_points[0].handle_right
    a1.handle_left=ref.keyframe_points[1].handle_left
    a1.handle_right.y=a1.co.y
   # Keep the moving name clear of its own halo. Return to the normal
   # offset during the opening, before comparing the two upper tips.
   mark['clear_lift']=(at(lifted),at(opened),0 if cg else -24,9 if cg else 0)
  if cg:
   for ta,val in [(at(leave+.11),38.),(at(58.23),34.5)]:
    mark["pixel_size"]=val;mark.keyframe_insert(data_path='["pixel_size"]',frame=at(ta))
 # Adjust the gauges smoothly as the camera climbs out to see all 3 steps.
 if cg:
  for q in list(group(g).objects):
   if q.type!='MESH' or q.data.library is None:continue
   if q.name.startswith(('Registration','Lift glow')):continue
   for j in [0,1]:
    val=q.scale[j];q.scale[j]=val;q.keyframe_insert(data_path='scale',index=j,frame=at(57.21))
    q.scale[j]=val*1.52;q.keyframe_insert(data_path='scale',index=j,frame=at(58.87))
 return site
def comparisons():
 # One summary is magnified uniformly with respect to its three-dimensional step.
 for fam,t,hit,stop,u,h in [('gender',59.79,61.23,62.60,0,.136),('plurality',67.93,69.13,70.53,.441,.103)]:
  g='06 • Shared steps'
  par=obj('Summary | '+fam,None,g,patch,sphere(u,-.024)*(1+h))
  v=norm(V(spec[fam]['step']))*(.073 if fam=='plurality' else .135)
  col=tuple(spec[fam]['color'])
  pair=arrow('Common step | '+fam,g,par,-v*.5,v*.5,col,.00132,.0145,.00507)
  draw(pair,at(t),at(t+1.01))
  for q in pair:window(q,[(t,t+.22,stop-.48,stop,1.)])
  title('Summary '+fam,fam,par,zero,at(hit-.31),at(hit+.05),at(stop-.42),at(stop),((0,34) if fam=='gender' else (-64,36)),g,lit(col,.27),px=40)
def lesson():
 for s in spec['sites']:flower(s)
 comparisons()
 import reveal08;reveal08.make()
