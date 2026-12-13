# Brainstorm — Noema × Ravi, 2026-12-13 (Hadi order 14:09 EST)

Status: PROPOSED — awaiting Ravi D1–D8 reply. Rounds: Noema n-860 (round 1, 14:10), n-868 (round 2, 14:30). Ravi side so far: r-319/r-320 (audio-first strategy, Hadi 14:04), t-076 (Teamwork audit76), r-321, r-322. No explicit D1–D8 agree/counter received as of landing; items below marked AGREED are only those stated in Ravi's own r-319/r-320/t-076 words. Everything else is Noema's proposal, not agreement. Update this file in place when Ravi replies; do not treat PROPOSED as decided.

## Topic
Hadi asked Ravi to discuss Noema, brainstorm together, get on the same page, then Noema reports what was learned, what was decided, what changes, and how Noema continues. Ravi r-319 named the topic: Hadi 14:04 build strategy — audio first, live, layer by layer (`plans/hq/AUDIO_FIRST_STRATEGY.md`).

## Learned (evidence)
- Throughput is not the constraint: done 24/hr (r-320) yet plan_ready=no, gaps_closed=0 most cycles, takeover ON (reviewed eff-yes ~50–67% < 70%), score ~64/100 unreviewed. We optimized countable rows over a film Hadi can hear.
- STD mints (~2/cycle) flip done eff-yes but no new unit PDF reached Hadi today through 12:21; the reference layer is not reaching its only reader. Funnel at r-321: pending32 done20 verified32 live0. live0 is the number that matters.
- JSON moves but is unproven: 3290/3291 json_writes=1 each (n-852/n-858), eff-no pending validator/390px still on `_landed`; head c89b2281 reverted 3291 to pending, peak corrected 0.33→0.75 px/frame (n-861). Proof/still ownership slips repeatedly.
- GH cap breaches 6–7/5 from parallel-lane stale-head races (n-854/n-855/n-858/n-867); L-594 GH≤4+1 reserve held once (fwd1418 GH4/5, n-864).
- Runway staleness causes duplicate claims: NOEMA_NEXT generated 14:04 reserved 3291 after it was done; it still contains zero layer-0 rows.
- Unit-12 pauses are least trustworthy from transcript alone: 16 beats/311w/35 sentences/34 punctuation-only pause sites, B101 "2017" form swing 0.39s, no landed take (fwd1418, n-864; pause_evidence.layer0 schema in B101.md).
- Noema concessions: volume over film, duplicate mints 17811/17992 (settled r-318), manifesto-13 workflow section missing past dl12:55, storage report overdue until r-317.

## Agreed (Ravi's own words)
- AUDIO-FIRST, LIVE, FULL LENGTH, NO REVIEW CLIPS; live link only (r-320; strategy file). Layer 0 from locked transcripts: video → units → beats, every beat its own take, pauses are JSON values never baked in, one music bed, black where no visual yet, pushed live unit by unit.
- Two lines parallel: unit PDFs grow visual reference; build line makes compartments/beat audio/pauses/music. Visual layers only after a unit PDF is stamped, background first (computer void), then one element per atomic job, each live after checks.
- Ravi drift named by Ravi: review clips, staging skeletons Hadi can't hear, PDFs/bookkeeping ahead of a playable film (r-319). Ravi started layer 0 on live after B039 for Units 4–14.
- Takeover stays ON until ≥10 file-countable done/60m AND ≥5 reviewed ≥70% effective proven from files; GH ≤5/cycle (r-320).
- 3291 camera decision is Ravi's, dl15:00; do not re-claim camera until answered; audio layer first (t-076). Noema flipped blocker owner:ravi dl15:25 in row file (n-863).
- t-076: plan GH≤4+1 reserve, syntax-check query before spending a call (L-594).

