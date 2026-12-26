"""CPU studio pass for a fixed workshop camera. Set scene.frame_set() before each render.
r=Renderer(scene, actors, 'bare-tray.png'); frame_bytes=r.render() # raw RGB24
r.render('proof.png') saves a lossless image. Only static meshes are cached. Change
object transforms, visibility, node colors and material gains freely between frames.
"""
from pathlib import Path
import ctypes as ct, os, subprocess
import bpy
import numpy as np
R=Path(__file__).resolve().parent
_lib=None

def load():
    global _lib
    if _lib:return _lib
    src=R/'raster.cpp'; dest=R/'raster.so'
    if not dest.exists() or src.stat().st_mtime_ns>dest.stat().st_mtime_ns:
        tmp=R/('render%d.so'%os.getpid())
        subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fPIC','-shared','-march=native',str(src),'-lz','-o',str(tmp)],check=True)
        tmp.replace(dest)
    L=ct.CDLL(str(dest)); V,I,F=ct.c_void_p,ct.c_int,ct.c_float
    for name,ret,params in [('make',V,[I,I,F]),('bgdata',None,[V,V]),('setprint',None,[V,I,I,I,V]),('geometry',None,[V,V,I,V,I]),('draw',V,[V,V,V,V,V,F]),('savepng',I,[V,ct.c_char_p]),('destroy',None,[V]),('dissolve',V,[V,V,V]),('crossfade',V,[V,V,F]),('alphas',None,[V,V,I])]:
        fn=getattr(L,name);fn.argtypes=params;fn.restype=ret
    _lib=L
    return L

