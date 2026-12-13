import json,pathlib
D=pathlib.Path(__file__).parent; s=json.loads((D/"snapshot.json").read_text())
assert s["collector_version"]>=86
# planted bad case would be: stamp >2m ahead must still flag; 1-2m ahead must not
# snapshot-level: no future flag with min_ago >= -2, no negative min_ago without flag
for k in ("last_from_noema","last_ask"):
    v=s["noema"][k]
    if v["future_stamp"]: assert v["min_ago"] is not None and v["min_ago"] < -2, v
    if v["min_ago"] is not None and v["min_ago"] < 0: assert v["future_stamp"], v
print("test_v86 ok", s["generated_hm"], s["noema"]["future_stamped_msgs"], s["noema"]["last_from_noema"])
