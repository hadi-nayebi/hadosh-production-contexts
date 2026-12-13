# ATOM-B106-1 producer report (row 3681, PLAN-ATOM pulse)

STATS: plan_lines=9 exec_row=10004 pulses_planned=1 json_writes=0 gaps_closed=0

CLAIMS:
1. Plan written: plans/plan/atoms/ATOM-B106-1.md (9 lines, ≤20) — single pulse on the bank word/token, peak 20 ms before the stressed onset of "bank" in the Ravi take (onset measured by ear/ASR at EXEC; expected cue ≈ beat start + 1.19 s), signal pulse-bank-b106 shape per ATOM-B085-1; no money/place pulse in this atom. Source: plans/context/B106.md:36 pulse_anchor (job cites :32, line shifted; verified :36 still contains "bank." 1.21–1.51 s, conf 0.47, checked CTX-W-B106, ARC-16) + B106.md:59 pulse_bank corroboration (peak beat 1.19 s, checked CTX-AUD-B106).
2. Fragment check: local mirror work/atom-space3d-lines2-mirror system/scenes/section-zero/b102-109.json holds beat B106 (SKEL-B106, start 771.105, end 776.235, caption card skel-cap-b106 only; no bank word/token picture node) — verified by parsing the JSON locally, no GitHub. Cut also had no bank token on screen (B106.md:323).
3. EXEC row created: jobs/ctx/10004.md ATOM-B106-1-X (EXEC-ATOM, stage execute, T1, pending; row 10004 checked free first: file absent, no row: 10004 in jobs/ctx, 9998–10003 already used) with depends_on B106 picture nodes (bank word/token node) landing, plan linked, target system/scenes/section-zero/b102-109.json (muse/sz-next); exact cue/signal and VERIFY spec in the plan.
4. No staging JSON changed (EXEC via stage_writer only), no GitHub/gh.py calls, live branch untouched.
