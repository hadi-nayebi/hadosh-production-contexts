"""Ground address → raised origin → local directions → comparison.

Each start tip and its partner are children of the same unscaled anchor.
A local fan unfolds once. The straight step and the partner reach the same tip.
"""
from view08 import *
from family08 import bearing,lattice,grid_fade
def window(o,ps):
 vis(o,[(at(a),at(d)) for a,b,c,d,m in ps])
 write=grid_fade if 'grid_level' in o else opacity
 write(o,[(at(t),v) for a,b,c,d,m in ps for t,v in ((a,0),(b,m),(c,m),(d,0))])
def windows(s,begin,full,level=1.):
 fam=s['family']
 # The spoken family name finishes before the local map withdraws.
 if fam=='plurality':return [(begin,full,70.06,70.55,level)]
 hold=moment(s['end'])
 if s['word']=='king':return [(begin,full,62.72,63.18,level)]
 return [(begin,full,hold-.12,hold+.18,level),(58.45 if s['word']=='man' else 57.87,58.89,62.72,63.18,level)]
def flower(s):
 w=s['word'];other=s['other'];fam=s['family'];cg=fam=='gender'
 t,hit,land,leave=[moment(s[k]) for k in ('lift','hit','land','end')]
 g='06 • '+fam+' | '+w
 u,v=s['u'],s['v'];p=sphere(u,v);normal=p;right=norm(V((cos(u),0,-sin(u))))
 site=obj('Local origin | '+w,None,g,patch,p);site['word']=w;site['group']=fam;site['u']=u;site['v']=v
 # Keep takeoff synchronized with the print fade. The first example
 # affords a longer look. Later occurrences echo its order and colors.
 rise=.78 if w=='man' else (.445 if cg else .54)
 lifted=t+rise
 opened=hit-.39 if w=='man' else hit+.132 if cg else hit-.015
 forward=norm(normal.cross(right))
 stem=normal*(.050 if cg else .046)
 k=normal*.0009
 # A fixed position stays lit below the copy as it rises. Both the
 # point and tether sample the identical lift interval.
 hub=obj('Raised hub | '+w,None,g,site,k)
 keys(hub,'location',[(at(t),k),(at(lifted),stem)])
 lent=stick('Registration | '+w,g,site,k,stem,lit(tones['house']),.00020)
 width=lent.scale.x
 keys(lent,'scale',[(at(t),(width,width,.00001)),(at(lifted),(width,width,lent.scale.z))])
 window(lent,windows(s,t,t+.25,.64))
 pin=dot('Location | '+w,g,site,k,tones['boat'],.00116)
 window(pin,windows(s,t-.025,t+.16,.90))
 for i,(scale,alpha) in enumerate([(.00132,1),(.00191,.32),(.00260,.14),(.0035,.069),(.0045,.036)]):
  amber=dot(('Map origin | ' if not i else 'Lift glow %s | '%i)+w,g,hub,zero,lit(tones['house'],.26),scale)
  window(amber,windows(s,t-.03,t+.21,alpha))
 off=V(spec[fam]['step']);a=normal*(.081 if cg else .088)-off*.5;b=a+off
 tint=tuple(spec[fam]['color'])
 # A local tangent grid belongs to the lifted hub, not the skin of
 # the sphere. The original screen-gauge node group stays linked.
 grid_start=lifted-.18
 grid_end=opened+.29
 for meshpart in lattice('Local grid | '+w,g,hub,right,forward,.060,
                         at(grid_start),at(grid_end),alpha=.50):
  window(meshpart,windows(s,grid_start,grid_start+.46))
 # Eight outgoing bearings. The six unlabeled examples occupy the
 # sides and depth of the volume so the comparison reads first.
 dirs=[
  (a-stem,tones['boat']),
  (right*(-.040)+normal*.001+forward*.013,tones['speed' if cg else 'transport']),
  (right*.041-normal*.003+forward*.011,tones['wood']),
  (right*.024-normal*.021-forward*.009,tones['patrol']),
  (b-stem,lit(tint,.36)),
  (right*(-.032)-normal*.012-forward*.014,tones['age']),
  ((right*.032+normal*.012+forward*.003 if cg else normal*.024-right*.002+forward*.008),tones['sport']),
  (right*(-.012)-normal*.027+forward*.005,tones['stone'])]
 elbows=[(normal,.28),(normal,.27),(normal,.27),
         (right+.18*normal,.34),
         ((normal if cg else normal+1.45*right),(.22 if cg else .34)),
         (-right+.30*normal,.38),((normal+.10*right if cg else normal+.36*right),.34),
         (-right-.15*normal,.36)]
 trail=[]
 step_start=max(opened-.035,hit-.04)
 target_start=land-.86
 target_stop=land+.08
 assert frame(at(target_stop))-frame(at(target_start))>=26
 for j,(endpoint,hue) in enumerate(dirs):
  if j==0:
   start=lifted
   finish=opened
   strength=1.
  elif j==4:
   start=target_start
   finish=target_stop
   strength=.69
  else:
   start=lifted-.13+(1,0,2,4,0,3,1,5)[j]*.047
   finish=start+(.91 if w=='man' else .74)
   strength=(1,.47,.46,.43,1,.41,.38,.40)[j]
  radius=(.00053 if j==0 else .00045 if j==4 else .00036) if cg else (.00049 if j==0 else .000425 if j==4 else .00034)
  axis,bend=elbows[j]
  pair=bearing(w+' | local '+str(j),g,hub,endpoint,hue,radius,at(start),
               at(finish),normal=axis,bend=bend,trail=trail if j==0 else None)
  for part in pair:
   window(part,windows(s,start,start+.34,strength))
 # The common step is an exact displacement. Only the local bearings bend.
 radius=.00067 if cg else .00065
 pair=arrow('Step | '+w,g,site,a,b,tint,radius,radius*10.96,radius*3.83)
 draw(pair,at(step_start),at(land+.15 if cg else land+.105))
 for o in pair:
  window(o,windows(s,step_start,step_start+.30))
  o['step_family']=fam;o['world_displacement']=list((W@off)*R)
 # Both example labels clear before the shared gender comparison.
 for i,(word,point) in enumerate([(w,a),(other,b)]):
  end=land-.074 if i else t+.32
  start=land-.408 if i else t+.012
  if cg:
   show=(at(start),at(end),at(leave-.07),at(leave+.16))
   w2=tuple(at(x) for x in (58.52,58.92,60.83,61.23))
   xshift=0 if i else -2
  else:
   show=tuple(at(x) for x in (start,end,70.13,70.48));w2=None
   xshift=(-49,8)[i]
  mark=title(word,word,site,point,*show,(xshift,36 if cg else (32 if i else 17)),g,lit(tint,.45) if i else lit(tones['boat']),px=38,window2=w2)
  if not i:
   # The type rides the copy and the leading spoke. The printed site,
   # moving name, and lifted tip have one uninterrupted spatial lineage.
   keys(mark,'location',[(at(t),k),(at(lifted),stem)])
   for f,point in trail[1:]:
    mark.location=stem+point
    mark.keyframe_insert(data_path='location',frame=f)
   # The traveling name changes the automatic handles of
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
   mark['clear_lift']=(at(lifted),at(opened),0 if cg else -24,11 if cg else 4)
  if cg:mark['pixel_size']=34.5
 return site
def comparisons():
 # One summary is magnified uniformly with respect to its three-dimensional step.
 for fam,t,hit,stop,u,h in [('gender',60.12,61.69,63.57,0,.136),('plurality',68.11,69.19,70.62,.441,.103)]:
  g='06 • Shared steps'
  par=obj('Summary | '+fam,None,g,patch,sphere(u,-.024)*(1+h))
  v=norm(V(spec[fam]['step']))*(.073 if fam=='plurality' else .135)
  col=tuple(spec[fam]['color'])
  pair=arrow('Common step | '+fam,g,par,-v*.5,v*.5,col,.00132,.0145,.00507)
  draw(pair,at(t),at(t+1.01))
  for q in pair:window(q,[(t,t+.22,stop-.48,stop,1.)])
  title('Summary '+fam,fam,par,zero,at(hit-.31),at(hit+.05),at(stop-.42),at(stop),((0,34) if fam=='gender' else (-13,108)),g,lit(col,.27),px=40)
def lesson():
 for s in spec['sites']:flower(s)
 comparisons()
 import reveal08;reveal08.make()
