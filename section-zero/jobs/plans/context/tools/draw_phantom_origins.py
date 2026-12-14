#!/usr/bin/env python3
"""Redraw shared/ref/phantom_origins.png (Gemini V4 §4.1, Hadi 2026-12-14): labels never overlap arrows;
panel A = up close, boat runs straight through each phantom origin; panel B = zoomed out across token space,
the same path reads CURVED because each phantom origin opens a new set of dimensions. Geometry sketch, not a style."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT='/home/hatch/workspace/section-zero/polish/plans/shared/ref/phantom_origins.png'
fig,(a,b)=plt.subplots(1,2,figsize=(15,7.2),dpi=100)
cols=['#3b8fb0','#5fa86a','#8e66b0']
def fan(ax,o,base,col,n=5,spread=1.1,L=0.9):
    for k in range(n):
        t=base+np.linspace(-spread,spread,n)[k]
        ax.annotate('',xy=(o[0]+L*np.cos(t),o[1]+L*np.sin(t)),xytext=o,arrowprops=dict(arrowstyle='-|>',color=col,lw=1.8))
# A: up close, straight
a.set_title('A. Up close (inside each pocket): boat is one straight direction',fontsize=12)
P=[(0,0),(2.5,0.75),(5,1.5),(7.5,2.25)]
a.annotate('',xy=(9.4,2.82),xytext=(0,0),arrowprops=dict(arrowstyle='-|>',color='#c07a2a',lw=4))
for ax_ in [(0.9,0),(0,0.9),(-0.45,-0.45)]: a.annotate('',xy=ax_,xytext=(0,0),arrowprops=dict(arrowstyle='-|>',color='#777',lw=2))
for i,o in enumerate(P[1:]):
    a.plot(*o,'o',mfc='white',mec='k',ms=8); fan(a,o,1.85,cols[i],spread=0.9,L=0.8)
    a.text(o[0]+0.25,o[1]-0.55,f'phantom origin {i+1}',fontsize=11,ha='left',va='top',bbox=dict(fc='white',ec='none',alpha=.9))
a.text(-0.2,-1.0,'true origin\n(shared by every direction)',fontsize=11,ha='left',va='top')
a.text(9.6,2.6,'boat: one straight direction',fontsize=11,ha='left',va='center',bbox=dict(fc='white',ec='none',alpha=.9))
a.set_xlim(-1.2,13.6); a.set_ylim(-2.4,4.6); a.set_aspect('equal'); a.axis('off')
# B: zoomed out, reads curved
b.set_title('B. Zoomed out across token space: the same path reads curved',fontsize=12)
t=np.linspace(0,1,200); x=9*t; y=3.2*np.sin(t*np.pi*0.85)+0.6*t
b.plot(x,y,color='#c07a2a',lw=4); b.annotate('',xy=(x[-1],y[-1]),xytext=(x[-5],y[-5]),arrowprops=dict(arrowstyle='-|>',color='#c07a2a',lw=4))
b.plot(0,0,'o',mfc='white',mec='k',ms=8); b.text(0.1,-0.5,'true origin',fontsize=11,va='top')
for i,ti in enumerate([0.3,0.58,0.84]):
    j=int(ti*199); o=(x[j],y[j]); b.plot(*o,'o',mfc='white',mec='k',ms=8)
    d=np.arctan2(y[j+1]-y[j-1],x[j+1]-x[j-1]); fan(b,o,d+1.57,cols[i],n=4,spread=0.6,L=0.7)
    b.plot([o[0]-1.2*np.cos(d),o[0]+1.2*np.cos(d)],[o[1]-1.2*np.sin(d),o[1]+1.2*np.sin(d)],'--',color='#444',lw=1)
    b.text(o[0],o[1]-0.8,f'pocket {i+1}: straight here',fontsize=10,ha='center',va='top',bbox=dict(fc='white',ec='none',alpha=.9))
b.set_xlim(-1,10.2); b.set_ylim(-2.4,4.6); b.set_aspect('equal'); b.axis('off')
fig.suptitle('Phantom origins: reference geometry (not a style)',fontsize=15)
fig.text(0.5,0.02,'Only three perpendicular axes fit around the true origin, so phantom origins are placed further along the path, each spreading its family apart (B088.2–B088.5).\n'
 'Riding inside any pocket, boat is straight (dashed tangents). Seen from far out, across about fifty dimensions on screen, the path reads curved. That bend belongs to the picture; the direction itself stays straight (B088.6).',ha='center',fontsize=10.5)
plt.savefig(OUT,bbox_inches='tight'); print(OUT)
