#!/usr/bin/env python3
"""SYS-DASHBOARD-ATOMIC-PNG: latest.png is replaced only by a completed
atomic write (temp file in the same folder + os.replace rename).

Enumeration (claim_proof): write success, writer raises mid-write, empty
write, rename failure, SIGKILL mid-write, stale-temp cleanup, faulty stamp
(completed faulty render replaces, marked), fresh fault card (render failure
never stamps the previous picture), and main() end to end with a fake render
(success replaces; render raising replaces with a fresh fault card).
Every failure shape leaves a whole picture: the previous one byte-identical,
or a complete marked fault card -- never a partial or missing latest.png.
"""
import os, signal, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dashboard as D

ok = True


def chk(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok = ok and bool(cond)


def temps(folder, base="latest.png"):
    return [n for n in os.listdir(folder) if n.startswith(f".{base}.") and n.endswith(".tmp.png")]


with tempfile.TemporaryDirectory() as td:
    out = os.path.join(td, "latest.png")
    prev = b"PREVIOUS-WHOLE-PICTURE" * 100
    open(out, "wb").write(prev)

    # 1. write success replaces, temp was in the same folder, none left behind
    seen = {}
    def good(tmp):
        seen["dir"] = os.path.dirname(tmp)
        open(tmp, "wb").write(b"NEW-PICTURE")
    D._atomic_replace(out, good)
    chk(open(out, "rb").read() == b"NEW-PICTURE", "success: new picture replaces previous")
    chk(seen["dir"] == td, "success: temp file in the same folder as latest.png")
    chk(temps(td) == [], "success: no temp left behind")
    open(out, "wb").write(prev)

    # 2. writer raises mid-write: previous byte-identical, temp cleaned
    def boom(tmp):
        open(tmp, "wb").write(b"PARTIAL")
        raise RuntimeError("killed-equivalent failure")
    try:
        D._atomic_replace(out, boom)
        chk(False, "writer raises: exception propagates")
    except RuntimeError:
        chk(True, "writer raises: exception propagates")
    chk(open(out, "rb").read() == prev, "writer raises: previous picture byte-identical")
    chk(temps(td) == [], "writer raises: temp cleaned")

    # 3. empty write refused by name, previous stands (empty-evidence probe)
    try:
        D._atomic_replace(out, lambda tmp: None)
        chk(False, "empty write: refused")
    except ValueError as e:
        chk("no picture" in str(e), "empty write: refused by name")
    chk(open(out, "rb").read() == prev, "empty write: previous picture byte-identical")
    chk(temps(td) == [], "empty write: temp cleaned")

    # 4. rename failure: previous byte-identical, temp cleaned
    real_replace = os.replace
    def bad_replace(a, b):
        raise OSError("rename failed (injected)")
    os.replace = bad_replace
    try:
        D._atomic_replace(out, lambda tmp: open(tmp, "wb").write(b"NEW"))
        chk(False, "rename failure: exception propagates")
    except OSError:
        chk(True, "rename failure: exception propagates")
    finally:
        os.replace = real_replace
    chk(open(out, "rb").read() == prev, "rename failure: previous picture byte-identical")
    chk(temps(td) == [], "rename failure: temp cleaned")

    # 5. SIGKILL mid-write (the 11:09 VM-restart shape): previous survives
    ready = os.path.join(td, "ready")
    child = subprocess.Popen([sys.executable, "-c", f"""
import os, sys, time
sys.path.insert(0, {os.path.dirname(os.path.abspath(__file__))!r})
import dashboard as D
def slow(tmp):
    with open(tmp, "wb") as f:
        f.write(b"PARTIAL" * 1000); f.flush(); os.fsync(f.fileno())
    open({ready!r}, "w").write("ready")
    time.sleep(60)
D._atomic_replace({out!r}, slow)
"""])
    for _ in range(200):
        if os.path.exists(ready):
            break
        time.sleep(0.05)
    chk(os.path.exists(ready), "kill mid-write: child reached the write")
    child.send_signal(signal.SIGKILL)
    child.wait()
    chk(open(out, "rb").read() == prev, "kill mid-write: previous picture byte-identical")
    # the orphaned temp is cleaned by the next run under the lock
    chk(len(temps(td)) == 1, "kill mid-write: exactly one orphaned temp")
    D._clean_stale_temps(out)
    chk(temps(td) == [], "stale-temp cleanup: orphan removed, picture untouched")
    chk(open(out, "rb").read() == prev, "stale-temp cleanup: previous still byte-identical")

    # 6. faulty stamp on a completed render: replaces atomically, banner drawn
    from PIL import Image
    Image.new("RGB", (400, 300), (10, 20, 30)).save(out)
    D.mark_faulty(out, ["a fault"])
    im = Image.open(out)
    chk(im.size == (400, 300) and im.getpixel((5, 5)) == (176, 42, 42),
        "mark_faulty: completed faulty picture stamped and replaced whole")
    chk(temps(td) == [], "mark_faulty: no temp left behind")

    # 7. fresh fault card never stamps the previous picture
    Image.new("RGB", (400, 300), (10, 20, 30)).save(out)
    D.mark_faulty(out, ["render failed"], fresh=True)
    chk(Image.open(out).size == (1080, 600), "fresh fault card: stands alone, previous not stamped")

    # 8. main() end to end, fake render: success replaces; raising render
    #    replaces with a fresh fault card (never previous, never missing)
    saved = {k: getattr(D, k) for k in
             ("OUT", "SNAP", "OPS", "load", "load_ledger", "stamp_status_changes",
              "render", "archive_run", "_method_report")}
    argv = sys.argv
    try:
        D.OUT = out
        D.SNAP = os.path.join(td, "snapshots")
        D.OPS = td
        D.load = lambda: ({}, [], [])
        D.load_ledger = lambda: []
        D.stamp_status_changes = lambda plan, now: False
        D.archive_run = lambda *a, **k: os.path.join(td, "run.json")
        D._method_report = lambda: {"line": "Method: test"}
        open(os.path.join(td, "workers.json"), "w").write('{"workers": []}')
        sys.argv = ["dashboard.py"]

        def fake_render(plan, workers, hist, ledger, now, out_, width, compact=True):
            D._atomic_replace(out_, lambda tmp: Image.new("RGB", (200, 100), (1, 2, 3)).save(tmp))
            return []
        D.render = fake_render
        open(out, "wb").write(prev)
        D.main()
        chk(Image.open(out).size == (200, 100), "main success: new picture is latest")
        chk(len(os.listdir(D.SNAP)) == 1, "main success: snapshot taken")

        def raising_render(plan, workers, hist, ledger, now, out_, width, compact=True):
            def partial(tmp):
                open(tmp, "wb").write(b"PARTIAL")
                raise RuntimeError("render died mid-write")
            D._atomic_replace(out_, partial)
            return []
        D.render = raising_render
        try:
            D.main()
            chk(False, "main render failure: exits nonzero")
        except SystemExit as e:
            chk(e.code == 1, "main render failure: exits nonzero")
        chk(Image.open(out).size == (1080, 600),
            "main render failure: fresh fault card is latest (not previous, not missing)")
        chk(temps(td) == [], "main render failure: no temp left behind")
    finally:
        for k, v in saved.items():
            setattr(D, k, v)
        sys.argv = argv

print("ALL PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
