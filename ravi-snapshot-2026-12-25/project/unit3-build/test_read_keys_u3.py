"""Self-probe for read_keys_u3.py (U3-READKEYS-UNCOMPRESSED).

Coverage: compressed (real zstd kit blend), uncompressed (same blend raw +
real v6 header/full read), gzip, truncated/garbage/missing failing by name
with no output written, and the keys structure SPEC-FILL-MAP consumes.
Run under cpu.lock: ../render-slot/cpulock -- nice -n 15 python3 test_read_keys_u3.py
"""
import gzip
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import read_keys_u3 as rk

V6 = os.path.join(ROOT, "unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend")
DESK = os.path.join(ROOT, "kit/assets/desk_words.blend")  # real zstd blend, small
WORK = os.path.join(HERE, "readkeys-work", "test-tmp")
PASS = []


def ok(name, cond, detail=""):
    assert cond, f"FAIL {name} {detail}"
    PASS.append(name)
    print(f"PASS {name} {detail}")


def expect_fail(name, src, out, needle):
    if os.path.exists(out):
        os.unlink(out)
    try:
        rk.read_keys(src, out)
    except rk.BlendKeysError as e:
        ok(name, needle in str(e) and not os.path.exists(out), f"({e})")
        return
    raise AssertionError(f"FAIL {name}: read_keys succeeded, want named failure {needle!r}")


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    out = os.path.join(WORK, "out.json")

    # Fixtures from one real blend in all three containers.
    desk_raw = subprocess.run(["zstd", "-dc", DESK], capture_output=True, check=True).stdout
    assert desk_raw[:7] == b"BLENDER"
    raw_path = os.path.join(WORK, "desk-raw.blend")
    gz_path = os.path.join(WORK, "desk.blend.gz")
    open(raw_path, "wb").write(desk_raw)
    open(gz_path, "wb").write(gzip.compress(desk_raw))

    docs = {}
    for name, src, kind in (("compressed-zstd", DESK, "zstd"),
                            ("uncompressed-raw", raw_path, "raw"),
                            ("compressed-gzip", gz_path, "gzip")):
        s = rk.read_keys(src, out)
        docs[kind] = json.load(open(out))
        ok(name, s["kind"] == kind and set(docs[kind]) == {"source", "object_action", "actions"}
           and docs[kind]["source"] == src, f"({s})")
    ok("containers-agree",
       docs["zstd"]["actions"] == docs["raw"]["actions"] == docs["gzip"]["actions"]
       and docs["zstd"]["object_action"] == docs["raw"]["object_action"]
       == docs["gzip"]["object_action"],
       f"({len(docs['raw']['object_action'])} animated objects)")

    # Real v6: uncompressed header bytes, then the full spec-fill read.
    with open(V6, "rb") as f:
        head = f.read(12)
    ok("v6-header", head == b"BLENDER-v403" and rk.sniff_kind(V6, head) == "raw", f"({head!r})")
    v6_out = os.path.join(WORK, "keys-v6-test.json")
    s = rk.read_keys(V6, v6_out)
    doc = json.load(open(v6_out))
    curves = [c for cs in doc["actions"].values() for c in cs]
    keyed = [c for c in curves if c["keys"]]
    ok("v6-full-read", s["kind"] == "raw" and s["actions"] > 0 and s["fcurves"] > 0
       and s["animated_objects"] > 0, f"({s})")
    ok("v6-structure-for-spec-fill",
       all(set(c) == {"path", "index", "extend", "keys"} for c in curves)
       and any(c["path"] == "location" for c in keyed)
       and all(len(k["co"]) == 2 and isinstance(k["ipo"], str)
               for c in keyed for k in c["keys"]),
       f"({len(keyed)} keyed curves, paths e.g. {sorted({c['path'] for c in keyed})[:6]})")
    cam = {o: a for o, a in doc["object_action"].items() if "cam" in o.lower()}
    ok("v6-camera-owner-map", bool(cam) and all(a in doc["actions"] for a in cam.values()),
       f"({cam})")

    # Known-bad: every one fails by name and writes nothing.
    def fixture(name, data):
        p = os.path.join(WORK, name)
        open(p, "wb").write(data)
        return p

    expect_fail("garbage", fixture("garbage.blend", b"not a blend at all, nope"), out,
                "unrecognised blend magic")
    expect_fail("empty", fixture("empty.blend", b""), out, "unrecognised blend magic")
    expect_fail("truncated-magic", fixture("t1.blend", b"BLEN"), out, "truncated file")
    expect_fail("truncated-header", fixture("t2.blend", b"BLENDER-v40"), out, "truncated")
    expect_fail("truncated-mid-block", fixture("t3.blend", desk_raw[:len(desk_raw) // 2]),
                out, "truncated blend")
    expect_fail("trailing-after-endb", fixture("t4.blend", desk_raw + b"junk"), out,
                "trailing bytes after ENDB")
    expect_fail("big-endian", fixture("t5.blend", b"BLENDER-V403" + desk_raw[12:]), out,
                "big-endian")
    expect_fail("32-bit", fixture("t6.blend", b"BLENDER_v403" + desk_raw[12:]), out, "32-bit")
    zgarbage = subprocess.run(["zstd", "-c", "-q"], input=b"hello world, not a blend",
                              capture_output=True, check=True).stdout
    expect_fail("zstd-of-garbage", fixture("t7.blend", zgarbage), out, "not a blend")
    expect_fail("zstd-truncated", fixture("t8.blend", open(DESK, "rb").read()[:40]), out,
                "zstd decompression failed")
    expect_fail("gzip-truncated", fixture("t9.blend", gzip.compress(desk_raw)[:40]), out,
                "gzip decompression failed")
    expect_fail("missing-file", os.path.join(WORK, "nope.blend"), out, "no such blend file")

    # Declared-but-missing wrapped parser fails by name.
    saved = rk.PARSER
    rk.PARSER = os.path.join(WORK, "no-parser.py")
    try:
        expect_fail("missing-parser", DESK, out, "wrapped parser missing")
    finally:
        rk.PARSER = saved

    # A failed run must not clobber a pre-existing good output.
    rk.read_keys(DESK, out)
    before = open(out, "rb").read()
    try:
        rk.read_keys(fixture("t10.blend", b"junk junk junk"), out)
        raise AssertionError("FAIL no-clobber: garbage read succeeded")
    except rk.BlendKeysError:
        ok("no-clobber-on-failure", open(out, "rb").read() == before)

    # CLI: success line + named failure exit code.
    p = subprocess.run([sys.executable, os.path.join(HERE, "read_keys_u3.py"), raw_path, out],
                       capture_output=True, text=True)
    ok("cli-raw", p.returncode == 0 and p.stdout.startswith("KEYS"), f"({p.stdout.strip()})")
    p = subprocess.run([sys.executable, os.path.join(HERE, "read_keys_u3.py"),
                        fixture("t11.blend", b"junk junk junk"), out],
                       capture_output=True, text=True)
    ok("cli-garbage", p.returncode == 1 and "FAIL" in p.stderr
       and "unrecognised blend magic" in p.stderr, f"({p.stderr.strip()})")

    print(f"ALL PASS ({len(PASS)} checks)")


if __name__ == "__main__":
    main()
