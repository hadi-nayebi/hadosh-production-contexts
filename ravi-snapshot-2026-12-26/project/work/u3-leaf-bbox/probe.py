"""U3-LEAF-BBOX probe: read-only SDNA inspection of v6 blend for shape keys on evaluated!=base meshes."""
import os, sys, json
HERE=os.path.dirname(os.path.abspath(__file__))
PROJ=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(PROJ,'unit3-build'))
import sdna_u3
BLEND=os.path.join(PROJ,'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend')
B=sdna_u3.open_blend(BLEND, os.path.join(HERE,'scratch'))
R=sdna_u3.Reader(B)
from collections import Counter
print('block codes KE:', sum(1 for b in B.blocks if b['code']==b'KE\0\0'))
for struct,field in [('Mesh','key'),('Key','block'),('Key','refkey'),('KeyBlock','name'),('KeyBlock','curval'),('KeyBlock','data'),('KeyBlock','totelem'),('Object','constraints'),('Object','adt'),('Mesh','adt'),('Key','adt')]:
    try: print(struct,field,R.f(struct,field))
    except Exception as e: print(struct,field,'MISSING',e)
names=['B002 | turning leaf 1','B002 | turning leaf 2','B002 | turning leaf 3','Dictionary | Left signatures','Dictionary | Left typeset leaf','Dictionary | Right signatures','Dictionary | Right typeset leaf','Direction | head']
for n in names:
    me=sdna_u3._mesh_at(R,n)
    kp=R.ptr_at(me,'Mesh','key')
    print('\n',n,'mesh.key ptr',kp,'code',R.code(kp))
    if kp and R.data(kp) is not None:
        key=R.data(kp)
        print('  Key name',R.name(key))
        for kb in R.listbase(key,'Key','block','KeyBlock'):
            nm=R.B.cstr(kb+R.f('KeyBlock','name')['off'])
            cur=R.scalar(kb,'KeyBlock','curval','f')
            tot=R.scalar(kb,'KeyBlock','totelem','i')
            dp=R.ptr_at(kb,'KeyBlock','data')
            print('   keyblock %-30r curval=%r totelem=%r data=%s'%(nm,cur,tot,dp))
            if dp and R.data(dp) is not None and tot>0:
                flat=R.B.rd(R.data(dp),'%df'%(3*tot))
                xs=flat[0::3]; ys=flat[1::3]; zs=flat[2::3]
                print('     data bbox x[%r,%r] y[%r,%r] z[%r,%r]'%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
