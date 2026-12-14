import importlib.util,pathlib,datetime
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
# v161 planted case 1: stamp written 150s after collect start, panel reads it after the stamp
# (snapshot840: 193.8s collect, branch_sync at13:45 future=true age0 ok=true) -> not future, age>=0
start=c.NOW; stamp=start+datetime.timedelta(seconds=150); read=stamp+datetime.timedelta(seconds=30)
age,future=c._branch_sync_timing(stamp,read)
assert future is False and age>=0,(age,future)
assert (start-stamp).total_seconds() < -120  # old collect-start comparison flagged this exact case
# v161 planted case 2: stamp genuinely 300s ahead of read time -> future
age2,future2=c._branch_sync_timing(read+datetime.timedelta(seconds=300),read)
assert future2 is True,(age2,future2)
print("test_v161 PASS")
