#!/usr/bin/env python3
"""adhoc_checks — proof gate for AD-HOC deliverables (Noema AD-HOC r6).

Usage:
  adhoc_checks.py proof --deliverable FILE --proof-cmd CMD
                        --proof-sha256 HEX64 [--pinned path:sha256,...|none]
  adhoc_checks.py --selftest

Exit 0 only if: sha256(CMD) == HEX64 (exact string, no trailing newline);
CMD is a single command with args (no shell operators, no single quote);
CMD embeds neither FILE nor its basename (cmp -s <deliverable> sealed
gibberish, r6); every file CMD references is pinned by content sha in
--pinned (a basename-checking external script sealed gibberish, r6; bare
command names are not file references, /dev/null is allowed); CMD exits 0
on FILE and refuses a same-size corrupted copy (first byte flipped) run
under the SAME basename in a temp dir (the old mktemp path let proofs
refuse the copy for path/identity reasons, never content).
Mint runs this same command on a good example deliverable before minting,
so an embedding or unpinned-file proof refuses the mint; the deliverable
check reruns it, so a skipped mint still cannot seal. Interpreter module
and inline-code forms (python3 -m <module>, python3 -c, sh -c, node -e)
refuse outright (Noema AD-HOC r7): the module token is no file reference,
so "python3 -m evilmod" with pinned none sealed gibberish by checking
the handed path, never the content. A script-file proof stays allowed
only pinned by content sha in --pinned.
"""
import hashlib, os, re, shlex, shutil, subprocess, sys, tempfile

SHELL_META = ("|", ";", "&", ">", "<", "`", "$(", "\n")
FILE_EXT = (".py", ".sh", ".js", ".json", ".md", ".txt", ".csv", ".tsv",
            ".png", ".jpg", ".jpeg", ".wav", ".mp3", ".mp4", ".pdf",
            ".html", ".yaml", ".yml", ".toml")


INTERPRETERS = {"python", "node", "deno", "ruby", "perl", "sh", "bash",
                "zsh", "dash", "ksh", "php", "lua", "rscript", "osascript"}
WRAPPERS = {"env", "xargs", "timeout", "nice", "nohup", "stdbuf", "command"}


def inline_form(argv):
    """Interpreter module/inline-code form (Noema AD-HOC r7), or None.
    Only the command position counts (argv[0], or argv[1] behind a plain
    wrapper like env), so grep -c/-e pattern proofs stay legal."""
    for i, tok in enumerate(argv[:2]):
        name = re.sub(r"[\d.]+$", "", os.path.basename(tok).lower())
        if name not in INTERPRETERS:
            if i == 0 and name in WRAPPERS:
                continue
            return None
        for flag in argv[i + 1:]:
            if flag == "--" or not flag.startswith("-"):
                break  # script path reached; later flags are the script's
            if flag in ("-m", "-c", "-e", "-p", "--eval", "--module", "-") \
                    or re.fullmatch(r"-[a-zA-Z]*[mce][a-zA-Z]*", flag) \
                    or flag.startswith(("--eval=", "-c", "-e")) and len(flag) > 2 \
                    and name in ("python", "node", "ruby", "perl", "php"):
                return f"{tok} {flag}"
        return None
    return None


def refuse(msg):
    print(f"ADHOC REFUSED: {msg}")
    return 3


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def referenced_files(cmd):
    """File paths CMD references: absolute/relative path tokens, known
    file extensions, or tokens that exist as files. Bare command names
    and plain pattern args (grep a/b) are not file references."""
    refs = []
    for tok in shlex.split(cmd):
        t = tok.split("=", 1)[-1] if "=" in tok and "/" in tok else tok
        if t == "/dev/null":
            continue
        if (t.startswith(("/", "./", "../", "~/")) or t.lower().endswith(FILE_EXT)
                or os.path.isfile(t)):
            refs.append(t)
    return refs


def cmd_proof(a):
    deliverable, cmd, pin = a["deliverable"], a["proof_cmd"], a["proof_sha256"]
    if not os.path.isfile(deliverable) or os.path.getsize(deliverable) == 0:
        return refuse(f"deliverable {deliverable!r} missing or empty")
    if hashlib.sha256(cmd.encode()).hexdigest() != (pin or "").lower():
        return refuse("proof_cmd_sha256 != sha256 of the exact proof_cmd string "
                      "(worker-swapped proof)")
    if "'" in cmd or any(m in cmd for m in SHELL_META):
        return refuse(f"proof_cmd {cmd!r} is not a single command with args "
                      "(shell operator or single quote)")
    base = os.path.basename(deliverable)
    if deliverable in cmd or base in cmd:
        return refuse(f"proof_cmd {cmd!r} embeds the deliverable path/basename "
                      f"{base!r}; it must prove the file it is handed, not "
                      "compare the deliverable to itself")
    pinned = {}
    raw = (a.get("pinned") or "none").strip()
    if raw and raw != "none":
        for item in raw.split(","):
            path, _, sha = item.rpartition(":")
            if not path or not re.fullmatch(r"[0-9a-fA-F]{64}", sha):
                return refuse(f"--pinned entry {item!r} is not path:sha256")
            pinned[path] = sha.lower()
    for path, sha in pinned.items():
        if not os.path.isfile(path) or file_sha(path) != sha:
            return refuse(f"pinned proof file {path!r} missing or sha256 "
                          "differs from its mint pin")
    for ref in referenced_files(cmd):
        if ref not in pinned:
            return refuse(f"proof_cmd references file {ref!r} not pinned by "
                          "content sha in source/target_files (--pinned)")
    try:
        argv = shlex.split(cmd)
    except ValueError as e:
        return refuse(f"proof_cmd does not parse: {e}")
    if not argv:
        return refuse("proof_cmd is empty")
    bad_form = inline_form(argv)
    if bad_form:
        return refuse(f"proof_cmd {cmd!r} is an interpreter module/inline-code "
                      f"form ({bad_form}); its code is no pinned file, so it "
                      "can check the handed path instead of the content "
                      "(Noema AD-HOC r7) — use a script file pinned by "
                      "content sha in --pinned")
    good = subprocess.run(argv + [deliverable], capture_output=True)
    if good.returncode != 0:
        return refuse(f"proof_cmd exits {good.returncode} on the deliverable")
    with tempfile.TemporaryDirectory() as d:
        corrupted = os.path.join(d, base)  # same basename as the deliverable
        shutil.copyfile(deliverable, corrupted)
        data = bytearray(open(corrupted, "rb").read())
        data[0] ^= 255
        open(corrupted, "wb").write(data)
        assert os.path.getsize(corrupted) == os.path.getsize(deliverable)
        bad = subprocess.run(argv + [corrupted], capture_output=True)
        if bad.returncode == 0:
            return refuse("proof_cmd exits 0 on a same-size corrupted copy "
                          "(first byte flipped, same basename); it proves "
                          "nothing about the content")
    print(f"ADHOC PROOF OK {base} proven, corrupted copy refused")
    return 0


