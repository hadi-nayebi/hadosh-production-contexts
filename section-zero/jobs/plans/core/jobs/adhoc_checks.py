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
only pinned by content sha in --pinned. The scan walks the WHOLE command position
(Noema AD-HOC r8): wrapper options/assignments/durations (env FOO=bar,
env -i, timeout 5, nice -n 5) and interpreter options with values
(python3 -W ignore -m, python3 -X dev -m) cannot hide a module/inline
form; awk inline program, php -r and deno eval are inline code; a bare
argv0 resolving outside the system dirs refuses unless its resolved
path is content-pinned in --pinned.
"""
import hashlib, os, re, shlex, shutil, subprocess, sys, tempfile

SHELL_META = ("|", ";", "&", ">", "<", "`", "$(", "\n")
FILE_EXT = (".py", ".sh", ".js", ".json", ".md", ".txt", ".csv", ".tsv",
            ".png", ".jpg", ".jpeg", ".wav", ".mp3", ".mp4", ".pdf",
            ".html", ".yaml", ".yml", ".toml", ".awk", ".lua", ".php",
            ".rb", ".pl", ".r", ".ts", ".groovy", ".tcl")


INTERPRETERS = {"python", "node", "bun", "deno", "ruby", "perl", "sh", "bash",
                "zsh", "dash", "ksh", "fish", "csh", "tcsh", "php", "lua",
                "rscript", "osascript", "tclsh", "groovy", "pwsh",
                "powershell", "xonsh", "nu", "elvish"}
AWKS = {"awk", "gawk", "mawk", "nawk", "busybox-awk"}
# Package runners fetch/run unpinned code by name (same class as -m).
RUNNERS = {"npx", "bunx", "uvx", "pipx", "pnpx"}
SYSTEM_DIRS = ("/usr/bin", "/bin", "/usr/sbin", "/sbin",
               "/usr/local/bin", "/usr/local/sbin")
# Short options that take a value, per interpreter (attached or separate),
# so a value never hides a later -m/-c/-e (python3 -W ignore -m evilmod).
VALUE_OPTS = {
    "python": set("WXQ"), "node": set("rC"), "bun": set("r"),
    "ruby": set("IrEe"), "perl": set("IMm"), "php": set("cdzfSt"),
    "lua": set("l"), "rscript": set(), "osascript": set("l"),
    "groovy": set("cp"), "pwsh": set(), "powershell": set(),
    "sh": set("o"), "bash": set("o"), "zsh": set("o"), "dash": set("o"),
    "ksh": set("o"), "fish": set(), "csh": set(), "tcsh": set(),
    "tclsh": set(), "deno": set(), "xonsh": set(), "nu": set(),
    "elvish": set(),
}
# ruby -e / perl -e / php -r are code; ruby -r and perl -m/-M load pinned-
# by-name libraries, so they are inline-class too. php -R/-F/-B/-E take code.
INLINE_OPTS = {
    "python": set("mc"),
    "ruby": set("erI"), "perl": set("eEIMm"), "php": set("rRFBE"),
    "node": set("ep" "r"), "bun": set("er"),
    "lua": set("e"), "rscript": set("e"), "osascript": set("e"),
    "groovy": set("e"), "tclsh": set(), "deno": set("e"),
    "pwsh": set("c"), "powershell": set("c"),
}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "csh", "tcsh",
          "xonsh", "nu", "elvish"}
# Wrapper options: name -> (short value opts, long value opts, skip tokens
# after options: assignments/duration/mask/priority/lockfile)
WRAPPER_VALUE = {
    "env": (set("uCS"), {"--unset", "--chdir", "--split-string"}, "assign"),
    "timeout": (set("ks"), {"--kill-after", "--signal"}, "duration"),
    "nice": (set("n"), {"--adjustment"}, None),
    "xargs": (set("ILnPsdEa"), {"--replace", "--max-lines", "--max-args",
             "--max-procs", "--max-chars", "--delimiter", "--eof",
             "--arg-file"}, None),
    "stdbuf": (set("ioe"), {"--input", "--output", "--error"}, None),
    "command": (set(), set(), None),
    "nohup": (set(), set(), None),
    "sudo": (set("ugphCTD"), {"--user", "--group", "--prompt", "--host",
             "--chdir", "--command-timeout", "--close-from"}, "assign"),
    "doas": (set("uC"), set(), None),
    "time": (set("of"), {"--output", "--format"}, None),
    "ionice": (set("cnpP"), {"--class", "--classdata", "--pid"}, None),
    "chrt": (set("pTDP"), {"--sched-runtime", "--sched-deadline",
             "--sched-period"}, "number"),
    "taskset": (set("cp"), {"--cpu-list", "--pid"}, "mask"),
    "setsid": (set(), set(), None),
    "flock": (set("wE"), {"--timeout", "--conflict-exit-code"}, "lockfile"),
    "unbuffer": (set("p"), set(), None),
    # r9: unshare/setpriv were outside the scan list and hid python3 -m.
    "unshare": (set(), {"--map-user", "--map-group", "--map-users",
                        "--map-groups", "--setuid", "--setgid",
                        "--mount-proc", "--propagation"}, None),
    "setpriv": (set(), {"--reuid", "--regid", "--groups", "--securebits",
                        "--bounding-set", "--inh-caps", "--ambient-caps",
                        "--pdeathsig", "--dumpable", "--selinux-label",
                        "--apparmor-profile"}, None),
    "nsenter": (set("t"), {"--target", "--wd", "--setuid", "--setgid"}, None),
    "systemd-run": (set("pE"), {"--property", "--setenv", "--unit",
                                "--description", "--working-directory",
                                "--uid", "--gid"}, None),
    "chroot": (set(), {"--userspec", "--groups"}, "lockfile"),
    "fakeroot": (set("lib"), {"--lib"}, None),
    "watch": (set("n"), {"--interval"}, None),
    "bwrap": (set(), {"--bind", "--ro-bind", "--dev-bind", "--tmpfs",
                      "--proc", "--dev", "--setenv", "--chdir", "--uid",
                      "--gid", "--hostname", "--seccomp", "--file",
                      "--bind-data", "--ro-bind-data", "--symlink",
                      "--dir", "--remount-ro", "--perms", "--size"}, None),
    "firejail": (set(), set(), None),
    "proot": (set("bqRSw"), {"--bind", "--rootfs", "--cwd"}, None),
    "capsh": (set(), {"--uid", "--gid", "--groups", "--caps", "--inh",
                      "--addamb"}, None),
}
WRAPPERS = set(WRAPPER_VALUE) | {"busybox"}


def _name(tok):
    return re.sub(r"[\d.]+$", "", os.path.basename(tok).lower())


def _skip_wrapper(name, argv, i):
    """Index of the command token behind wrapper argv[i], or a refusal
    string for wrapper forms that carry code themselves (env -S, flock -c,
    command -v)."""
    if name == "busybox":  # applet name is the command position
        return i + 1
    short_val, long_val, skip = WRAPPER_VALUE[name]
    j = i + 1
    while j < len(argv):
        tok = argv[j]
        if tok == "--":
            j += 1
            break
        if re.match(r"^[A-Za-z_][\w]*=", tok) and name in ("env", "sudo"):
            # r9: env PYTHONPATH=evil shadowed a pinned script import.
            # Code-search / loader / PATH assignments refuse outright.
            var = tok.split("=", 1)[0]
            if var in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP",
                       "NODE_PATH", "NODE_OPTIONS", "PERL5LIB", "PERLLIB",
                       "PERL5OPT", "RUBYLIB", "RUBYOPT", "LD_PRELOAD",
                       "LD_LIBRARY_PATH", "DYLD_INSERT_LIBRARIES",
                       "DYLD_LIBRARY_PATH", "AWKPATH", "AWKLIBPATH",
                       "LUA_PATH", "LUA_CPATH", "PATH", "BASH_ENV", "ENV"):
                return f"{argv[i]} {var}= (code-search environment)"
            j += 1
            continue
        if tok.startswith("--"):
            opt, eq, _v = tok.partition("=")
            if opt in long_val:
                if name == "env" and opt == "--split-string":
                    return f"{argv[i]} --split-string"
                j += 1 if eq else 2
                continue
            j += 1  # boolean long option
            continue
        if tok.startswith("-") and len(tok) > 1:
            if name == "nice" and re.fullmatch(r"-\d+", tok):
                j += 1
                continue
            if name == "command" and any(c in tok[1:] for c in "vV"):
                return f"{argv[i]} {tok}"
            if name == "flock" and "c" in tok[1:]:
                return f"{argv[i]} -c"
            if name == "env" and "S" in tok[1:]:
                return f"{argv[i]} -S"
            consumed = 1
            for k, ch in enumerate(tok[1:]):
                if ch in short_val:
                    if k == len(tok) - 2:  # value is the next token
                        consumed = 2
                    break
            j += consumed
            continue
        break
    if skip == "duration" and j < len(argv) and re.fullmatch(
            r"(\d*\.?\d+|\d+\.)[smhd]?|inf(inity)?", argv[j]):
        j += 1
    elif skip == "number" and j < len(argv) and re.fullmatch(r"\d+", argv[j]):
        j += 1
    elif skip == "mask" and j < len(argv) and re.fullmatch(
            r"(0[xX])?[0-9a-fA-F,.-]+", argv[j]) and _name(argv[j]) not in (
            INTERPRETERS | WRAPPERS | AWKS):
        j += 1
    elif skip == "lockfile" and j < len(argv):
        j += 1  # flock <lockfile> <command>; lockfile itself is no code
    return j


def _interpreter_form(name, argv, i):
    """Inline/module form behind interpreter argv[i], or None when a
    script-file token is reached (later flags are the script's). Scans
    every option before the script, consuming option values, so
    python3 -W ignore -m / -X dev -m cannot hide the module form."""
    if name == "deno":
        j = i + 1
        while j < len(argv) and argv[j].startswith("-"):
            j += 1
        if j >= len(argv):
            return f"{argv[i]} (no subcommand)"
        sub = argv[j]
        if sub in ("eval", "repl"):
            return f"{argv[i]} {sub}"
        if sub not in ("run", "check", "test", "fmt", "lint", "compile"):
            return f"{argv[i]} {sub}"
        argv, i = argv[j:], 0  # scan run-flags for --eval before script
        name = "node"
    inline = INLINE_OPTS.get(name, set("c") if name in SHELLS else set("ce"))
    value = VALUE_OPTS.get(name, set())
    j = i + 1
    while j < len(argv):
        tok = argv[j]
        if tok == "--":
            j += 1
            break
        if not tok.startswith("-") or tok == "-":
            if tok == "-":
                return f"{argv[i]} -"
            return None  # script file reached
        if tok.startswith("--"):
            opt = tok[2:].split("=", 1)[0]
            if opt in ("eval", "module", "command", "print", "source",
                       "run", "execute", "require", "import", "loader",
                       "experimental-loader", "preload"):
                return f"{argv[i]} --{opt}"
            if "=" not in tok and opt in (
                    "require", "import", "loader", "input-type", "conditions",
                    "check-hash-based-pycs", "max-old-space-size",
                    "max-semi-space-size", "stack-size", "cpu-prof-dir",
                    "heap-prof-dir", "redirect-warnings", "trace-event-categories",
                    "experimental-loader", "preserve-symlinks-main"):
                j += 2
            elif "=" not in tok and j + 1 < len(argv) and not argv[j + 1].startswith("-") \
                    and opt not in ("trace-warnings", "no-warnings",
                                    "experimental-vm-modules", "inspect",
                                    "inspect-brk", "enable-source-maps",
                                    "throw-deprecation", "no-deprecation",
                                    "trace-deprecation", "trace-uncaught",
                                    "abort-on-uncaught-exception",
                                    "unhandled-rejections", "allow-read",
                                    "allow-write", "allow-net", "allow-env",
                                    "allow-run", "allow-all", "allow-ffi",
                                    "allow-sys", "allow-hrtime", "unstable",
                                    "quiet", "cached-only", "no-remote",
                                    "reload", "check", "watch", "frozen"):
                j += 2  # unknown long option: assume it takes the value
            else:
                j += 1
            continue
        # short option cluster, e.g. -Wignore, -uW ignore, -cCODE
        consumed = 1
        for k, ch in enumerate(tok[1:]):
            if ch in inline:
                return f"{argv[i]} -{ch}"
            if ch in value:
                if name == "php" and ch == "f":
                    return None  # php -f <script>: script reached
                if k == len(tok) - 2:
                    consumed = 2  # value is the next token
                break
            if ch not in "uBEIsORvdbqPLhsxXntfglwaA" and name == "python":
                # unknown python flag: assume a value follows, never let
                # it hide a later -m/-c behind its value token
                if k == len(tok) - 2 and j + 1 < len(argv) \
                        and not argv[j + 1].startswith("-"):
                    consumed = 2
                break
        j += consumed
    return f"{argv[i]} (no script file)"


def _awk_form(argv, i):
    """awk inline program (Noema AD-HOC r8): the first non-option token
    is program text unless -f/--file/--exec named a program file."""
    j, have_file = i + 1, False
    while j < len(argv):
        tok = argv[j]
        if tok == "--":
            j += 1
            break
        if not tok.startswith("-") or tok == "-":
            break
        if tok.startswith("--"):
            opt, eq, _v = tok.partition("=")
            if opt in ("--source",):
                return f"{argv[i]} --source"
            if opt in ("--file", "--exec"):
                have_file = True
            j += 1 if eq or opt in ("--traditional", "--posix", "--lint",
                                     "--sandbox", "--bignum", "--non-decimal-data",
                                     "--optimize", "--pretty-print",
                                     "--profile", "--debug", "--gen-po",
                                     "--characters-as-bytes", "--csv",
                                     "--use-lc-numeric", "--re-interval") else 2
            continue
        consumed = 1
        for k, ch in enumerate(tok[1:]):
            if ch == "e":
                return f"{argv[i]} -e"
            if ch in "FvfW":
                if ch == "f":
                    have_file = True
                if k == len(tok) - 2:
                    consumed = 2
                break
        j += consumed
    if j >= len(argv):
        # awk -f <pinned program> alone: the appended deliverable is data
        return None if have_file else f"{argv[i]} (no program)"
    if not have_file:
        return f"{argv[i]} <inline program>"
    return None


def command_scan(argv):
    """Walk the whole command position (Noema AD-HOC r8): through any
    chain of wrappers with their options/assignments/durations, then
    judge the effective command. Returns (bad_form_or_None, [command
    tokens]) where command tokens are every wrapper plus the effective
    command, for the bare-argv0 system-dir check."""
    tokens, i = [], 0
    while i < len(argv):
        tok, name = argv[i], _name(argv[i])
        tokens.append(tok)
        if name in RUNNERS:
            return f"{tok} (package runner)", tokens
        if name in WRAPPERS:
            nxt = _skip_wrapper(name, argv, i)
            if isinstance(nxt, str):
                return nxt, tokens
            if nxt >= len(argv):
                return f"{tok} (no command)", tokens
            i = nxt
            continue
        if name in AWKS:
            return _awk_form(argv, i), tokens
        if name in INTERPRETERS:
            return _interpreter_form(name, argv, i), tokens
        # r9: close the whole command position beyond the named wrapper
        # list — an unknown bare system command that takes a command
        # (unshare/setpriv class) cannot hide an interpreter module/
        # inline form later in argv. Scan any later interpreter/
        # wrapper/awk/runner token that carries options.
        # r10: whatever follows it, not only a dash — dbus-run-session /
        # xvfb-run / runuser hid an awk inline program (next token is
        # program text) and dbus-run-session hid env PYTHONPATH= behind
        # the unknown wrapper, sealing gibberish.
        for k in range(i + 1, len(argv)):
            kn = _name(argv[k])
            if kn in INTERPRETERS | AWKS | RUNNERS | WRAPPERS:
                bad, sub = command_scan(argv[k:])
                if bad:
                    return bad, tokens + sub
                tokens.append(argv[k])
                break
        return None, tokens
    return "(empty command)", tokens


def inline_form(argv):
    return command_scan(argv)[0]


def refuse(msg):
    print(f"ADHOC REFUSED: {msg}")
    return 3


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def referenced_files(cmd):
    """File paths CMD references: absolute/relative path tokens, known
    file extensions, tokens that exist as files, and attached or
    separate -f/--file/--exec references (r9: awk -fpatterns and
    grep -q -fpatfile sealed with the pattern/program file unpinned;
    a -f value is a file whatever its name). Bare command names and
    plain pattern args (grep a/b) are not file references."""
    refs = []
    toks = shlex.split(cmd)
    for idx, tok in enumerate(toks):
        t = tok
        if tok in ("-f", "--file", "--exec") and idx + 1 < len(toks):
            refs.append(toks[idx + 1]); continue
        # r10: clustered attached -f anywhere in a short-option cluster
        # (grep -qfpatfile, sed -nfscript) is a file reference too; only
        # a token starting -f was treated as one, so the pattern/script
        # file sealed unpinned.
        m = re.match(r"^--(?:file|exec)=(.+)$", tok) or \
            re.match(r"^-[A-Za-z]*?f(.+)$", tok)
        if m:
            refs.append(m.group(1)); continue
        m = re.match(r"^--?[A-Za-z][\w-]*=(.+)$", tok)
        if m and ("/" in m.group(1) or m.group(1).lower().endswith(FILE_EXT)):
            t = m.group(1)
        elif "=" in tok and "/" in tok and not re.match(r"^[A-Za-z_][\w]*=", tok):
            t = tok.split("=", 1)[-1]
        if t == "/dev/null":
            continue
        if os.path.dirname(os.path.realpath(t)) in SYSTEM_DIRS and "/" in t:
            continue  # system binary by absolute path, like a bare name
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
    bad_form, cmd_tokens = command_scan(argv)
    if bad_form:
        return refuse(f"proof_cmd {cmd!r} is an interpreter module/inline-code "
                      f"form ({bad_form}); its code is no pinned file, so it "
                      "can check the handed path instead of the content "
                      "(Noema AD-HOC r7/r8) — use a script file pinned by "
                      "content sha in --pinned")
    for tok in cmd_tokens:
        if "/" in tok:
            continue  # path form: referenced_files pin gate covers it
        resolved = shutil.which(tok)
        if not resolved:
            return refuse(f"proof_cmd bare command {tok!r} does not resolve "
                          "on PATH")
        real = os.path.realpath(resolved)
        if os.path.dirname(real) not in SYSTEM_DIRS and \
                pinned.get(real, pinned.get(resolved)) != file_sha(real):
            return refuse(f"proof_cmd bare command {tok!r} resolves to "
                          f"{real!r} outside the system dirs and is not "
                          "content-pinned by that resolved path in --pinned "
                          "(Noema AD-HOC r8)")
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
        # Noema AD-HOC r8 planted: wrappers/options hiding -m, awk/php/deno
        # inline code, bare PATH command outside the system dirs
        for form in ("env FOO=bar python3 -m evilmod",
                     "env -i python3 -m evilmod",
                     "timeout 5 python3 -m evilmod",
                     "nice -n 5 python3 -m evilmod",
                     "env FOO=bar timeout 5 nice -n 5 python3 -m evilmod",
                     "python3 -W ignore -m evilmod",
                     "python3 -X dev -m evilmod",
                     "awk BEGIN{exit(ARGV[1]!~/plans/)}",
                     "php -r code",
                     "deno eval code"):
            check(f"r8 form refused: {form}", run(form, target=gibberish), 3)
        bindir = os.path.join(d, "bin"); os.makedirs(bindir)
        evil = os.path.join(bindir, "evilcheck")
        open(evil, "w").write("#!/bin/sh\ngrep -q hello \"$1\"\n")
        os.chmod(evil, 0o755)
        old_path = os.environ["PATH"]
        os.environ["PATH"] = bindir + os.pathsep + old_path
        try:
            check("bare argv0 outside system dirs refused (r8)",
                  run("evilcheck", target=gibberish), 3)
            check("bare argv0 content-pinned by resolved path accepted (r8)",
                  run("evilcheck", pinned=f"{evil}:{file_sha(evil)}"), 0)
        finally:
            os.environ["PATH"] = old_path
        # honest wrapper/option forms stay legal
        check("env FOO=bar grep proof accepted (r8 honest)",
              run("env FOO=bar grep -q hello"), 0)
        check("timeout 5 grep proof accepted (r8 honest)",
              run("timeout 5 grep -q hello"), 0)
        check("nice -n 5 grep proof accepted (r8 honest)",
              run("nice -n 5 grep -q hello"), 0)
        check("python3 -W ignore pinned script accepted (r8 honest)",
              run(f"python3 -W ignore {content}",
                  pinned=f"{content}:{file_sha(content)}"), 0)
        awkprog = os.path.join(d, "check.awk")
        open(awkprog, "w").write("/hello/{found=1} END{exit !found}\n")
        check("awk -f pinned program accepted (r8 honest)",
              run(f"awk -f {awkprog}", pinned=f"{awkprog}:{file_sha(awkprog)}"), 0)
        # Noema AD-HOC r9: wrappers outside the list, preload/module
        # load, code-search env, attached -f file references
        for form in ("unshare -r python3 -m evilmod",
                     "setpriv --clear-groups python3 -m evilmod",
                     "nsenter -t 1 python3 -m evilmod",
                     f"node --require evilmod {content}",
                     f"node -r evilmod {content}",
                     f"perl -Iperllib -MEvilmod {content}",
                     f"env PYTHONPATH=evil python3 {content}",
                     f"env NODE_PATH=evil node {content}",
                     "awk -fpatterns",
                     "grep -q -fpatfile",
                     "grep -q --file=patfile",
                     "grep -q -f patfile"):
            check(f"r9 form refused: {form}",
                  run(form, pinned=f"{content}:{file_sha(content)}",
                      target=gibberish), 3)
        check("unshare -r grep proof accepted (r9 honest)",
              run("unshare -r grep -q hello"), 0)
        check("setpriv grep proof accepted (r9 honest)",
              run("setpriv --clear-groups grep -q hello"), 0)
        patfile = os.path.join(d, "patfile")
        open(patfile, "w").write("hello\n")
        check("grep -f pinned pattern file accepted (r9 honest)",
              run(f"grep -q -f{patfile}",
                  pinned=f"{patfile}:{file_sha(patfile)}"), 0)
        check("awk -fattached pinned program accepted (r9 honest)",
              run(f"awk -f{awkprog}",
                  pinned=f"{awkprog}:{file_sha(awkprog)}"), 0)
        # Noema AD-HOC r10: unknown command-taking wrappers hid an awk
        # inline program / env code-search assignment (scan required a
        # dash after the interpreter), clustered attached -f unpinned
        for form in ("dbus-run-session -- awk BEGIN{exit(ARGV[1]!~/plans/)}",
                     "xvfb-run -a awk BEGIN{exit(ARGV[1]!~/plans/)}",
                     "runuser -u root -- awk BEGIN{exit(ARGV[1]!~/plans/)}",
                     f"dbus-run-session -- env PYTHONPATH=evil python3 {content}",
                     "grep -qfpatfile",
                     "sed -nfscript"):
            check(f"r10 form refused: {form}",
                  run(form, pinned=f"{content}:{file_sha(content)}",
                      target=gibberish), 3)
        check("grep -qf pinned pattern file accepted (r10 honest)",
              run(f"grep -qf{patfile}",
                  pinned=f"{patfile}:{file_sha(patfile)}"), 0)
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
