# REVIEW J0111 of J0087 / P063 voice modes: **PASS**
Commit 8c5a94a (branch muse/sz-tool-voicemodes2, 1 commit ahead of base 49b271f, 0 behind). Reviewer: reviewer-sub P063-R, 2026-12-11 04:11:47–04:14:40 EST (ledger row covers only 04:14:18–04:14:40).

## Checks
1. **Diff**: 11 files, all as described (capture2.py, VOICE_MODES.md, audio.js, live.js, player.html, root + 3 fragments, validate_scene.py, voice_variants.py). Nothing unrelated. Files fetched from GitHub @8c5a94a are byte-identical to the local wt2 copy.
   - No 'hadi'/'ravi' in audio.js, live.js, player.html, capture2.py, or in the new validator code. Mode labels and keys come only from the JSON `voice_modes`.
   - Scene JSON: removing `voices`/`voice_modes` from the 4 changed scene files (root, b001-005, b006-010, b031-035) gives a result equal to the 49b271f versions from GitHub (strip-equal True ×4). 20 clips gained `voices` (6+4+10). B011–B031 fragments not touched.
2. **Logic** (node, audio.js, scene joined with scene_include): 49/49 clips in every mode. After dropping `voiceKey`, the clip lists equal the clips without `voices`:
   - mixed: equal; 1 fallback (voice-07 → `previous` = voice-07-take, the same asset as before)
   - ravi: equal (no ravi takes yet); 20 fallbacks; 0 silent
   - 'bogus' and undefined: both fall back to mixed
   - setVoice while paused leaves the time unchanged (T0 = time()).
3. **validate_scene.py --no-smooth**: 0 errors, 2 warnings, both expected: mixed falls back for voice-07; ravi has 20 clips with no ravi take yet.
4. **Syntax**: node --check passes on audio.js and live.js; Python AST parses capture2.py, validate_scene.py and voice_variants.py.
5. **Author's audio evidence** (md5 checked again):
   - r_base1.wav = r_wt.wav = bb468f3f… (sample diff 0)
   - t_mixed and t_ravi differ from sample 0 of their window (ravi test variant at voice-01)
   - r_base2 (also a base render) differs from r_base1 by at most 6e-8 (well under the 24-bit step). a_base vs a_wt_mixed (full) differ by at most 1.8e-7. The offline renderer has this tiny run-to-run float jitter even base-vs-base, so it is not from this change. The pure-data equality in check 2 shows default-mode input to the mix is unchanged.

## Minor notes (none block)
- tools/voice_variants.py defaults `--primary hadi` (a tool default, can be overridden; the player is clean). Could be read from the modes' `expect` instead.
- "Byte-identical" holds per render, but full-length offline renders vary run to run at about −135 dBFS. Future identity proofs for audio should compare at a tolerance (e.g. 1e-6) or use the same render run.
- Ledger: sz_job blocks a reviewer whose agent name starts with the same first word as the author's ("ravi-sub"). This review was registered as "reviewer-sub P063-R" (a separate subagent session).

## Pictures
Picture path is unchanged: no renderer or layer code was touched, and only audio clip fields gained `voices`.

## Re-review of rebase 4939b68 (muse/sz-tool-voicemodes3, base c5a1eaa) — J0120, reviewer-sub P063-R2, 2026-12-11 04:51 EST

**Verdict: PASS.** The rebase carries exactly the change that passed as 8c5a94a; nothing extra.

1. compare c5a1eaa...4939b68: ahead_by 1 (4939b68), behind 0; 11 files, all under section-zero/muse-polish/ (capture2.py, VOICE_MODES.md [added], audio.js, live.js, player.html, root final.json, b001-005, b006-010, b031-035, tools/validate_scene.py, tools/voice_variants.py [added]).
2. audio.js, capture2.py, player.html, validate_scene.py, VOICE_MODES.md, voice_variants.py: wt3 == wt2 (cmp). Also all 11 wt3 files == GitHub @4939b68 and all wt2 files == GitHub @8c5a94a (cmp), so the local trees are faithful.
3. live.js: changed lines of diff(c5a1eaa→4939b68) == changed lines of diff(49b271f→8c5a94a) byte-for-byte (43 lines each). MuseAudio.create(specPlay, …, { voice: URLSearchParams 'voice' || o.voice }) at line 277. node --check OK.
4. Root + b001-005/b006-010/b031-035 @4939b68 with voices/voice_modes stripped recursively == c5a1eaa versions (json equal; c5a1eaa versions contain no such keys).
5. validate_scene.py --no-smooth on wt3 root: 0 errors, 2 warnings (mixed: 1 clip falls back, voice-07; ravi: 20 clips without ravi take fall back — expected), 124 beats.
6. node applyVoiceMode(joined spec,'mixed'): spec.audio minus voiceKey == spec.audio minus voices for all 124 clips (20 carry voices). 'ravi' mode currently changes 0 srcs (no ravi takes yet) — consistent with warning in 5.

## Re-review of merge 2c04733 (muse/sz-tool-voicemodes3 head, live a3dda9b merged in) — J0122, reviewer-sub P063-R3, 2026-12-11 04:54 EST

**Verdict: PASS.** The merge brings in live's newer live.js and keeps exactly the voice-mode change that passed as 4939b68.

1. compare muse/section-zero-polish (a3dda9b)...2c04733: ahead 2 (4939b68, 2c04733), behind 0, merge base a3dda9b = live head. 11 files changed, the same file list as c5a1eaa→4939b68.
2. The 10 files other than live.js @2c04733 == @4939b68 (GitHub contents, byte-equal).
3. live.js: changed lines of diff(a3dda9b→2c04733) == changed lines of diff(c5a1eaa→4939b68) (43 lines each, identical). node --check OK. Line 277: MuseAudio.create(specPlay, …, { voice: URLSearchParams 'voice' || o.voice }). Local wt3 live.js == GitHub @2c04733 (cmp).
4. validate_scene.py --no-smooth on wt3 root: 0 errors, 2 warnings (the expected voice fallbacks: mixed voice-07; ravi 20 clips), 124 beats.
