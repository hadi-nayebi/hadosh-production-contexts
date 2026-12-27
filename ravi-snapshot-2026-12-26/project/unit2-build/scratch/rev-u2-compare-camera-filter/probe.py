import sys, os, json, shutil
import numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build'))
import compare_gen_fix1 as C
sets=C.intended_sets(); F=2748
kept=sorted(n for n,o in sets['layout'].items() if o['group'].startswith('u2_props') and n not in sets['labels'] and n not in sets['flights'] and n not in sets['flight_subtree'] and n not in sets['p1_subtree'])[0]
keys=['Camera | Wide \u2192 Tray', kept]; types={keys[0]:'CAMERA',kept:'MESH'}
dd=os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/scratch/rev-u2-compare-camera-filter/dumps')
def case(name, gen_chans, gen_ch, cam_g=None, res_fix=None, res_gen=None, p=(0,0,-5)):
    shutil.rmtree(dd,ignore_errors=True); os.makedirs(dd)
    for label,chans,ch,cam in [('fix1',['camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),np.eye(3,4)),('gen',gen_chans,gen_ch,cam_g if cam_g is not None else np.eye(3,4))]:
        mw=np.tile(np.eye(3,4),(F,2,1,1)).astype(float); mw[:,0]=cam; mw[:,1,:,3]=p
        C._write_dump(dd,label,keys,types,chans,mw.reshape(F,2,12),np.ones((F,2,4)),np.ones((F,2),np.uint8),ch)
        h=json.load(open(os.path.join(dd,label+'.json')))
        if label=='fix1' and res_fix is not None: h['res']=res_fix
        if label=='gen' and res_gen is not None: h['res']=res_gen
        json.dump(h,open(os.path.join(dd,label+'.json'),'w'))
    rep=C.compare(dd,sets=sets,require_fixes=False)
    print(name,'verdict',rep['verdict'],'camera',rep['camera'],'camfails',[f for f in rep['fails'] if 'camera' in f['kind']])
# GEN sensor differs (36->18: true GEN projection scale doubles) / missing / lens missing
case('gen sensor 18 vs fix1 36',['camera|lens','camera|sensor_width'],np.tile([35.,18.],(F,1)))
case('gen sensor channel missing',['camera|lens'],np.tile([35.],(F,1)))
case('gen lens channel missing',['camera|sensor_width'],np.tile([36.],(F,1)))
case('gen res differs',[ 'camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),res_gen=[640.,360.])
case('fix1 res bool',[ 'camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),res_fix=[True,720.])
case('fix1 res nan',[ 'camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),res_fix=[float('nan'),720.])
# sparse: single centre point judged, GEN camera rotated 0.01 rad about Y: centre diff ~ fpx*tan? rotation moves centre point projection by fpx*theta ~12px actually. Use roll about Z: centre stays, edge moves huge.
th=0.01; m=np.eye(3,4); m[:3,:3]=[[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]]
case('roll 0.01rad centre-only judged',['camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),cam_g=m)
# reflected GEN camera (det -1) centre point
m2=np.eye(3,4); m2[0,0]=-1
case('reflected gen camera centre',['camera|lens','camera|sensor_width'],np.tile([35.,36.],(F,1)),cam_g=m2)
