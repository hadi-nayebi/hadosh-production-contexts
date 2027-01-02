"""Check projected surfaces of a loaded Blender 4.3.2 chapter without modifying it.

blender -b --factory-startup --disable-autoexec -t 1 Chapter-2.blend --python-exit-code 1 -P proof/depth.py -- depth.json [stride]

Use stride 1 to test all frames. Requires g++ and Blender's own numpy.
"""
import bpy
import numpy as np
import ctypes as ct
from pathlib import Path
from collections import Counter
import sys, tempfile, time, resource, hashlib, subprocess, json

# Camera projection gives X, Y and W = -Z_camera. Clip against the four side planes
# first, before applying any near or far test. Handles triangles spanning the view
# even when none of their vertices lands within the photograph.
KERNEL = r"""
#include <cmath>
#include <algorithm>
#include <vector>
struct V{
 double x,y,w;
 double side(int k) const{
  return w + (k==0?x:k==1?-x:k==2?y:-y);
 }
 unsigned code() const {
  return (x<-w) | ((x>w)<<1) | ((y<-w)<<2) | ((y>w)<<3);
 }
};
extern "C" int bounds(int nv, const float *v, int nf, const int *f,
                     const double *m, double *out){
 std::vector<V> p(nv);
 std::vector<unsigned> code(nv);
 double lo=1e100,hi=-lo;
 for(int i=0;i<nv;i++,v+=3){
  auto row=[&](int r){return v[0]*m[r]+v[1]*m[r+1]+v[2]*m[r+2]+m[r+3];};
  p[i]={row(0),row(4),row(12)};
  if(!std::isfinite(p[i].x+p[i].y+p[i].w)) return -1;
  code[i]=p[i].code();
 }
 int count=0;
 for(int i=0;i<nf;i++,f+=3){
  int a=f[0],b=f[1],c=f[2];
  if(unsigned(a)>=nv || unsigned(b)>=nv || unsigned(c)>=nv) return -2;
  if(code[a]&code[b]&code[c])continue;
  unsigned mask=code[a]|code[b]|code[c];
  V buf[2][16]={{p[a],p[b],p[c]}};
  int n=3,src=0;
  for(int k=0;k<4 && n;k++)if(mask & (1u<<k)){
   int t=0;
   V A=buf[src][n-1]; double u=A.side(k);
   for(int j=0;j<n;j++){
    V B=buf[src][j]; double v=B.side(k);
    if((u<0)!=(v<0)){
     double r=u/(u-v);
     buf[1-src][t++]={A.x+r*(B.x-A.x),A.y+r*(B.y-A.y),A.w+r*(B.w-A.w)};
    }
    if(v>=0)buf[1-src][t++]=B;
    A=B;u=v;
   }
   src=1-src;n=t;
  }
  if(!n)continue;
  ++count;
  for(int j=0;j<n;j++){
   double z=buf[src][j].w;
   lo=std::min(lo,z); hi=std::max(hi,z);
  }
 }
 out[0]=lo;out[1]=hi;return count;
}
"""

def load_kernel():
    with tempfile.TemporaryDirectory(prefix='surface-depth-') as tmp:
        so=Path(tmp)/'depth.so'
        subprocess.run(['g++','-std=c++17','-O3','-shared','-fPIC','-x','c++','-','-o',so],
                       input=KERNEL.encode(),check=True)
        run=ct.CDLL(str(so)).bounds
    run.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p]
    def bounds(verts,faces,proj):
        out=(ct.c_double*2)()
        n=run(len(verts),verts.ctypes.data,len(faces),faces.ctypes.data,proj.ctypes.data,out)
        if n<0:raise ValueError('Non-finite coordinates or invalid indices')
        return (n,out[0],out[1])
    m=np.eye(4);m[3]=[0,0,1,0]
    f=np.array([[0,1,2]],np.int32)
    def test(v):return bounds(np.array(v,np.float32),f,m)
    assert test([(-4,-4,1),(4,-4,1),(0,4,1)])==(1,1.,1.)
    assert test([(-4,0,1),(-4,1,1),(-4,-1,1)])[0]==0
    assert test([(0,0,-1),(1,1,-1),(2,2,-1)])[0]==0
    assert test([(0,0,2),(4,0,1),(0,1,2)])==(1,1.6,2.)
    assert test([(0,0,.00001),(.1,.1,1.),(.5,0,200)])[1]<.0001
    return bounds

