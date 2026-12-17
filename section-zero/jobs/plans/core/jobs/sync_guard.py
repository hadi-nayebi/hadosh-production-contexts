#!/usr/bin/env python3
"""Sync-overwrite refusal gate (queueR291, r-1145 dated ask).

Class: a queue/wake sync copies fresh-tree blobs over the local checkout
unconditionally. If the stream had already edited a file locally (stamp,
note draft, INDEX row) and then re-syncs to catch parallel landings, the
local edit is silently overwritten and the stream lands stale or loses the
unit. Bit queueR283/R287/R288 (first-pass edits overwritten by parent
re-sync, reapplied by hand each time).

Rule: before overwriting a local file with a fresh-tree blob, compare
three blob shas:
  base  = blob sha the local checkout was synced from (recorded at sync)
  local = current local file blob sha
  tree  = fresh-tree blob sha about to be written
Overwrite is safe iff local == base (no local edit) or local == tree
(already identical). Anything else is a local edit the sync would destroy:
refuse, name the path, exit 3. The stream then reapplies its edit on the
fresh base explicitly instead of discovering the loss at land time.

Usage:
  sync_guard.py check --base BASE_SHA --local PATH --tree TREE_SHA
      exit 0 safe / already identical; exit 3 refused; exit 2 usage.
  sync_guard.py --selftest
"""
import hashlib
import os
import sys
import tempfile


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def verdict(base: str, local_sha: str, tree: str) -> tuple:
    if local_sha == tree:
        return 0, "already identical to fresh tree"
    if local_sha == base:
        return 0, "no local edit since base sync"
    return 3, "local edit would be overwritten by sync"


def check(base: str, local_path: str, tree: str) -> int:
    if not os.path.lexists(local_path):
        print(f"OK {local_path}: absent locally, nothing to overwrite")
        return 0
    if os.path.islink(local_path) or not os.path.isfile(local_path):
        # Directory crashed open() with IsADirectoryError; a fifo would
        # block it; a symlink (broken or not) reads/writes its target, not
        # the named path. None is a blob a sync may overwrite: refuse.
        print(f"REFUSED {local_path}: not a regular file (directory, fifo or symlink), sync must not overwrite")
        return 3
    local_sha = blob_sha(open(local_path, "rb").read())
    code, why = verdict(base, local_sha, tree)
    tag = "OK" if code == 0 else "REFUSED"
    print(f"{tag} {local_path}: {why} (base {base[:8]} local {local_sha[:8]} tree {tree[:8]})")
    return code


def selftest() -> int:
    cases = []
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "f.md")
        base_data, edit_data, tree_data = b"base\n", b"local edit\n", b"fresh tree\n"
        base, edit, tree = blob_sha(base_data), blob_sha(edit_data), blob_sha(tree_data)
        open(p, "wb").write(base_data)
        cases.append(("unedited local, tree moved -> safe", check(base, p, tree) == 0))
        open(p, "wb").write(edit_data)
        cases.append(("local edit, tree moved -> refused", check(base, p, tree) == 3))
        open(p, "wb").write(tree_data)
        cases.append(("local already equals tree -> safe", check(base, p, tree) == 0))
        open(p, "wb").write(edit_data)
        cases.append(("local edit, tree unmoved -> refused", check(base, p, base) == 3))
        cases.append(("absent local -> safe", check(base, os.path.join(td, "nope.md"), tree) == 0))
        os.mkdir(os.path.join(td, "dir"))
        cases.append(("local directory -> refused, no crash", check(base, os.path.join(td, "dir"), tree) == 3))
        os.symlink(os.path.join(td, "gone.md"), os.path.join(td, "broken.md"))
        cases.append(("broken symlink -> refused", check(base, os.path.join(td, "broken.md"), tree) == 3))
        open(p, "wb").write(base_data)
        os.symlink(p, os.path.join(td, "link.md"))
        cases.append(("symlink to file -> refused", check(base, os.path.join(td, "link.md"), tree) == 3))
    ok = all(v for _, v in cases)
    for name, v in cases:
        print(("PASS " if v else "FAIL ") + name)
    print(f"sync_guard selftest {sum(v for _, v in cases)}/{len(cases)}")
    return 0 if ok else 1


def main(argv) -> int:
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) == 7 and argv[0] == "check" and argv[1] == "--base" \
            and argv[3] == "--local" and argv[5] == "--tree":
        return check(argv[2], argv[4], argv[6])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
