# LOCK U1 — DRAFT, NOT LOCKED (pending Hadi lock approval)

Prepared 2026-12-19 evening (lock prep). Hadi lock rule 2026-12-19 16:18: a unit locks only
when PDF, JSON (every beat/scene/unit review-passed) and assets (real needs table, every
asset pinned + reviewed) are all 100%; LOCK record = PDF sha + unit JSON sha + asset
shas + verdict ids; after lock, changes only via A/B variant; story order U1 first, then U2.
**This file does not lock anything. Do not cite U1 as locked until Hadi approves and this
record is re-pinned against fresh git at that moment.**

## Pins (recomputed locally 2026-12-19 evening; re-pin at approval if staging moved)

- PDF: `plans/context/units/unit-01/unit-01-APPROVED-v9.pdf`
  sha256 `3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98`, 11,137,388 bytes
  (approved 100%. Shared-pack copy `plans/shared/approved_units/unit-01.pdf` is different
  bytes — do not pin that one.)
- Unit JSON (staging compartment, muse/sz-next path per `plans/context/video.json`):
  `section-zero/muse-polish/system/scenes/section-zero/unit-01.json`
  sha256 `f23d60e8de4f0dcb85fdf59f8e9da308502e08aea8e8e092ad138b3d86dc10cd`, 91,445 bytes;
  4 scenes, 9 beats. Scene/unit merge evidence: compartments `1a5f025aa03`, root merge
  `1c28f7be29f` (MERGE_REPORT.md); staging root at prep time
  `section-zero-b001-035.final.json` sha256
  `57530f7f93a95d649d570cadd7007457c676a119a509070f0c9b2b0e76b7ae26`, 792,461 bytes.
  WARNING: `plans/context/compartments/unit-01.json` is an older divergent copy
  (60,582 bytes, no scenes[]) — not the pinned file; do not lock against it.
- Assets needs table: `hidden_files/assets_line/ASSET_NEEDS_U1.md` (goal workspace;
  `ASSET_NEEDS-U1.md` is a symlink to it)
  sha256 `c502d8b3e9568952703aea869375207927807c58ad0254ccd36247e2dbcd6bc3`, 219,471 bytes;
  597 rows, every row carries its own asset sha256 pin (the asset shas for this lock are
  the 597 pins in that table). Registry `assets_line/out/unit-01/REGISTRY.json`
  sha256 `5bc5a6219e8dcadb30c675996298940894bcc0b6383f5f6d1f7baf0df02cf208`, 952,985 bytes;
  597/597 status review-pass.

## Verdict ids (all PASS, independent non-maker)

- Beats 9/9: U1-B001-R1 … U1-B008-R1, U1-B009-R2
  (`plans/context/video_build/verdicts/U1-B001.md` … `U1-B009.md`)
- Scenes 4/4: U1-SCENE-SR PASS (`verdicts/U1-scene.md`, reviewed 2026-12-19 19:59 EST);
  post-merge refresh verdict U1-SCENE-R8 PASS (`verdicts/U1-SCENE-R8.md`, landed 34f957218e1)
- Unit: U1-UNIT-SR PASS (`verdicts/U1-unit.md`); U1-UNIT-R8 PASS (`verdicts/U1-UNIT-R8.md`)
- Scene/unit verdict landing verified in fresh git: muse/sz-jobs batch `89fd93c97d4`
  (2026-12-19 20:06:13), all four U1/U2 verdict files byte-identical to local;
  fresh head at check `227a8f8080f`.
- Assets: non-maker table review `hidden_files/assets_line/reviews/LOCK-U1-U2-table-review.md`
  — U1 PASS: 597 rows, 597 pins recomputed ok, 0 missing, 0 assets missing from table,
  every PDF panel element served, 597/597 byte-identical to pre-2026-12-14 git blobs.
  Registry reviewer: non-maker 84b63733, reviewed 2026-12-19 16:47.
  Needs-table row wording refreshed 2026-12-19 evening from "awaiting non-maker review"
  to review-pass to match this record (no asset changed).
- Seals: `plans/context/video_build/seals/U1-B001.md` … `U1-B009.md`, first landed
  `9a67bcea078` (VB-U1-SEALS) on muse/sz-jobs; PENDING-SEAL-COMMIT bookkeeping cleared
  2026-12-19 evening (that edit itself lands separately — check git log of each seal).

## What would make a lock claim false (check at approval)

1. Staging moved after prep: unit JSON / root / fragments changed without re-review, or
   the pinned sha no longer matches muse/sz-next at approval. Re-pin + re-verify.
2. RESOLVED 2026-12-19 20:35: concurrent post-merge seal refresh landed as P14
   `34f957218e1` (seal/gate refresh B001–B009 at staging f0808d1, U1-SCENE-R8/U1-UNIT-R8
   PASS, unit-01.LOCK.json DRAFT). Local cleared seals are a superset of remote head
   718826641a8e — diff is only the two bookkeeping lines per file (15 files; U1-B009
   already landed cleared). No older snapshot landed over the cleared edits.
   Staging moved f0808d1 → a8bcb70a4df (20:27 batch: only b026-030/b036-040/b040-045
   fragments); unit-01.json and root sha256 above re-verified unchanged at a8bcb70a4df.
3. Assets manifest list still omits 230 of the 597 rows (JSON carries their sha);
   the two upright-language-models sha flags are resolved in root+manifest
   (file shas 0ab4d775…/3fc4e45f… pinned, stale shas absent at prep).
4. Canonical `plans/context/assets/registry.json` (925 entries) does not carry the
   out/unit-01 review-pass statuses under the same ids — lock cites the out registry +
   needs table, not the canonical registry.
5. Live publish is a separate line: live still not verified as playing this U1 at prep.
   Locking U1 is about PDF+JSON+assets, not about live.
6. Hadi has not yet given lock approval. Until then: NOT LOCKED.
