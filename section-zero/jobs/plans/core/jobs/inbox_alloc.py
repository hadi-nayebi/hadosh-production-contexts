#!/usr/bin/env python3
"""Inbox-number allocator gate (lead note ids collided repeatedly on 2026-12-15:
n-1899, n-1900, n-1901 each landed twice because streams picked max+1 from
stale heads). One deterministic allocator, fed the CURRENT inbox filenames,
so the number is computed in code from a named input, never eyeballed.

  inbox_alloc.py reserve --lead noema|ravi --slug <slug>
                         [--tree-file tree.json | --names-file FILE]
                         [--id N] [--lock-out DIR]
                         [--inflight-dir DIR[,DIR...]]
      Print the allocated note path, e.g.
      plans/hq/inbox_noema/n-1905-queueR54.md  (single stdout line).
      Next id = max(existing numeric ids for that lead) + 1. Gaps are NOT
      reused: a gap may be a note in flight on another head, and reusing it
      recreates the collision this gate exists to kill. Duplicate ids already
      in the inbox are skipped past (max+1) and reported as a stderr WARN.
      --id N requests a specific id instead (e.g. re-checking a planned
      name): refused if that id or the exact filename already exists.
      Exit 0 = allocated (path on stdout); exit 3 = id / exact path already
      exists (REFUSED on stderr, nothing on stdout, so $(...) capture is
      safe); exit 2 = usage / bad slug / unreadable input.
  inbox_alloc.py --selftest   planted cases (see selftest()).

Input (exactly one source; default = the local inbox dir beside this file,
plans/hq/inbox_<lead>/, and a missing dir is exit 2, never a silent n-1):
  --tree-file   JSON with an "entries" list of {"path": ...} (the queue
                tree.json shape; a bare list, or GitHub's "tree" list, also
                accepted). Only paths under .../hq/inbox_<lead>/ count.
                Fail-closed (watchdog1043): a truncated tree (GitHub
                "truncated": true, top level or nested), an empty entries
                list, an entry without a string path, or a tree with zero
                paths under the lead's inbox refuses exit 2 — each of those
                previously allocated from a partial/absent census (n-1 or
                max-of-what-survived), recreating the duplicate-id
                collision this gate exists to kill.
  --names-file  one filename or path per line; blank lines and #-comments
                ignored. Only basenames matching the lead count.
A name counts as an existing id only if it matches ^<n|r>-(\\d+)(-.*)?\\.md$
(bare r-843.md counts; r-git-161926.md, n-ack-git.md, README.md, t-125.md
and the other lead's notes are ignored). Slug: [A-Za-z0-9][A-Za-z0-9-]{0,63},
no trailing hyphen, no .md suffix. Deterministic; no GitHub calls, no clock.
This allocates a number from the input it is given; it cannot see a head
newer than that input, so feed it a fresh tree/names list and land the note
in the same commit batch (create-only files make a late collision visible,
and commit_check / the next allocation then skip past it).

Reserve lock (queueR152, duplicate n-2024): --lock-out DIR also writes
DIR/plans/hq/inbox_<lead>/_alloc/<n|r>-<id>.lock (O_EXCL: an existing lock
file refuses exit 3) to land in the SAME commit as the note. The lock path
is a pure function of lead+id, so two streams allocating the same id from
the same head produce the same path: batch_gate refuses an alloc lock
already in the tree (create-only, like owner resp), and this allocator
counts lock paths in its input as existing ids, so a lock that landed
ahead of its note still reserves the number. Without --lock-out behaviour
is unchanged; pairing (note must carry its lock) switches on after one
round both sides, like claim.py --require-claim.

In-flight scan (watchdog1743, duplicate n-2263): a tree-fed allocator
cannot see notes other streams hold locally before landing, so two
streams fed the same head allocate the same id. --inflight-dir takes
comma-separated sibling stream dirs, walked recursively; every
<n|r>-<id>[-slug].md and <n|r>-<id>.lock basename found counts as an
existing id, merged with the tree/names/local input. A missing
in-flight dir is exit 2, never a silent skip (a typo'd scan that sees
nothing recreates the duplicate). Still no GitHub calls, no clock.
"""
import json, os, re, sys, tempfile

