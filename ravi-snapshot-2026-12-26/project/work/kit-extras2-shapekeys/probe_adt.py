import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); PROJ=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0,os.path.join(PROJ,'unit3-build')); import sdna_u3
BLEND=os.path.join(PROJ,'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend')
R=sdna_u3.Reader(sdna_u3.open_blend(BLEND,os.path.join(HERE,'scratch')))
for f in ('action','drivers','nla_tracks','tmpact'):
    try: print('AnimData',f,R.f('AnimData',f))
    except Exception as e: print('AnimData',f,'MISSING')
for nm in ('B002 | turning leaf 1','Dictionary | Left typeset leaf'):
    me=sdna_u3._mesh_at(R,nm); key=R.data(R.ptr_at(me,'Mesh','key'))
    adtp=R.ptr_at(key,'Key','adt'); print(nm,'adt ptr',adtp)
    if adtp and R.data(adtp):
        adt=R.data(adtp)
        actp=R.B.ptr(adt+R.f('AnimData','action')['off'])
        print(' action ptr',actp,'name',R.name(R.data(actp)) if actp and R.data(actp) else None)
        print(' drivers',len(list(R.listbase(adt,'AnimData','drivers','FCurve'))))
        try:
            tracks=list(R.listbase(adt,'AnimData','nla_tracks','NlaTrack')); print(' nla_tracks',len(tracks))
            for t in tracks:
                for st in R.listbase(t,'NlaTrack','strips','NlaStrip'):
                    ap=R.ptr_at(st,'NlaStrip','act')
                    print('  strip action',R.name(R.data(ap)) if ap and R.data(ap) else None)
        except Exception as e: print(' nla err',e)
