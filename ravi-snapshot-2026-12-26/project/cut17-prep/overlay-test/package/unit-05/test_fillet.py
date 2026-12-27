"""Read-only inspection of the saved Unit 5 close-up at every film frame.

blender --factory-startup -b -t 2 -Y FILM.blend --python-exit-code 1 \
  -P test_fillet.py -- REPORT.json

A sibling CSV records projected quantities. Use --legacy after REPORT.json
only for the old 24-chord negative control. That mode requires a reversal.
Coordinates are in Blender metres unless marked as workshop units or pixels.
Timing budgets are local editorial
choices. This test does not estimate human thresholds or audience response.
"""
import bpy, sys, csv, json
from pathlib import Path
import numpy as np

sc = bpy.context.scene
obj = sc.objects
args = sys.argv[sys.argv.index('--') + 1:]
target = Path(args[0])
legacy = '--legacy' in args
N = 24 if legacy else 32
names = 'canoe kayak longship coracle galleon carrack trireme runabout speedboat yacht hovercraft houseboat cutter'.split()
fps = sc.render.fps / sc.render.fps_base
assert (sc.render.resolution_x,sc.render.resolution_y,fps)==(1280,720,30)
# Metric registration inherited from the R4 workshop handoff. The other
# 13 positions are read from live pins in the preceding straight view.
origin = np.array([3.792702198,2.224240541,1.026971817])
u5 = .031
assert all('Arc | %s %d' % (k,N) in obj for k in names)
arc = [[obj['Arc | %s %d' % (k,j)] for j in range(N+1)] for k in names]
stem = [obj['Shaft | '+k] for k in names]
head = [obj['Head | '+k] for k in names]
pins = [obj['Pin | '+k] for k in names]
common = obj['Common run']
joint = obj['Local | joint' if legacy else 'Distant | hearth']
for o in [*head,*stem,common,*[ob for a in arc for ob in a]]:
    z = np.array([v.co.z for v in o.data.vertices])
    assert o.type=='MESH' and abs(z.min())<1e-5 and abs(z.max()-1)<1e-5, o.name
def vec(ob):
    return np.array(ob.matrix_world.col[2][:3])
def point(ob):
    return np.array(ob.matrix_world.translation)
def alpha(ob):
    return 0. if ob.hide_render else float(ob.color[3])
def norms(x):
    return np.linalg.norm(x,axis=-1)
def unit(x):
    return x / np.maximum(norms(x)[...,None],1e-15)
def dot(x,y):
    return np.sum(x*y,axis=-1)
def angle(x,y):
    return np.degrees(np.arctan2(norms(np.cross(x,y)),dot(x,y)))
def plane_angle(x,y):
    return np.degrees(np.arctan2(x[...,0]*y[...,1]-x[...,1]*y[...,0],dot(x,y)))
def proj(P):
    p=(P-C)@B
    return np.array([640.,360.]) + p[...,:2]*np.array([lens,-lens])/(-p[...,2,None])
def projdir(P,U):
    # Analytic projected direction, robust even for subpixel rod lengths.
    p=(P-C)@B
    v=U@B
    return unit((v[...,:2]-v[...,2,None]*p[...,:2]/p[...,2,None])*np.array([1.,-1.]))
def update(key,meas,limit=None,mask=None):
    data=np.asarray(meas,dtype=float)
    if mask is not None:
        data=np.where(mask,data,-np.inf)
    i=np.unravel_index(np.argmax(data),data.shape)
    v=float(data[i])
    if v==-np.inf:return
    assert np.isfinite(v), (key,t)
    k=names[i[0]] if data.ndim and data.shape[0]==13 else ''
    d={'value':v,'vessel':k,'frame':int(f),'unit_s':round(float(t),5)}
    if limit is not None:d['tolerance']=limit
    if key not in maxima or v>maxima[key]['value']:
        maxima[key]=d
    if limit is not None and v>limit:
        r=fail.setdefault(key,{'first_frame':int(f),'frames':0,'first_vessel':k})
        r['frames']+=1
        r['last_frame']=int(f)
