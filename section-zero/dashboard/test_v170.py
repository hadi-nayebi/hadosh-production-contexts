import pathlib, datetime
src=pathlib.Path(__file__).with_name("collect.py").read_text()
ns={"re":__import__("re")}
for name in ["_esc_depth2","_chip_bare_future"]:
    start=src.index(f"def {name}"); end=src.index("\ndef ",start+1); exec(src[start:end],ns)
assert ns["_esc_depth2"]("ESC-CLAIMED-PASTDL-ESC-ALARM-R-658")
assert not ns["_esc_depth2"]("ESC-ALARM-R-658")
assert not ns["_esc_depth2"]("ESC-CLAIMED-PASTDL-ROW-1")
now=datetime.datetime(2026,12,14,22,44)
assert ns["_chip_bare_future"](["narration built 23:15 sha x"],now)==["23:15"]
assert ns["_chip_bare_future"](["narration built 12-13 23:15 sha x"],now)==[]
assert ns["_chip_bare_future"](["built 17:44"],now)==[]
print("test_v170 PASS")
