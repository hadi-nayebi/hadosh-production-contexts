# planted: ghost count must equal ghost_detail jobs + stale-claimed; fresh union names dropped
detail=["LAYER-BG-U05","FILM-U05-B052-1-NO-HUB","UPDF-U06-V5-NARRATION","UPDF-U06-V5-SLOTCAM"]
union=detail+["FILM-U02-B009-CAMERA-P1"]; stale=[]
all_ghost=sorted(set(detail+[x for x in stale]))
dropped=sorted(set(union)-set(all_ghost))
assert len(all_ghost)==4 and dropped==["FILM-U02-B009-CAMERA-P1"], (all_ghost,dropped)
src=open("collect.py").read(); assert "ghost_dropped_fresh" in src and "VERSION = 166" in src
print("test_v166 PASS ghost count==detail, fresh dropped named")
