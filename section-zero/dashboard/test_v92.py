# v92 planted: FLAGS negation must not close a flag
import json,pathlib
D=pathlib.Path(__file__).parent; s=(D/"collect.py").read_text(); assert "VERSION = 92" in s
assert "not closed" in s and "stays open" in s
def closes(last):
    last=last.lower()
    return 'closed' in last and 'not closed' not in last and 'never closed' not in last and 'stays open' not in last
assert not closes(" moved 23:36 delta +1 — check 23:30 not closed on a flapping number, stays open")
assert closes(" terminal fix-myself 17:16: — CLOSED (row done)")
snap=json.loads((D/"snapshot.json").read_text())
row=[r for r in snap["flags"]["rows"] if r["id"]=="dash-flag-20261212-2248-2"][0]
# after the v92 collect this row is open again unless FLAGS.md itself closed it
if "stays open" in row["status"]:
    assert row["closed"] is False and row["state"]=="open", row
print("test_v92 ok")
