"""U3-GATE-SPEC test: window derivation + gate selftest (reference passes,
known-bads fail). Run: python3 unit3-build/test_gate_u3_gen.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate_u3_gen as G  # noqa: E402

cfg = G.config()
assert cfg["window"] == (104, 4084), cfg["window"]   # appear 98 + ALPHA_IN 6, leave 4108 - exit 24
assert cfg["hub"] == [0.1, -0.58, 0.1442], cfg["hub"]
assert len(cfg["boats"]) == 12, cfg["boats"]
assert cfg["desk_words"].get("decision") == "omit"
print("config ok: window", cfg["window"], "hub", cfg["hub"], "boats", len(cfg["boats"]))
sys.exit(G.selftest())
