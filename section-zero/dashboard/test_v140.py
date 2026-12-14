import json,pathlib,re
D=pathlib.Path(__file__).parent; src=(D/"collect.py").read_text()
assert "VERSION = 140" in src and "focus['requests']" in src
t="## OPEN\n- R-A x\n- R-B y\n## DONE\n- R-C z\n"
assert re.findall(r"^- (R-[A-Z0-9-]+)",t.split("## OPEN")[-1].split("## DONE")[0],re.M)==["R-A","R-B"]
snap=json.loads((D/"snapshot.json").read_text())
if snap.get("collector_version",0)>=140:
    assert snap["focus"]["areas"][0]["id"]=="F0", snap["focus"]["areas"]
    assert "R-TLDR-FOCUS" in snap["focus"]["requests"]["open"]
print("test_v140 PASS")
