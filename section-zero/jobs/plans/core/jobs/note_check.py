#!/usr/bin/env python3
"""Shared HQ-note proof (GATE 2026-12-15, rejection analysis: 153 of 1,162 review change lines = "HQ note check
too weak": `test -s` / bare grep passed a one-letter, wrong-instance or hand-numbered note).

One canonical checker for every note deliverable, replacing `test -s` / grep note checks:

  python3 plans/core/jobs/note_check.py <note> [--instance <id>] [--require k1,k2] [--words key:N[,key:N]]
                                         [--equal 'k=v;k2=v2'] [--git]

Proves, exit 0 only if all hold (exit 3 with one reason otherwise):
  1. file exists and has a real body: >= 1 non-header line carrying >= 3 distinct words (not whitespace, not one letter)
  2. header line 1 is `# <id> ...`; <id> equals the filename stem's id:
       numbered notes  r-N / n-N / t-N  -> header number == filename number (catches a hand-picked number that
                                            new_note.py would have rewritten), and no other note in the same
                                            directory carries that number (a collision = not created by new_note.py)
       instance notes  <instance_id>-<kind>.md -> header names that stem
  3. --instance: a line `instance: <id>` matches exactly AND the filename stem starts with <id>
  4. --require: each key present as `key: value`, value not empty/null/none/todo/tbd/?/x
  5. --words key:N: value has >= N distinct words;  --equal k=v: value equals exactly
  6. no unfilled template placeholder `<like_this>` anywhere in the note
  7. --git: the file is tracked at HEAD in its repository (it landed, not just written locally)
--selftest runs planted fails (empty, one letter, wrong header id, hand-written number, duplicate number,
wrong instance, missing key, placeholder left) and the good cases.
"""
import os, re, subprocess, sys, tempfile

BAD_VAL = {"", "null", "none", "todo", "tbd", "?", "x"}
NUMBERED = re.compile(r'^([rnt])-(\d+)$')


def _vals(text):
    v = {}
    for line in text.splitlines():
        m = re.match(r'^([A-Za-z_][\w-]*):\s*(.*?)\s*$', line)
        if m and m.group(1) not in v:
            v[m.group(1)] = m.group(2)
    return v


def check(path, instance=None, require=(), words=(), equal=(), git=False):
    if not os.path.isfile(path):
        return False, f"missing {path}"
    text = open(path, encoding="utf-8", errors="replace").read()
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return False, f"empty note {path}"
    stem = os.path.basename(path)[:-3] if path.endswith(".md") else os.path.basename(path)
    h = re.match(r'^#\s+(\S+)', lines[0])
    if not h:
        return False, "line 1 is not a '# <id> ...' header"
    hid = h.group(1).rstrip(":—-")
    num = NUMBERED.match(stem)
    if num:
        hm = NUMBERED.match(hid)
        if not hm or hm.group(1) != num.group(1) or hm.group(2) != num.group(2):
            return False, f"header id {hid!r} != filename {stem!r} (hand-numbered? create notes only with new_note.py)"
        d = os.path.dirname(path) or "."
        same = [f for f in os.listdir(d) if re.match(rf'^{num.group(1)}-{num.group(2)}(\D.*)?\.md$', f) and f != os.path.basename(path)]
        if same:
            return False, f"number {stem} also used by {same} (collision: not allocated by new_note.py)"
    elif hid != stem:
        return False, f"header id {hid!r} != filename stem {stem!r}"
    body = [l for l in lines[1:] if not re.match(r'^[A-Za-z_][\w-]*:\s', l)] or lines[1:]
    if not any(len(set(re.findall(r'[A-Za-z0-9][\w\'-]*', l.lower()))) >= 3 for l in body):
        return False, "no body line with >= 3 distinct words"
    v = _vals(text)
    if instance is not None:
        if v.get("instance") != instance:
            return False, f"instance {v.get('instance')!r} != {instance!r}"
        if stem != instance and not stem.startswith(instance + "-"):
            return False, f"filename {stem!r} is not instance {instance!r} or {instance + '-<kind>'!r}"
    for k in require:
        if v.get(k, "").strip().lower() in BAD_VAL:
            return False, f"note key {k} missing or empty"
    for k, n in words:
        if len(set(v.get(k, "").lower().split())) < n:
            return False, f"note {k} has fewer than {n} distinct words"
    for k, want in equal:
        if v.get(k) != want:
            return False, f"note {k} {v.get(k)!r} != {want!r}"
    ph = re.search(r'<[A-Za-z][A-Za-z0-9_-]*(?: [A-Za-z0-9_-]+)*>', text)
    if ph:
        return False, f"unfilled placeholder {ph.group(0)}"
    if git:
        # Landed means present at HEAD with these bytes: a staged-but-uncommitted
        # file is in the index (ls-files passes it) yet nothing has landed, and a
        # file edited after landing no longer matches the landed note.
        d = os.path.dirname(os.path.abspath(path))
        top = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode != 0:
            return False, f"{path} not in a git repository (not landed)"
        rel = os.path.relpath(os.path.abspath(path), top.stdout.strip())
        if rel.startswith(".."):
            return False, f"{path} outside its git repository (not landed)"
        r = subprocess.run(["git", "-C", top.stdout.strip(), "show", f"HEAD:{rel}"], capture_output=True)
        if r.returncode != 0:
            return False, f"{path} not at HEAD (not landed)"
        if r.stdout != open(path, "rb").read():
            return False, f"{path} differs from HEAD (edited after landing?)"
    return True, f"note {stem} proven"