LEADS = {"noema": "n", "ravi": "r"}
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,63}\Z")
HERE = os.path.dirname(os.path.abspath(__file__))


def id_pattern(lead):
    return re.compile(rf"{LEADS[lead]}-(\d+)(?:-.*)?\.md\Z")


def lock_pattern(lead):
    return re.compile(rf"{LEADS[lead]}-(\d+)\.lock\Z")


def lock_path(lead, nid):
    return f"plans/hq/inbox_{lead}/_alloc/{LEADS[lead]}-{nid}.lock"


def existing(names, lead):
    """(set of numeric ids, set of basenames) for this lead from raw names/paths.
    Alloc-lock basenames count as existing ids (queueR152)."""
    pat, lpat, ids, files = id_pattern(lead), lock_pattern(lead), set(), set()
    for raw in names:
        base = os.path.basename(str(raw).strip())
        m = pat.match(base) or lpat.match(base)
        if m:
            ids.add(int(m.group(1)))
            files.add(base)
    return ids, files


def duplicates(names, lead):
    pat, seen, dup = id_pattern(lead), set(), set()
    for raw in names:
        m = pat.match(os.path.basename(str(raw).strip()))
        if m:
            i = int(m.group(1))
            (dup if i in seen else seen).add(i)
    return sorted(dup)


def allocate(lead, slug, names, want_id=None):
    """Return (exit_code, path_or_None). Refusals print to stderr."""
    if lead not in LEADS:
        print(f"REFUSED bad lead {lead!r} (noema|ravi)", file=sys.stderr); return 2, None
    if not slug or not SLUG.match(slug) or slug.endswith("-"):
        print(f"REFUSED bad slug {slug!r} ([A-Za-z0-9][A-Za-z0-9-]{{0,63}}, no trailing -)",
              file=sys.stderr); return 2, None
    if want_id is not None and want_id < 1:
        print(f"REFUSED bad id {want_id!r} (positive integer)", file=sys.stderr); return 2, None
    ids, files = existing(names, lead)
    dup = duplicates(names, lead)
    if dup:
        shown = ",".join(map(str, dup[-10:]))
        print(f"WARN {len(dup)} duplicate {LEADS[lead]}- ids already in inbox "
              f"(highest: {shown})", file=sys.stderr)
    nid = want_id if want_id is not None else (max(ids) + 1 if ids else 1)
    fname = f"{LEADS[lead]}-{nid}-{slug}.md"
    if fname in files:
        print(f"REFUSED exact path already exists: plans/hq/inbox_{lead}/{fname}",
              file=sys.stderr); return 3, None
    if nid in ids:
        clash = sorted(f for f in files if id_pattern(lead).match(f)
                       and int(id_pattern(lead).match(f).group(1)) == nid)
        print(f"REFUSED id {LEADS[lead]}-{nid} already exists: {', '.join(clash)}",
              file=sys.stderr); return 3, None
    return 0, f"plans/hq/inbox_{lead}/{fname}"


def names_from_tree(path, lead):
    with open(path) as f:
        data = json.load(f)
    # watchdog1043: GitHub marks an incomplete recursive tree
    # "truncated": true; allocating max+1 from it can reissue a live id.
    if isinstance(data, dict) and data.get("truncated"):
        raise ValueError("tree file: truncated tree refused (incomplete census)")
    entries = data.get("entries", data.get("tree", [])) if isinstance(data, dict) else data
    # wake1748: the API tree dump streams actually save is
    # {"head": ..., "tree": {"sha": ..., "tree": [entries]}} — the
    # nested GitHub shape refused exit 2 and forced a names-file
    # workaround. Unwrap one dict level; a non-list still refuses.
    if isinstance(entries, dict):
        if entries.get("truncated"):
            raise ValueError("tree file: truncated tree refused (incomplete census)")
        entries = entries.get("tree", entries.get("entries", []))
    if not isinstance(entries, list) or not entries:
        raise ValueError("tree file: no entries/tree list (empty census refused)")
    marker = f"/hq/inbox_{lead}/"  # _alloc locks live under it, included
    out = []
    for e in entries:
        p = e.get("path") if isinstance(e, dict) else e
        if not isinstance(p, str):
            raise ValueError(f"tree file: entry without a string path: {e!r:.80}")
        if marker in "/" + p:
            out.append(p)
    if not out:
        raise ValueError(f"tree file: no paths under hq/inbox_{lead}/ "
                         "(wrong or partial tree refused, never a silent n-1)")
    return out


