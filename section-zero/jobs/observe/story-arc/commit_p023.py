import sys, base64
sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.github-pat/bin")
import gh
R="/repos/hadi-nayebi/hadosh-production-contexts"; BR="muse/sz-plans"
loc="/home/hatch/workspace/section-zero/polish/plans/"
files=sys.argv[2:]; msg=sys.argv[1]
st,b=gh.call("GET",f"{R}/branches/{BR}"); head=b["commit"]["sha"]; tree=b["commit"]["commit"]["tree"]["sha"]
ents=[]
for rel in files:
    st,bl=gh.call("POST",f"{R}/git/blobs",{"content":base64.b64encode(open(loc+rel,"rb").read()).decode(),"encoding":"base64"}); assert st==201,bl
    ents.append({"path":"section-zero/muse-polish/plans/"+rel,"mode":"100644","type":"blob","sha":bl["sha"]})
st,nt=gh.call("POST",f"{R}/git/trees",{"base_tree":tree,"tree":ents}); assert st==201,nt
st,c=gh.call("POST",f"{R}/git/commits",{"message":msg,"tree":nt["sha"],"parents":[head]}); assert st==201,c
st,r=gh.call("PATCH",f"{R}/git/refs/heads/{BR}",{"sha":c["sha"],"force":False}); print("ref",st,c["sha"])
