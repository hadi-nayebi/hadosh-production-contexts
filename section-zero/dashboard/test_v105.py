import pathlib
t=(pathlib.Path(__file__).parent/"collect.py").read_text()
assert t.index("panel('trajectories'") < t.index("panel('lanes'") < t.index("panel('flow'") < t.index("panel('swarms'")
print("test_v105 PASS")
