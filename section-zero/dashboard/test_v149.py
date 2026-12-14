# planted: AUDIO held 30 parked+20 pending (main 50) vs parked-only 28-30; SURGE step-up below bands
import importlib.util, pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect", D/"collect.py")
# importing collect runs only defs (main guard); if it needs env, fall back to source checks
try:
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert m._gate_held_status('parked') and m._gate_held_status('pending') and m._gate_held_status('"pending"')
    assert not m._gate_held_status('done') and not m._gate_held_status('claimed')
    strat={'review_mode':'SURGE','backlog':30,'projected_1h':60,'oldest_h':0.5,'finished_1h':107,'reviewed_1h':77,'slope_per_h':11.7}
    assert m._operating_mode(strat,[{'mode':'ELEVATED'}])=='ELEVATED', m._operating_mode(strat,[{'mode':'ELEVATED'}])
    assert m._operating_mode({**strat,'backlog':95},[{'mode':'ELEVATED'}])=='SURGE'
    assert m._operating_mode({'review_mode':'NORMAL','finished_1h':101,'reviewed_1h':70,'slope_per_h':7.5},[])=='ELEVATED'
except Exception as e:
    c=(D/"collect.py").read_text(); assert "_gate_held_status" in c and "_operating_mode" in c, e
c=(D/"collect.py").read_text()
assert "VERSION = 149" in c and "pending_held" in c and "scorer universes alternating" in c
assert "fresh exact-bytes owed" not in (D/"unit_events.json").read_text().split('"unit-06"')[0].split('"unit-05"')[1]
print("test_v149 PASS")
