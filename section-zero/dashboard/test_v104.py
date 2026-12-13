# v104 planted: alias tokens beside count 0; stale pct example; trajectories order
import pathlib
t=(pathlib.Path(__file__).parent/"collect.py").read_text()
assert "build_done_not_landed_tokens" in t and "[b for b in _all_ids if b in build_done and b not in landed]" in t
assert "1311/1315 = 99.7" not in t.split("pct_note")[1][:200]
assert t.index("panel('trajectories'") < t.index("panel('swarms'")
assert "noncanonical (alias/folded" in t
print("test_v104 PASS")