maxima,fail,rows={},{},[]
sc.frame_set(1+round(49*fps))
far=point(stem[0])
forward=unit(origin-far)
base=np.array([point(o) for o in pins])
assert abs(norms(origin-far)/u5-33)<.001
assert np.all((dot(base-origin,forward)<0)==(np.arange(13)<7))
valid_arcs=0
full_frames=0
quiet_from,quiet_to=(55.30,61.23) if legacy else (56.27,61.50)
for f in range(1+round(51*fps),2+round(66.3*fps)):
    sc.frame_set(f)
    t=(f-1)/fps
    C=point(sc.camera)
    B=np.array(sc.camera.matrix_world)[:3,:3]
    lens=sc.camera.data.lens*1280/sc.camera.data.sensor_width
    P=np.array([point(o) for o in pins])
    H=np.array([point(o) for o in head])
    U=unit(np.array([vec(o) for o in head]))
    screen_axis=projdir(H,U)
    aa=np.degrees(np.arctan2(screen_axis[:,1],screen_axis[:,0]))
    update('fixed_tip_error_m',norms(P-base),3e-6)
    update('head_tip_line_error_m',norms(np.cross(P-H,U)),4e-6)
    update('minimum_head_opacity_loss',1-np.array([alpha(o) for o in head]),.01)
    row={'unit_s':t,'master_s':t+337.5,'f':f,'master_f':10125+f,
         'joint_alpha':alpha(joint),'joint_x':None,'joint_y':None,
         'tail_span_y_px':None,'tail_mean_x_px':None,'left_heads':int(np.sum(np.abs(aa)>90)),
         **{k+'_angle_deg':float(aa[i]) for i,k in enumerate(names)}}
    if alpha(joint)>0:
        row['joint_x'],row['joint_y']=proj(point(joint))
    rows.append(row)
    active=np.array([[alpha(o)>.001 for o in a] for a in arc])
    full=quiet_from<=t<=quiet_to
    if full:
        full_frames+=1
        update('incomplete_local_arcs',1-active.astype(float).mean(axis=1),0.)
        update('local_ray_error_deg',angle(P-origin,U),.1)
        update('fixed_local_dot_error_px',norms(proj(origin)-proj(point(joint))),.15)
        update('local_dot_coverage_loss',1.-alpha(joint),.01)
        update('wrong_local_directions',((screen_axis[:,0]<0)!=(np.arange(13)<7)).astype(float),0.)
    if not active.any():
        continue
    update('missing_branch',(~active.any(axis=1)).astype(float),0.)
    mask=active.all(axis=1)
    update('incomplete_rod_sets',(active.any(axis=1)&~mask).astype(float),0.)
    if not mask.any():continue
    valid_arcs+=int(mask.sum())
    xyz=np.array([[point(o) for o in a] for a in arc])
    V=np.array([[vec(o) for o in a] for a in arc])
    W=unit(V)
    end=xyz+V
    start=xyz[:,0]
    out=xyz[:,-1]
    d=proj(start)
    row['tail_span_y_px']=float(np.ptp(d[:,1]))
    row['tail_mean_x_px']=float(np.mean(d[:,0]))
    # The incoming line can be shared or still distinct. Use the live
    # line with the closest axis to the entry point when both are visible.
    G=unit(start-far)
    A=np.array([unit(vec(o)) for o in stem])
    common_dir=unit(vec(common))
    independent=np.array([alpha(o) for o in stem])>.001
    use_common=(alpha(common)>.001)&(~independent|(angle(common_dir,G)<angle(A,G)))
    I=np.where(use_common[:,None],common_dir,A)
    known=independent|use_common
    update('missing_incoming_run',(~known).astype(float),0.,mask)
    I=np.where(known[:,None],I,G)
    update('incoming_centerline_error_m',norms(np.cross(start-far,I)),1.2e-5,mask&known)
    update('head_outgoing_error_deg',angle(W[:,-1],U),.20,mask)
    update('outgoing_ray_miss_m',norms(np.cross(P-out,U)),5e-6,mask)
    update('largest_cap_spacing_units',norms(end[:,:-1]-xyz[:,1:])/u5,.003,mask[:,None])
    update('head_cap_spacing_units',norms(end[:,-1]-H)/u5,.003,mask)
    # An independent run joins its own curve. A shared line extends all
    # the way to the live corner and need not end at the first tangent point.
    ends=np.array([point(o)+vec(o) for o in stem])
    update('independent_cap_spacing_units',norms(ends-start)/u5,.003,mask&~use_common&independent)
    if full:
        update('common_visibility_loss',1-alpha(common),.01)
        update('entry_aim_at_workshop_zero_m',norms(np.cross(start-origin,I)),6e-6,mask)
        update('departure_aim_at_workshop_zero_m',norms(np.cross(out-origin,U)),6e-6,mask)
    # Extrapolate the two supporting rays to their closest approach.
    cross=np.cross(I,U)
    normal=unit(cross)
    sin=norms(cross)
    stable=mask&(sin>.015)
    separation=abs(dot(out-start,normal))
    update('intersection_line_miss_m',separation,4e-6,stable)
    signed=np.sum(np.cross(out-start,U)*normal,axis=1)/np.maximum(sin,1e-9)
    corner=start+I*signed[:,None]
    if full:
        update('corner_from_two_tangents_m',norms(corner-origin),1.8e-5,stable)
    if alpha(common)>.995:
        live=point(common)+vec(common)
        update('live_corner_departure_m',norms(np.cross(out-live,U)),8e-6,mask&use_common)
        update('live_corner_alignment_m',norms(corner-live),3e-5,stable&use_common)
        if alpha(joint)>.995:
            update('live_corner_projection_error_px',norms(proj(corner)-proj(point(joint))),.6,stable&use_common)
    # A circular arc's chord direction bisects the endpoint tangents. The
    # neighboring chord directions estimate each end tangent to second order.
    arcU=W[:,:N]
    first=unit(3*arcU[:,0]-arcU[:,1])
    last=unit(3*arcU[:,-1]-arcU[:,-2])
    update('entrance_tangent_deg',angle(first,I),1.15,mask)
    update('exit_tangent_deg',angle(last,U),1.15,mask)
    # Check all internal chord pairs in 3D and in the image. In near-edge-on
    # views ignore projected chords shorter than 0.08 pixel for the screen
    # sign test. Every rod still participates in the spatial check.
    turn_axis=np.cross(arcU[:,:-1],arcU[:,1:])
    delta=np.degrees(np.arctan2(dot(turn_axis,normal[:,None,:]),dot(arcU[:,:-1],arcU[:,1:])))
    update('reverse_3d_step_deg',np.maximum(-delta,0),.65,stable[:,None])
    update('reverse_3d_sum_deg',np.maximum(-delta-.05,0).sum(axis=1),1.5,stable)
    update('turn_out_of_plane_deg',np.degrees(np.arcsin(np.clip(abs(dot(arcU,normal[:,None,:])),0,1))),1.,stable[:,None])
    ax2=projdir(xyz[:,:N],arcU)
    sign=plane_angle(projdir(start,I),projdir(out,U))
    turn=plane_angle(ax2[:,:-1],ax2[:,1:])*np.sign(sign[:,None])
    length=norms(proj(end[:,:N])-proj(xyz[:,:N]))
    good=(length[:,:-1]>.08)&(length[:,1:]>.08)&(np.abs(sign[:,None])>1)&(np.abs(sign[:,None])<179.8)&stable[:,None]
    update('reverse_screen_step_deg',np.maximum(-turn,0),1.2,good)
    update('reverse_screen_sum_deg',np.where(good,np.maximum(-turn-.10,0),0).sum(axis=1),2.,stable)
    # Circle fit at internal joints. The midpoint of the two neighboring
    # cap ends cancels their equal-and-opposite small extensions.
    V0=.5*(end[:,:N-1]+xyz[:,1:N])
    D=V0-V0.mean(axis=1,keepdims=True)
    qx=dot(D,I[:,None,:]); qy=dot(D,np.cross(normal,I)[:,None,:])
    dist=qx*qx+qy*qy
    fit=stable&(angle(I,U)>12)&(norms(out-start)>.0005)
    if fit.any():
        coeff=np.stack([2*qx,2*qy,np.ones_like(qx)],axis=2)
        sol=(np.linalg.pinv(coeff[fit])@dist[fit,:,None])[:,:,0]
        radii=np.hypot(qx[fit]-sol[:,0,None],qy[fit]-sol[:,1,None])
        spread=np.zeros(13)
        spread[fit]=np.ptp(radii,axis=1)/u5
        update('circle_radial_spread_units',spread,.00055,fit)
