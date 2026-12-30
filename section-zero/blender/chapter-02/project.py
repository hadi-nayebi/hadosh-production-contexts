"""Project the saved, evaluated 3D world onto a single camera using the studio's emission shaders.

Blender script or module. Run from the chapter root.
  blender -b --factory-startup --disable-autoexec -t 2 Chapter-2.blend --python-exit-code 1 -P project.py -- --output review --frames 1 4182
  blender -b --factory-startup --disable-autoexec -t 2 Chapter-2.blend --python-exit-code 1 -P project.py -- --range 1 180 --film clip.mp4
"""
import argparse
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
import tempfile
import time
import zlib

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
SHADED,CULL,BACKGROUND,PRINT,INK,WASH,CONTOUR,ENAMEL = (1,2,4,8,16,32,64,128)
FLAGS = ['-std=c++17','-O3','-fopenmp','-fPIC','-shared']
F, I, P = ct.c_float, ct.c_int, ct.c_void_p


def compile_engine():
    source = [ROOT/'paint.cc', ROOT/'camera/glass.cc']
    with tempfile.TemporaryDirectory(prefix='concept-') as d:
        dll = Path(d)/'paint.so'
        sp.run(['g++',*FLAGS,*source,'-l:libfftw3f.so.3','-o',dll],check=True)
        engine = ct.CDLL(str(dll))
    for name, args in dict(workers=[I], start_frame=[I,F,F,F], plate=[I,P], recall=[P],
                           mesh=[I,P,I,P,P,P,I,P], resolve=[], convert=[P],
                           glass=[P,F,F],glass2x=[P,F,F]).items():
        fn = getattr(engine,name)
        fn.argtypes=args
        fn.restype = P if name=='resolve' else None
    return engine


def array(coll,key,n,dtype=np.float32):
    result=np.empty(len(coll)*n,dtype)
    coll.foreach_get(key,result)
    return result.reshape(-1,n)


def topology(mesh):
    """Read Blender's evaluated triangle indices, including Geometry Nodes.

    The 4.3.2 loop-triangle array is contiguous (three 32-bit corner indices).
    Verify the array span before reading. Always materialize vertex indices
    in owned memory before releasing the evaluated geometry. Other builds
    use Blender's public copy operation.
    """
    tri=mesh.loop_triangles
    count=len(tri)
    corners=mesh.attributes.get('.corner_vert')
    if bpy.app.version==(4,3,2) and corners and count>128:
        begin=tri[0].as_pointer()
        end=tri[-1].as_pointer()
        if begin and end-begin==12*(count-1) and tri[1].as_pointer()==begin+12:
            storage=(ct.c_int32*(3*count)).from_address(begin)
            indices=np.ctypeslib.as_array(storage).reshape(count,3)
            if (tuple(indices[0])==tuple(tri[0].loops) and tuple(indices[-1])==tuple(tri[-1].loops)
                    and indices.min()>=0 and indices.max()<len(corners.data)):
                return array(corners.data,'value',1,np.int32).ravel()[indices]
    return array(tri,'vertices',3,np.int32)


def attribute(m,key):
    a=m.attributes[key]
    if a.domain!='POINT':
        raise ValueError(f'Unsupported {key} domain')
    return array(a.data,'color',4) if a.data_type=='FLOAT_COLOR' else array(a.data,'value',1)


def shade_grid(o,m):
    reveal=o['grid_reveal']
    t=min(1,max(0,(reveal-5./9.)*2.25))
    t=t*t*(3-2*t)
    color=attribute(m,'col')
    if t<1:
        color*=t
        color+=(1-t)*attribute(m,'col_build')
    factor=o['grid_base_line']+(o['grid_base_principal']-o['grid_base_line'])*attribute(m,'principal')
    op=attribute(m,'fade')*factor*o['grid_alpha']
    if reveal<.999999:
        op*=np.clip(1+(reveal-attribute(m,'reveal'))*36,0.,1.)
    color[:,3:4]=op
    return color


def scalar(node):
    return node.outputs[0].default_value


def shade_shell(v,eye,nodes,alpha):
    weight=next(n for n in nodes if n.type=='LAYER_WEIGHT')
    stops=next(n for n in nodes if n.type=='VALTORGB').color_ramp.elements
    rays=eye-v
    facing=np.abs(np.einsum('ij,ij->i',rays,v))/np.maximum(np.linalg.norm(rays,axis=1),1e-9)
    blend=weight.inputs[0].default_value
    exponent=2*blend if blend<.5 else .5/(1-blend)
    x=1-np.power(facing,exponent)
    out=np.empty((len(v),4),np.float32)
    for i in range(3):
        out[:,i]=np.interp(x,[k.position for k in stops],[k.color[i] for k in stops])
    out[:,3]=alpha
    return out


