import pathlib, re
src=pathlib.Path(__file__).with_name("collect.py").read_text()
assert "VERSION = 155" in src
ns={"re":re}
for name in ["_adopted_mode","_dup_fm_keys","_freshest_updated"]:
    a=src.index(f"def {name}"); b=src.index("\ndef ",a+1); exec(src[a:b],ns)
# REJECT-first adoption (real 09:32 form) must yield ELEVATED, not None/SURGE
msgs=[{"kind":"strategy-adoption","at":"2026-12-14 09:32 EST","id":"hq-ack","body":"REJECT stale keep-SURGE dash-rec-0842; ADOPT teamwork-rec keep-ELEVATED/shift-to-ESC"}]
assert ns["_adopted_mode"](msgs,"2026-12-14 09:28")[1:]==("ELEVATED","hq-ack"), ns["_adopted_mode"](msgs,"2026-12-14 09:28")
msgs2=[{"kind":"strategy-adoption","at":"2026-12-14 08:32 EST","id":"x","body":"ADOPT reviews SURGE shift; REJECT keep-ELEVATED"}]
assert ns["_adopted_mode"](msgs2,"2026-12-14 08:29")[1]=="SURGE"
fm='id: LAYER-B040-4\nupdated: "2026-12-14 09:32 EST"\nstatus: done\nupdated: "2026-12-13 19:30 EST"\n'
assert ns["_dup_fm_keys"](fm)==["updated"]
assert ns["_freshest_updated"](fm)=="2026-12-14 09:32"  # stale duplicate last must not manufacture age
assert ns["_dup_fm_keys"]("id: X\nstatus: done\n")==[]
for tok in ["duplicate_fm_count","esc_overdue_now","projected_face_label","oldest_face_label","mins_now"]:
    assert tok in src, tok
print("test_v155 PASS")