def scan(output,stride):
    s=bpy.context.scene
    start=time.monotonic()
    run=load_kernel()
    digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    assert (s.frame_start,s.frame_end)==(1,11608)
    clip=(s.camera.data.clip_start,s.camera.data.clip_end)
    # Critical times come from the inherited motion review. Only times are used.
    extremes=[1,2809,2882,3818,3888,4017,4070,4146,4158,4312,4489,4700,4873,4895,4909,4982,
              5060,6786,6846,6894,6946,7043,7294,7299,8150,8285,8367,8484,10633,11085,11132,
              11281,11297,11389,11439,11608]
    checks=[106,220,266,490,689,875,1003,1271,1525,1715,1910,1999,2000,2001,2002,2070,2498,
            2508,2534,2545,2730,3558,3610,3666,4189,4459,4593,4807,4808,4809,4810,4920,6128,
            6297,6723,6781,6782,7114,7260,7315,7343,7540,8303,8324,8493,8629,8641,8717,8953,
            9036,9123,9135,9228,9279,9460,9598,9625,9664,9841,9859,10093,10174,10480,10710,
            10784,10839,10905,10951,11081,11119,11130,11145,11164,11207,11221,11222,11296,
            11400,11416,11532]
    times=set(range(1,11609,stride))|set(checks)|{m.frame for m in s.timeline_markers}
    for f in extremes:
        times.update(x for x in range(f-1,f+2) if 1<=x<=11608)
    for f in (2808,5154,8314,4489,4895,11085):
        times.update(f+k/4 for k in range(-12,17))
    def span():
        return dict(min=[1e100],max=[-1e100])
    def update(d,lo,hi,fr,name):
        if lo<d['min'][0]:d['min']=[lo,fr,name]
        if hi>d['max'][0]:d['max']=[hi,fr,name]
    phases=[dict(start=f,historical_clip=p,depth=span(),samples=0) for f,p in
            ((1,[.0005,65]),(2809,[.0001,65]),(5155,[.0005,80]),(8315,[.0008,145]))]
    counts,types=Counter(),Counter()
    seen=set()
    issues={}
    classes={}
    def problem(kind,name,frame,lo,hi):
        d=issues.setdefault(kind+' | '+name,dict(samples=0,first=frame,depth=span()))
        d.update(last=frame,samples=d['samples']+1)
        update(d['depth'],lo,hi,frame,name)
    first=1e100;last=-first
    for k,fr in enumerate(sorted(times)):
        phase=next(p for p in reversed(phases) if fr>=p['start'])
        phase['samples']+=1
        near,far=phase['historical_clip']
        s.frame_set(int(fr),subframe=fr-int(fr))
        for layer in s.view_layers:
            with bpy.context.temp_override(view_layer=layer):
                dg=bpy.context.evaluated_depsgraph_get()
                camera=s.camera.evaluated_get(dg)
                assert (camera.data.clip_start,camera.data.clip_end)==clip
                first=min(first,camera.data.lens);last=max(last,camera.data.lens)
                transform=camera.calc_matrix_camera(dg,x=1280,y=720)@camera.matrix_world.inverted()
                for inst in dg.object_instances:
                    o=inst.object
                    if o.hide_render or o.hide_viewport or o.color[3]<=0:continue
                    if o.type in ('EMPTY','CAMERA'):continue
                    assert o.type in ('CURVE','MESH','FONT'),o.name
                    # Blender also lists the mesh generated by each curve and font.
                    # Read that mesh directly, without duplicating the parent shell.
                    if o.type!='MESH':
                        counts['curve_or_font_sources']+=1
                        continue
                    mesh=o.data
                    nt=len(mesh.loop_triangles)
                    if not nt:continue
                    name=o.name
                    if inst.is_instance:counts['mesh_instances']+=1
                    types[o.original.type]+=1
                    seen.add(name)
                    vertices=np.empty((len(mesh.vertices),3),np.float32)
                    mesh.vertices.foreach_get('co',vertices.ravel())
                    faces=np.empty((nt,3),np.int32)
                    mesh.loop_triangles.foreach_get('vertices',faces.ravel())
                    mat=np.asarray(transform@inst.matrix_world,np.float64,order='C')
                    n,lo,hi=run(vertices,faces,mat)
                    counts['triangles']+=nt
                    counts['triangles_touching_view']+=n
                    if not n:
                        counts['fully_outside']+=1
                        continue
                    counts['intersecting_objects']+=1
                    if name=='ATLAS • Surface dots':counts['crowd_samples']+=1
                    if o.modifiers:counts['modified_samples']+=1
                    update(phase['depth'],lo,hi,fr,name)
                    tag='crowd' if name=='ATLAS • Surface dots' else o.original.type
                    update(classes.setdefault(tag,span()),lo,hi,fr,name)
                    if lo<=clip[0] or hi>=clip[1]:problem('current',name,fr,lo,hi)
                    if lo<=near or hi>=far:problem('historical',name,fr,lo,hi)
        if k%100==0:print('depth',k+1,len(times),fr,round(time.monotonic()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    result=dict(scene_sha256=digest,blender=bpy.app.version_string,clip=clip,lens_mm=[first,last],
                samples=len(times),integer_frames=sum(int(x)==x for x in times),stride=stride,
                guards='Markers, focal and shift extrema, camera motion peaks, chapter beats. Quarter frames from -3 through +4 at 2808, 5154, 8314, 4489, 4895 and 11085.',
                sign='Positive scene depth along camera -Z. Each bound is [depth, frame, object].',
                method='Both view layers. Clip evaluated triangles to the four lateral planes before testing depth. Keep occluded surfaces, back faces and shader-masked geometry conservatively. Exclude hidden and zero object alpha as in project.py.',
                limits='Sampled times only. The test bounds geometry, not per-pixel opacity or z-fighting.',
                counts=counts,sources=types,unique_mesh_names=len(seen),ranges=phases,by_type=classes,
                plane_contacts=issues,elapsed_s=round(time.monotonic()-start,1),
                peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Depth contacts',list(issues)[:10],flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    scan(Path(args[0]),int(args[1]) if len(args)>1 else 15)
