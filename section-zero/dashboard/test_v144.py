import importlib.util, datetime, zoneinfo
spec=importlib.util.spec_from_file_location("collect","/home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard/collect.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
TZ=zoneinfo.ZoneInfo("America/New_York"); now=datetime.datetime(2026,12,14,0,27,tzinfo=TZ)
assert m._future_stamp(now+datetime.timedelta(minutes=1),now) is False
assert m._future_stamp(now+datetime.timedelta(minutes=3),now) is True
assert m._future_stamp(now-datetime.timedelta(minutes=5),now) is False
print("test_v144 PASS")
