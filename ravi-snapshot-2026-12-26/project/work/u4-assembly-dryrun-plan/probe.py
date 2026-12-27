import json, os
P='/home/hatch/workspace/projects/section-zero-blender'
ch=json.load(open(f'{P}/draft/CHUNKS.json'))
u4=[u for u in ch['units'] if u['unit']==4][0]
hdr=json.load(open(f'{P}/unit4-build/dump/v3.json'))
acc=json.load(open(f'{P}/unit4-build/dump/v3-acceptance.json'))
dump=json.load(open(f'{P}/unit4-build/dump/dump-v3.json'))
print('unit4 frames',u4['frames'],'source',u4['source'])
print('dump n_frames',hdr['n_frames'],'keys',len(hdr['keys']),'channels',len(hdr['channels']),'ref_sha',hdr['sha256_before'][:12],'acceptance',acc['verdict'],'unreadable',len(acc['unreadable']))
print('objects',len(dump['objects']),'markers',dump['scene']['markers'])
total=0
for c in u4['chunks']:
    s,e=c['frame_start'],c['frame_end']
    grid=[f for f in range(s,e+1) if (f-1)%3==0]
    n=len(grid)+(0 if s in grid else 1); total+=n
    print(c['chunk'],s,e,'output',e-s+1,'sec',round((e-s+1)/30,2),'beats',c['beats'],'draft_rendered',n,'render_est_min@0.74s',round(n*0.74/60,2))
print('total draft rendered',total,'render est min',round(total*0.74/60,2))
print('unit wav samples exact 48k',u4['frames']*1600)
print('spec dir exists',os.path.isdir(f'{P}/unit4-build/spec'),'draft/u4 exists',os.path.isdir(f'{P}/draft/u4'))
assert u4['frames']==hdr['n_frames']==1962 and total==656
print('PROBE PASS')