def fixed_emission(mat):
    e=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
    color=np.asarray(e.inputs[0].default_value,dtype=np.float32)
    color[:3]*=e.inputs[1].default_value
    color[3]=1
    return color


class Projector:
    """Evaluate one loaded, unchanged scene. Make a fresh instance after modifying its data."""
    def __init__(self,scene=None,engine=None):
        self.scene=scene or bpy.context.scene
        s=self.scene
        r=s.render
        if (r.resolution_x,r.resolution_y,r.fps,r.fps_base,s.view_settings.view_transform)!=(1280,720,30,1,'Standard'):
            raise ValueError('Use the chapter view and clock')
        if len(bpy.data.scenes)!=1 or not s.camera or any(m.camera for m in s.timeline_markers):
            raise ValueError('Expected one scene and uninterrupted camera')
        if any(lib.is_missing for lib in bpy.data.libraries):
            raise ValueError('Missing linked library')
        self.engine=engine or compile_engine()
        self.engine.workers(max(1,min(8,int(os.environ.get('PAINT_THREADS','1')))))
        self.layers=[(layer,[o for o in layer.objects if o.type in ('MESH','CURVE','FONT')]) for layer in s.view_layers]
        self.meshes={}
        self.films={}
        self.img=np.empty((720,1280,3),np.uint8)
        self.big=np.empty((1440,2560,3),np.uint8)

    def image(self,img,idx):
        key=img.name
        if key not in self.films:
            if tuple(img.size)!=(1280,720):
                raise ValueError(f'Missing or wrong-sized texture {key!r}')
            a=np.empty(720*1280*4,np.float32)
            img.pixels.foreach_get(a)
            if img.colorspace_settings.name=='sRGB' and not img.is_float:
                a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
            self.films[key]=a
        self.engine.plate(idx,self.films[key].ctypes.data)

    def geometry(self,o,dg):
        if o.name in self.meshes:
            return self.meshes[o.name]
        native=o.type=='MESH'
        m=o.data if native else o.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            if not m or not len(m.vertices) or not len(m.loop_triangles):
                return None
            v=array(m.attributes['position'].data,'vector',3)
            f=topology(m)
            materials=list(m.materials)
            if o.active_material and len(materials)==1:
                materials[0]=o.active_material
            data={'v':v,'f':f,'mats':materials}
            if len(materials)>1:
                idx=array(m.loop_triangles,'material_index',1,np.int32).ravel()
                data['parts']=[f[idx==i] for i in range(len(materials))]
            elif materials and materials[0]:
                name=materials[0].name
                if name.startswith('GridAsset'):
                    data['colors']=shade_grid(o,m)
                if name.startswith('Print / '):
                    uv=m.uv_layers.active
                    if not uv or len(v)!=4:
                        raise ValueError('Expected a UV-mapped photographic print')
                    data['uv']=np.empty((4,2),np.float32)
                    for loop in m.loops:
                        data['uv'][loop.vertex_index]=uv.data[loop.index].uv
                if name.startswith('Opal •'):
                    data['colors']=attribute(m,'Tint')
                if 'contours' in name:
                    data['colors']=attribute(m,'Printing ink')
                    data['attrs']=np.column_stack([attribute(m,k) for k in ('Cartogram','Ink spacing','Type clearance')])
            if not o.modifiers and o.type in ('FONT','MESH') and o.data.shape_keys is None and o.data.animation_data is None:
                self.meshes[o.name]=data
            return data
        finally:
            if not native:
                o.to_mesh_clear()

    def draw(self,o,dg,view,camera,rear):
        if o.hide_render or o.hide_viewport or o.color[3]<=0:
            return
        data=self.geometry(o,dg)
        if data is None:
            return
        v,f,materials=data['v'],data['f'],data['mats']
        mat=np.asarray(view@o.matrix_world,dtype=np.float32,order='C')
        mode=BACKGROUND if rear else 0
        def send(rgb,index=f,attr=None):
            self.engine.mesh(len(v),v.ctypes.data,len(index),index.ctypes.data,
                             mat.ctypes.data,rgb.ctypes.data,mode,attr.ctypes.data if attr is not None else None)
        if len(materials)>1:
            for material,index in zip(materials,data['parts']):
                if not material.name.startswith(('Ray •','Head •')):
                    raise ValueError('Unsupported multi-material mesh '+o.name)
                send(fixed_emission(material),index)
            return
        if not materials or not materials[0]:
            raise ValueError('Unshaded geometry '+o.name)
        material=materials[0]
        name=material.name
        nodes=material.node_tree.nodes
        color=np.array(o.color,np.float32)
        attr=None
        if name.startswith('Glass •'):
            pass
        elif name.startswith('Map axes'):
            mode|=CULL
        elif name.startswith('GridAsset'):
            mode|=SHADED|CULL
            color=data['colors']
        elif name.startswith('GridZ'):
            mode|=CULL
            color=np.array([1.,.6653873,.28744084,.8*o['grid_alpha']*o['z_weight']],np.float32)
        elif name.startswith('Print / '):
            idx=int('B040' in name)
            mode|=SHADED|PRINT|(idx<<8)
            self.image(next(n.image for n in nodes if n.type=='TEX_IMAGE'),idx)
            color=np.tile(color,(4,1))
            color[:,:2]=data['uv']
        elif name.startswith('Memory •'):
            mode|=ENAMEL|SHADED
            textures=[n.image for n in nodes if n.type=='TEX_IMAGE']
            if len(textures)!=3:
                raise ValueError('Expected three memory exposures')
            for i,img in enumerate(textures):
                self.image(img,i+2)
            settings=np.array([*(scalar(n) for n in nodes if n.type=='VALUE'),
                               *(n.inputs[0].default_value for n in nodes if n.type=='MIX_RGB' and not n.inputs[0].is_linked)],np.float32)
            if len(settings)!=5:
                raise ValueError('Memory controls changed')
            self.engine.recall(settings.ctypes.data)
            color=np.tile(color,(4,1))
            color[:,:2]=(v[:,:2]-v[:,:2].min(axis=0))/np.ptp(v[:,:2],axis=0)
        elif name.startswith('Opal •'):
            mode|=SHADED
            color=data['colors'].copy()
            color[:,:3]*=nodes['Emission'].inputs[1].default_value
            color[:,3]=1
        elif name.startswith('Beneath'):
            mode|=SHADED
            eye=np.asarray(o.matrix_world.inverted()@camera,np.float32)
            color=shade_shell(v,eye,nodes,color[3])
        elif name.startswith('Map ink'):
            power=scalar(next(n for n in nodes if n.type=='VALUE'))*nodes['Math'].inputs[1].default_value
            if power<=0:
                return
            if 'contours' in name:
                mode|=SHADED
                attr=data['attrs']
                color=data['colors'].copy()
                color[:,:3]*=power
                if 'Wash' in name:
                    mode|=WASH
                else:
                    mode|=CONTOUR
                    color[:,3]=attr[:,2]
                    attr=attr.copy()
                    eye=np.asarray(o.matrix_world.inverted()@camera,np.float32)
                    rays=eye-v
                    dist2=np.einsum('ij,ij->i',rays,rays)
                    dot=np.einsum('ij,ij->i',rays,v)
                    half=nodes['Half sample'].inputs[1].default_value
                    attr[:,2]=np.maximum(.63,half*dist2/np.maximum(dot,.035*np.sqrt(dist2)))
            else:
                mode|=INK
                color=fixed_emission(material)
                color[:3]*=power
        else:
            raise ValueError('Unresolved material '+name+' on '+o.name)
        send(color,attr=attr)

    def raster(self,frame):
        s=self.scene
        if not s.frame_start<=frame<=s.frame_end:
            raise ValueError('Outside scene clock')
        s.frame_set(frame)
        tree=s.node_tree.nodes
        high=bool(tree.get('Live side glass') and tree['Live side glass'].check)
        glare=tree['Glare'].mix if 'Glare' in tree else -1.
        glass=tree['Math'].inputs[1].default_value if high else 0.
        gain=next((n.inputs[0].default_value for n in s.world.node_tree.nodes if n.type=='MIX_RGB'),0.)
        self.engine.start_frame(2 if high else 1,gain,s.camera.data.clip_start,s.camera.data.clip_end)
        for layer,objects in self.layers:
            with bpy.context.temp_override(view_layer=layer):
                dg=bpy.context.evaluated_depsgraph_get()
                cam=s.camera.evaluated_get(dg)
                view=cam.calc_matrix_camera(dg,x=1280,y=720)@cam.matrix_world.inverted()
                rear=layer.name=='grid+background'
                for obj in objects:
                    self.draw(obj.evaluated_get(dg),dg,view,cam.matrix_world.translation,rear)
        raw=self.engine.resolve()
        if high or glare>-1:
            (self.engine.glass2x if high else self.engine.glass)(raw,glare,glass)
        if high:
            self.engine.convert(self.big.ctypes.data)
            rgb=sp.check_output(['ffmpeg','-v','error','-nostdin','-filter_threads','1','-threads','1',
                                 '-f','rawvideo','-s','2560x1440','-pix_fmt','rgb24','-i','-',
                                 '-vf','scale=1280:720:flags=lanczos,format=rgb24','-threads','1','-f','rawvideo','-'],
                                input=self.big.tobytes())
            return np.frombuffer(rgb,np.uint8).reshape(self.img.shape)
        self.engine.convert(self.img.ctypes.data)
        return self.img


