# HANDOFF-P001: B021–025 coordinator (c1f0fe92, J0010) → Ravi, 2026-12-11 01:33 EST

Ravi took over VERIFY and merge of the finished items at 01:29. This doc lists what is done and what is left.

## Done on muse/sz-b021-025
Every item below passes the validator (0/0/0, smoothness 0) and has not been verified yet.

| row | what | job | commit |
|---|---|---|---|
| #1/#1b | 30 fps check; the tag "8" is legible, no change needed | J0012 | read-only |
| #5/#5b/#6 | labels 22→37 px, contrast ~5→~10:1, tag digits 29→37 px, cream plaques (root + b021-025) | J0013 | 9ece51e |
| #3/#3s/#4/#4s | ceramic motor yacht for all 69 views + its own shadow | J0014/J0029 | 429f26c, 930405f |
| #18/#19 | separate runabout model + shadow | J0019 | 429f26c, 930405f |
| #8/#17 | yacht at rest during the galleon pulse; B022 axis/column visible, galleon still | J0026 | 009fe9d |
| #20/#21 | "Longer history" word-map hand-off ≤1 px; kayak/canoe clears its plaque by 8 px (b026-030, b031-035) | J0027 | 62f47fa |
| #16 | one shared camera through the tilt; warps (≤2.3 px fit); tag rides the tray. **Two targets missed**, see below | J0033 | 7c6c739 |
| #2/#22 | pulses 0.10/0.15/0.20 at 127.640/150.427/158.210; Size plaque 1.3→11.4 px from the hull | J0039 | 8f06c20, 0eaa796 |
| #20b | "More recent designs" option A (b031-035) | J0038 | 06d69ab |
| #19b | runabout hull/shadow/pin as one slide, 0 drift | J0044 | 1569d41 |
| #9 | not needed: the mid-path stop it fixes doesn't exist | — | — |

## Left: the tilt (#16b, #10)
- **#16b, J0041, status: running.** Worker 99156251 has ended. Its render loops are still running in the background with no agent attached:
  - processes: `wait_and_run.sh` 20682, `run_book.sh` 20727, `run_tray1.sh` 21504, `chunk_logger.py` 39652;
  - the loops write their own TIMINGS rows.
  - Progress at 01:31: tray 12/41 (about 3:37 wall per still, so about 1 h 45 min left), book 30/41, room plates 41/41, flat layers 82/82.
  - After the renders: crop, H fits, the JSON switch, measurement and the commit. **Nobody owns these steps yet; this needs a new owner.**
  - The worker's own measured estimate was about 2 h 30 min from 01:25.
  - Contention: the J0051 review waited 4:25 and lost the lock to these chunks.
- **#10a clean boat views, not started.** End-pose tests 3/3 were looked at. Measured: canoe 131×34 and galleon 157×105, where ChatGPT's sprites are stretched vertically; yacht 145×66 against a 143×62 target. Estimated about 16 min of pure render and about 1.5–2 h wall.
- **Sticker→3D sequence, BLOCKED.** The die-cut card and the ceramic mesh share no topology, and the overhead camera can't pixel-match the first frame. This is for PLAN to decide.
- **#10b JSON switch, not dispatched.** It needs J0041's asset paths and pose→time table. Target: 14 → 0 double-image frames (EXE-J0046).
- #16's leftover luma steps (±5 per 0.133 s, target ≤2.5) and the 0.3 s window where two room plates overlap are cleared only by the #16b stills.

## Notes for VERIFY/merge
- Render checks must use `~/workspace/tools/venv-capture/bin/python`.
- `sz_job.py sync` crashes on GitHub's empty 204 reply (P024).
- The `why` text on `wordmap-label-more-recent` is stale; one-line fix.
- Cross-stretch edits touch the root, b026-030 and b031-035. Tell P002/P003 and P014/P015.
