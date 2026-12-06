"""A stationary Blender CRT, photographed from a level camera on a dolly."""
from pathlib import Path
import ctypes
import subprocess
import numpy as np
import cv2 as cv
from void_scene import void,smooth,CENTER,WIDTH,HEIGHT
D=Path(__file__).resolve().parent
size=(WIDTH,HEIGHT)
def unit(a):return a/np.linalg.norm(a)
up=np.array([0.,1.,0.])
focal=1480.
def basis(forward):
    forward=unit(forward)
    right=unit(np.cross(up,forward))
    return np.array([right,np.cross(right,forward),forward])
start_eye=np.array([0.,2.,0.])
start_axes=basis(np.array([0.,-.308,1.]))
def ray(u,v):return np.array([(u-640)/focal,(v-360)/focal,1.])@start_axes
def ground(u,v):
    d=ray(u,v)
    return start_eye-d*start_eye[1]/d[1]
def proj(world,eye,axes):
    pts=(world-eye)@axes.T
    return np.column_stack([CENTER+focal*pts[:,:2]/np.maximum(pts[:,2:],.001),pts[:,2]])
# Floor coordinates are fixed for the entire shot. Local -Y faces left toward the tray.
anchor=ground(1515,717)
ahead=unit(np.array([-.87,0.,-.49]))
right=unit(np.cross(ahead,up))
local=np.array([right,-ahead,up])
width=.64
def world(v):return anchor+width*(v@local)
def camera(p):
    # Delay most travel until the turn has revealed the cabinet on the workbench.
    q=smooth(p,0.,.975)
    approach=glass_mid+ahead*.99
    end=glass_mid-ahead*.09
    eye=(1-q)**3*start_eye+3*(1-q)**2*q*(start_eye+np.array([.16,-.32,.12]))+3*(1-q)*q*q*approach+q**3*end
    direction=unit(glass_mid-eye) if np.dot(eye-glass_mid,ahead)>.015 else -ahead
    blend=smooth(p,.0,.64)
    forward=unit((1-blend)*start_axes[2]+blend*direction)
    return eye,basis(forward)
room=cv.imread(str(D/'room-extension.jpg'))
assert room is not None
m=np.load(D/'mesh.npz')
localverts=np.ascontiguousarray(m['vertices'],dtype='f4')
vertices=world(localverts)
tri=np.ascontiguousarray(m['triangles'],dtype=np.int32)
colors=np.ascontiguousarray(m['colors'],dtype=np.uint8)
norm=m['normals']@local
names=m['names'].astype(str)
glassmask=np.ascontiguousarray(np.array(['glass' in n.lower() for n in names],np.uint8)[m['part']])
glass_mid=world(m['glass'].mean(0))
lib=D/'raster.so'
if not lib.exists() or lib.stat().st_mtime<(D/'raster.cpp').stat().st_mtime:
    subprocess.run(['g++','-O3','-shared','-fPIC',str(D/'raster.cpp'),'-o',str(lib)],check=True)
draw=ctypes.CDLL(str(lib)).draw
def ptr(a):return ctypes.c_void_p(a.ctypes.data)
# Two planes meet along the far edge of the actual photographed tabletop.
# The CRT and its contact shadow use the ground plane throughout.
uv=np.float32([[0,0],[1280,0],[1280,720],[0,720]])
edge=np.float32([[0,400],[3380,809]])
# Refine the physical edge from the registered table corners.
import json
j=json.loads((D/'world.json').read_text())
def native_uv(x):
    d=np.array(x)-j['eye']
    return [640+j['f']*np.dot(d,j['right'])/np.dot(d,j['view']),247.14605-j['f']*np.dot(d,j['up'])/np.dot(d,j['view'])]
corners=np.array([native_uv(pt) for pt in [[-8,2.35,0],[8.5,2.35,0],[8.5,-7.5,0],[-8,-7.5,0]]])
# The far edge visible across the right wing is the back-to-front sloping left boundary of this quad.
edges=list(zip(corners,np.roll(corners,-1,axis=0)))
def edge_height(line,x):
    a,b=line
    return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