with target.with_suffix('.csv').open('w',newline='') as out:
    writer=csv.DictWriter(out,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
def col(name):
    return np.array([r[name] for r in rows],dtype=float)
times=col('unit_s')
headings=np.column_stack([col(k+'_angle_deg') for k in names])
def phase(start,end):
    idx=np.where((times>=start)&(times<=end))[0]
    turns=np.abs(np.diff(np.unwrap(np.deg2rad(headings[idx]),axis=0),axis=0))*180/np.pi
    i,j=np.unravel_index(np.argmax(turns),turns.shape)
    swaps=np.nonzero(np.diff(col('left_heads')[idx]))[0]
    stamps=[(round(float(times[idx[s+1]]),5),int(col('left_heads')[idx[s+1]])) for s in swaps]
    theta=np.rad2deg(np.unwrap(np.deg2rad(headings[idx,j])))
    progress=(theta-theta[0])/(theta[-1]-theta[0])
    p10,p90=np.interp([.1,.9],np.maximum.accumulate(progress),times[idx])
    return dict(peak_vessel_middle_80_s=float(p90-p10),peak_vessel_middle_80_deg=float(.8*abs(theta[-1]-theta[0])),
                first_to_last_reversal_s=round(stamps[-1][0]-stamps[0][0],5) if stamps else 0,
                reversal_frames=stamps,peak_step_deg=float(turns[i,j]),vessel=names[j],
                peak_step_ends_s=float(times[idx[i+1]]),peak_deg_s=float(turns[i,j]*fps))
def interval(key,start,end,require_alpha=False):
    idx=(times>=start)&(times<=end)&np.isfinite(col(key))
    if require_alpha:idx&=col('joint_alpha')>=.5
    x=col(key)[idx];t=times[idx]
    p=(x-x[0])/(x[-1]-x[0])
    a,b=np.interp([.1,.9],np.maximum.accumulate(p),t)
    i=np.argmax(abs(np.diff(x)))
    return dict(start_s=float(t[0]),end_s=float(t[-1]),total_px=float(abs(x[-1]-x[0])),
                middle_80_s=float(b-a),lo_s=float(a),hi_s=float(b),
                peak_px_frame=float(abs(x[i+1]-x[i])),peak_px_s=float(fps*abs(x[i+1]-x[i])),
                peak_ends_s=float(t[i+1]))
timing=dict(entry=phase(51.5,quiet_from),exit=phase(quiet_to,66.2),
            amber=interval('joint_x',51.5,quiet_from,True),
            withdrawal=interval('joint_x',quiet_to,66.2,True))
assert full_frames>90 and valid_arcs>13*full_frames
# Review budgets set ahead of the new render. The older cut's camera
# projection packed its sign changes into 0.30 and 0.20 s, and the moving
# point into 0.73 s. Require twice the reversal windows, at least 50% more
# time for the point, and less than half the earlier peak angular steps.
limits={'entry_peak_deg_frame':8.,'exit_peak_deg_frame':8.,
        'entry_sign_span_min_s':1.,'exit_sign_span_min_s':1.,
        'joint_middle_80_min_s':1.1,'withdrawal_min_s':1.1}
for side in ('entry','exit'):
    counts=np.array([v for s,v in timing[side]['reversal_frames']])
    direction=1 if side=='entry' else -1
    if len(counts)==0 or np.any(direction*np.diff(counts)<=0) or counts[-1]!=(7 if side=='entry' else 0):
        fail[side+'_inconsistent_reversal_order']=counts.tolist()
    if timing[side]['peak_step_deg']>limits[side+'_peak_deg_frame']:
        fail[side+'_fast_head_turn']=timing[side]['peak_step_deg']
    if timing[side]['first_to_last_reversal_s']<limits[side+'_sign_span_min_s']:
        fail[side+'_compressed_reversals']=timing[side]['first_to_last_reversal_s']
if timing['withdrawal']['middle_80_s']<limits['withdrawal_min_s']:
    fail['compressed_withdrawal']=timing['withdrawal']['middle_80_s']
if not legacy:
    update('absent_amber',1-col('joint_alpha'),.005)
    update('separated_tails_px',np.nanmax(col('tail_span_y_px')),1.5)
    for a,b,sign in [(51.5,quiet_from,1.),(quiet_to,66.2,-1.)]:
        x=col('joint_x')[(times>=a)&(times<=b)]
        assert np.isfinite(x).all() and min(sign*np.diff(x))>-.04 and max(abs(np.diff(x)))<10
        assert np.ptp(x)>630 and min(x)>75 and max(x)<750
if timing['amber']['middle_80_s']<limits['joint_middle_80_min_s']:
    fail['compressed_amber_motion']=timing['amber']['middle_80_s']
report={'mode':'24-chord negative control' if legacy else '32-chord fillet',
        'sampled_frames':len(rows),'arc_vessel_frames':valid_arcs,
        'settled_frames':full_frames,'maxima':maxima,'timing':timing,'editorial_limits':limits,'failures':fail}
target.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if legacy:
    assert 'reverse_3d_step_deg' in fail and 'reverse_screen_step_deg' in fail
else:
    assert not fail,fail
