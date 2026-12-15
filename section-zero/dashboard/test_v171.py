import pathlib, datetime
src=pathlib.Path(__file__).with_name("collect.py").read_text()
ns={"datetime":datetime}
for name in ["_focus_age","_main_status"]:
    start=src.index(f"def {name}"); end=src.index("\ndef ",start+1); exec(src[start:end],ns)
tz=datetime.timezone(datetime.timedelta(hours=-5))
now=datetime.datetime(2026,12,14,23,44,tzinfo=tz)
assert ns["_focus_age"]("2026-12-14 14:30 EST",now)==(554,True)
assert ns["_focus_age"]("2026-12-14 23:30 EST",now)==(14,False)
assert ns["_focus_age"](None,now)==(None,True)
assert ns["_main_status"](0,1)=="active"   # planted: 23:33 main msg, 0 ack-kind
assert ns["_main_status"](0,90)=="hq silent"
assert ns["_main_status"](2,90)=="active"
assert ns["_main_status"](0,None)=="hq silent"
print("test_v171 PASS")
import re as _re
assert _re.findall(r'^#{2,3} (F\d) — (.+)$',"## F0 — MULTI-DAY PLAN FIRST\n### F1 — PDF layer",_re.M)==[("F0","MULTI-DAY PLAN FIRST"),("F1","PDF layer")]
print("test_v171 F0 PASS")
