import importlib.util, datetime, zoneinfo
spec=importlib.util.spec_from_file_location("collect","/home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard/collect.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
TZ=zoneinfo.ZoneInfo("America/New_York"); now=datetime.datetime(2026,12,13,23,58,tzinfo=TZ)
b=m._strategy_band({'t':'2026-12-13 23:38','review_mode':'SURGE','backlog':101},[],now)
assert b['age_min']==20 and b['stale'] is True, b
b2=m._strategy_band({'t':'2026-12-13 23:50','review_mode':'SURGE','backlog':90},[],now)
assert b2['stale'] is False, b2
print("test_v143 PASS")
