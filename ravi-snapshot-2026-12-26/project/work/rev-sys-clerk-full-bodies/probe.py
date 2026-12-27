"""Reviewer plants for SYS-CLERK-FULL-BODIES. In-memory / temp copies only."""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import chat_scan

def md5(s): return hashlib.md5(s.encode()).hexdigest()
def row(body, en="message.assistant", t="2026-12-26T04:00:00"):
    return {"t": t, "en": en, "b": body[:300], "blen": len(body), "bmd5": md5(body[:300])}

results = []
def plant(name, rows, expect):
    """expect: 'pass' or substring the refusal must name."""
    try:
        out = chat_scan.convert(copy.deepcopy(rows))
        got = "pass"
    except Exception as e:
        got = f"{type(e).__name__}: {e}"
    ok = (got == "pass") if expect == "pass" else (expect in got)
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + " -> " + got[:110])

# honest shapes the builder did not plant
plant("unicode >300 (emoji+CJK) honest", [row("🎬" * 150 + "字" * 200)], "pass")
plant("user row honest", [row("please fix it", en="message.user")], "pass")
plant("widget bubble skipped", [row("[[hatch_widget:x]]")], "pass")
plant("blen exactly 300", [row("a" * 300)], "pass")
plant("blen 301 body cut at 300", [row("a" * 301)], "pass")
# hostile row shapes
r = row("hello"); r["en"] = ["message.assistant"]; plant("en list unhashable", [r], "en")
r = row("hello"); r["en"] = {"x": 1}; plant("en dict unhashable", [r], "en")
r = row("hello"); r["bmd5"] = r["bmd5"].upper(); plant("bmd5 uppercase", [r], "verbatim")
r = row("hello"); r["blen"] = 300; plant("blen inflated, short body", [r], "verbatim")
r = row("x" * 400); r["b"] = "x" * 299; r["bmd5"] = md5("x" * 299)
plant("299 of 300, md5 recomputed for 299", [r], "verbatim")
r = row("hello"); r["t"] = "2026-12-26T04:00:00-05:00"; plant("t with offset", [r], "t")
r = row("hello"); r["t"] = "2026-13-26T04:00:00"; plant("t month 13", [r], "t")
r = row("hello"); r["b"] = None; plant("b null, blen/bmd5 present", [r], "body")
plant("rows is a string", "hello", "row")
plant("second row snippet (first honest)", [row("fine"), {**row("y" * 400), "b": "y" * 50}], "verbatim")
# known limits, recorded not counted as plants
r = row("z" * 400); r["b"] = "z" * 90; r["blen"] = 90; r["bmd5"] = md5("z" * 90)
print("LIMIT forgery (snippet + recomputed blen/bmd5) ->",
      "pass" if chat_scan.convert([r]) else "refused")
try:
    chat_scan.convert([{**row("hello"), "b": "\ud800hello", "blen": 6}])
    print("LIMIT lone surrogate -> pass")
except Exception as e:
    print("LIMIT lone surrogate ->", type(e).__name__, str(e)[:60])

# main() top-level shapes, on a temp copy; sentinel must survive any refusal
shapes = [("empty object {}", {}), ("result empty", {"result": {}}),
          ("rows null", {"rows": None}), ("result int", {"result": 5}),
          ("rows dict", {"rows": {}}), ("top string", "hello"),
          ("top int", 5), ("rows empty list", {"rows": []}),
          ("honest wrapped", {"result": {"rows": [row("hi")]}}),
          ("honest bare list", [row("hi")])]
with tempfile.TemporaryDirectory() as td:
    shutil.copy(os.path.join(OPS, "chat_scan.py"), os.path.join(td, "chat_scan.py"))
    for name, payload in shapes:
        sentinel = os.path.join(td, "chat-scan.json")
        open(sentinel, "w").write("SENTINEL")
        pth = os.path.join(td, "rows.json")
        json.dump(payload, open(pth, "w"))
        p = subprocess.run([sys.executable, os.path.join(td, "chat_scan.py"), pth],
                           capture_output=True, text=True)
        after = open(sentinel).read()
        print(f"MAIN {name}: rc={p.returncode} sentinel={'kept' if after=='SENTINEL' else 'OVERWRITTEN '+after[:40]!r} "
              f"out={(p.stdout+p.stderr).strip()[:90]!r}")
    # live rows file (04:14 pre-fix shape) through the temp copy
    sentinel = os.path.join(td, "chat-scan.json"); open(sentinel, "w").write("SENTINEL")
    live = os.path.join(OPS, "roles/state/chat-rows.json")
    p = subprocess.run([sys.executable, os.path.join(td, "chat_scan.py"), live],
                       capture_output=True, text=True)
    print(f"MAIN live chat-rows.json: rc={p.returncode} sentinel="
          f"{'kept' if open(sentinel).read()=='SENTINEL' else 'OVERWRITTEN'} "
          f"out={(p.stdout+p.stderr).strip()[:110]!r}")

print(f"plants {sum(results)}/{len(results)} PASS")