def png(rgb):
    """Lossless RGB8, no clock or process metadata."""
    def chunk(name,body):
        tail=struct.pack('>I',zlib.crc32(name+body))
        return struct.pack('>I',len(body))+name+body+tail
    h,w,c=rgb.shape
    scan=np.zeros((h,1+w*3),np.uint8)
    scan[:,1:]=rgb.reshape(h,w*3)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+
            chunk(b'sRGB',b'\0')+chunk(b'IDAT',zlib.compress(scan,2))+chunk(b'IEND',b''))


def write(path,data):
    tmp=path.with_name('.'+path.name+'.'+str(os.getpid()))
    tmp.write_bytes(data)
    os.replace(tmp,path)


def encoder(path):
    return sp.Popen(['ffmpeg','-nostdin','-y','-v','error','-filter_threads','1',
                     '-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an',
                     '-vf','scale=1280:720:out_color_matrix=bt709:flags=lanczos,format=yuv420p',
                     '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                     '-c:v','libx264','-threads','1','-crf','18','-preset','fast',
                     '-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',str(path)],stdin=sp.PIPE)


def cli():
    parser=argparse.ArgumentParser(description='Render the loaded chapter')
    frames=parser.add_mutually_exclusive_group(required=True)
    frames.add_argument('--frames',nargs='+',type=int)
    frames.add_argument('--range',nargs=2,type=int,metavar=('FIRST','LAST'))
    parser.add_argument('--output',type=Path,help='Folder for five-digit numbered PNGs')
    parser.add_argument('--film',type=Path,help='Silent H.264 video of a contiguous range')
    parser.add_argument('--receipt',type=Path,help='Raw RGB SHA-256 and elapsed time for each picture')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not args.output and not args.film and not args.receipt:
        parser.error('Select --output, --film, --receipt or a combination')
    if args.film and not args.range:
        parser.error('Use --range FIRST LAST with --film')
    frames=args.frames or range(args.range[0],args.range[1]+1)
    if not frames or min(frames)<1 or max(frames)>bpy.context.scene.frame_end:
        parser.error('Frames outside the scene clock')
    for folder in (args.output,args.film and args.film.parent,args.receipt and args.receipt.parent):
        if folder:
            folder.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    p=Projector()
    elapsed=lambda: round(time.perf_counter()-start,5)
    print('Ready',elapsed(),flush=True)
    rows=[]
    film=None
    if args.film:
        tmp=args.film.with_name('.'+str(os.getpid())+'-'+args.film.name)
        film=encoder(tmp)
    try:
        for i,frame in enumerate(frames):
            tic=time.perf_counter()
            rgb=p.raster(frame)
            paint=time.perf_counter()-tic
            if args.output:
                write(args.output/f'{frame:05}.png',png(rgb))
            if film:
                film.stdin.write(rgb)
            if args.receipt:
                rows.append(dict(frame=frame,rgb=hashlib.sha256(rgb).hexdigest(),render=round(paint,6),elapsed=elapsed()))
            if i==0 or i==len(frames)-1 or i%30==29:
                print('Frame',frame,'elapsed',elapsed(),'render',round(paint,4),flush=True)
        if film:
            film.stdin.close()
            if film.wait():
                raise RuntimeError('Encoder failed')
            os.replace(tmp,args.film)
        if args.receipt:
            write(args.receipt,(json.dumps(rows,indent=1)+'\n').encode())
    finally:
        if film and film.poll() is None:
            film.kill()
            film.wait()
        if film and tmp.exists():
            tmp.unlink()
    print('Rendered',len(frames),'in',elapsed(),'s',flush=True)


if __name__=='__main__':
    cli()
