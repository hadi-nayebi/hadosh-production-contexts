"""Bridge the names on the two exposures with two moving porcelain tags."""
from fleet import *

def bridge(tips):
 sc.frame_set(501)
 for k,samples in spec['guide_tags'].items():
  # Recover the unit's original lettering, glaze, rim and their small depth offsets.
  face=ob('Tag | '+k+' • lettering')
  frame=face.matrix_world.normalized().inverted()
  root=empty('Callout | '+k,g='04 • Lettering')
  vec(root,'location',[(f,O+V(xyz)) for f,xyz in samples])
  root.scale=(.91,)*3
  con=root.constraints.new('COPY_ROTATION');con.target=sc.camera
  for part in ('lettering','porcelain','rim','leader'):
   child=ob('Tag | '+k+' • '+part)
   q=frame@child.matrix_world
   rgba=tuple(child.color[:3])+(1.,)
   solid(child,rgba)
   if part=='leader':
    # The shaft and its endpoints share world coordinates, independent of the card's scale.
    child.data=ob('Shaft | '+k).data;child.color=(.92,.45,.09,1.)
    child.parent=tips[k]
    rim=ob('Tag | '+k+' • rim')
    bounds=[(rim.matrix_basis@V(v)).x for v in rim.bound_box]
    edge=empty('Leader seat | '+k,g='04 • Lettering');edge.parent=root
    edge.location.x=(min(bounds) if k=='speedboat' else max(bounds))*.986
    assert .006 < abs(edge.location.x)<.03,(k,bounds)
    follow(child,edge);length(child,tips[k],edge)
    child.scale.x=child.scale.y=.000145
   else:
    child.parent=root;child.matrix_basis=q
   alpha(child,[(201,0),(217,1),(529,1),(544,0)])
   visible(child,[(202,543)])
 sc.frame_set(1)

def afterglow():
 # Let the incoming warm phosphor dissipate during the first push.
 w=sc.world;tree=w.node_tree;ns=tree.nodes;new=ns.new;link=tree.links.new
 tex=next(o for o in ns if o.type=='TEX_COORD')
 bg=next(o for o in ns if o.type=='BACKGROUND')
 base=bg.inputs[0].links[0].from_socket
 d=new('ShaderNodeVectorMath');d.operation='SUBTRACT';link(tex.outputs['Window'],d.inputs[0]);d.inputs[1].default_value=(.5,.5,0)
 scale=new('ShaderNodeVectorMath');scale.operation='MULTIPLY';link(d.outputs[0],scale.inputs[0]);scale.inputs[1].default_value=(16/9,1,0)
 r=new('ShaderNodeVectorMath');r.operation='LENGTH';link(scale.outputs[0],r.inputs[0])
 ramp=new('ShaderNodeValToRGB');link(r.outputs['Value'],ramp.inputs[0])
 c=ramp.color_ramp;c.elements[0].color=(1,.3,.02,1);c.elements[1].position=.24;c.elements[1].color=(0,0,0,1)
 for x,v in [(.015,(.8,.13,.01,1)),(.034,(.18,.04,.005,1)),(.07,(.04,.012,.0005,1)),(.13,(.006,.002,0,1))]:c.elements.new(x).color=v
 mix=new('ShaderNodeMixRGB');mix.blend_type='ADD';link(base,mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],bg.inputs[0])
 for f,v in [(1,1.),(11,.88),(26,0.)]:
  mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert('default_value',frame=f)
