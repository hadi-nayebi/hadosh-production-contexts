"""Measure the rendered type against its projected glyphs, then edit a copy.

Blender 4.3.2, called on the silent scene with the existing full-size checks.
Only measurements leave the runner. A human should still watch the movie.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import bpy
import numpy as np

W,H=1280,720

def pixels(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        assert tuple(im.size)==(W,H)
        rgba=np.empty(W*H*4,dtype='f')
        im.pixels.foreach_get(rgba)
        return rgba.reshape(H,W,4)[:,:,:3].copy()
    finally:
        bpy.data.images.remove(im)

def face(o,vp,dg):
    # Independent silhouette from the font mesh. Unlike a bounding box this
    # catches a grid, a shell, or a foreground shaft covering the letters.
    item=o.evaluated_get(dg)
    mesh=item.to_mesh()
    try:
        mesh.calc_loop_triangles()
        n=len(mesh.vertices)
        verts=np.empty(3*n,dtype='f')
        mesh.vertices.foreach_get('co',verts)
        m=vp@np.array(item.matrix_world)
        xy=verts.reshape(n,3)@m[:,:3].T+m[:,3]
        assert np.all(xy[:,3]>0)
        points=(1+xy[:,:2]/xy[:,3:])*[W/2,H/2]
        indices=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',indices)
        triangles=points[indices.reshape(-1,3)]
    finally:
        item.to_mesh_clear()
    low=(points.min(axis=0)//4*4-8).astype(int)
    high=(np.ceil(points.max(axis=0)/4)*4+8).astype(int)
    x0,y0=low
    x1,y1=high
    assert x0>=0 and y0>=0 and x1<=W and y1<=H,(o.name,low,high)
    mask=np.zeros((y1-y0,x1-x0),dtype=bool)
    # Intersect subpixel contours with the centers of the picture rows.
    for y in range(len(mask)):
        row=y0+y+.5
        tri=triangles[(triangles[:,:,1].min(1)<=row)&(triangles[:,:,1].max(1)>row)]
        if not len(tri):continue
        xa,ya=tri[:,:,0],tri[:,:,1]
        xb,yb=np.roll(xa,1,axis=1),np.roll(ya,1,axis=1)
        keep=(ya>row)!=(yb>row)
        x=xa[keep]+(xb[keep]-xa[keep])*(row-ya[keep])/(yb[keep]-ya[keep])
        ab=np.ceil(x.reshape(-1,2)-x0-.5).astype(int)
        delta=np.zeros(mask.shape[1]+1,dtype=int)
        np.add.at(delta,ab.min(1),1)
        np.add.at(delta,ab.max(1),-1)
        mask[y]=delta.cumsum()[:-1]>0
    assert mask.sum()>4,(o.name,int(mask.sum()))
    return mask,(x0,y0,x1,y1)

def values(image,m):
    # Measure ink against immediately surrounding pixels at 1280 and
    # 320 px wide, the latter downsampled in display space.
    image=np.clip(image,0,1)
    def stats(luma,ink):
        border=np.logical_or.reduce([np.roll(ink,d,axis=a)
              for a in (0,1) for d in (-1,1)]) & ~ink
        assert np.any(ink) and np.any(border)
        fore=luma[ink]
        base=np.median(luma[border])
        return float(np.median(fore)-base),float((fore>base+.10).mean())
    y=image@np.array([.2126,.7152,.0722])
    full,ratio=stats(y,m)
    def small(a):return a.reshape(a.shape[0]//4,4,a.shape[1]//4,4).mean((1,3))
    phone=small(y)
    area=small(m)
    mobile,_=stats(phone,area>=min(.46,area.max()))
    return round(full,3),round(ratio,3),round(mobile,3)

def main(folder):
    scene=bpy.context.scene
    cam=scene.camera
    dg=bpy.context.evaluated_depsgraph_get()
    titles=[o for o in scene.objects if o.type=='FONT' and o.name.startswith('Text | ')]
    rows=[]
    def at(f):
        scene.frame_set(f)
        return np.array(cam.calc_matrix_camera(dg,x=W,y=H)@cam.matrix_world.inverted())
    for p in sorted(folder.glob('*.png')):
        f=int(p.stem)
        vp=at(f)
        raw=pixels(p)
        display=np.where(raw<.0031308,raw*12.92,1.055*np.maximum(raw,0)**(1/2.4)-.055)
        for o in titles:
            if o.hide_render or o.color[3]<.88:continue
            mask,(l,b,r,t)=face(o,vp,dg)
            a,q,small=values(display[b:t,l:r],mask)
            rows.append((f,o.name[7:],t-b-16,a,q,small))
    assert len(rows)>20
    print('Letter samples',len(rows),'on',len(set(r[0] for r in rows)),'frames.',flush=True)
    assert len(rows)>120 and all(q>.82 and full>.12 and mobile>.045
                                for _,_,_,full,q,mobile in rows),sorted(rows,key=lambda r:r[-1])[:4]
    for name in sorted(set(r[1] for r in rows)):
        group=[r for r in rows if r[1]==name]
        print('Letter minima',name,*(min(group,key=lambda x:x[i])[i] for i in range(2,6)),
              'at',min(group,key=lambda x:x[4]+x[5])[0],flush=True)
    # Simulate one precise editorial request in memory on the reopened survey.
    # Change both appearances via the shared font curve, render, and discard.
    f=1885
    vp=at(f)
    chosen=bpy.data.objects['Text | Fleet houseboat']
    assert not chosen.hide_render and chosen.color[3]>.88
    assert bpy.data.objects['Shade | Fleet houseboat'].data==chosen.data
    peers={o.name:o.data.body for o in titles if o!=chosen}
    _,(x0,y0,x1,y1)=face(chosen,vp,dg)
    before=pixels(folder/f'{f:05}.png')
    old=chosen.data.body
    assert old=='houseboat'
    chosen.data.body='boat'
    assert all(bpy.data.objects[n].data.body==v for n,v in peers.items())
    s=scene.render
    s.use_sequencer=False
    s.use_compositing=True
    s.image_settings.file_format='PNG'
    s.image_settings.color_mode='RGB'
    s.image_settings.color_depth='8'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    with TemporaryDirectory() as tmp:
        s.filepath=str(Path(tmp)/'change.png')
        bpy.ops.render.render(write_still=True)
        after=pixels(Path(s.filepath))
    chosen.data.body=old
    delta=np.abs(after-before).max(2)
    inside=int((delta[y0:y1,x0:x1]>.10).sum())
    delta[max(0,y0-12):y1+12,max(0,x0-12):x1+12]=0
    far=int((delta>.10).sum())
    print('Isolated type edit',inside,'changed pixels in the target,',far,'outside',flush=True)
    assert inside>=50 and far<15,(inside,far)
    assert chosen.data.body==old

if __name__=='__main__':
    main(Path(sys.argv[sys.argv.index('--')+1]))
