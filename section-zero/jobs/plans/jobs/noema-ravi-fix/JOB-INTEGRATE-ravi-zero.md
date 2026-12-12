---
id: JOB-INTEGRATE-ravi-zero
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: yes
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB INTEGRATE — Ravi-only zero (local, no GitHub/HQ yet)

## Pending objective
Integrate B011–B031 Ravi takes + voices.ravi patches + root strict order=[ravi] into live v86 fragments locally; validator non-Ravi count must be 0. One non-Ravi/unknown clip = hard FAIL, no conditional pass.

## Observe (established context)
- Context doc: JOB-CONTEXT-ChatGPT-established.md. Live v86 3a2e836, film B001–B035 ends 240.952s; root voice_modes.modes.ravi.order was [ravi,hadi,previous] (designed clone fallback = defect). 41 narration clips, 20 Ravi, 21 missing B011–B031.
- Job docs read: JOB-B011-015/016-020/021-025/026-031, JOB-player-strict (root strict patch + audio.js in patches/; B033-01 already correct live).
- Standards: exact final_script wording, Ravi TTS -20.1 LUFS 48k mono, placed clips unmoved, JSON holds every decision, assets registered with sha256.

## Plan
Fetch live fragments b001-005…b031-035 (b021-025 1.15MB exceeds connector display; shallow sparse clone of muse/section-zero-polish used, read-only) + patched root. Apply all patch assets/clips (note clip-id padding differs: voice-16…20 vs voice-026…031 — first validator runs caught this, 36/41, fixed mapping). Normalize B021–B025 asset src to assets/audio/voice/placeholder-ravi/B0xx_ravi.wav. Copy 21 wavs to integrated/assets/audio/voice/placeholder-ravi/. Run validate_ravi_zero.py on integrated root (follows $includes).

## Execute evidence
- Written: integrated/section-zero-b001-035.final.json (root order=["ravi"], strict=true), integrated/section-zero/b001-005.json … b031-035.json, integrated/assets/audio/voice/placeholder-ravi/B011_ravi.wav … B031_ravi.wav (21 files).
- Applied voices.ravi to 21 clips: voice-11…15, voice-16…20, voice-021…025, voice-026…029, take-30, voice-031. All 21 wav sha256 match patch manifests (sha bad = []).
- No GitHub/HQ writes.

## Verify
```
python3 validate_ravi_zero.py ravi-fix/integrated/section-zero-b001-035.final.json
RAVI-ZERO: 41/41 narration clips proven Ravi, 0 non-Ravi/unknown, 0 fail lines
PASS (exit 0)
```
- [x] Non-Ravi count = 0 by validator; root strict order=[ravi]
- [x] 21 assets registered in owning fragments, sha256 verified vs files
- [ ] SLOT-DURATION RISK (not checked by validator, must fix/confirm before ship): several takes exceed placed clip slot — B021 take 8.318s vs slot 7.59s, B022 7.741 vs 7.10, B024 6.665 vs 5.61, B027 11.40 vs voice-027 slot 3.265 (check if B027 narration spans multiple clips/timing), B030 10.2 vs take-30 slot 6.32, B026 7.1 vs 6.965, B028 7.07 vs 6.58, B029 9.33 vs 8.83, B031 2.77 vs 2.152. Player truncation/overlap behaviour unverified — separate verify worker must check in player and re-slot/regenerate faster where needed. Do NOT claim film PASS on identity alone.
- [ ] Listen start-to-end RAVI ONLY in player (Hadi ears = final); pulses re-measure on new Ravi onsets; captions verbatim.

## Condense lesson
Validator caught clip-id padding mismatch twice (36/41) — integration must run validator, never eyeball patches. Identity-zero ≠ timing-correct: slot-duration check belongs in validator next iteration.

## FIX2 B021/B022/B024 slot overflow — done
Regenerated speed-adjusted (118/115/120), exact wording, -20.1 LUFS: B021 7.236/7.59s, B022 6.658/7.10, B024 5.182/5.61; B023 6.429/7.295 and B025 7.796/7.975 checked fit unchanged. Assets+manifest+integrated fragment sha updated; validator 41/41 PASS. Other slot risks (B026-B031 etc.) remain open above.

