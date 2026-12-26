# REV-WRANGLER-CMDLINE-ARGV0 — review of WRANGLER-CMDLINE-ARGV0 (commit 0e6fa01)

Date: 2026-12-25 03:45–03:50 EST. Reviewer: review worker a2ac0025.
Skills read first: worker_review, worker_ops.

## Verdict

| Job | Verdict |
|---|---|
| WRANGLER-CMDLINE-ARGV0 | **right way** |

## What was reviewed

The residual flag from REV-WRANGLER-DEAD-EXPECT: a cmdline containing the
bare word `blender` plus the target .blend name (`grep blender <blend>`)
still counted as the render, masking the wrangler DEAD check for a poll.
Fix: `is_render_cmdline` in roles/render_wrangler.py is now
argv0/sequence-aware — `_wrapper_prefix` parses the launch wrappers in
order (setsid/nohup, bash/sh -c, timeout <dur>, flock [opts] <lockfile>,
nice, env VAR=val), the blender binary must sit in command position after
that prefix, and the target .blend (exact basename) must be one of its
arguments. Two minors: DEAD order text and frame_decodes docstring now read
"≤1000 bytes or fail decode", exactly the count/delete criterion
(renderstat MIN_BYTES = 1000, `getsize <= 1000` is bad, matching
assemble_u1.py); renderstat.progress() applies abspath to both sides of
the done-path test.

## Independent research (process identity)

- pgrep(1) (procps): the pattern normally matches only the process name;
  `-f` matches the full command line, and `-x` requires an exact match.
  The professional default is name identity, with full-cmdline matching the
  explicitly weaker opt-in — exactly the direction of this fix
  (https://man.archlinux.org/man/pgrep.1).
- /proc/<pid>/cmdline holds the argv array from execve; argv[0]
  conventionally names the program but is userspace-controlled, while
  comm is set by the kernel from the executable basename and
  /proc/<pid>/exe is the kernel-maintained link to the executed inode
  (LWN, "The kernel's command-line commotion",
  https://lwn.net/Articles/999770/). So argv0-in-command-position is the
  right strength for this threat model — accidental masking by our own
  tools (grep/vim/sha256sum naming the file) — while a deliberately
  spoofed argv0 would need comm/exe, which no process here does.

## Evidence re-run (serial under cpu.lock, nice 15; live frames untouched)

- roles/test_roles.py **74/74 PASS** (10 new argv0 checks, both directions
  plus order-text check); roles/test_roles_fix.py **47/47 PASS**.
- Reviewer probe scratch/rev-wrangler-cmdline-argv0/probe.py, 15 cases,
  all correct: masking forms rejected (grep, bash -c grep, python3 -c
  mention, timeout/flock wrapped around a grep mention, blender on another
  .blend, near-name binary blenderx, echo of the full command); live forms
  accepted (blender argv0, bash -c timeout/flock wrapper, timeout, flock
  waiter, setsid nohup bash -c, nice -n, env VAR=val).
- Live process table (read-only): the running Unit 1 render matches in all
  4 of its process forms — bash -c wrapper, timeout, flock, blender — so
  the stricter matcher does not false-fire DEAD on the real render.
- Order-text minor verified by grep: no "< 1 kB" remains in
  render_wrangler.py/renderstat.py; criterion text, MIN_BYTES and the
  assembly check all say ≤1000 bytes.

## Flags (verdict unchanged, no redo)

1. The wrapper grammar covers our launch forms, not all of shell:
   `env -i`, `nice --adjustment=15`, or a `cd … && timeout …` shell parent
   would not match as wrappers. Bounded: in every such launch the child
   timeout/flock/blender processes still appear in /proc with matching
   cmdlines, so DEAD stays correct; only a queued render whose *only*
   visible process were such a shell parent could false-fire, and our
   restart_cmd launches bash -c directly into timeout/flock.
2. The .blend may appear anywhere in blender's arguments (not only after
   -b). A blender process naming the target file is the render for this
   watchdog's purpose; tightening to -b position would risk false DEAD on
   argument-order changes for no masking gain.
3. argv0 is spoofable in principle (see research); comm/exe would be the
   stronger identity if a process ever disguised itself. Not our failure
   mode; noted only.

Lesson already in worker_ops (WRANGLER-CMDLINE-ARGV0, Dec 25 2026):
process identity is argv0/sequence, never a token anywhere in the
cmdline — pgrep -x, not -f. No skill edit needed from this review.
