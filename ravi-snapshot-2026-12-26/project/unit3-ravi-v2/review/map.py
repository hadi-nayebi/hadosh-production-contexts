import json
A=json.load(open('/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v1/logs/assemble.json'))
def o2out(f):
    n=0
    for _,a,b,k,c in A['runs']:
        if k=='hold':
            n+=c; continue
        if a<=f<=b: return n+(f-a)+1
        n+=b-a+1
    return None
