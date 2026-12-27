"""U5-C1-DRAFT: in-memory prune of the families U5-GEN-INPUTS marks replace:* (never saved).
21532 baked grid pieces (collections 'Origin grid','Common grid') -> one linked grid asset per hub;
242 dash/landed-axis rods (collections 'Grammar dashes','Grammar landed axes', not 'Glow run') -> GN dashes.
They are not build inputs, so the reference dump keeps only the 754 build objects (inventory.log sum).
Rule copied from work/u5-gen-inputs/inventory.py lines 16-17. Run as the first -P script; the dump scripts follow.
"""
import bpy, json, os, sys
REPL = ('Origin grid', 'Common grid', 'Grammar dashes', 'Grammar landed axes')
def coll(o):
    c = o.users_collection
    return c[0].name if c else ''
rm = [o for o in bpy.data.objects if coll(o) in REPL and not o.name.startswith('Glow run')]
n0 = len(bpy.data.objects)
bpy.data.batch_remove(rm)
n1 = len(bpy.data.objects)
print('U5PRUNE removed', len(rm), 'kept', n1, 'of', n0)
assert n0 == 22528 and len(rm) == 21774 and n1 == 754, (n0, len(rm), n1)
