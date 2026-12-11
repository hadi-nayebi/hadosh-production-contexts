# CND-6: REVIEW lessons condensed (11 jobs, 05:26–06:25 EST 2026-12-11) · J0193
1. **PLAYBOOK CHANGED** (`plans/playbooks/REVIEW.md`, edited in place, read back):
   - Check **A**: per-item answers come from SIMULATING the player's pick per mode (applyVoiceMode over every clip), not
     from field presence; a clip with no `voices` plays its main file in every mode (J0191, J0134).
   - Check **B**: list every open-ended layer (time end 1e9) and render one frame after its stretch ends (J0173 B083 tray
     leak, J0182 557 s word-map leak).
   - Check **C**: read the voice clip's own clock first (J0184); whisper offset now 70–180 ms (J0179); boundary frames
     (first frame of each slate/edit/build) double as the leak sweep (J0167, J0182) — two lessons merged into one line.
   - Check **D**: pixel-scan the label rows across ALL motion frames (hull + ring); a move must be ≥30 phone px (~95 px
     @720p) to read; highlight ring concentric with the path, drawn in step (J0173 → J0184).
   - Duration: CND-6 medians; build+review on the branch while a lock is held, take the lock only to merge (J0181 lost
     its integrate to a 27-min root hold; J0180/J0190 did it right).
   - Lessons: still-flag frame-diff line kept (adds P124 disproof); new lines for reusable checkers (check.py, audit2.py
     with time-insert patch) and tool-review method (J0176). Stale "B083 leak" detail moved into check B.
2. **EFFECTIVENESS** (11): effective **9** (J0167 3 slate defects fixed before live, J0168 after-pause sources 2→0,
   J0173 9 defects/5 jobs — P122 + P128 already live, J0175 film 4:57→13:50, J0176 tests 14/14 + 7/7, J0182 B083 leak 1→0,
   J0183 557 s leak 1→0, J0184 galleon loop 14×7→32×13 phone px, J0134 re-read 19→0) · no effect **1** (J0191: premise
   false, correctly stopped with no card) · pending **1** (J0181 PASS done, not integrated: root lock) · faked **0**.
   Rate **9/11 = 82%** (CND-3: 57%).
   - **Miss:** J0175 passed the whole-film slates without a leak sweep; the B040 tray under B083 was found by backward
     review J0173, then fixed by P128. Check B now forces it.
3. **RECURRING DEFECTS → INSTRUCTION FIX** (done above): open-ended layers leaking (B) · moves too small to read on a
   phone (D) · clock confusion film vs node (C, + one frame pair settles it) · voice "fix" scoped from fields not player
   behaviour (A) · lock held through build/verify (Duration line).
4. **NEXT-RUN CHECKS:** next 3 stretch reviews list their open-ended layers + one post-stretch frame each; next voice
   review attaches a per-mode simulation table.
5. **TIME vs TARGET:** single-change median **5:20** (p25 3:19, p75 7:02, n=7; target CHK 1:29; CND-3 2:52) — rising,
   driven by J0182 15:31 (render waits during the 06:05–06:18 stale warm server, every fast hold killed at 120 s;
   server restarted 06:18, P129 queued). Stretch verify 23:09 (J0181, paused on lock; target 8–15).
6. **NEW JOBS:** none new: P129 (warm-server health probe) and P130 (root lock only for integrate) already queued cover
   both time overruns.
7. **TASTE ITEMS FOR HADI:** none.

Ledger fixes this run: J0134 effective "before 39" → "19→0"; J0175 title eb23d51 → 7e9aeeb (commit column already 7e9aeeb).
CONDENSE GATE — PASS
