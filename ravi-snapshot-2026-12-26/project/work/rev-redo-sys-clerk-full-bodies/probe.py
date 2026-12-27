#!/usr/bin/env python3
"""REV-REDO-SYS-CLERK-FULL-BODIES own container plants.

Temp copy of live OPS/chat_scan.py (inode-checked, never hardlink),
sentinel chat-scan.json beside the copy. Refusals must be rc1, named
'rows container', no traceback, sentinel untouched. Honest containers
rc0. Malformed-JSON/missing-file recorded separately (fails closed?).
"""
import json, os, shutil, subprocess, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
live_rows = json.load(open(os.path.join(OPS, "roles/state/chat-rows.json")))
row = live_rows["rows"][0]

REFUSE = [
    ("case-variant Rows", {"Rows": []}),
    ("case-variant RESULT", {"RESULT": {"rows": []}}),
    ("double-nested result", {"result": {"result": {"rows": []}}}),
    ("rows is string", {"rows": "abc"}),
    ("rows is int", {"rows": 123}),
    ("result is list", {"result": []}),
    ("result rows is object", {"result": {"rows": {}}}),
    ("result is bool", {"result": True}),
    ("top-level float", 3.5),
    ("honest rows + empty result (result judged)",
     {"rows": [row], "result": {}}),
    ("rows list of non-dict", {"rows": [5]}),
]
ACCEPT = [
    ("rows + sibling meta", {"rows": [row], "meta": 1}),
    ("wrapped + sibling count", {"result": {"rows": [row], "count": 1}}),
    ("live chat-rows verbatim", live_rows),
]

fails = []
with tempfile.TemporaryDirectory() as td:
    dst = os.path.join(td, "chat_scan.py")
    shutil.copyfile(os.path.join(OPS, "chat_scan.py"), dst)
    assert os.stat(dst).st_ino != os.stat(
        os.path.join(OPS, "chat_scan.py")).st_ino, "hardlink!"
    sentinel = os.path.join(td, "chat-scan.json")
    rows_path = os.path.join(td, "rows.json")

    def run(payload=None, raw=None, path=None):
        with open(sentinel, "w") as f:
            f.write("SENTINEL")
        if path is None:
            with open(rows_path, "w") as f:
                f.write(raw if raw is not None else json.dumps(payload))
            path = rows_path
        p = subprocess.run([sys.executable, dst, path],
                           capture_output=True, text=True)
        return p, open(sentinel).read()

    for name, payload in REFUSE:
        p, kept = run(payload)
        ok = (p.returncode == 1 and kept == "SENTINEL"
              and "Traceback" not in p.stderr
              and ("rows container" in p.stderr or "chat row" in p.stderr))
        print(("PASS" if ok else "FAIL"), "refuse", name,
              "rc", p.returncode, p.stderr.strip()[:90])
        if not ok:
            fails.append(name)
    for name, payload in ACCEPT:
        p, kept = run(payload)
        ok = p.returncode == 0 and kept != "SENTINEL"
        print(("PASS" if ok else "FAIL"), "accept", name,
              "rc", p.returncode, p.stdout.strip()[:90])
        if not ok:
            fails.append(name)
    # Recorded separately: unnamed but must fail closed, write nothing.
    for name, kw in [("malformed JSON", {"raw": "{rows:"}),
                     ("empty file", {"raw": ""}),
                     ("missing file", {"path": os.path.join(td, "nope.json")})]:
        p, kept = run(**kw)
        ok = p.returncode != 0 and kept == "SENTINEL"
        print(("PASS" if ok else "FAIL"), "fail-closed", name,
              "rc", p.returncode,
              "traceback" if "Traceback" in p.stderr else "named")
        if not ok:
            fails.append(name)

print("ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
