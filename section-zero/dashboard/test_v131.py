# v131 planted: commits-by-branch is a mutable pointer (TTL240); last_push never older than head
import pathlib, datetime
D=pathlib.Path(__file__).parent; s=(D/"collect.py").read_text()
assert "VERSION = 131" in s and "'/commits?sha=muse/' in path_k" in s and "max(pushes + [t])" in s
NOW=datetime.datetime(2026,12,13,15,59); head=NOW-datetime.timedelta(minutes=47); stale=[NOW-datetime.timedelta(minutes=120)]
assert round((NOW-max(stale+[head])).total_seconds()/60)==47
assert round((NOW-max([]+[head])).total_seconds()/60)==47
print("test_v131 PASS")