## Verify B011-B020 (separate worker)
All 10: wording exact vs inventory, sha manifest=asset=integrated, LUFS -20.3..-19.6, TP ≤-2.5, speech < slot after B011 fix (was 2.292>2.28, regenerated speed160 speech 1.927, sha 87fbdc83… updated everywhere). Headroom B011-B020: 0.353/0.717/0.906/1.439/1.930/0.731/1.122/0.816/1.233/1.302s. Validator re-run after fix: see report. B021-B031 slot risk above remains open.

## Overflow fix B026–B031

## Overflow fix verify (integrated slots, exact clip text)
Root cause: prior takes used final_script beat `dur` (est. clock), not placed clip slots; B027/B030 final_script text is EXPANDED changed text, but placed clips in integrated b026-030 carry old cut narration (beat `written.narration`: B027 "…each boat." only, B030 old two sentences) — full expanded text does NOT belong in these sub-slots and was not crammed in. Regenerated B027/B030 exact placed-clip text (TTS speed 130), B031 speed 145 for headroom; B026/B028/B029 speech already fit, re-padded to exact slot. All files = slot duration, 48k mono, -20.1 LUFS, copied to integrated assets, sha updated in manifest.json/patch.json/integrated b026-030.json. Expanded B027/B030 wording still needs a time-insert/retiming job if Hadi wants it in film — not silently dropped, flagged here.
| Beat | Slot s | Speech s | Headroom s | LUFS | sha256 | Exact clip text |
|---|---|---|---|---|---|---|
| B026 | 6.965 | 0.17–5.936 | 1.029 | -20.1 | `a15e27c099beb42a…` | On the line, we could arrange these boats by size. On the plane, we can see how they compare both size and history. |
| B027 | 3.265 | 0.149–2.692 | 0.574 | -20.11 | `05f6ce3c4f587e74…` | Now draw an arrow from the center to each boat. |
| B028 | 6.58 | 0.0–5.694 | 0.886 | -20.1 | `c84d62d50873156c…` | Think about a canoe and a kayak. Both are small boats with long histories. Which way would their arrows point? |
| B029 | 8.83 | 0.138–6.598 | 2.232 | -20.11 | `1d16b511d8473bc9…` | They point almost the same way. Now look at the yacht. It’s larger, and its design is more recent. Its arrow points a different way. |
| B030 | 6.32 | 0.0–5.13 | 1.19 | -20.1 | `7bfbe341720a3df9…` | With one number we could compare size. With directions we can see when words are alike in more than one way. |
| B031 | 2.1525 | 0.115–2.053 | 0.1 | -20.1 | `f4580679ca29e2db…` | Let’s add a few more vessel words. |
Validator: 41/41 proven Ravi, 0 non-Ravi (re-run after fix). Speech-vs-slot PASS all 6.

## Package execute (branch attempt)
Packaged tree `package/muse-sz-noema-ravi-zero/` mirroring repo paths: root strict, fragments b001-035 (b011-035 changed), compiler/v2/audio.js strict, 21 wav placeholder-ravi, job docs section-zero/jobs-noema/ravi-zero/, MANIFEST.json (37 files). Validator on packaged root: 41/41 PASS. Local commit f49d794 on branch muse/sz-noema-ravi-zero (fresh staging repo, NOT based on live history).
PUSH BLOCKED, not faked: sparse clone of live branch failed execution-risk check (cannot run git/copy inside it without user go-ahead); gh not authenticated; connector snapshot is UTF-8-only (cannot carry 21 wav) and creates approval cards. Push needs: user-approved clone processing or Ravi-side apply of package/MANIFEST onto muse/section-zero-polish@3a2e836 as muse/sz-noema-ravi-zero. Never push live, never force.

## Drive package upload evidence (2026-12-11 10:00 EST)
- Zip: `hidden_files/ravi-fix/muse-sz-noema-ravi-zero.zip`, 12,063,724 bytes, sha256 `8939fa8cef5116a59630514513daa79f5047468191bd38f1d710b825ffd4e7fa`, 52 entries, `.git/` excluded.
- Uploaded to Drive `Section Zero/working/jobs/ravi-zero/` (folder id `12pTO5FNtrSJ832XTiVXXMjolObSOMqaw`).
- Drive file: `muse-sz-noema-ravi-zero.zip`, id `1W8qBr2HXvmJoeq3YLBpW4kH6VGUixy1D`, https://drive.google.com/file/d/1W8qBr2HXvmJoeq3YLBpW4kH6VGUixy1D/view?usp=drivesdk
- No HQ write in this job.

