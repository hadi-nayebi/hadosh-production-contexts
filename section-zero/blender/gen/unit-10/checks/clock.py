import json,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parents[1]/'filmwork';S=P/'unit10-build/spec'
def rd(f):return json.loads((S/(f+'.json')).read_text())
r,l,c=rd('route'),rd('lines'),rd('render')
assert len(set(k for t,k,w in l))==len(l)==27 and [k for t,k,w in l if not w]==['B087','B091.5','B094.2']
assert [x for x in c['markers']]==[[k,round(t*r['fps'])+1] for t,k,w in l]
assert c['frame_end']==r['duration']*30==4635
assert all(i[0]<j[0] for i,j in zip(l,l[1:]))
assert [s[0] for s in r['stations']]==['boat','invention','idea','noun']
assert all(y[1]<x[1] and x[2]<y[2] for x,y in zip(r['stations'],r['stations'][1:]))
assert r['discovery']=='common origin' and l[-1][1]=='B094.1'
assert len(rd('entrance')['shared_scene']['active'])==13
assert r['sample_rate']/r['fps']==1600
for f in ['sources/Concepts.blend','sources/Yacht05.blend','kit/assets/grid.blend','kit/fonts/Lora_700Bold.ttf']:
 print(f,hashlib.sha256((P/f).read_bytes()).hexdigest())
print('27 cues • 4 local families • 1 discovery • 4635 frames •',c['frame_end']*1600,'stereo frames')
