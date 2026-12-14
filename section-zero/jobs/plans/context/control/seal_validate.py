#!/usr/bin/env python3
"""Delivery-seal validator (v27, Hadi 2026-12-14 15:26 EST).

Validates a job seal line from front matter or a git commit message.
A job is incomplete until its delivery step is executed and sealed;
prepared/drafted/queued is not done.

Usage:
  seal_validate.py '<seal line>'        # exit 0 valid, 1 invalid
  seal_validate.py --file <job.md>      # find 'seal:' line in front matter
  seal_validate.py --selftest           # pass/fail examples
"""
import re, sys

SCHEMAS = {
    "message": {"answered": r"^[rt]-\d+(\.\d+)?$", "mailbox_file": r"^\S+$",
                "readback_union": r"^\d+$", "legacy_frozen": r"^\d+$"},
    "film":    {"validator_exit": r"^0$", "still": r"^\S+$",
                "player_checked": r"^\S+$"},
    "review":  {"verdict": r"^(pass|fail)$", "ok": r"^\d+$",
                "wrong": r"^\d+$", "flip_commit": r"^[0-9a-f]{7,40}$"},
    "pdf":     {"drive_id": r"^\S+$", "reached_hadi": r"^\S+$"},
}
BLOCKED = {"cause": r"^\S+$", "retry": r"^\S+$", "owed_age": r"^\S+$"}
PLACEHOLDER = re.compile(r"^<.*>$|^(todo|tbd|prepared|drafted|queued|pending)$", re.I)

def parse(line):
    line = line.strip()
    m = re.search(r"seal:\s*(.*)$", line)
    if not m:
        return None, ["no 'seal:' found"]
    rest = m.group(1).strip()
    fields, blocked = {}, False
    for tok in rest.split():
        if tok == "BLOCKED":
            blocked = True
        elif "=" in tok:
            k, v = tok.split("=", 1)
            fields[k] = v
        else:
            return None, [f"unparseable token: {tok!r}"]
    return (fields, blocked), []

def validate(line):
    parsed, errs = parse(line)
    if errs:
        return errs
    fields, blocked = parsed
    if blocked:
        schema, kind = BLOCKED, "BLOCKED"
    else:
        kind = fields.get("type", "")
        if kind not in SCHEMAS:
            return [f"type missing/unknown: {kind!r} (want {sorted(SCHEMAS)} or BLOCKED)"]
        schema = SCHEMAS[kind]
    for k, pat in schema.items():
        v = fields.get(k)
        if v is None or v == "":
            errs.append(f"{kind}: missing required field {k}")
        elif PLACEHOLDER.match(v):
            errs.append(f"{kind}: field {k} is placeholder/prepared-state: {v!r}")
        elif not re.match(pat, v):
            errs.append(f"{kind}: field {k}={v!r} fails schema {pat}")
    extra = set(fields) - set(schema) - {"type"}
    if extra:
        errs.append(f"{kind}: unknown fields {sorted(extra)}")
    return errs

SELFTEST = [
    # (line, should_pass)
    ("seal: type=message answered=r-616 mailbox_file=n-1573__noema-main__1797278000000.json readback_union=2290 legacy_frozen=2259", True),
    ("seal: type=film validator_exit=0 still=stills/u5-042.png player_checked=2026-12-14T15:40EST", True),
    ("seal: type=review verdict=pass ok=5 wrong=0 flip_commit=abc1234", True),
    ("seal: type=pdf drive_id=1ETBkFTyBxZJYauUiQEqULIlKZlMwLTBQ reached_hadi=2026-12-14T16:00EST", True),
    ("seal: BLOCKED cause=drive_daily_limit retry=next_drive_available_wake owed_age=1.2h", True),
    ("seal: type=message answered=r-616", False),                                  # prepared-not-posted
    ("seal: type=message answered=r-616 mailbox_file=prepared readback_union=2290 legacy_frozen=2259", False),
    ("seal: type=film validator_exit=1 still=x.png player_checked=15:40", False),  # validator failed
    ("seal: type=review verdict=pass ok=5 wrong=0", False),                        # no flip commit
    ("seal: BLOCKED cause=drive_limit", False),                                     # blocked without retry/age
    ("status: done-unreviewed", False),                                             # no seal at all
    ("seal: type=bookkeeping count=42", False),                                     # unknown type
]

def selftest():
    fails = 0
    for line, want in SELFTEST:
        errs = validate(line)
        got = not errs
        ok = got == want
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'} expect={'valid' if want else 'reject'} "
              f"got={'valid' if got else 'reject'} :: {line[:80]}"
              + (f"  [{'; '.join(errs)}]" if errs else ""))
    print(f"selftest: {len(SELFTEST)-fails}/{len(SELFTEST)} correct")
    return 1 if fails else 0

if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    if len(args) == 2 and args[0] == "--file":
        text = open(args[1]).read()
        m = re.search(r"^seal:.*$", text, re.M)
        if not m:
            print(f"REJECT {args[1]}: no seal line (job incomplete, zero credit)")
            sys.exit(1)
        line = m.group(0)
    elif len(args) == 1:
        line = args[0]
    else:
        print(__doc__); sys.exit(2)
    errs = validate(line)
    if errs:
        print("REJECT: " + "; ".join(errs)); sys.exit(1)
    print("VALID seal"); sys.exit(0)
