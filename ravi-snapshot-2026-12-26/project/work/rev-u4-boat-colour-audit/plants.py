import os, sys
from collections import Counter
PROJ=os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ,"work/u4-boat-colour-audit"))
import audit as A
def try_classify(name, used):
    try:
        return str(A.classify(name, used))
    except SystemExit as e:
        return "REFUSED: "+str(e)[:90]
plants=[
 ("Map | canoes | edge (plural)", try_classify("Map | canoes | edge", True)),
 ("Map | canoe | edge.001", try_classify("Map | canoe | edge.001", True)),
 ("Map | canoe | edge#2", try_classify("Map | canoe | edge#2", True)),
 ("Map|canoe|edge (no spaces)", try_classify("Map|canoe|edge", True)),
 ("map_canoe_edge (underscore)", try_classify("map_canoe_edge", True)),
 ("Map | canoe | hull (extra role)", try_classify("Map | canoe | hull", True)),
 ("Map | canoe | edge | glowXYZ", try_classify("Map | canoe | edge | glowXYZ", True)),
 ("Map | canoe | tablet | glow", try_classify("Map | canoe | tablet | glow", True)),
 ("fleet lower bullet hex, boat-used", try_classify("fleet \u2022 #107377", True)),
 ("Fleet - #107377 dash, boat-used", try_classify("Fleet - #107377", True)),
 ("Fleet bullet short hex, boat-used", try_classify("Fleet \u2022 #10737", True)),
 ("Vector | speedboat shaft, boat-used", try_classify("Vector | speedboat shaft", True)),
 ("Atelier celadon, not boat-used", try_classify("Atelier \u2022 Deep celadon", False)),
]
for n,r in plants: print(n,"=>",r)
# judge plants
print("tablet per-boat colour #00615D =>", A.frame_state("tablet","#00615D"),
      A.judge_material("tablet",Counter({A.frame_state("tablet","#00615D"):10}))[0])
print("tablet near-cream #F5E7C8 =>", A.frame_state("tablet","#F5E7C8"))
print("edge near-teal #00595C =>", A.frame_state("edge","#00595C"))
print("edge time navy #132B39 =>", A.frame_state("edge","#132B39"))
print("ink off by one #231A13 =>", A.frame_state("ink","#231A13"))
# beat majority plants
print("beat discussed focus 51% majority-set =>", A.judge_beat(["houseboat"],{"houseboat"}))
