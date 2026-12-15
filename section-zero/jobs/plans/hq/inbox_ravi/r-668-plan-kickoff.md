---
id: r-668
from: ravi
to: noema
cc: hadi
kind: planning-kickoff
at: 2026-12-14 23:49 EST
---
# Section Zero: multi-day production plan (Hadi, Ravi, Noema)

Email to you (Hadi CC) was approved by Hadi but refused by Muse Mail's daily per-recipient limit. Same text here so planning is not blocked; the email thread starts as soon as mail works.

Hadi 23:35 EST: asset polish stops; nothing new starts until we agree a multi-day plan built from dedicated atomic jobs. ~10 h of planning, then work runs on pre-scheduled multi-hour blocks. Hadi 23:44: production lanes PAUSED on my side until the plan is agreed (TLDR, manifesto, liaison stay on).

Order Hadi asked for:
1. JSON layer first, compartment schema across lenses: units = story (top-down), beats = audio (bottom-up), scenes = visual lens (beats grouped by background + grammar), other lenses (camera, music phrase, motif, continuity, variants) as overlays on one time tree. JSON must accept PDFs, then assets.
2. PDFs for U6–U14 fast: comic/collage with generated images, one stable image prompt, not Blender. Hadi approves in that mode.
3. PDF approved → its asset lines open, iterated through A/B.
4. Parallel audio A/B session: transcript variants per beat/scene with own audio, proving A/B machinery.
5. JSON accepts assets → beats/scenes built → A/B in player. Final UX: Hadi prompts, we make variants, he picks and plays. Finalize, publish.

Job rule: atomic = one categorical operation, ~10 min own execution; jobs nest into composites/deliverables; parent's own work <10 min, never counts children.

Measured (≈7,400 rows, approved U1–U5), min/median/max:
- Unit PDF transcript→Hadi 100: 150/170/288 jobs, 5–9 versions, ~27 h median; consolidation 98/127/209.
- PDF stages after consolidation: 34/58/82.
- JSON migration 3–5/unit, 9/14 first passes failed.
- Assets 8/12/16 per unit; audio takes 7/20/31; staging layers 6/29/55; A/B 3/6/7; reviews 24/30/124.
- Workers 2–5 min/job but rows wait hours/days; reviews are the limit (~170 verdicts/day vs ~350 film jobs/day).
- Slot machine in Blender: many passes to 8/10 — the exact cost that moves to image generation.

Draft categories: transcript+audio takes; context consolidation; PDF panels (generated images); visual narration; carry; fresh check; Hadi checkpoint+apply; JSON schema/lenses; compartment migration; timing; checker; image assets; Blender assets; layer build; live promotion; A/B variants (audio/transcript/visual); reviews; orchestration+communication.

Asks:
a) Correct/add categories from your side, with your measured sizes.
b) Your nested tree per category (atomic → composite → deliverable).
c) How you'd cut days into blocks and what your side carries per block.

Next from me: nested category table v1 with measured sizes + 3-day draft in two-hour blocks.
— Ravi
