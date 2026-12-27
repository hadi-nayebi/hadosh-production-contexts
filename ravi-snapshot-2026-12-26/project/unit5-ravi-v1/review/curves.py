import bpy,sys,json
out=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene
J={'Print accent 00':(118,150,137),'Print example galleon':(622,650,639),'Print example cutter':(645,672,661),'Print example speedboat':(645,672,661),
'Distant | hearth':(1012,1050,1031),'Distant | hearth | heart':(1012,1050,1031),'Name • boatness':(2425,2460,2447),'Ending | ness':(2470,2512,2500),
'Root | kind':(2525,2570,2554),'Suffix | kind':(2555,2595,2580),'Root | dark':(2580,2625,2608),'Suffix | dark':(2605,2645,2629),'Root | boat':(2640,2680,2662),
'Tag | speedboat • porcelain':(400,440,417),'Tag | speedboat • lettering':(400,440,417),'Tag | speedboat • leader':(400,440,417),
'Tag | houseboat • porcelain':(450,490,467),'Tag | houseboat • lettering':(450,490,467),'Tag | houseboat • leader':(450,490,467),'Ending | ness#2':(2640,2680,2662)}
R={}
for key,(a,b,w) in J.items():
    name=key.split('#')[0]; o=bpy.data.objects.get(name)
    if not o: R[key]='missing';continue
    rows=[]
    for f in range(a,b+1):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg)
        mw=e.matrix_world; s=mw.to_scale()
        rows.append([f,float("%.6g"%s[0]),[round(x,4) for x in e.color],[round(x,4) for x in mw.translation],e.get('bloom',None) if hasattr(e,'get') else None, e.hide_render])
    R[key]={'word':w,'rows':rows}
json.dump(R,open(out,'w'))
