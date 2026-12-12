---
id: JOB-labels-b021-035
row: ?
beat: B021-B035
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
start: "?"
end: "?"
branch: ?
---

# JOB labels B021–B035 — size/contrast/phone

Context: JOB-CONTEXT-ChatGPT-established.md. Standards: label cap ≥34px @1280×720 target, 27px hard floor, contrast ≥4.5:1 (≥7 target), legible 412×915, ink-no-plaque on tray. Local only; no GitHub/HQ. Integrated fragments audited: b021-025, b026-030, b031-035 (+root chip asset notes). Zero `type:text` nodes in B021–035 — all labels are image assets, so JSON fix = box scale only; re-typeset needs asset job.

## OBSERVE
| Label | Where | Cap @720 | Contrast | Phone portrait cap (×412/1280) |
|---|---|---|---|---|
| `label-size` j0065-ink-size, box 85×36.75 @1073.75,443 | B023+ | 34 (asset note) | ink (34,24,13) vs cream ≈15.2:1 calc; tray actual unverified | 10.9px |
| `label-longer-history` box 251.25×47 | B023+ | **32** | same ink | 10.3px |
| `label-more-recent` box 374.25×46.25 | B023+ | **32** | same ink | 10.3px |
| galleon `[8,-5]` badge j0013, box 178.5×72.5 | B021 | 36 (asset note) | cream plate (248,239,216), audit range 5.2–10.3:1 | 11.6px |
| B026–B030 | — | no new label nodes; axis labels persist (time→inf) | — | — |
| 12 word chips + teal/amber variants, boxes h39–42, w96–166 | B031–035 | **~20** (root note: NotoSans-Regular 28px font; x-height 13–16 measured in DEFECTS_B001-035) | audit 5.2–10.3:1 (≥4.5 PASS, <7 some) | ~6.4px cap / 4.2–5.2 x — unreadable |
| `print-photo` snapshot-6322 box 1134×532 | B033 | tray labels inside print, scale/transform unverified in JSON-only audit | — | unverified |

## PLAN/EXECUTE (done, local)
Scale the two 32px axis labels ×34/32 centre-preserved in `integrated/section-zero/b021-025.json`; asset notes updated:
- `label-longer-history`: [306.25,256,251.25,47] → [298.398,254.531,266.953,49.938] — cap 34. In-frame, no new overlap (nearest label-size x1073; history axis x~688 clear).
- `label-more-recent`: [233.75,570,374.25,46.25] → [222.055,568.555,397.641,49.141] — cap 34, bottom 617.7<720.
JSON re-parsed OK. Note: scaling image box scales baked homography/keystone equally — verify in player that ink still reads on tray plane; if keystone breaks, asset re-typeset at cap34 (J0065 make_ink.py) is the correct fix.

## VERIFY
- Axis/badge labels now cap 34/34/34/36 @720: PASS target. Portrait 10.9–11.6px: borderline, landscape phone (×915/1280) 24–26px PASS.
- Contrast: ink-on-cream 15.2:1 calc PASS ≥7; chips 5.2–10.3 PASS ≥4.5 floor, FAIL ≥7 target for low end (exact per-chip unmeasured — assets not local).
- NOT verified: in-player/phone render, tray-actual background contrast, print-photo label size, keystone after box scale. No film PASS claimed.

## Remaining FAILs (exact, not fixed — layout does not allow JSON-only)
1. **B031–035 chips cap ~20 < 27 floor < 34 target.** Reaching 34 needs ×1.7 boxes; centre-preserved that overlaps 9 pairs (galleon/carrack, yacht/houseboat, yacht/hovercraft, kayak/canoe, kayak/coracle, longship/trireme, trireme/carrack, houseboat/hovercraft, houseboat/speedboat at ×1.5; more at ×1.7) and destroys size×history map positions (position IS the meaning). Even current ×1.0 trireme/carrack boxes overlap. Fix = re-typeset chips (font 28→~48px) + re-spaced word-map layout job with leader/offset design, or Hadi decision to accept smaller map labels. Do not fake by scaling.
2. **Portrait phone:** cap34 = 10.9px at 412 wide — at/below 11pt floor; in-frame labels cannot reach phone-native size in portrait preview (DEFECTS #3). Landscape PASS. Needs Hadi/player decision, not JSON.
3. Chip contrast low end 5.2:1 < 7 target (PASS 4.5 floor).
4. Print-photo embedded labels + post-scale keystone unverified — separate player verify.

## CONDENSE
Lesson: label size lives in baked assets, not JSON text; audit must read asset notes (cap/font) + boxes. Axis labels fixable by box scale; semantic-map chips are a layout redesign, not a scale. Next jobs: (a) chip re-typeset+re-space, (b) player verify axis keystone/phone, (c) per-chip contrast from assets.
