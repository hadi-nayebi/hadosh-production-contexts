#!/usr/bin/env python3
"""Delivery-seal validator (v27, learn1527-1214). A job is incomplete until
its delivery step is executed and sealed; prepared/drafted/queued = not done.
Usage: seal_validator.py <file>  |  seal_validator.py --selftest
Seal line: seal: type=message answered=<r-id> mailbox_file=<id> readback_union=<n> legacy_frozen=<count>
           seal: type=film validator_exit=0 still=<path> player_checked=<t>
           seal: type=review verdict=<pass|fail> ok=<n> wrong=<n> flip_commit=<sha>
           seal: type=pdf drive_id=<id> reached_hadi=<t>
           seal: BLOCKED cause=<exact> retry=<when> owed_age=<t>
Exit 0 = sealed (or honestly BLOCKED with cause/retry/age); exit 1 = refuse credit."""
import re, sys
REQ = {
 "message": ["answered","mailbox_file","readback_union","legacy_frozen"],
 "film": ["validator_exit","still","player_checked"],
 "review": ["verdict","ok","wrong","flip_commit"],
 "pdf": ["drive_id","reached_hadi"],
}
BAD = {"", "none", "None", "prepared", "drafted", "queued", "owed", "unseen", "tbd", "TBD"}
def check(text):
    m = re.search(r"(?m)^seal:\s*(.+)$", text)
    if not m: return False, "no seal line: prepared is not done, zero credit"
    fields = dict(re.findall(r"(\w+)=(\S+)", m.group(1)))
    if "BLOCKED" in m.group(1):
        miss = [k for k in ("cause","retry","owed_age") if fields.get(k) in BAD or k not in fields]
        return (not miss), ("BLOCKED seal complete: visible, aged, zero credit" if not miss
                             else f"BLOCKED seal missing {miss}")
    t = fields.get("type")
    if t not in REQ: return False, f"unknown/missing seal type={t}"
    miss = [k for k in REQ[t] if k not in fields or fields[k] in BAD]
    if miss: return False, f"type={t} seal missing/placeholder {miss}: delivery not executed"
    if t == "film" and fields["validator_exit"] != "0":
        return False, "film seal validator_exit != 0"
    if t == "review" and fields["verdict"] not in ("pass","fail"):
        return False, "review seal verdict must be pass|fail"
    return True, f"type={t} seal complete"
def selftest():
    cases = [
      ("message complete passes", "seal: type=message answered=r-620 mailbox_file=n-1600 readback_union=2310 legacy_frozen=2259", True),
      ("message prepared refused", "seal: type=message answered=r-620 mailbox_file=none readback_union=unseen legacy_frozen=2259", False),
      ("blocked complete passes-as-blocked", "seal: BLOCKED cause=Drive_limit retry=next_wake owed_age=50m", True),
      ("blocked no retry refused", "seal: BLOCKED cause=Drive_limit owed_age=50m", False),
      ("film validator fail refused", "seal: type=film validator_exit=1 still=x.png player_checked=15:30", False),
      ("film complete passes", "seal: type=film validator_exit=0 still=x.png player_checked=15:30", True),
      ("review no flip refused", "seal: type=review verdict=pass ok=5 wrong=0", False),
      ("pdf complete passes", "seal: type=pdf drive_id=abc reached_hadi=15:40", True),
      ("no seal refused", "done-unreviewed, report prepared", False),
    ]
    ok = True
    for name, text, want in cases:
        got, why = check(text); good = got == want; ok &= good
        print(("PASS" if good else "FAIL"), name, "-", why)
    print("ALL PASS" if ok else "FAILURES"); return 0 if ok else 1
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest": raise SystemExit(selftest())
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    good, why = check(text); print(("SEALED " if good else "REFUSED ") + why)
    raise SystemExit(0 if good else 1)
