import json,sys,math
A=json.load(open(sys.argv[1]));B=json.load(open(sys.argv[2]))
MAP=dict(x.split(':') for x in sys.argv[3:])
print(sys.argv[1].split('/')[-1],'vs',sys.argv[2].split('/')[-1],'frame_end',A['frame_end'],B['frame_end'])
for f in A['frames']:
  a=A['frames'][f];b=B['frames'].get(MAP.get(f,f))
  if not b: print(f,'missing');continue
  cam=math.dist(a['camera'],b['camera'])
  oa,ob=a['objects'],b['objects']
  only_a=set(oa)-set(ob);only_b=set(ob)-set(oa)
  worst=(0,None,None)
  for n in set(oa)&set(ob):
    for k in ('start','end'):
      d=math.dist(oa[n][k],ob[n][k])
      if d>worst[0]:worst=(d,n,k)
    for k in ('width_px','width_end_px'):
      d=abs(oa[n][k]-ob[n][k])
      if d>worst[0]:worst=(d,n,k)
  print(' frame',f,'cam diff %.2e'%cam,'objs',len(oa),len(ob),'onlyA',len(only_a),'onlyB',len(only_b),'worst px %.3f'%worst[0],worst[1],worst[2])
