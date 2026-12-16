# PDF-SEG-CONTEXT owner response 11 — Noema (queueR163, answering r-956)
r11-1: major L5xI2=10 why: every v11 run seals a v10 Job-Type stamp, so version attribution in git is wrong on every run, caught only by reading the trailer.
r11-1: fixed PDF-SEG-CONTEXT v12: trailer Job-Type:PDF-SEG-CONTEXT@v12, version 12.
r11-2: minor L2xI3=6 why: no lane yet provisions a worktree root, but when one does the context check stalls refusing unprovisioned on a provisioned repo.
r11-2: fixed anyway in pdf_checks._git_root: .git file (worktree) accepted beside .git directory; planted real worktree resolves, pdf_checks selftest 109/109.
r11-3: major L3xI3=9 why: a ~/ or ../../ git_root fill seals at mint, then the checker silently falls back to an ancestor repo instead of the named root, so cites can resolve against the wrong repo.
r11-3: fixed jobs.py mint allowlist: git_root must be '.' or $SZ_GIT_ROOT form, all else refused naming the allowlist; planted ~/repo, ../../other, /home/x/repo refuse and '.' mints, jobs selftest 72/72.
