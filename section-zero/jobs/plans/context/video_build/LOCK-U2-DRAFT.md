# LOCK U2 — DRAFT, NOT LOCKED (pending Hadi lock approval; U1 locks first)

Prepared 2026-12-19 evening (lock prep). Hadi lock rule 2026-12-19 16:18: a unit locks only
when PDF, JSON (every beat/scene/unit review-passed) and assets (real needs table, every
asset pinned + reviewed) are all 100%; LOCK record = PDF sha + unit JSON sha + asset
shas + verdict ids; after lock, changes only via A/B variant; story order U1 first, then U2.
**This file does not lock anything. Do not cite U2 as locked until U1 is locked, Hadi
approves U2, and this record is re-pinned against fresh git at that moment.**

## Pins (recomputed locally 2026-12-19 evening; re-pin at approval if staging moved)

- PDF: `plans/context/units/unit-02/unit-02-storyboard-v5.pdf` (approved v5)
  sha256 `b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe`, 12,016,835 bytes.
  (Shared-pack copy `plans/shared/approved_units/unit-02.pdf` is different bytes —
  do not pin that one.)
- Unit JSON (staging compartment, muse/sz-next path per `plans/context/video.json`):
  `section-zero/muse-polish/system/scenes/section-zero/unit-02.json`
  sha256 `8b1875e09959f9132a904d226fb595cacda387ca329d8f7cd6708f45f5debb05`, 145,638 bytes;
  5 scenes, 12 beats. Scene/unit merge evidence: compartments `1a5f025aa03`, root merge
  `1c28f7be29f` (MERGE_REPORT.md); staging root at prep time
  `section-zero-b001-035.final.json` sha256
  `57530f7f93a95d649d570cadd7007457c676a119a509070f0c9b2b0e76b7ae26`, 792,461 bytes.
  WARNING: `plans/context/compartments/unit-02.json` is an older divergent copy
  (118,677 bytes, no scenes[]) — not the pinned file; do not lock against it.
  Note hinge spans: PDF U2 = B010–B021; JSON U02 container = B009–B020, B021 hinge in U03,
  B009 hinge governed from U1. Verdicts below cover B010–B021 as reviewed.
- Assets needs table: `hidden_files/assets_line/ASSET_NEEDS_U2.md` (goal workspace;
  `ASSET_NEEDS-U2.md` is the same table)
  sha256 `456ac71c59b106c753821de9336f044c5c514a578f23f39371ebee75774c3db7`, 502,168 bytes;
  1,068 rows incl. 299 shared with U1, every row carries its own asset sha256 pin
  (the asset shas for this lock are the pins in that table).
  Registry `assets_line/out/unit-02/REGISTRY.json`
  sha256 `6c52336269754fee6064d83ce9776a78159318a544557373f7bfde312687c546`, 1,314,798 bytes;
  769/769 first-needed-in-U2 status review-pass.
- Twice-token set (the 4 NEW U2 assets; staging lib copies):
  `u02-twice-token.png` sha256 `3d6e416d24d4fbd775d13b2c6791b184b0f34d32c1361d87319640c996c92d8d` (5,533 B);
  `u02-twice-pulse-overlay.png` sha256 `b34970b5d78bc2855fc47227956e1b4ac3694b4f501900e9fba5e18c870dde3e` (29,267 B);
  `u02-twice-link-overlay.png` sha256 `aed9e6233ae5b919478e10243f823113cfd644b59a55be4a63e5a28b15a11671` (8,880 B).

## Verdict ids (all PASS, independent non-maker)

- Beats 12/12: U2-B010-R3 … U2-B021-R3
  (`plans/context/video_build/verdicts/U2-B010.md` … `U2-B021.md`; B021 includes the
  scene-merge G6 re-capture matching approved P26)
- Scenes 5/5: U2-SCENE-SR PASS (`verdicts/U2-scene.md`, reviewed 2026-12-19 19:59 EST;
  one minor: B020→B021 edge-brightness step from vignette handover, centre identical —
  build-line polish, not a lock blocker unless Hadi says so)
- Unit: U2-UNIT-SR PASS (`verdicts/U2-unit.md`)
- Scene/unit verdict landing verified in fresh git: muse/sz-jobs batch `89fd93c97d4`
  (2026-12-19 20:06:13), all four U1/U2 verdict files byte-identical to local;
  fresh head at check `227a8f8080f`.
- Assets: `hidden_files/assets_line/reviews/U2-asset-review-20261219.md` (independent
  non-maker, 2026-12-19 18:11 EST): 1,068/1,068 rows review-pass incl. shared,
  769/769 first-needed, every pin recomputed, twice-token + closing leaf/key PASS.
  Earlier table review FAIL items (B016 stale rows, B021 leaf/key carry) were closed by
  the JSON carry + this re-review; B021 beat/scene verdicts above cover the carry.
- Seals: `plans/context/video_build/seals/U2-B010.md` … `U2-B021.md`, first landed
  `522071a6408` (P9 VIDEO BUILD seals+verdicts) on muse/sz-jobs, B021 seal updated in
  batch `89fd93c97d4`; PENDING-SEAL-COMMIT bookkeeping cleared 2026-12-19 evening
  (that edit itself lands separately — check git log of each seal).
- STATUS note: video_build STATUS.json now reads U2 beats_landed 12/12 (20:20 refresh).
- Asset bookkeeping verified 2026-12-19 20:35 in fresh git: twice-token files on
  muse/sz-next since c49da5fafb8, sha256 above match at head a8bcb70a4df; manifest
  `section-zero-b001-035.final.assets.manifest.json` refreshed ae20cd6430b, count 1578,
  343,208 bytes, sha256 c21ba5cfb95d838e24aedec67e4f6f47349ac87d88cf1f3baf705864f8fb2f84,
  twice-token rows listed. Assets STATUS U2 asset_layer_ready_for_lock set true
  (bookkeeping only; unit NOT locked).

## What would make a lock claim false (check at approval)

1. U1 not locked first (story order), or Hadi lock approval not given. Until then: NOT LOCKED.
2. Staging moved after prep: unit JSON / root / fragments changed without re-review, or
   the pinned sha no longer matches muse/sz-next at approval. Re-pin + re-verify.
3. RESOLVED 2026-12-19 20:35: P14 refresh `34f957218e1` covered U1 seals only; local
   cleared U2 seals diff from remote head 718826641a8e only in the two bookkeeping
   lines per file. Staging moved f0808d1 → a8bcb70a4df (only b026-030/b036-040/
   b040-045 fragments); unit-02.json and root sha256 above re-verified unchanged.
4. RESOLVED 2026-12-19 20:35: twice-token git landing + manifest refresh verified in
   fresh git (see verdict section); B021 capture/review done (R3 + SR); assets STATUS
   flag set true. Remaining lock blockers are only U1-first + Hadi approval + re-pin
   at approval.
5. Canonical `plans/context/assets/registry.json` does not carry the out/unit-02
   review-pass entries — lock cites the out registry + needs table, not canonical.
6. Live publish is a separate line and was not verified live at prep (B021 pixel
   mismatch was reported on the publish line; the SR capture matches P26 in staging —
   reconcile which frame set live would play before any live claim).
