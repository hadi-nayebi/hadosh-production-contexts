"""U4 copy (U4-SPEC-FILL): generic SDNA reader, used on Picture-04-Ravi-v3.blend -> unit4-build/dump/keys-v3.json.
Unit 3 spec-fill keys reader: same keys JSON as unit1-fix2/read_keys.py, but the
input .blend may be zstd-compressed, gzip-compressed, or UNCOMPRESSED.

Why: Picture-03-Ravi-v6.blend is uncompressed (BLENDER-v403 header), while
unit1-fix2/read_keys.py and unit2-build/extract_spec.py stream `zstd -dc`
without -f, so spec-fill step 1 (dump/keys-v6.json, cited by 35 SPEC-FILL-MAP
rows) would fail on v6. This helper sniffs the magic bytes, decompresses,
validates the blend block structure, then wraps the EXISTING parser (no second
SDNA parser): the validated bytes are re-compressed to a temp zstd file the
old parser can stream, and its JSON is structure-checked before writing.

Magic: zstd 28 b5 2f fd | gzip 1f 8b | raw b'BLENDER' + ptr-size + endian + version.
Anything else, a truncated file, or a decompressed payload that is not a
well-formed 64-bit little-endian blend (the only shape the wrapped parser
reads) fails by name and writes nothing.

Output structure is exactly the wrapped parser's: {"source", "object_action",
"actions"} with source corrected to the path as given. Written atomically.

Run: python3 read_keys_u3.py SRC.blend OUT.json
"""
import gzip
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PARSER = os.path.join(HERE, "..", "unit1-fix2", "read_keys.py")
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"
GZIP_MAGIC = b"\x1f\x8b"
RAW_MAGIC = b"BLENDER"


class BlendKeysError(Exception):
    """Named failure: message always carries the input path and the reason."""


def sniff_kind(path, head):
    """Classify by magic bytes. head = first >=12 bytes (or whole file if shorter)."""
    if head.startswith(ZSTD_MAGIC):
        return "zstd"
    if head.startswith(GZIP_MAGIC):
        return "gzip"
    if head.startswith(RAW_MAGIC):
        return "raw"
    # A short file that is a strict prefix of a known magic is truncated, not garbage.
    for magic, kind in ((ZSTD_MAGIC, "zstd"), (GZIP_MAGIC, "gzip"), (RAW_MAGIC, "raw")):
        if len(head) < len(magic) and magic.startswith(head) and head:
            raise BlendKeysError(f"{path}: truncated file ({len(head)} bytes, partial {kind} magic)")
    raise BlendKeysError(
        f"{path}: unrecognised blend magic {head[:8].hex() or '(empty file)'} "
        f"(want zstd {ZSTD_MAGIC.hex()}, gzip {GZIP_MAGIC.hex()}, or BLENDER header)")


def decompress(path, kind, raw):
    if kind == "raw":
        return raw
    if kind == "gzip":
        try:
            return gzip.decompress(raw)
        except Exception as e:  # BadGzipFile, EOFError, zlib.error
            raise BlendKeysError(f"{path}: gzip decompression failed: {e}") from e
    p = subprocess.run(["zstd", "-dc", path], capture_output=True)
    if p.returncode != 0:
        tail = p.stderr.decode("utf8", "replace").strip().splitlines()[-1:] or ["no stderr"]
        raise BlendKeysError(f"{path}: zstd decompression failed (rc={p.returncode}): {tail[0]}")
    return p.stdout


def validate_blend_bytes(path, data):
    """Header + block walk: catches truncation/garbage before the wrapped parser,
    which would otherwise die unnamed (StopIteration on missing DNA1) or silently
    stop mid-file. Only 64-bit little-endian blends are accepted: that is what
    unit1-fix2/read_keys.py parses (24-byte block headers, '<' unpacks)."""
    if len(data) < 12:
        raise BlendKeysError(f"{path}: truncated blend header ({len(data)} of 12 bytes)")
    hdr = data[:12]
    if hdr[:7] != RAW_MAGIC:
        raise BlendKeysError(f"{path}: decompressed payload is not a blend (header {hdr[:8]!r})")
    if hdr[7:8] == b"_":
        raise BlendKeysError(f"{path}: 32-bit blend not supported by keys parser (header {hdr!r})")
    if hdr[7:8] != b"-":
        raise BlendKeysError(f"{path}: bad blend pointer-size byte in header {hdr!r}")
    if hdr[8:9] == b"V":
        raise BlendKeysError(f"{path}: big-endian blend not supported by keys parser (header {hdr!r})")
    if hdr[8:9] != b"v" or not hdr[9:12].isdigit():
        raise BlendKeysError(f"{path}: bad blend header {hdr!r}")
    off, codes = 12, []
    while True:
        if off + 24 > len(data):
            raise BlendKeysError(
                f"{path}: truncated blend: block header at {off} runs past EOF "
                f"({len(data)} bytes, blocks so far {codes[-3:]}, no ENDB)")
        code = data[off:off + 4].decode("latin1").rstrip("\0")
        size = struct.unpack("<I", data[off + 4:off + 8])[0]
        if off + 24 + size > len(data):
            raise BlendKeysError(
                f"{path}: truncated blend: block {code!r} at {off} declares {size} "
                f"payload bytes, only {len(data) - off - 24} remain")
        codes.append(code)
        off += 24 + size
        if code == "ENDB":
            break
    if "DNA1" not in codes:
        raise BlendKeysError(f"{path}: blend has no DNA1 block (blocks {codes[:8]}...)")
    if off != len(data):
        raise BlendKeysError(f"{path}: {len(data) - off} trailing bytes after ENDB block")
    return hdr[9:12].decode()


