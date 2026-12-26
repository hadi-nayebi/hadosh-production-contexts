"""U2-INV-ROWS-REAPPLY: merge FADES-18 I26/U2-58 text from pre-inv-u2 .bak
into live INVENTORY-DRAFT.md/.json, keeping INV-U2's other edits in those rows.
Lock both files (<file>.lock), re-read immediately before writing, diff after.
Method: worker_build Lessons (REV-U2-INV-FADES-18, Dec 25 2026) - flock +
re-read-before-write + post-write diff; atomic write via temp + os.replace
(Python docs, os.replace) so readers never see a half-written file.
"""
import fcntl, hashlib, json, os, pathlib, sys

INV = pathlib.Path.home() / "workspace/projects/section-zero-blender/unit2-inventory"
SCR = pathlib.Path(__file__).parent
MD, JS = INV / "INVENTORY-DRAFT.md", INV / "INVENTORY-DRAFT.json"
BMD, BJS = INV / "INVENTORY-DRAFT.pre-inv-u2.md.bak", INV / "INVENTORY-DRAFT.pre-inv-u2.json.bak"

CURVES = " (297 colour + 297 hide_viewport + 297 hide_render curves)"
ROUNDTRIP = "; the GEN has only the channels the spec writes (round trip lists every channel)"

def sha(b): return hashlib.sha256(b).hexdigest()

def one_line(text, prefix):
    hits = [ln for ln in text.splitlines() if ln.startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits))
    return hits[0]

def merge_i26_text(bak_current, bak_right):
    # keep INV-U2 facts the FADES-18 text lacks: curve counts + round-trip clause
    assert "297 'Clear plate' copies (one per Cut-13 faded object)" in bak_current
    cur = bak_current.replace(
        "297 'Clear plate' copies (one per Cut-13 faded object)",
        "297 'Clear plate' copies (one per Cut-13 faded object)" + CURVES, 1)
    assert bak_right.endswith("the two-layer Cycles picture is not a target.")
    right = bak_right[:-1] + ROUNDTRIP + "."
    return cur, right

def atomic_write(path, data: bytes):
    tmp = path.with_name(path.name + ".tmp-reapply")
    with open(tmp, "wb") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)

# --- take both file locks (lesson: flock <file>.lock) ---
locks = []
for p in (MD, JS):
    lf = open(str(p) + ".lock", "w")
    fcntl.flock(lf, fcntl.LOCK_EX)
    locks.append(lf)
print("locks held:", [str(p) + ".lock" for p in (MD, JS)])

# --- re-read everything immediately before writing ---
md_before = MD.read_bytes(); js_before = JS.read_bytes()
bmd = BMD.read_text(); bjs = json.loads(BJS.read_text())
md = md_before.decode(); live = json.loads(js_before)
(SCR / "before.md").write_bytes(md_before)
(SCR / "before.json").write_bytes(js_before)
print("before md sha", sha(md_before)[:16], "json sha", sha(js_before)[:16])

# JSON formatting must round-trip byte-exact before we touch it
for ensure in (False, True):
    for nl in ("", "\n"):
        if (json.dumps(live, indent=1, ensure_ascii=ensure) + nl).encode() == js_before:
            ENSURE, NL = ensure, nl; break
    else:
        continue
    break
else:
    sys.exit("ABORT: json dump(indent=1) does not reproduce live bytes; not writing")
print("json format: indent=1 ensure_ascii=", ENSURE, "trailing_nl=", bool(NL))

bak_items = {r["id"]: r for r in bjs["items"]}
bak_rows = {r["id"]: r for r in bjs["animation_rows"]}

# --- JSON merge: only I26 + U2-58, keep INV-U2 driver on U2-58 ---
changed = []
for r in live["items"]:
    if r["id"] == "I26":
        b = bak_items["I26"]
        cur, right = merge_i26_text(b["current_build"], b["right_way"])
        for k, v in (("current_build", cur), ("right_way", right),
                     ("citation", b["citation"]), ("corrected_by", b["corrected_by"])):
            if r.get(k) != v: changed.append(f"items.I26.{k}")
            r[k] = v
