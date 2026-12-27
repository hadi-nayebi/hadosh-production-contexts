"""chat_scan verbatim-body gate (SYS-CLERK-FULL-BODIES, Dec 26 2026).

Cause: the 04:00 clerk saved shortened snippets into chat-rows.json, so
promise/ask detection and the auditor VOICE scan judged snippets. The db
query now carries length(body) and md5(left(body,300)); convert() refuses
by name any row whose saved body is not exactly that verbatim text.
Run from OPS: python3 test_chat_scan.py
"""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_scan  # noqa: E402


def md5(s):
    return hashlib.md5(s.encode()).hexdigest()


def row(body, en="message.assistant", t="2026-12-26T04:00:00"):
    return {"t": t, "en": en,
            "b": body[:300], "blen": len(body), "bmd5": md5(body[:300])}


PASS = []
FAIL = []


def ok(name, cond):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name)


def refuses(name, rows, needle):
    try:
        chat_scan.convert(rows)
    except Exception as e:  # refusal must be by name, not a crash
        ok(name, needle in str(e))
        if needle not in str(e):
            print("   refused with:", e)
    else:
        ok(name, False)
        print("   was accepted")


def main():
    # Honest rows pass, promise past the old snippet cut survives.
    body = "x" * 240 + " I'll send chunk 5 by 5:30." + "y" * 60
    out = chat_scan.convert([row(body)])
    ok("honest 300-char body passes, promise past char 240 kept",
       "by 5:30" in out[0]["text"] and len(out[0]["text"]) == 300)
    ok("short honest body passes",
       chat_scan.convert([row("short")])[0]["text"] == "short")
    ok("empty body passes",
       chat_scan.convert([row("")])[0]["text"] == "")
    ok("null body passes as empty",
       chat_scan.convert([{"t": "2026-12-26T04:00:00", "en": "message.user",
                           "b": None, "blen": None, "bmd5": None}]
                         )[0]["text"] == "")
    ok("voice presentation classified",
       chat_scan.convert([row("Voice note", en="delta.presentation")]
                         )[0]["kind"] == "voice")

    # The live known-bad: snippet saved instead of the full body.
    r = row(body)
    r["b"] = body[:90]
    refuses("snippet (90 of 300 chars) refused by name", [r], "verbatim")
    r = row(body)
    r["b"] = "summary: " + body[:292]  # paraphrase, same length
    refuses("same-length paraphrase refused by name", [r], "verbatim")
    r = row("hello world")
    del r["blen"], r["bmd5"]  # pre-fix row shape, unverifiable
    refuses("row without blen/bmd5 refused by name", [r], "blen")
    r = row("hello")
    r["b"] = "hello world, more than the source"
    refuses("body longer than source refused", [r], "verbatim")
    r = row("z" * 301)
    r["b"] = "z" * 301
    r["bmd5"] = md5("z" * 301)
    refuses("301-char body refused (only chat_scan truncates)", [r],
            "verbatim")

    # Hostile shapes refuse by name, never crash unnamed / pass.
    for name, mutate, needle in [
            ("blen bool", lambda r: r.update(blen=True), "blen"),
            ("blen float", lambda r: r.update(blen=5.0), "blen"),
            ("blen str", lambda r: r.update(blen="5"), "blen"),
            ("blen negative", lambda r: r.update(blen=-1), "blen"),
            ("blen huge", lambda r: r.update(blen=10 ** 400), "verbatim"),
            ("bmd5 missing", lambda r: r.pop("bmd5"), "bmd5"),
            ("bmd5 int", lambda r: r.update(bmd5=7), "bmd5"),
            ("bmd5 empty", lambda r: r.update(bmd5=""), "verbatim"),
            ("b int", lambda r: r.update(b=7), "body"),
            ("b list", lambda r: r.update(b=["hello"]), "body"),
            ("b missing", lambda r: r.pop("b"), "body"),
            ("unknown en", lambda r: r.update(en="message.system"), "en"),
            ("en missing", lambda r: r.pop("en"), "en"),
            ("t missing", lambda r: r.pop("t"), "t"),
            ("row not dict", None, "row"),
    ]:
        if mutate is None:
            refuses(name + " refused by name", ["hello"], needle)
        else:
            r = row("hello")
            mutate(r)
            refuses(name + " refused by name", [r], needle)

    # main(): a refused rows file writes nothing, exits nonzero by name.
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(chat_scan.__file__, os.path.join(td, "chat_scan.py"))
        sentinel = os.path.join(td, "chat-scan.json")
        with open(sentinel, "w") as f:
            f.write("SENTINEL")
        bad = row(body)
        bad["b"] = body[:90]
        rows_path = os.path.join(td, "rows.json")
        with open(rows_path, "w") as f:
            json.dump({"rows": [bad]}, f)
        p = subprocess.run([sys.executable, os.path.join(td, "chat_scan.py"),
                            rows_path], capture_output=True, text=True)
        ok("main refuses snippet rc!=0, chat-scan.json untouched",
           p.returncode != 0 and "verbatim" in (p.stdout + p.stderr)
           and open(sentinel).read() == "SENTINEL")
        with open(rows_path, "w") as f:
            json.dump({"rows": [row(body)]}, f)
        p = subprocess.run([sys.executable, os.path.join(td, "chat_scan.py"),
                            rows_path], capture_output=True, text=True)
        ok("main accepts honest rows rc0",
           p.returncode == 0
           and "by 5:30" in open(sentinel).read())

    # Known-bad catalogue over the row check (worker_build rule).
    try:
        import known_bad_shapes as kbs
    except ImportError:
        ok("known_bad_shapes importable", False)
    else:
        def check(r):
            try:
                chat_scan.convert([copy.deepcopy(r)])
                return True
            except Exception:
                return False
        base = row("hello world, I'll send it by 5:30")
        try:
            rep = kbs.assert_all_fail(
                check, base,
                allow_surviving={
                    ("set_equality_both_ways", "<root> extra entry invented"):
                        "db rows may carry extra columns; convert reads "
                        "t/en/b/blen/bmd5 only",
                },
                # single-row input: no list/evidence/span/matrix field
                allow_not_applicable=[
                    "declared_evidence_skipped", "duplicate_keep_last",
                    "one_side_only", "identity_swap_count_preserving",
                    "boundary_and_span", "malformed_mixed_entries",
                    "timestamp_value", "matrix_improper", "wrong_container",
                    "extent_vs_origin"])
            ok("known-bad catalogue: all binding mutants killed", True)
            print("catalogue mutants:",
                  sum(v["mutants"] for v in rep.values()))
        except AssertionError as e:
            ok("known-bad catalogue: all binding mutants killed", False)
            print("catalogue:", e)

    print(f"{len(PASS)} PASS, {len(FAIL)} FAIL {FAIL}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