def validate_keys_structure(path, doc):
    """The shape spec-fill consumes (SPEC-FILL-MAP keys-v6 rows: actions{},
    object_action owner map, per-curve path/index/keys with co/hl/hr/ipo)."""
    def bad(why):
        raise BlendKeysError(f"{path}: keys JSON structure invalid: {why}")
    if not isinstance(doc, dict) or set(doc) != {"source", "object_action", "actions"}:
        bad(f"top-level keys {sorted(doc) if isinstance(doc, dict) else type(doc).__name__}")
    if not isinstance(doc["object_action"], dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in doc["object_action"].items()):
        bad("object_action is not a str->str map")
    if not isinstance(doc["actions"], dict):
        bad("actions is not a dict")
    for aname, curves in doc["actions"].items():
        if not isinstance(curves, list):
            bad(f"action {aname!r} curves not a list")
        for c in curves:
            if not isinstance(c, dict) or set(c) != {"path", "index", "extend", "keys"}:
                bad(f"action {aname!r} curve keys {sorted(c) if isinstance(c, dict) else c!r}")
            if c["path"] is not None and not isinstance(c["path"], str):
                bad(f"action {aname!r} curve path {c['path']!r}")
            if not isinstance(c["index"], int) or isinstance(c["index"], bool):
                bad(f"action {aname!r} curve index {c['index']!r}")
            if c["extend"] is not None and not isinstance(c["extend"], int):
                bad(f"action {aname!r} curve extend {c['extend']!r}")
            if not isinstance(c["keys"], list):
                bad(f"action {aname!r} curve keys not a list")
            for k in c["keys"]:
                if not isinstance(k, dict) or set(k) != {"hl", "co", "hr", "ipo", "h1", "h2"}:
                    bad(f"action {aname!r} key keys {sorted(k) if isinstance(k, dict) else k!r}")
                for f in ("hl", "co", "hr"):
                    v = k[f]
                    if (not isinstance(v, list) or len(v) != 2 or
                            not all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                    and math.isfinite(x) for x in v)):
                        bad(f"action {aname!r} key {f} {v!r}")
                if not isinstance(k["ipo"], (str, int)):
                    bad(f"action {aname!r} key ipo {k['ipo']!r}")
                if k["h1"] is not None and not isinstance(k["h1"], str):
                    bad(f"action {aname!r} key h1 {k['h1']!r}")
                if k["h2"] is not None and not isinstance(k["h2"], str):
                    bad(f"action {aname!r} key h2 {k['h2']!r}")


def read_keys(src, out):
    """Read keys from src (zstd/gzip/raw blend) and write the keys JSON to out.
    Returns a summary dict. Raises BlendKeysError (named) on any bad input;
    out is only replaced after the new document validates."""
    if not os.path.isfile(src):
        raise BlendKeysError(f"{src}: no such blend file")
    if not os.path.isfile(PARSER):
        raise BlendKeysError(f"{src}: wrapped parser missing: {PARSER}")
    with open(src, "rb") as f:
        raw = f.read()
    kind = sniff_kind(src, raw[:12])
    data = decompress(src, kind, raw)
    version = validate_blend_bytes(src, data)

    out_dir = os.path.dirname(os.path.abspath(out))
    os.makedirs(out_dir, exist_ok=True)
    tmp_blend = tmp_json = None
    try:
        # Normalise to the one form the wrapped parser streams: zstd.
        fd, tmp_blend = tempfile.mkstemp(dir=out_dir, suffix=".blend.zst")
        with os.fdopen(fd, "wb") as f:
            p = subprocess.run(["zstd", "-c", "-q"], input=data, stdout=f,
                               stderr=subprocess.PIPE)
        if p.returncode != 0:
            raise BlendKeysError(f"{src}: zstd recompression failed (rc={p.returncode})")
        fd, tmp_json = tempfile.mkstemp(dir=out_dir, suffix=".keys.json")
        os.close(fd)
        p = subprocess.run([sys.executable, PARSER, tmp_blend, tmp_json],
                           capture_output=True, text=True)
        if p.returncode != 0:
            tail = (p.stderr or p.stdout).strip().splitlines()[-1:] or ["no output"]
            raise BlendKeysError(f"{src}: keys parser failed (rc={p.returncode}): {tail[0]}")
        with open(tmp_json) as f:
            doc = json.load(f)
    finally:
        for t in (tmp_blend, tmp_json):
            if t and os.path.exists(t):
                os.unlink(t)
    validate_keys_structure(src, doc)
    doc["source"] = src
    fd, tmp_out = tempfile.mkstemp(dir=out_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(doc, f)
        os.replace(tmp_out, out)
    except BaseException:
        if os.path.exists(tmp_out):
            os.unlink(tmp_out)
        raise
    return {"kind": kind, "blend_version": version, "source": src, "out": out,
            "actions": len(doc["actions"]),
            "fcurves": sum(len(v) for v in doc["actions"].values()),
            "animated_objects": len(doc["object_action"])}


def main(argv):
    if len(argv) != 3:
        print("usage: python3 read_keys_u3.py SRC.blend OUT.json", file=sys.stderr)
        return 2
    try:
        s = read_keys(argv[1], argv[2])
    except BlendKeysError as e:
        print(f"FAIL {e}", file=sys.stderr)
        return 1
    print(f"KEYS {s['actions']} actions {s['fcurves']} fcurves "
          f"{s['animated_objects']} animated objects "
          f"({s['kind']} blend v{s['blend_version']}: {s['source']} -> {s['out']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
