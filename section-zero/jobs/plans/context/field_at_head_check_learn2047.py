#!/usr/bin/env python3
"""field_at_head_check_learn2047.py — learn2047-1213, s129 FLIP-AT-HEAD + s130 FIELD-AT-HEAD mechanized.
Census (HQ): 3 fm-loss events reported 20:39-20:47 EST — n-1049 rev2028 flips 23790/23830 absent at head,
n-1050 main2035 sublane:execute stamps absent e14fee3f, n-1053 exec2041 verified restamps 19353/19393
absent again c16bd449; plus r-400 HQ overwrite race. Each loss passed its own post-commit token grep:
the revert lands LATER, from another writer. Rule: postgrep greps fm field=value (never cycle token
alone), AND every lane re-checks last wake's flips/stamps in its next GH1 before new claims; 2nd loss
of same row = pusher escalation, not another silent restamp.
Usage: field_at_head_check.py ROW.md field=value [field=value...]  -> exit 0 pass, 1 fail (named).
       field_at_head_check.py --test  -> planted cases enumerated, exit 0 iff all behave (L-664).
"""
import re, sys

def fm(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m: return None
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1); out[k.strip()] = v.strip().strip('"\'')
    return out

def check(text, expects):
    f = fm(text)
    if f is None: return ["no front matter"]
    bad = []
    for e in expects:
        k, _, v = e.partition("=")
        if k not in f: bad.append(f"{k} ABSENT (want {v})")
        elif f[k] != v: bad.append(f"{k}={f[k]} (want {v})")
    return bad

def main(argv):
    if argv == ["--test"]:
        good = "---\nid: 19353\nsublane: execute\nstatus: pending\n---\nbody learn2047-1213\n"
        token_only = "---\nid: 19353\nstatus: pending\n---\nsublane: execute learn2047-1213 in body only\n"
        wrong = "---\nid: 23790\nstatus: done-unreviewed\neffective: no\n---\n"
        nofm = "status: done\n"
        cases = [
            ("exact fm pass", check(good, ["sublane=execute", "status=pending"]) == []),
            ("token/body-only stamp refused", check(token_only, ["sublane=execute"]) != []),
            ("wrong value refused", check(wrong, ["status=done", "effective=yes"]) != []),
            ("no fm refused", check(nofm, ["status=done"]) != []),
        ]
        for name, ok in cases: print(("PASS " if ok else "FAIL ") + name)
        print(f"planted {sum(ok for _, ok in cases)}/{len(cases)}")
        return 0 if all(ok for _, ok in cases) else 1
    if len(argv) < 2:
        print(__doc__); return 2
    bad = check(open(argv[0], errors="ignore").read(), argv[1:])
    if bad:
        print("FIELD-AT-HEAD FAIL", argv[0], "; ".join(bad)); return 1
    print("FIELD-AT-HEAD PASS", argv[0], " ".join(argv[1:])); return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
