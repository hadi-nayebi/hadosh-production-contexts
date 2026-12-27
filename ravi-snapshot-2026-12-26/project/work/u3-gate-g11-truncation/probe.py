"""U3-GATE-G11-TRUNCATION probe: G11 message completeness, before vs after.

Reads the stored gate --json outputs of the GEN C4 run (frames 2189-2948)
taken before and after the fix. Asserts the before message named only 6
of 19 failing pairs, the after message names all 19 failing + 5 flagged
pairs with counts, and the structured g11 / other rows / flags are
byte-identical (message-only change).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
b = json.load(open(os.path.join(HERE, "gate-c04-before.json")))
a = json.load(open(os.path.join(HERE, "gate-c04-after.json")))


def g11msg(d):
    return [r["msg"] for r in d["rows"] if r["code"] == "G11"][0]


bm, am = g11msg(b), g11msg(a)
print("before: structured failing %d flagged %d, pairs named in message %d"
      % (len(b["g11"]["failing"]), len(b["g11"]["flagged"]), bm.count(" vs ")))
print("after:  structured failing %d flagged %d, pairs named in message %d"
      % (len(a["g11"]["failing"]), len(a["g11"]["flagged"]), am.count(" vs ")))
assert bm.count(" vs ") == 6 and len(b["g11"]["failing"]) == 19
assert "FAIL 19 failing pairs: " in am
assert "moving-clearance flags 5: " in am
for e in a["g11"]["failing"] + a["g11"]["flagged"]:
    assert "%s vs %s" % (e["card"], e["point"]) in am, e
assert "settled -2.4 px at f2584" in am  # the pair truncation hid
assert a["g11"] == b["g11"], "structured g11 changed"
assert a["flags"] == b["flags"], "flags changed"
assert [r for r in a["rows"] if r["code"] != "G11"] == \
       [r for r in b["rows"] if r["code"] != "G11"], "other rows changed"
print("structured g11, flags, other rows identical before/after")
print("ALL PASS")
