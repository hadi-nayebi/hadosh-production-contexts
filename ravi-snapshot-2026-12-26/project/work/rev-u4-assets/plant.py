# REV-U4-ASSETS unseen-spelling plants into check_u4_assets.problems (in-memory census copies only). cwd PROJ
import copy,sys,os
sys.path.insert(0,'unit4-build'); sys.path.insert(0,'kit')
import check_u4_assets as K, blend_census
E=K.expected(); base=blend_census.census(K.LIB); assert not K.problems(base,E)
for n,par in [('arrowhead.016',None),('Grid \u2022 divisions.001',None),('Spindle | inlay.001','B036 | Speed axis'),('Vector|canoe',None)]:
    c=copy.deepcopy(base); c['objects'].append(n); c['object_parents'].append(dict(name=n,parent=par,parent_library=None))
    print(repr(n),'->',K.problems(c,E) or 'ACCEPTED')