edges=[e for e in edges if min(e[0][0],e[1][0])<=1600<=max(e[0][0],e[1][0])]
edge=min(edges,key=lambda e:edge_height(e,1600))
line=np.array([ground(x,edge_height(edge,x)) for x in [0,2000]])
walln=unit(np.cross(up,line[1]-line[0]))
K=np.array([[focal,0,640],[0,focal,360],[0,0,1.]])
def plane_h(eye,axes,normal,point):
    d=normal@(point-start_eye)
    return K@axes@(np.eye(3)+np.outer(start_eye-eye,normal)/d)@start_axes.T@np.linalg.inv(K)
pixel_x=np.arange(WIDTH)[None,:]
pixel_y=np.arange(HEIGHT)[:,None]
def frame(tabletop_image,progress):
    p=float(progress)
    if p<=0:return tabletop_image.copy()
    eye,axes=camera(p)
    dist=np.dot(eye-glass_mid,ahead)
    if dist<.15:return void(p,CENTER)
    ground_h=plane_h(eye,axes,up,anchor)
    wall_h=plane_h(eye,axes,walln,line[0])
    pano=room.copy();pano[:720,:1280]=tabletop_image
    pano[shadow_slice]=np.uint8(pano[shadow_slice]*shade)
    stage=cv.warpPerspective(pano,wall_h,size,borderMode=cv.BORDER_REPLICATE)
    surface=cv.warpPerspective(pano,ground_h,size,borderMode=cv.BORDER_REPLICATE)
    # Project the infinite join as a homogeneous line. A far endpoint can
    # pass behind the eye while the top of the room is still visible.
    points=(line-eye)@axes.T@K.T
    edge_screen=np.cross(points[0],points[1])
    test=K@axes@(anchor-eye)
    polarity=np.sign(edge_screen@test)
    below=polarity*(edge_screen[0]*pixel_x+edge_screen[1]*pixel_y+edge_screen[2])>=0
    stage[below]=surface[below]
    pr=np.ascontiguousarray(proj(vertices,eye,axes))
    view=eye-vertices;view/=np.linalg.norm(view,axis=1)[:,None]
    light=unit(np.array([-.5,.86,-.41]))
    half=view+light;half/=np.linalg.norm(half,axis=1)[:,None]
    value=np.ascontiguousarray(.69+.33*np.maximum(0,norm@light)+.095*np.maximum(0,np.sum(norm*half,axis=1))**18)
    portal=np.zeros((HEIGHT,WIDTH),np.uint8);depth=np.full(portal.shape,1e8,np.float32)
    draw(WIDTH,HEIGHT,len(tri),*[ptr(q) for q in [pr,tri,colors,value,localverts,glassmask,stage,portal,depth]])
    if np.any(portal):
        center=proj(glass_mid[None],eye,axes)[0,:2]
        inside=void(p,center)
        alpha=cv.GaussianBlur(portal.astype('f4'),(3,3),.48)*(1-.45*(1-smooth(p,.45,.80)))
        alpha=alpha.astype("f4");stage=cv.blendLinear(stage,inside,1-alpha,alpha)
    return stage
def contact(x0,x1,y0,y1,strength,blur):
    poly=world(np.array([[x0,y0,0],[x1,y0,0],[x1,y1,0],[x0,y1,0]]))
    shadow=np.zeros(room.shape[:2],np.uint8)
    cv.fillConvexPoly(shadow,np.rint(proj(poly,start_eye,start_axes)[:,:2]).astype(np.int32),255,cv.LINE_AA)
    return 1-strength*cv.GaussianBlur(shadow,(0,0),blur).astype('f4')/255
def extent(key):
    parts=[i for i,n in enumerate(names) if key in n.lower()]
    v=m['vertices'][tri[np.isin(m['part'],parts)].flatten()]
    return v.min(0),v.max(0)
fullshade=np.ones(room.shape[:2],np.float32)
for key in ['chassis','keyboard body']:
    lo,hi=extent(key)
    for blur,amp in [(9,.22),(2,.25)]:
        fullshade*=contact(lo[0],hi[0],lo[1],hi[1],amp,blur)
iy,ix=np.where(fullshade<.9999)
shadow_slice=np.s_[iy.min():iy.max()+1,ix.min():ix.max()+1]
shade=fullshade[shadow_slice][:,:,None]