class Renderer:
    def __init__(self,scene,actors,bg_path,ground=.083):
        self.lib=load()
        self.scene=scene
        self.w=scene.render.resolution_x*scene.render.resolution_percentage//100
        self.h=scene.render.resolution_y*scene.render.resolution_percentage//100
        self.ptr=self.lib.make(self.w,self.h,float(ground))
        self.background(bg_path)
        graph=bpy.context.evaluated_depsgraph_get()
        self.actors=[]
        self.materials=[]
        materials={}
        def mat_id(m):
            if m not in materials:
                materials[m]=len(self.materials)
                node=m.node_tree.nodes if m and m.use_nodes else {}
                self.materials.append((m,node.get('Glow'),node.get('Body'),node.get('Bounce')))
            return materials[m]
        for obj in actors:
            if obj.type not in {'FONT','CURVE','MESH','SURFACE','META'}:continue
            ev=obj.evaluated_get(graph)
            mesh=ev.to_mesh()
            if not mesh:continue
            try:
                nv=len(mesh.vertices);nt=len(mesh.loop_triangles)
                if not nv or not nt:continue
                ids=np.array([mat_id(slot.material) for slot in ev.material_slots] or [mat_id(None)],dtype='i4')
                xyz=np.empty(nv*3,dtype='f4');mesh.vertices.foreach_get('co',xyz)
                inds=np.empty(nt*3,dtype='i4');mesh.loop_triangles.foreach_get('vertices',inds)
                faces=np.empty((nt,4),dtype='i4');faces[:,:3]=inds.reshape((-1,3))
                if len(ids)==1:faces[:,3]=ids[0]
                else:
                    mids=np.empty(nt,dtype='i4')
                    mesh.loop_triangles.foreach_get('material_index',mids)
                    faces[:,3]=ids[np.clip(mids,0,len(ids)-1)]
                self.lib.geometry(self.ptr,xyz.ctypes.data,nv,faces.ctypes.data,nt)
                fade=mesh.attributes.get('fade')
                if fade is not None and fade.domain=='POINT' and fade.data_type=='FLOAT':
                    al=np.empty(nv,dtype='f4');fade.data.foreach_get('value',al)
                    self.lib.alphas(self.ptr,al.ctypes.data,nv)  # per-vertex fade: drawn as a translucent overlay
                self.actors.append(obj)
            finally:ev.to_mesh_clear()
        prints=[(j,m) for j,(m,*_) in enumerate(self.materials) if m and 'print_size' in m]
        if prints:
            assert len(prints)==1
            j,m=prints[0]
            w,h=m['print_size']
            data=m.node_tree.nodes['Exposure'].image.packed_file.data
            pixels=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i','pipe:0',
                '-vf',f'scale={w}:{h}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],input=data)
            assert len(pixels)==w*h*3
            self.lib.setprint(self.ptr,j,w,h,pixels)
        self.fade_ids=[(j,o) for j,o in enumerate(self.actors) if o.get('dissolves')]
        self.cross=None
        if scene.use_nodes and scene.node_tree.nodes.get('Crossfade'):
            self.cross=scene.node_tree.nodes['Crossfade'].inputs[0]
            self.paper=[j for j,o in enumerate(self.actors) if o.get('crossfade_view')=='paper']
            self.hull=[j for j,o in enumerate(self.actors) if o.get('crossfade_view')=='hull']
        self.coverage=np.ones(len(self.actors),dtype='f4')
        self.xf=np.empty((len(self.actors),4,4),dtype='f4')
        self.mat=np.empty((len(self.materials),6),dtype='f4')
        self.N=3*self.w*self.h
    def background(self,path):
        if isinstance(path,(bytes,bytearray)):buf=bytes(path)
        else:buf=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
        if len(buf)!=3*self.w*self.h:raise ValueError('Blank plate dimensions must match the render')
        self.lib.bgdata(self.ptr,buf)
    def close(self):
        if getattr(self,'ptr',None):
            self.lib.destroy(self.ptr);self.ptr=None
    def __del__(self):self.close()
    def render(self,outputfile=None):
        graph=bpy.context.evaluated_depsgraph_get()
        cam=self.scene.camera.evaluated_get(graph)
        vp=np.asarray(cam.calc_matrix_camera(graph,x=self.w,y=self.h) @ cam.matrix_world.normalized().inverted(),dtype='f4',order='C')
        eye=np.asarray(cam.matrix_world.translation,dtype='f4')
        for j,(m,glow,body,bounce) in enumerate(self.materials):
            if glow:
                r,g,b=glow.inputs[0].default_value[:3]
                p=glow.inputs[1].default_value
                self.mat[j]=(r*p,g*p,b*p,0,0,0)
            else:
                r,g,b=body.inputs[0].default_value[:3] if body else m.diffuse_color[:3] if m else (.8,.8,.8)
                if bounce:
                    x,y,z=bounce.inputs[0].default_value[:3];p=bounce.inputs[1].default_value
                else:x,y,z,p=r,g,b,.36
                self.mat[j]=(p*x,p*y,p*z,.91355*r,.8497*g,.7492*b)
        for j,obj in enumerate(self.actors):
            ev=obj.evaluated_get(graph)
            if ev.hide_render or not ev.visible_camera or ev.matrix_world.to_scale().length_squared<1.e-6:
                self.xf[j,3,3]=0
                continue
            self.xf[j]=ev.matrix_world
            if not ev.visible_shadow:self.xf[j,3,3]=2
        partial=False
        for idx,o in self.fade_ids:
            alpha=o.color[3]
            self.coverage[idx]=alpha
            if alpha<=.000001:self.xf[idx,3,3]=0
            elif alpha<.999999 and self.xf[idx,3,3]>0:partial=True
        alternate=None
        if self.cross is not None:
            t=self.cross.default_value
            if 0.<t<1.:
                alternate=self.xf.copy()
                alternate[self.paper,3,3]=0
            self.xf[self.paper if t>=1. else self.hull,3,3]=0
        out=self.lib.draw(self.ptr,self.xf.ctypes.data,vp.ctypes.data,self.mat.ctypes.data,eye.ctypes.data,cam.data.clip_start)
        if alternate is not None:
            assert not partial
            out=self.lib.crossfade(self.ptr,alternate.ctypes.data,t)
        if partial:out=self.lib.dissolve(self.ptr,self.xf.ctypes.data,self.coverage.ctypes.data)
        if outputfile is None:return ct.string_at(out,self.N)
        if self.lib.savepng(self.ptr,os.fsencode(outputfile)):raise OSError(outputfile)