def _parse(argv):
    a = {"require": [], "words": [], "equal": [], "instance": None, "git": False}
    path, i, seen = None, 0, set()
    while i < len(argv):
        x = argv[i]
        if x in ("--instance", "--require", "--words", "--equal"):
            if x in seen:
                raise ValueError(f"duplicate flag {x}")
            seen.add(x)
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                raise ValueError(f"{x} needs a value")
            val = argv[i + 1]; i += 2
            if x == "--instance":
                a["instance"] = val
            elif x == "--require":
                a["require"] = [k for k in val.split(",") if k]
                if not a["require"]:
                    raise ValueError("--require needs at least one key")
            elif x == "--words":
                for part in val.split(","):
                    k, sep, n = part.partition(":")
                    if not sep or not k or not re.fullmatch(r"[0-9]+", n) or int(n) < 1:
                        raise ValueError(f"--words entry {part!r} is not key:positive-count")
                    a["words"].append((k, int(n)))
            else:
                for part in val.split(";"):
                    k, sep, want = part.partition("=")
                    if not sep or not k:
                        raise ValueError(f"--equal entry {part!r} is not key=value")
                    a["equal"].append((k, want))
        elif x == "--git":
            if x in seen:
                raise ValueError("duplicate flag --git")
            seen.add(x); a["git"] = True; i += 1
        elif x.startswith("-"):
            raise ValueError(f"unknown flag {x}")
        else:
            if path is not None:
                raise ValueError("more than one note path")
            path = x; i += 1
    return path, a

