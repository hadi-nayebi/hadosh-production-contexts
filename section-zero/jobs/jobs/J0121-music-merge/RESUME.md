# J0121 (P067m) — PAUSED 2026-12-11 05:25 EST: waiting on root lock (J0128, P051-M2) and b021-025 lock (J0119)

## Done (all measured, nothing committed or pushed)
- Job tree = copy of pipeline/wt at live b5710e3 (`build.sh` rebuilds it idempotently: copies pipeline/wt, adds music_fill.py + score analysis JSON from c58ref/, patches ONLY the music block into live validate_scene.py and the one-line audio.js `from` fix, runs `apply_music.py wt --gain 0.060`).
- music_fill on the scene beat clock (generated.times = scene): 8 edits / 7 joins, 41 score-N refs removed from 7 fragments, root audio 28→21 clips, limiter ceiling −1.5. Anchors B036→bar65 (−0.09 s), B049→bar1 (−1.23 s), B078→bar45 (+1.16 s), B087→bar13 (+0.02 s); ending bars 63–74 from 783.63 s.
- Validator: 0 errors, 2 warnings (voice-mode fallbacks, pre-existing).
- Joins (noduck stem, joins.py; baseline downbeats level p90 8.37 / spectral p90 10.13 dB): j1 225.93 64→61 −3.80/5.08; j2 254.17 68→49 −6.92/5.88; j7 783.63 55→63 −0.77/**4.80** (was 12.79 in J0092 → no bar-pair change needed). No clicks, grid err ≤0.04 ms.
- Loudness (numpy voice+music stems validated vs browser: music stem within 0.03 dB; browser mix 60–120 s −14.2 LUFS vs sim −14.1): whole mix −14.3 LUFS, sample peak −1.3 dBFS before browser TP limiter (ceiling −1.5); 0–240 −14.2, 240–end −14.4. master.gain_db 4.8 unchanged.
- Voice over music: median 28.5 dB, p10 21.3 dB, <12 dB in 1.3 % of speech windows.
- Pauses 0–240 s vs live clips: median −1.76 dB; 2 of 21 pause windows >1 dB louder (max +2.8 dB at 195 s — different score bars after the bar-line edit, not gain).
- card.json ready.

## Resume step
1. When `plans/locks/root` and the fragment locks (b001-005, b006-010, b011-015, b016-020, b021-025, b026-030, b031-035) are free: run `python3 refresh_wt.py` (pipeline/wt → latest live), then `bash build.sh` (re-runs music_fill on the final beat clock, incl. P051-M2 +10.49 s if it landed), take the locks.
2. Re-run `python3 joins.py` on a fresh `stem.py --noduck` render and `vm.py`/sim loudness if the clock changed; validator 0 errors.
3. `sz_job.py branch muse/sz-music-merge` from live, write `.sz_worktree.json` for wt, `sz_job.py commit --job J0121`.
4. Separate REVIEW agent `--of J0121`, reviewed commit in its row; integrate with `--card card.json -m "P067m: music now runs the whole film (one score, bar-line edits, gain 0.060, duck −6 dB)"`; `refresh_wt.py`; job end with --effective/--lesson; AUD-M lesson in place.