for r in live["animation_rows"]:
    if r["id"] == "U2-58":
        b = bak_rows["U2-58"]
        assert "color[3] 1453-1468 (FIX1)" in r["driver"], r["driver"]  # INV-U2 edit kept
        for k in ("current_build", "notes", "corrected_by"):
            if r.get(k) != b[k]: changed.append(f"animation_rows.U2-58.{k}")
            r[k] = b[k]
assert changed, "nothing to change - corrections already present?"
js_after = (json.dumps(live, indent=1, ensure_ascii=ENSURE) + NL).encode()

# --- MD merge: replace exactly the I26 and U2-58 lines with .bak lines (+ INV-U2 facts) ---
lines = md.splitlines(keepends=True)
idx = {}
for i, ln in enumerate(lines):
    for rid in ("I26", "U2-58"):
        if ln.startswith(f"| {rid} |"):
            assert rid not in idx, rid
            idx[rid] = i
assert set(idx) == {"I26", "U2-58"}, idx
i26 = one_line(bmd, "| I26 |")
assert "297 'Clear plate' copies (one per Cut-13 faded object)" in i26
i26 = i26.replace("297 'Clear plate' copies (one per Cut-13 faded object)",
                  "297 'Clear plate' copies (one per Cut-13 faded object)" + CURVES, 1)
assert "the two-layer Cycles picture is not a target. |" in i26
i26 = i26.replace("the two-layer Cycles picture is not a target. |",
                  "the two-layer Cycles picture is not a target" + ROUNDTRIP + ". |", 1)
u258 = one_line(bmd, "| U2-58 |")
new_lines = list(lines)
new_lines[idx["I26"]] = i26 + "\n"
new_lines[idx["U2-58"]] = u258 + "\n"
md_after = "".join(new_lines).encode()

# --- write both, still under lock ---
atomic_write(MD, md_after)
atomic_write(JS, js_after)

# --- verify by re-reading after write ---
md2 = MD.read_bytes().decode(); js2 = json.loads(JS.read_bytes())
for phrase in ("1 real fade (walnut roll enter f1453-1468",
               "16 stale leftovers", "1 with no visible change (B016 arrow f1679-1696",
               "The only real fade among the 18 Fac intervals",
               "kit/fades.py scope = this one group, kind enter, f1453-1468"):
    assert phrase in md2, phrase
    assert phrase in json.dumps(js2), phrase
# diff: only the two md lines changed
a, b = md.splitlines(), md2.splitlines()
assert len(a) == len(b)
diff_lines = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
assert diff_lines == sorted(idx[r] + 1 for r in idx), diff_lines
# diff: json deep-compare, only the two rows
before = json.loads(js_before)
def deep(x, y, path=""):
    out = []
    if type(x) is not type(y): return [path]
    if isinstance(x, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y: out.append(f"{path}.{k}")
            else: out += deep(x[k], y[k], f"{path}.{k}")
    elif isinstance(x, list):
        assert len(x) == len(y), path
        for i, (u, v) in enumerate(zip(x, y)): out += deep(u, v, f"{path}[{i}]")
    elif x != y: out.append(path)
    return out
jd = deep(before, js2)
print("json fields changed:", changed)
print("json deep-diff paths:", jd)
assert all(p.startswith(".items[25].") or p.startswith(".animation_rows[57].") for p in jd), jd
assert before["items"][25]["id"] == js2["items"][25]["id"] == "I26"
assert before["animation_rows"][57]["id"] == js2["animation_rows"][57]["id"] == "U2-58"
assert js2["animation_rows"][57]["driver"] == before["animation_rows"][57]["driver"]
print("md diff lines (1-based):", diff_lines)
print("after md sha", sha(md_after)[:16], "json sha", sha(js_after)[:16])
print("PASS: I26 + U2-58 corrections present in .md and .json; nothing else changed")
