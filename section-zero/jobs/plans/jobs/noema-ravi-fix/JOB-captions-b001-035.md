---
id: JOB-captions-b001-035
row: ?
beat: B001-B035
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
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:10"
end: "?"
branch: ?
---

# JOB captions B001–B035 — captions verbatim vs placed narration

Context: JOB-CONTEXT-ChatGPT-established.md (captions = narration verbatim; exact wording, changed B007/B015/B027/B030, recorded B032/B033; RAVI ONLY zero). Integrated tree `ravi-fix/integrated/` (root + 7 fragments, validator 41/41 before this job). Cap 5 min. 2026-12-11 ~10:06–10:10 EST.

## PENDING
Audit every caption against placed narration exact; fix JSON mismatches; list fails. No conditional pass.

## OBSERVE
- **No caption field existed anywhere** in integrated root/fragments (grep `caption|subtitle` = 0 hits in JSON). Only text source was `beats[].written.narration` (+ `on_screen_text` labels). If player derives captions from narration, audit below applies; if not, captions were absent = FAIL. Player wiring not in integrated tree — unverified.
- Compared 35 beats: `written.narration` vs `brief-p071/final_script.json` (P065 lock) and vs placed-take text (manifests B011–B031: manifest-B011-015, assets/manifest-B016-020, manifest-B021-025, overflow-fix-B026-031).
- Result before fix: 32/35 narration == final_script exact. Take-text match 20/21 (B011–B014, B016–B031).
- **B015 MISMATCH (real caption defect):** narration/caption said old line "…The arithmetic relationship was there before we put a single word on the line." Placed Ravi take `ravi-b015` speaks changed final_script line "…That \"twice\" belongs to the numbers, not to the words." Caption ≠ spoken in RAVI ONLY. Hadi asset `arithmetic-voice-15` presumably speaks old line (asset name + old narration), so no single caption matched both modes.
- **B027/B030:** narration == placed take exact ("…to each boat." / "With one number we could compare size…"), ≠ expanded changed final_script. Caption matches what film says; script expansion not in film (known time-insert flag). Changing caption to unspoken text would create mismatch — not done.
- B001–B010, B032–B035: narration == final_script exact (B007 changed, B032/B033 recorded included); no local take-text manifest, spoken-word proof rests on script/kind + prior audits, not re-listened here.
- `on_screen_text` >3 words only in notes: B003 number-group note, B032–B035 "(word map as in B031)" — inventory notes, not caption sentences; still draft/needs-Hadi marked in JSON.

## PLAN
1. Add explicit `written.caption` = exact placed narration, all 35 beats (JSON holds every decision).
2. B015: narration+caption → exact spoken changed line; `voices.hadi=null`, clip `asset=ravi-b015` (B007 precedent: changed wording, only Ravi take of current wording, both modes play Ravi until clone of ticked wording arrives).
3. Re-parse all fragments, re-audit counts, re-run Ravi-zero validator.

## EXECUTE (done, integrated/ only; no GitHub/HQ)
- 7 fragments `integrated/section-zero/b001-005.json` … `b031-035.json`: `written.caption` added after every `written.narration` (5/fragment, 35 total), surgical line insert, no reformat.
- `b011-015.json` B015: narration+caption = `We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words.`; `voice-15` asset `arithmetic-voice-15`→`ravi-b015`, `voices.hadi`→`null` (ravi `ravi-b015`, previous null unchanged).

## VERIFY
- All 7 fragments parse JSON. Beats 35, `caption == narration` 35/35.
- Narration vs final_script: 33/35 exact; remaining mismatches B027, B030 only (placed old cut text, see FAIL).
- Take-text vs caption B011–B031: 21/21 exact after B015 fix.
- Validator: `validate_ravi_zero.py integrated/section-zero-b001-035.final.json` → **41/41 proven Ravi, 0 non-Ravi, PASS exit 0** (unchanged).
- Not verified: player actually renders `written.caption` (field is new; integrator must wire/confirm caption source), B001–B010/B032–B035 spoken wording by ear/ASR, caption timing/splitting per clip (B032/B033 multi-clip beats have one beat-level caption), phone-size legibility.

## FAIL / open (no film PASS claimed)
1. **Player caption wiring unverified** — captions existed only as narration text; new `written.caption` needs player/integrator confirmation it is what renders, timed to clips.
2. **B027/B030 expanded changed wording not in film** — caption truthfully matches placed old narration; final_script expansion needs time-insert/retiming job (Ravi-serialized), then caption+take update together.
3. **B015 Hadi clone of changed wording missing** — both modes now Ravi for B015 (correct wording over clone); clone re-record is separate job, then restore `voices.hadi`.
4. B001–B010/B032–B035 caption-vs-spoken not ear/ASR-verified in this chunk; multi-sentence beats (e.g. B032 5 clips, B033 3 clips) have no per-clip caption split/timing in JSON.

## CONDENSE
Lesson: caption audit must compare three texts — caption field, placed take text, final_script — per mode; changed-wording beats (B007/B015/B027/B030) are where they diverge. B015 was silently caption-wrong in RAVI ONLY while validator passed identity. Add caption==take-text check to validator/integration gate.
