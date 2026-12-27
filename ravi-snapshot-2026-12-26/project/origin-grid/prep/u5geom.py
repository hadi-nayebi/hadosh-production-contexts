# Unit 5 geometry in the one FILM_FRAME (kit/film_frame.py; Hadi Dec 24, 2026
# 20:24 one coordinate system). FA-J33: this module used to build the frame
# from camera rotations (TURN = Unit4-end camera x plate3 camera^-1), which
# tilted every grid/axis/arrow 55.8 deg off world Z; FA-J2 re-framed the
# scene, and any rebuild from the old code would have reintroduced the tilt.
# Now: local data coords map to world by translation + scale only, axes are
# the film axes, and the fourth direction is the equal-angle d4 (FA-J3).
# No stage import: it resets the file.
import json, statistics, sys
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
from film_frame import FILM_X, FILM_Y, FILM_Z
P=Path('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project')
rd=lambda p: json.loads(Path(p).read_text())
plate4=rd(P/'plate4.json')
X,Y,Z,O=V(FILM_X),V(FILM_Y),V(FILM_Z),V((0,0,0))
AX=(X,Y,Z)                      # SIZE, HISTORY, SPEED == world axes, always
S=.031
E0=V((3.792702198,2.224240541,1.026971817))   # local hub O in world (FILM-FRAME-JOIN.json hub_local)
D4=V((-1,-1,1)).normalized()    # fourth direction, 54.74 deg from each axis (FA-J3)
back=D4                         # legacy name: FAR sits at -back*33 in local coords
def W(p): return E0+p*S         # local data coords -> world; no rotation, ever
names=['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft','houseboat','cutter','carrack','trireme']
tips={k:V(plate4['Map pin | '+k]['pos'])-V(plate4['Vector | '+k]['pos']) for k in names}
mean=sum(tips.values(),O.copy())/len(tips)
FAR=-back*33.                   # distant hub in local coords; W(FAR) is 1.023 u from E0
def median_len(origin_local): return statistics.median((t-origin_local).length for t in tips.values())*S
def fork_from_hearth(cam_pos, hearth_world):
    """Point on the FAR..O line that the hearth (drawn at screen depth .81) sits over."""
    a=W(FAR); b=W(O); u=(b-a); r=(hearth_world-cam_pos)
    # closest points between line a+u*s and ray cam+r*k
    w0=a-cam_pos; A=u.dot(u); B=u.dot(r); C=r.dot(r); D=u.dot(w0); E=r.dot(w0)
    den=A*C-B*B; s=(B*E-C*D)/den
    s=max(0.,min(1.,s)); return a+u*s, 1-s   # d: 1 = FAR, 0 = local O
