"""Pack the last clear frame before the shutter in a camera-facing photo.
Re-run after changing the map, lighting or workshop behind the exposure.
"""
import sys,os,bpy,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import motifs as m,fast,focus
def expose(s):
    u=s['unit']
    peak={3:2976,4:704}[u]
    cue='B033' if u==3 else 'B040'
    frame=peak-4
    cache=Path(os.environ.get("CACHE","/tmp/opening"))/f'u{u}'
    path=cache/('cam1385.png' if u==3 else 'cam0097.png')
    dest=cache/f'{cue}-exposure.png'
    s.frame_set(frame)
    # Only the card, never any of the original teaching models, is excluded.
    actors=[ob for ob in s.objects if ob.get('lesson')==u and not ob.get('background') and not ob.get('photo_surface')]
    r=fast.Renderer(s,actors,focus.plate(path) if u==4 else path)
    r.render(str(dest))
    r.close()
    image=bpy.data.images.load(str(dest),check_existing=False)
    image.pack()
    image.name=cue+' | Full exposure'
    image.filepath='//photos/'+dest.name
    assert image.packed_file.data==dest.read_bytes()
    title=cue+' | Photograph'
    material=bpy.data.materials.get(title)
    if material:
        node=material.node_tree.nodes['Exposure']
        old=node.image
        node.image=image
        if not old.users:bpy.data.images.remove(old)
    else:
        cam=s.camera
        d=4.0
        factor=d*cam.data.sensor_width/(1280*cam.data.lens)
        # Camera coordinates, full image at integer edges. Six pixels of stock.
        root=m.empty(title,((160-640)*factor,(360-102)*factor,-d),cam)
        root['lesson']=u
        m.plate(root,'Photo | rim',(0,-2*factor,-.010),272*factor,164*factor,'#80552F',.019,.003)
        m.plate(root,'Photo | paper',(0,-2*factor,-.005),268*factor,160*factor,'#FFF5DA',.015,.003)
        material=m.h.emit(title,'#FFFFFF')
        tree=material.node_tree
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.name='Exposure';tex.image=image;tex.location=(-420,0)
        tree.links.new(tex.outputs['Color'],tree.nodes['Glow'].inputs[0])
        material['print_size']=[256,144]
        uv=((0,0),(1,0),(1,1),(0,1))
        face=m.mesh('Photo | Full frame',[((x-.5)*256*factor,(y-.5)*144*factor,0) for x,y in uv],
                    [(0,1,2,3)],(0,0,0),material,root)
        layer=face.data.uv_layers.new()
        for lp in face.data.loops:layer.data[lp.index].uv=uv[lp.vertex_index]
        for part in root.children_recursive:
            part.visible_shadow=False
            part['lesson']=u
            part['photo_surface']=True
        m.on(root,peak+6,12);m.off(root,peak+79,12)
    material['capture_frame']=frame
    material['capture_sha256']=hashlib.sha256(image.packed_file.data).hexdigest()
    print('EXPOSED',u,frame,material['capture_sha256'])
    s.frame_set(peak+36)
if __name__=='__main__':
    s=bpy.context.scene
    assert s['unit'] in (3,4) and not bpy.data.sounds
    expose(s)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