def selftest():
    d = tempfile.mkdtemp()
    def mk(name, body):
        p = os.path.join(d, name); open(p, "w").write(body); return p
    good_i = mk("JOB-u1-3-submit.md", "# JOB-u1-3-submit — sealed\ninstance: JOB-u1-3\nresult: plan rows written and checked\n\nAll twelve rows cite a panel.\n")
    good_r = mk("r-41.md", "# r-41 — wake 1432: reviews landed\n\nThree reviews landed in commit abc123, two accepts.\n")
    cases = [
        ("good instance note", check(good_i, "JOB-u1-3", ["result"], [("result", 3)]), True),
        ("good numbered note", check(good_r), True),
        ("empty", check(mk("JOB-e-submit.md", "   \n\n")), False),
        ("one letter", check(mk("JOB-o-submit.md", "x\n")), False),
        ("header only, one-letter body", check(mk("JOB-h-submit.md", "# JOB-h-submit\ninstance: JOB-h\nx\n"), "JOB-h"), False),
        ("wrong header id", check(mk("JOB-w-submit.md", "# JOB-other-submit\ninstance: JOB-w\nreal words in the body\n"), "JOB-w"), False),
        ("hand-written number", check(mk("r-50.md", "# r-49 — copied header\n\nthree real words here\n")), False),
        ("duplicate number", (mk("n-60.md", "# n-60 — a\n\nfirst note real words\n"),
                              check(mk("n-60-b.md", "# n-60 — b\n\nsecond note real words\n")))[1], False),
        ("wrong instance", check(good_i, "JOB-u1-4"), False),
        ("missing key", check(good_i, "JOB-u1-3", ["verdict"]), False),
        ("too few words", check(good_i, "JOB-u1-3", [], [("result", 9)]), False),
        ("equal mismatch", check(good_i, "JOB-u1-3", [], [], [("result", "other")]), False),
        ("placeholder left", check(mk("JOB-p-submit.md", "# JOB-p-submit\ninstance: JOB-p\nresult: wrote <asset_id> to the registry\n"), "JOB-p"), False),
        ("--git untracked", check(good_r, git=True), False),
        ("placeholder uppercase", check(mk("JOB-q-submit.md", "# JOB-q-submit\ninstance: JOB-q\nresult: wrote <ASSET_ID> to the registry\n"), "JOB-q"), False),
        ("placeholder hyphen", check(mk("JOB-s-submit.md", "# JOB-s-submit\ninstance: JOB-s\nresult: wrote <asset-id> to the registry\n"), "JOB-s"), False),
        ("instance prefix collision", check(mk("JOB-u1-30-submit.md", "# JOB-u1-30-submit\ninstance: JOB-u1-3\nresult: plan rows written and checked\n"), "JOB-u1-3"), False),
    ]
    # --git: staged-but-uncommitted is in the index, not at HEAD; committed bytes pass.
    subprocess.run(["git", "init", "-q", d], capture_output=True)
    subprocess.run(["git", "-C", d, "config", "user.email", "a@b.c"], capture_output=True)
    subprocess.run(["git", "-C", d, "config", "user.name", "a"], capture_output=True)
    subprocess.run(["git", "-C", d, "add", "r-41.md"], capture_output=True)
    cases.append(("--git staged not landed", check(good_r, git=True), False))
    subprocess.run(["git", "-C", d, "commit", "-qm", "note"], capture_output=True)
    cases.append(("--git committed", check(good_r, git=True), True))
    for argv in (["x.md", "--instance"], ["x.md", "--words", "result:abc"], ["x.md", "--words", "result:-1"],
                 ["x.md", "--words", "result:0"], ["--bogus", "x.md"], ["x.md", "y.md"],
                 ["x.md", "--require", "a", "--require", "b"], ["x.md", "--equal", "result"]):
        try:
            _parse(argv); cases.append((f"parse refuses {argv}", (True, ""), False))
        except ValueError:
            cases.append((f"parse refuses {argv}", (False, ""), False))
    ok = sum((r[0] is want) for _, r, want in cases)
    for name, r, want in cases:
        if r[0] is not want: print("FAIL", name, r)
    print(f"note_check selftest {ok}/{len(cases)}")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        sys.exit(selftest())
    try:
        path, a = _parse(sys.argv[1:])
    except ValueError as e:
        print(f"REFUSED {e}"); sys.exit(2)
    if not path:
        print(__doc__); sys.exit(2)
    ok, why = check(path, a["instance"], a["require"], a["words"], a["equal"], a["git"])
    print(("OK " if ok else "REFUSED ") + why)
    sys.exit(0 if ok else 3)
