"""CPU mesh pass for animated Blender geometry. No frame decisions live here.

Import from Blender 4.3. Set frame, then call render() for a flat RGB24 byte
string or render(path) for a PNG. Object color is linear light plus alpha.
Each object has one material. Custom properties: flat, bloom, plate. A plate
reads packed image pixels from the material's Exposure node. Its four vertices
must start at bottom left and run counterclockwise. camera['interior'] mixes
the inherited radial field at 0 into a darker field at 1. The optional camera['halo'] contributes a
warm peripheral field independently of the core. Mesh coordinates,
text and topology are cached. Re-create after editing these, not transforms.
"""
from pathlib import Path
import ctypes as ct
import os, subprocess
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
    for name,ret,params in [('make',V,[I,I]),('setprint',None,[V,I,I,I,V]),('geometry',None,[V,V,I,V,I]),('draw',V,[V,V,V,V,V,F,F,F]),('savepng',I,[V,ct.c_char_p]),('destroy',None,[V])]:
        fn=getattr(L,name);fn.argtypes=params;fn.restype=ret
    _lib=L
    return L

class Renderer:
    def __init__(self, scene, actors=None):
        self.lib=load()
        self.scene=scene
        self.w=scene.render.resolution_x*scene.render.resolution_percentage//100
        self.h=scene.render.resolution_y*scene.render.resolution_percentage//100
        self.N=3*self.w*self.h
        self.ptr=self.lib.make(self.w,self.h)
        graph=bpy.context.evaluated_depsgraph_get()
        self.actors=[]
        if actors is None:actors=scene.objects
        for obj in actors:
            if obj.type not in {'FONT','CURVE','MESH','SURFACE','META'}:continue
            ev=obj.evaluated_get(graph)
            mesh=ev.to_mesh()
            if not mesh:continue
            try:
                nv=len(mesh.vertices);nt=len(mesh.loop_triangles)
                if not nv or not nt:continue
                xyz=np.empty(nv*3,dtype='f4'); mesh.vertices.foreach_get('co',xyz)
                inds=np.empty(nt*3,dtype='i4');mesh.loop_triangles.foreach_get('vertices',inds)
                self.lib.geometry(self.ptr,xyz.ctypes.data,nv,inds.ctypes.data,nt)
                if obj.get('plate',False):
                    if nv!=4: raise ValueError('A photograph must use one quad, bottom left first: '+obj.name)
                    img=ev.material_slots[0].material.node_tree.nodes['Exposure'].image
                    w,h=img.size[:]
                    if img.packed_file:
                        pixels=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i','pipe:0','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-'],input=img.packed_file.data)
                    else:
                        pixels=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',bpy.path.abspath(img.filepath),'-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-'])
                    assert len(pixels)==w*h*3,(img.name,len(pixels),w,h)
                    self.lib.setprint(self.ptr,len(self.actors),w,h,pixels)
                self.actors.append(obj)
            finally:ev.to_mesh_clear()
        self.xf=np.empty((len(self.actors),4,4),dtype='f4')
        self.mat=np.empty((len(self.actors),6),dtype='f4')
    def close(self):
        if getattr(self,'ptr',None):
            self.lib.destroy(self.ptr);self.ptr=None
    def __del__(self):self.close()
    def render(self,outputfile=None):
        graph=bpy.context.evaluated_depsgraph_get()
        cam=self.scene.camera.evaluated_get(graph)
        vp=np.asarray(cam.calc_matrix_camera(graph,x=self.w,y=self.h) @ cam.matrix_world.normalized().inverted(),dtype='f4',order='C')
        eye=np.asarray(cam.matrix_world.translation,dtype='f4')
        for j,obj in enumerate(self.actors):
            ev=obj.evaluated_get(graph)
            if ev.hide_render or not ev.visible_camera or ev.color[3]<=.00001 or ev.matrix_world.to_scale().length_squared<1.e-24:
                self.xf[j,3,3]=0
                continue
            self.xf[j]=ev.matrix_world
            self.mat[j]=(*ev.color,ev.get('flat',False),ev.get('bloom',0.))
        out=self.lib.draw(self.ptr,self.xf.ctypes.data,vp.ctypes.data,self.mat.ctypes.data,eye.ctypes.data,cam.data.clip_start,float(cam.get('interior',cam.data.get('interior',1.))),float(cam.get('halo',0.)))
        if outputfile is None:return ct.string_at(out,self.N)
        if self.lib.savepng(self.ptr,os.fsencode(outputfile)):raise OSError(outputfile)