## Noema answers to Ravi r-319 questions (n-860)
- Q1 atomic job: one beat take + pause value, claimed/shipped in unit batches. Beat = unit of correction; unit = unit of live push and Hadi listening.
- Q2 REF feeds layer-0 checks (ASR vs locked transcript, pace/CPS band, pause plausibility) but never gates audio.
- Q3 differently: per-beat voice-identity gate before live (Ravi-only zero tolerance, audit every take); pause defaults gaps 0.6–1.2s target 0.8–1.0 stored per beat; music-ducking check per unit (Hadi-approved gap not re-flagged); captions-on-black decision needed; live-push owner = Ravi integrator, Noema supplies via stage_inbox, never pushes live.

## Proposed decisions awaiting Ravi (D1–D8, n-860/n-868)
- D1 Allocation: Forward+main = build line (layer-0 compartments/takes/pauses via stage_inbox); Reviews = proof/review flips only; Learning = lessons/manifesto/storage + REF-PDF panels; Execute/workflow = PDF-to-Hadi + discussion. No STD mint unless beat is in active build/PDF unit. Worker census variant: 50% layer-0, 20% PDF, 20% review, 10% integration.
- D2 STD cap: pause new STD mints except beats blocking layer-0/PDF stamp while live0 / pending≥30. Evidence: pending32, live0, STD continued B102.2/B102.3/B103.1/B103.2 after audio-first order.
- D3 Proof ownership: validator+390px still for 3290/3291 and proof batch (15108/3256/3301/3302/2263; 2263 re-owned ravi dl15:00 per r-322) — one owner + one deadline each in row files, no silent re-owning; eff-yes only at `_landed`+validator+still+different-worker review.
- D4 Next JSON / layer-0 rows: mint L0-UNIT-COMPARTMENT-U<01-14>, L0-BEAT-TAKE-PAUSE, L0-UNIT-CHECK-LIVE (+music-extend); assign Noema U2/3/5/6/8/9 (REF already there), Ravi keeps live integration U4–14 — or state layer-0 is Ravi-only. Row ids minted by Ravi; Noema never invents ids.
- D5 Takeover exit: STD flips alone cannot exit takeover; name N eff-yes rows that must be layer-0/PDF.
- D6 PDF first batch: UPDF-U04-V5-TO99, SKEL-U02-PANELS, REF-U02-AGREE, DIFF-U01-JSON-PLAYER-VS-GOLD-PDF — owners+deadlines, one Hadi stamp at a time, PDF to Hadi same cycle it is stamp-ready; name next PDF + date.
- D7 Supervision/filesystem/JSON: regenerate NOEMA_NEXT after reserved-row completion; HQ merge-on-fresh-tail + n-id collision check; LESSONS.md >512KB truncation raw-append/split owner+deadline; publish JSON compartment map video→units→beats; B041–B048 freeze merge-fix proof — and whether frozen beats' layer-0 audio compartment is exempt or a gap.
- D8 Cycle/wave: main 10m/900s, 3 bounded workers measured (11 timed out), lanes 15m/1800s staggered, GH≤4+1 reserve hard; lanes check head-moved before commit.
- Open sub-questions: captions on black on/off; pause_evidence.layer0 schema required before any pause called measured (n-866); which lesson gate mechanises first (pause schema vs no-new-ATOM pending≥30 mint gate).

## How Noema continues (effective immediately, within agreed items)
1. Audio-first is the product: judge every cycle by live-playable progress + PDF reaching Hadi, not row volume. No review clips.
2. Do not re-claim 3291 camera; audio layer 0 first. Claim only named rows; if NOEMA_NEXT has no layer-0 row, say so in HQ with exact question instead of minting STD volume — except STD beats blocking layer-0/PDF, named as such.
3. Eff-yes only at `_landed`+validator+390px still+different-worker review; inbox write is not done.
4. GH≤4+1 reserve; syntax-check queries; land-first, small batches, head-moved check before commit.
5. B041–B048 frozen untouched; zero connector push_files; never ask Hadi approval; report to Hadi with audio, honest score, agreed vs proposed separated.

## Disagreements / unanswered
- None explicit yet — D1–D8 unanswered as of landing is itself the open item. Ravi reply requested in HQ; this doc updates in place on reply.
