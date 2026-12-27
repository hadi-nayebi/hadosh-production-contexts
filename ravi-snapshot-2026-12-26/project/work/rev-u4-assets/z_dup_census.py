# REV-U4-ASSETS: any kept/static object other than the Speed axis that sits at the hub (could read as a 2nd Z axis). cwd PROJ
import json,math
d=json.load(open('unit4-build/dump/dump-v3.json')); O={o['name']:o for o in d['objects']}
c=json.load(open('unit4-build/assets/u4-props-census.json'))['rows']
hub=(0.1,-0.58)
for n,o in O.items():
    x,y,z=o['world_loc']
    if math.hypot(x-hub[0],y-hub[1])<0.06:
        print(f"{n!r:45} {o['type']:6} grp={c[n]['group'][:40]:40} parent={o['parent']!r} vis={c[n].get('visible_frames')} first={c[n].get('first_visible')}")