## Package v2 (pulses+labels) — 2026-12-11 10:02 EST
Repackaged from integrated/ (pulses retime JOB-pulses-b001-035 + labels JOB-labels-b021-035 applied there) into `package-v2/muse-sz-noema-ravi-zero-v2/` mirroring repo paths: root strict, fragments b001-035 (b006-010…b031-035 changed vs v1), compiler/v2/audio.js strict, 21 wav placeholder-ravi, all JOB-*.md under section-zero/jobs-noema/ravi-zero/, MANIFEST.json sha256/bytes. 42 files.
Validator on packaged root: `RAVI-ZERO: 41/41 narration clips proven Ravi, 0 non-Ravi/unknown, 0 fail lines — PASS (exit 0)`.
Zip: `hidden_files/ravi-fix/muse-sz-noema-ravi-zero-v2.zip`, 12,071,274 bytes, sha256 `0dce3cf37f19dfa8fc8953d167f865c25898d7db6edf0ac301220cc847c51025`.
Uploaded Drive `Section Zero/working/jobs/ravi-zero/` folder `12pTO5FNtrSJ832XTiVXXMjolObSOMqaw`, file id `1AxOVleAai6mEmCQlXfAydexdEvnCS5VW`. No HQ write. Known FAILs carried in job docs (B012 triple pulse, missing pulses, B031-035 chips cap~20, B027/B030 expanded wording) — v2 is not film PASS.

## Package v3 (chips+missing pulses) — 2026-12-11 10:05 EST
Repackaged from integrated/ into `package-v3/muse-sz-noema-ravi-zero-v3/` mirroring repo paths: root strict (chip asset sha updated), fragments b001-035 (missing pulses B022 galleon/B026 size×2+history/B027 centre/B028 canoe in b021-025+b026-030; chips layout/leaders b031-035), compiler/v2/audio.js strict, 21 wav placeholder-ravi, 14 chip webp at `scenes/assets/opening/muse/final/chip-*.webp` (cap34, 0/66 overlaps per JOB-chips-b031-035), all 13 JOB-*.md under section-zero/jobs-noema/ravi-zero/, MANIFEST.json sha256/bytes. 58 files.
Validator on packaged root: `RAVI-ZERO: 41/41 narration clips proven Ravi, 0 non-Ravi/unknown, 0 fail lines — PASS (exit 0)`.
Zip: `hidden_files/ravi-fix/muse-sz-noema-ravi-zero-v3.zip`, 12,156,499 bytes, sha256 `490ceccfdfdc90d8eefe39ec7239a44a1060f73b84421739e6bac3b3559e0937`.
Uploaded Drive `Section Zero/working/jobs/ravi-zero/` folder `12pTO5FNtrSJ832XTiVXXMjolObSOMqaw`, file id `1ZjKQc5sC9lrLnG4RyIJXIoHbdmk_RLO6`. No HQ write. Known FAILs carried in job docs (B009/B028-kayak/B031/B035 missing pulses, B027/B030 expanded wording, in-player verify owed) — v3 is not film PASS.

## Package v4 (captions/B015) — 2026-12-11 10:08 EST
Repackaged integrated/ into package-v4/muse-sz-noema-ravi-zero-v4/ (61 files): written.caption 35/35, B015 narration/caption=changed spoken line, voices.hadi=null asset=ravi-b015; tilt snap candidate included NOT applied; all JOB-*.md incl captions/tilt-canoe. Validator packaged root 41/41 PASS exit0. Zip muse-sz-noema-ravi-zero-v4.zip 12302878B sha256 1622dbc70607a7a0afa3ec2db11332e31bc5912d0088d0fdef546bddc01fa60b, Drive id 1pH6AKXCsWl3YX6bBiNDaoP9GfmA9nHz5. HQ n-019 appended fresh (26->27 msgs), supersedes v3, tilt/canoe fails named. No new Ravi since r-011 09:16. Not film PASS.
