"""Dump the proven label-choice B values (Picture-03-labelchoice.blend) for transplant into v3."""
import bpy, json, sys
out = sys.argv[sys.argv.index('--')+1]; D = {}
for o in bpy.data.objects:
    n = o.name
    if n.startswith('Word | '):
        D[n] = dict(dloc=list(o.delta_location))
        ink = [c for c in o.children if c.type == 'FONT'][0]
        D[n]['ink'] = dict(name=ink.name, scale=list(ink.scale), body=ink.data.body, font=ink.data.font.name, space=ink.data.space_character)
    elif n.startswith(('Glaze | ', 'Rim | ')):
        D[n] = dict(verts=[list(v.co) for v in o.data.vertices])
    elif n in ('Tag | SIZE', 'Tag | EARLIER', 'Tag | RECENT'):
        D[n] = dict(dscale=list(o.delta_scale))
    elif n == 'Ink | smaller':
        D[n] = dict(dscale=list(o.delta_scale), body=o.data.body, font=o.data.font.name, space=o.data.space_character, shear=o.data.shear)
json.dump(D, open(out, 'w'))
print('DUMPED', len(D))
