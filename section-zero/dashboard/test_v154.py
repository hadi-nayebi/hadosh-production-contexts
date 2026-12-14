import pathlib, re
src=pathlib.Path(__file__).with_name("collect.py").read_text()
assert "VERSION = 154" in src
ns={"re":re}
for name in ["_requests_parse","_adopted_mode"]:
    a=src.index(f"def {name}"); b=src.index("\ndef ",a+1); exec(src[a:b],ns)
r=ns["_requests_parse"]("- R-A · x · 100% (done proof)\n- R-B · approved 100% by Hadi · in progress\n- R-C · 90% (x)","- R-D · done\n### R-E · OPEN\nWhat")
assert r["open"]==["R-B","R-C","R-E"],r
assert r["done"]==["R-A","R-D"] and r["done_unmoved"]==["R-A"],r
msgs=[{"kind":"strategy-adoption","at":"2026-12-14 08:20 EST","id":"old","body":"ADOPT keep ELEVATED"},
      {"kind":"strategy-adoption","at":"2026-12-14 08:32 EST","id":"hq-ack","body":"ADOPT reviews SURGE shift; REJECT keep-ELEVATED"}]
assert ns["_adopted_mode"](msgs,"2026-12-14 08:29")[1:]==("SURGE","hq-ack")
assert ns["_adopted_mode"](msgs,"2026-12-14 09:00") is None
assert "_GH_STALE_SERVED" in src and "head_read_stale_s" in src and "not current" in src
print("test_v154 PASS")
