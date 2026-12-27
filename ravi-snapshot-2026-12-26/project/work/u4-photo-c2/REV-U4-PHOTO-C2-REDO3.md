# REV-U4-PHOTO-C2-REDO3 — verdict: right way

Reruns (cpulock --job REV-U4-PHOTO-C2-REDO3 -- nice -n 15, from PROJ):
proof.py rc0, 86 PASS, RESULT PASS all, identical to proof.log except
temp-dir path (rev-redo3-proof.log). rev_redo2_plants.py rc0, plants 53
bad [], identical to rev-redo2-plants-redo3.log except temp path
(rev-redo3-plants53.log) — the null plants that were BAD at redo2 now
refuse by name. Live spec sha
d3fdb55f046403a1aff3e3e3f6120910283d403e227da6b640db88e36f9812db
unchanged; no Blender. Census rev-redo3-census.log: 1 live photo-apply
record, 0 keys outside RECORD_KEYS; unseen kind 'DRAFT' refused by name.

## Covered, right
Sentinel fix is structural, as prescribed: load_json returns
MISSING=object() for missing (*_exists FAIL) and unreadable/invalid
(*_readable FAIL, exception in detail); a loaded JSON null is not
MISSING, so it reaches the isinstance-dict FAIL by name at all four
sites (record: "apply record is not a JSON object", never
missing/unreadable; manifest/old-packed/retime-report *_is_object).
Retime src/dst type+non-empty checked before realpath, FAIL
retime_src_path/retime_dst_path by name, no traceback. Builder plants:
null at all four sites (manifest with record sha matching the null
file), src=123, dst=123, dst=[]; proof 78->86 PASS = exactly those 7
plants + good-chain-after.

My plants (rev_redo3_plants.py, rev-redo3-plants.log, 47 plants bad []):
each of the four load sites x missing / null / invalid JSON / empty
file / directory-in-place, asserting the distinct name AND the absence
of the other categories' names (missing=*_exists, null=*_is_object /
not-a-JSON-object, unreadable=*_readable); manifest null with sha
mismatch (both FAILs); retime src/dst = ''/True/False/None/{}/0/' '/
missing key, all FAIL by name; hash_of None conflations (applied/
pristine/manifest/old-png/retimed file missing with bound sha null)
all rc1 by *_exists; spec null REFUSE; OSError branch forced via
monkeypatched open (root reads chmod-0): load_json returns MISSING,
FAIL *_readable with the PermissionError named; sentinel distinct
from None/False/0/''/[]/{}; good chain PASS before and after.

Nothing else changed vs redo2: no git/backup exists for a literal
diff (named limit), but mtimes show only hash_check.py, proof.py,
proof.log and the plants log touched in the redo3 window, proof PASS
delta is exactly the scoped plants, and a full read of hash_check.py
shows only the sentinel, the four guards and the src/dst type checks
beyond the redo2 behaviour the prior review recorded. The redo2
archive item (retime src=123 traceback) is closed by the same pass.
Lesson already lives in worker_build photo line (distinct sentinel,
null at every load site).

## MUST-FIX
None.

## Archive
- Directory in place of a JSON file FAILs *_exists with detail
  "missing: <path>" though the path exists as a directory (all four
  sites). Fails closed rc1 by name, never a wrong PASS; detail
  wording only. Disposition: dropped (review-archive.jsonl).
