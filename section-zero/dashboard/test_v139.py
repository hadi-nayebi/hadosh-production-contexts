# v139 planted: chip vN behind disk storyboard vN = stale; equal/ahead = not
import json,pathlib,re
D=pathlib.Path(__file__).parent; src=(D/"collect.py").read_text()
assert "VERSION = 139" in src and "chip_stale" in src
def stale(chip,disk): return bool(disk and chip and max(disk)>max(chip))
assert stale([4],[4,5]) and not stale([5],[4,5]) and not stale([9],[2]) and not stale([],[3])
snap=json.loads((D/"snapshot.json").read_text())
if snap.get("collector_version",0)>=139:
    assert snap["beats"]["chip_stale"]==[], snap["beats"]["chip_stale"]
    chips={u["n"]:u["chips"] for u in snap["beats"]["units"]}
    assert any("v5 built 21:37" in c for c in chips[2]), chips[2]
    assert any("v2 score72" in c for c in chips[11]), chips[11]
print("test_v139 PASS")
