# SYS-WRANGLER-REPEAT-WAKE

Cause (measured): `draft_finished` was edge-triggered on the wrangler
state `active` set, and `_draft_conditions` returns no condition while
Blender is live. Live sequence: u3/c02 finished + idle woke 03:16 EST
Dec 26; Blender ran the U4 dump 03:18-03:23, clearing the key from
`active`; idle again 03:26, the same finish read as new and woke again.
The tag also carried manifest mtime (int seconds), so a redraw inside
one mtime second could not wake at all.

Reproduced before the fix: from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-wrangler-repeat-wake/probe.py`
-> idle/live/idle/idle wakes twice; new manifest same mtime wakes never
(`before.log`).

Fix (`roles/render_wrangler.py` + `roles/test_wrangler_draft.py` only,
report-tier; nothing in front of Blender/draft):
- `draft_activity` hashes the manifest bytes it parses
  (`manifest_sha256`); wake tags carry chunk + manifest sha256.
- Woken `draft_finished` tags persist in state
  (`draft_finished_woken`); a handled finish never re-wakes across a
  live-Blender interval. Later polls carry it in the routine line:
  "draft u3/c02 finished 154/154 (finish already reported)".
- A redrawn manifest (new bytes) wakes again, then only once.
- Pre-fix live state (wake recorded only as active
  `draft_finished:<chunk>@<manifest mtime>`) is adopted, so upgrading
  does not re-wake the handled c02 finish once; a legacy tag for an
  older manifest does not suppress a redraw.
- Malformed remembered state (str/dict/non-str entries) reads as never
  woken: one wake, never silence, no crash.
- The finished order judges idle-slot from the register: it names the
  ready Blender job(s) (`focus.blender_waiting`, same read as
  `slot_idle`) to admit, or says no ready Blender job waits and the
  idle slot alone is not a fault, instead of a generic admit order.

Proof (re-run right before code-done, under cpulock):
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-wrangler-repeat-wake/probe.py` -> 3 PASS, FAILURES none (`probe.log`).
- from OPS `python3 roles/test_wrangler_draft.py` -> 32 PASS, FAILURES none (`test.log`).
- from OPS `python3 roles/test_roles.py` -> 248/248 PASS (`test.log`).
- Live dry run from OPS `python3 roles/render_wrangler.py --dry` ->
  silent, draft u3/c02 finished 154/154 (finish already reported),
  new [] (`live-dry.log`).

Named limits: only `draft_finished` is remembered; checks-failed /
unreadable / unfinished-idle faults still re-wake after a live interval
(a fault repeating is the Alertmanager pattern, out of this job's
boundary). A legacy same-second redraw is indistinguishable from the
handled manifest by mtime; sha tags remove that from now on. The woken
list grows by one tag per finished chunk attempt (bounded by chunks x
redraws; state file stays small).
