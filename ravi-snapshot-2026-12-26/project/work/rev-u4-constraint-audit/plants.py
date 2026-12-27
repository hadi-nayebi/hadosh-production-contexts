import importlib.util
spec=importlib.util.spec_from_file_location('audit','work/u4-constraint-audit/audit.py'); a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
names={"Anchor","Card","Cam","Rig"}
def o(name,typ="MESH",drawn=100,cons=()): return {"name":name,"type":typ,"drawn":drawn,"constraints":list(cons)}
plants=[
 ("lowercase-camera-type",o("Cam",typ="camera",cons=[["DAMPED_TRACK","c","Anchor",1.0,False]])),
 ("muted-zero",o("Card",cons=[["COPY_LOCATION","c","Anchor",0.0,True]])),
 ("camera-muted",o("Cam",typ="CAMERA",cons=[["DAMPED_TRACK","c","Anchor",1.0,True]])),
 ("influence-neg-tiny",o("Card",cons=[["COPY_LOCATION","c","Anchor",-1e-9,False]])),
 ("influence-int-1",o("Card",cons=[["COPY_LOCATION","c","Anchor",1,False]])),
 ("target-empty-string",o("Card",cons=[["COPY_LOCATION","c","",1.0,False]])),
 ("target-self",o("Card",cons=[["COPY_LOCATION","c","Card",1.0,False]])),
 ("extra-field-record",o("Card",cons=[["COPY_LOCATION","c","Anchor",1.0,False,"x"]])),
 ("constraints-tuple",{**o("Card"),"constraints":(["COPY_LOCATION","c","Anchor",1.0,False],)}),
 ("drawn-missing-neg1-muted",o("Card",drawn=-1,cons=[["COPY_LOCATION","c","Anchor",1.0,True]])),
 ("armature-no-target",o("Rig",typ="EMPTY",cons=[["ARMATURE","c",None,1.0,False]])),
 ("camera-solver-no-target",o("Card",cons=[["CAMERA_SOLVER","c",None,1.0,False]])),
 ("follow-track-no-target",o("Card",cons=[["FOLLOW_TRACK","c",None,1.0,False]])),
 ("transform-cache-target",o("Card",cons=[["TRANSFORM_CACHE","c","Anchor",1.0,False]])),
 ("type-trailing-space",o("Card",cons=[["COPY_LOCATION ","c","Anchor",1.0,False]])),
 ("mute-int-0",o("Card",cons=[["COPY_LOCATION","c","Anchor",1.0,0]])),
 ("worst-of-two",o("Card",cons=[["STRETCH_TO","c","Anchor",1.0,False],["COPY_LOCATION","d",None,1.0,False]])),
]
for label,own in plants:
    print(label,'class',a.classify(own),'verdict',a.judge_owner(own,names)[0])
print('syn pivot',bool(a.SYN.search('B037 | Pivot')),'syn floorboard',bool(a.SYN.search('Oiled floorboard')))
