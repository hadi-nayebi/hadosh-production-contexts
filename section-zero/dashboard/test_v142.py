import importlib.util, datetime, zoneinfo
spec=importlib.util.spec_from_file_location("collect","/home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard/collect.py")
# importing collect runs module-level only (main guarded?) - check
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
assert m._lane_origin(8,52)=='active', "learning doing rows must not read quiet"
assert m._lane_origin(0,52)=='quiet'
assert m._lane_origin(0,None)=='silent'
TZ=zoneinfo.ZoneInfo("America/New_York"); now=datetime.datetime(2026,12,13,23,37,tzinfo=TZ)
b=m._strategy_band({'t':'2026-12-13 23:01','review_mode':'SURGE','backlog':125},[{'t':'2026-12-13 23:01','review_mode':'SURGE','backlog':125}],now)
assert b['mode']=='SURGE' and b['age_min']==36 and b['stale'] is True, b
assert m._strategy_band(None,[],now)['stale'] is True
assert 'AUDIO-BASE-100' in m._gate_red_why([{'gate':'AUDIO-BASE-100','blocking':117}],423)
assert m._gate_red_why([{'gate':'X','blocking':5}],30)==''
print("test_v142 PASS")