def names_from_file(path):
    with open(path) as f:
        return [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]


def names_from_local_dir(lead):
    d = os.path.normpath(os.path.join(HERE, "..", "..", "hq", f"inbox_{lead}"))
    if not os.path.isdir(d):
        raise FileNotFoundError(f"local inbox dir not found: {d} "
                                "(pass --tree-file or --names-file)")
    names = os.listdir(d)
    alloc = os.path.join(d, "_alloc")
    if os.path.isdir(alloc):
        names += os.listdir(alloc)
    return names


def names_from_inflight(dirs, lead):
    """Basenames under sibling stream dirs (recursive). Missing dir raises."""
    out = []
    for d in dirs:
        if not os.path.isdir(d):
            raise FileNotFoundError(f"in-flight dir not found: {d}")
        for root, _sub, files in os.walk(d):
            out.extend(files)
    return out


def reserve(opts):
    lead, slug = opts.get("--lead"), opts.get("--slug")
    tree, names_file = opts.get("--tree-file"), opts.get("--names-file")
    if tree and names_file:
        print("REFUSED pass only one of --tree-file / --names-file", file=sys.stderr)
        return 2
    want_id = None
    if "--id" in opts:
        try:
            want_id = int(opts["--id"])
        except (TypeError, ValueError):
            print(f"REFUSED bad id {opts['--id']!r} (positive integer)", file=sys.stderr)
            return 2
    if lead not in LEADS:  # validate before touching input files
        print(f"REFUSED bad lead {lead!r} (noema|ravi)", file=sys.stderr); return 2
    try:
        names = (names_from_tree(tree, lead) if tree else
                 names_from_file(names_file) if names_file else
                 names_from_local_dir(lead))
        if opts.get("--inflight-dir"):
            dirs = [d for d in opts["--inflight-dir"].split(",") if d]
            if not dirs:
                print("REFUSED --inflight-dir empty", file=sys.stderr)
                return 2
            names = names + names_from_inflight(dirs, lead)
    except (OSError, ValueError) as e:
        print(f"REFUSED cannot read inbox names: {e}", file=sys.stderr); return 2
    code, path = allocate(lead, slug, names, want_id)
    if code == 0 and opts.get("--lock-out"):
        nid = int(re.search(r"-(\d+)-", path).group(1))
        lp = lock_path(lead, nid)
        dest = os.path.join(opts["--lock-out"], lp)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        try:
            fd = os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            print(f"REFUSED alloc lock already exists: {lp} "
                  f"(id {LEADS[lead]}-{nid} reserved by another stream)",
                  file=sys.stderr)
            return 3
        with os.fdopen(fd, "w") as f:
            f.write(f"lead: {lead}\nid: {LEADS[lead]}-{nid}\n"
                    f"slug: {slug}\nnote: {path}\n")
        print(f"lock: {lp}", file=sys.stderr)
    if code == 0:
        print(path)
    return code


