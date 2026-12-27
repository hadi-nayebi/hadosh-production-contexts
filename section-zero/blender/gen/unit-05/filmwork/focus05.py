"""The glow carried over from the terminal."""
from fleet import *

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