def selftest():
    ok = total = 0
    def check(name, got, want):
        nonlocal ok, total
        total += 1
        if got == want:
            ok += 1
        else:
            print(f"SELFTEST FAIL {name}: exit {got}, want {want}")
    with tempfile.TemporaryDirectory() as d:
        deliverable = os.path.join(d, "out.txt")
        open(deliverable, "w").write("hello world\n")
        def run(cmd, pinned="none", target=deliverable):
            return cmd_proof({"deliverable": target, "proof_cmd": cmd,
                              "proof_sha256": hashlib.sha256(cmd.encode()).hexdigest(),
                              "pinned": pinned})
        check("good grep proof accepted", run("grep -q hello"), 0)
        # Noema AD-HOC r6 planted: self-compare and basename external script
        gibberish = os.path.join(d, "gib.txt")
        open(gibberish, "wb").write(b"\x00\x01\x02 gibberish bytes")
        check("cmp self-compare refused (r6)",
              run(f"cmp -s {gibberish}", target=gibberish), 3)
        check("basename embed refused (r6)",
              run("grep -q gib.txt", target=gibberish), 3)
        script = os.path.join(d, "pathcheck.py")
        open(script, "w").write(
            "import os,sys; sys.exit(0 if os.path.basename(sys.argv[1])"
            "=='gib.txt' else 1)\n")
        check("unpinned external script refused (r6)",
              run(f"python3 {script}", target=gibberish), 3)
        # pinned by content sha, the same script still cannot seal gibberish:
        # the corrupted copy keeps the basename, so it exits 0 on it too
        check("pinned basename script refused on corrupted copy (r6)",
              run(f"python3 {script}", pinned=f"{script}:{file_sha(script)}",
                  target=gibberish), 3)
        check("pinned sha mismatch refused",
              run(f"python3 {script}", pinned=f"{script}:{'0'*64}",
                  target=gibberish), 3)
        # Noema AD-HOC r7 planted: interpreter module/inline forms sealed
        # gibberish (module token is no file reference, pinned none)
        check("python3 -m module proof refused (r7)",
              run("python3 -m evilmod", target=gibberish), 3)
        check("python3 -c inline proof refused (r7)",
              run("python3 -c pass", target=gibberish), 3)
        check("sh -c inline proof refused (r7)",
              run("sh -c true", target=gibberish), 3)
        check("node -e inline proof refused (r7)",
              run("node -e 1", target=gibberish), 3)
        check("env python3 -m module proof refused (r7)",
              run("env python3 -m evilmod", target=gibberish), 3)
        # honest forms stay legal: grep flags, pinned content script
        check("grep -c proof accepted (r7 honest)",
              run("grep -c hello"), 0)
        content = os.path.join(d, "contentcheck.py")
        open(content, "w").write(
            "import sys; sys.exit(0 if b'hello' in open(sys.argv[1],'rb')"
            ".read() else 1)\n")
        check("pinned content script accepted (r7 honest)",
              run(f"python3 {content}", pinned=f"{content}:{file_sha(content)}"), 0)
        check("size-only proof refused", run("test -s"), 3)
        check("bare true refused", run("true"), 3)
        check("shell operator refused", run("grep -q hello | cat"), 3)
        swapped = cmd_proof({"deliverable": deliverable, "proof_cmd": "true",
                             "proof_sha256": hashlib.sha256(
                                 b"grep -q hello").hexdigest(),
                             "pinned": "none"})
        check("swapped proof refused by sha pin", swapped, 3)
    print(f"adhoc_checks selftest {ok}/{total}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(selftest())
    if not args or args[0] != "proof":
        print(__doc__); sys.exit(2)
    a, i = {}, 1
    while i < len(args):
        if args[i].startswith("--") and i + 1 < len(args):
            a[args[i][2:].replace("-", "_")] = args[i + 1]; i += 2
        else:
            print(__doc__); sys.exit(2)
    if not {"deliverable", "proof_cmd", "proof_sha256"} <= set(a):
        print(__doc__); sys.exit(2)
    sys.exit(cmd_proof(a))