def selftest():
    import contextlib, io
    def run(lead, slug, names, want_id=None):
        with contextlib.redirect_stderr(io.StringIO()):
            return allocate(lead, slug, names, want_id)
    dup_names = ["n-1900-queueR50.md", "n-1900-wake1718.md",
                 "n-1901-queueR51.md", "n-1901-wake1723.md",
                 "n-1903-queueR52-r843.md", "n-1903-other.md"]
    cases = [
        ("empty inbox -> n-1",
         run("noema", "first", []) == (0, "plans/hq/inbox_noema/n-1-first.md")),
        ("gaps not reused: 1,3,7 -> 8",
         run("noema", "x", ["n-1-a.md", "n-3-b.md", "n-7-c.md"])
         == (0, "plans/hq/inbox_noema/n-8-x.md")),
        ("duplicate ids skipped past max: dup 1900/1901/1903 -> 1904",
         run("noema", "queueR54", dup_names)
         == (0, "plans/hq/inbox_noema/n-1904-queueR54.md")),
        ("non-numeric ignored: r-843 + r-git-161926 -> r-844",
         run("ravi", "reply", ["r-843.md", "r-git-161926.md", "r-git-162305.md",
                               "README.md", "t-125.md", "None.md"])
         == (0, "plans/hq/inbox_ravi/r-844-reply.md")),
        ("other lead + lane names ignored",
         run("ravi", "reply", ["n-1904-queueR53.md", "exec2111.md", "r-10.md"])
         == (0, "plans/hq/inbox_ravi/r-11-reply.md")),
        ("exact-path reuse refused exit 3 (--id)",
         run("noema", "queueR50", dup_names, 1900)[0] == 3),
        ("numeric-id reuse, different slug, refused exit 3 (--id)",
         run("noema", "brandnew", dup_names, 1901)[0] == 3),
        ("free --id allocated",
         run("noema", "planned", dup_names, 1950)
         == (0, "plans/hq/inbox_noema/n-1950-planned.md")),
        ("bad slugs refused exit 2",
         all(run("noema", s, [])[0] == 2 for s in
             ["", "../evil", "a/b", "-lead", "trail-", "has space",
              "note.md", "under_score", "dot.name", "x" * 65, None])),
        ("good slugs ok: queueR52-r843, wake1718",
         run("noema", "queueR52-r843", [])[0] == 0
         and run("noema", "wake1718", [])[0] == 0),
        ("bad lead refused exit 2", run("execute", "x", [])[0] == 2),
        ("bad --id refused exit 2", run("noema", "x", [], 0)[0] == 2),
    ]
    cases += [
        ("alloc lock counts as existing id: lock 9 -> 10",
         run("noema", "x", ["plans/hq/inbox_noema/_alloc/n-9.lock"])
         == (0, "plans/hq/inbox_noema/n-10-x.md")),
        ("alloc lock id reuse refused exit 3 (--id)",
         run("noema", "x", ["n-9.lock"], 9)[0] == 3),
        ("other lead lock ignored",
         run("noema", "x", ["r-99.lock", "n-3-a.md"])
         == (0, "plans/hq/inbox_noema/n-4-x.md")),
    ]
    with tempfile.TemporaryDirectory() as d:
        tree = os.path.join(d, "tree.json")
        with open(tree, "w") as f:
            json.dump({"head": "abc", "entries": [
                {"path": "section-zero/jobs/plans/hq/inbox_noema/n-1904-queueR53.md"},
                {"path": "section-zero/jobs/plans/hq/inbox_ravi/r-9999.md"},
                {"path": "section-zero/jobs/plans/hq/inbox_execute/exec9999.md"},
                {"path": "section-zero/jobs/plans/hq/inbox_noema/n-ack-git.md"},
            ]}, f)
        names = os.path.join(d, "names.txt")
        with open(names, "w") as f:
            f.write("# comment\n\nr-843.md\nplans/hq/inbox_ravi/r-git-161926.md\n")
        with contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            cli = [
                ("CLI --tree-file filters to lead inbox -> n-1905",
                 reserve({"--lead": "noema", "--slug": "queueR54",
                          "--tree-file": tree}) == 0
                 and run("noema", "queueR54", names_from_tree(tree, "noema"))
                 == (0, "plans/hq/inbox_noema/n-1905-queueR54.md")),
                ("CLI nested GitHub tree shape -> n-1905 (wake1748)",
                 (lambda nt: run("noema", "wake1748", names_from_tree(nt, "noema"))
                  == (0, "plans/hq/inbox_noema/n-1905-wake1748.md"))(
                     (lambda f: (json.dump({"head": "abc", "tree": {"sha": "x", "tree": [
                         {"path": "section-zero/jobs/plans/hq/inbox_noema/n-1904-queueR53.md"},
                         {"path": "section-zero/jobs/plans/hq/inbox_ravi/r-9999.md"}]}}, f),
                         f.close(), f.name)[2])(open(os.path.join(d, "nested.json"), "w")))),
                ("CLI --names-file -> r-844 path",
                 reserve({"--lead": "ravi", "--slug": "reply",
                          "--names-file": names}) == 0
                 and run("ravi", "reply", names_from_file(names))
                 == (0, "plans/hq/inbox_ravi/r-844-reply.md")),
                ("CLI both input flags refused exit 2",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file": tree,
                          "--names-file": names}) == 2),
                ("CLI missing names file refused exit 2",
                 reserve({"--lead": "noema", "--slug": "x",
                          "--names-file": os.path.join(d, "nope.txt")}) == 2),
                ("CLI --lock-out writes lock, second reserve same id exit 3",
                 reserve({"--lead": "noema", "--slug": "queueR152",
                          "--names-file": names, "--lock-out": d}) == 0
                 and os.path.exists(os.path.join(
                     d, "plans/hq/inbox_noema/_alloc/n-1.lock"))
                 and reserve({"--lead": "noema", "--slug": "other",
                              "--names-file": names, "--lock-out": d,
                              "--id": "1"}) == 3),
                ("CLI non-integer --id refused exit 2",
                 reserve({"--lead": "noema", "--slug": "x", "--id": "1905x",
                          "--names-file": names}) == 2),
            ]
        cases += cli
        # watchdog1043 fail-closed tree plants
        def treefile(name, obj):
            fp = os.path.join(d, name)
            with open(fp, "w") as f:
                json.dump(obj, f)
            return fp
        good = [{"path": "section-zero/jobs/plans/hq/inbox_noema/n-5-a.md"}]
        with contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            cases += [
                ("truncated tree refused exit 2 (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("trunc.json", {"truncated": True,
                                                  "entries": good})}) == 2),
                ("nested truncated tree refused exit 2 (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("ntrunc.json", {"head": "h", "tree": {
                              "sha": "s", "truncated": True,
                              "tree": good}})}) == 2),
                ("entries without paths refused exit 2, never n-1 (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("nopath.json",
                                   {"entries": [{"sha": "a"}]})}) == 2),
                ("empty entries refused exit 2, never n-1 (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("empty.json", {"entries": []})}) == 2),
                ("tree with only other lead inbox refused exit 2 (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("wronglead.json", {"entries": [
                              {"path": "plans/hq/inbox_ravi/r-1808.md"}]})}) == 2),
                ("non-string path refused exit 2, no traceback (watchdog1043)",
                 reserve({"--lead": "noema", "--slug": "x", "--tree-file":
                          treefile("badpath.json",
                                   {"entries": [{"path": 123}]})}) == 2),
            ]
        # watchdog1743 in-flight scan plants (duplicate n-2263 mechanism)
        sib = os.path.join(d, "sibling-stream", "out")
        os.makedirs(sib)
        open(os.path.join(sib, "n-2263-queueR306.md"), "w").close()
        open(os.path.join(sib, "n-2264.lock"), "w").close()
        open(os.path.join(sib, "r-9999.md"), "w").close()
        with contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            cases += [
                ("in-flight note+lock counted: base names + sibling in-flight 2263/2264 -> 2265",
                 reserve({"--lead": "noema", "--slug": "watchdog1743",
                          "--names-file": names,
                          "--inflight-dir": os.path.join(d, "sibling-stream")}) == 0
                 and run("noema", "watchdog1743",
                         names_from_file(names)
                         + names_from_inflight([os.path.join(d, "sibling-stream")], "noema"))
                 == (0, "plans/hq/inbox_noema/n-2265-watchdog1743.md")),
                ("in-flight id reuse refused exit 3 (--id 2263)",
                 reserve({"--lead": "noema", "--slug": "gapquest3",
                          "--names-file": names, "--id": "2263",
                          "--inflight-dir": sib}) == 3),
                ("missing in-flight dir refused exit 2, never silent",
                 reserve({"--lead": "noema", "--slug": "x",
                          "--names-file": names,
                          "--inflight-dir": os.path.join(d, "nope")}) == 2),
            ]
    for label, ok in cases:
        print(("OK  " if ok else "FAIL"), label)
    n = sum(ok for _, ok in cases)
    print(f"selftest: {n}/{len(cases)}")
    return 0 if n == len(cases) else 1


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv[:1] == ["reserve"]:
        rest = argv[1:]
        if len(rest) % 2 or any(not a.startswith("--") for a in rest[::2]):
            print(__doc__, file=sys.stderr); return 2
        return reserve(dict(zip(rest[::2], rest[1::2])))
    print(__doc__, file=sys.stderr); return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
