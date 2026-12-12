---
id: N-753
beat: B001-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-753 CODE B001-B035 broken-refs fix proposal

Based on `JOB-code-broken-refs-n744.md`. Method (Python, read-only; `integrated/` not edited): inventoried all 46 files under `integrated/` with sha256; for each of the 1,704 broken refs (32 section-defined + 1,672 root) searched that inventory by declared `sha256`, exact basename (case-insensitive), and exact stem. Fixable only on an exact sha256+basename match — no fuzzy/name-similarity substitutions. Full per-ref classification (every id, source file, `src`, classification, evidence/replacement) is in `patch-broken-refs-n753.json` (`applied: false`, JSON-validated).

## Claims (3)

1. **14/1,704 fixable exactly, all root `chip-*`.** `chip-canoe, chip-carrack, chip-coracle, chip-galleon, chip-houseboat, chip-houseboat-teal, chip-hovercraft, chip-kayak, chip-longship, chip-runabout, chip-speedboat, chip-speedboat-amber, chip-trireme, chip-yacht`: declared `src` is `assets/opening/muse/final/chip-<name>.webp`, and `integrated/chips-b031-035/assets/opening/muse/final/chip-<name>.webp` exists with identical basename, identical path suffix after the `chips-b031-035/` prefix, and sha256 exactly matching the declared `sha256`. Proposed op per entry in the patch: `copy_file` from that candidate to `integrated/assets/opening/muse/final/chip-<name>.webp` (no JSON edit; canonical `src` preserved), with repointing `src` to the `chips-b031-035/...` path recorded as the alternative. Not applied.
2. **1,690/1,704 unfixable from the local `integrated/` tree** (evidence code `E0` in patch: no sha256, exact-basename, or exact-stem match among the 46 inventory files — 21 present Ravi voice wavs B011–B031, 14 chips, layout/JSON files). That is all 32 section-defined missing (`ravi-b001`–`ravi-b010`, `j0013-badge-*` ×5, `j0019-runabout`, `j0019-runabout-shadow`, `j0065-*` ×4, `line-b033-02`, `line-b033-01-ravi`, `ravi-b032-01`–`05`, `ravi-b033-02`, `ravi-b033b`, `ravi-b034`, `ravi-b035`) plus 1,658 root refs (by extension: 1,547 `.webp`, 78 `.png`, 62 `.wav`, 1 `.svg`, 1 `.mp3`, 1 `.json`). E.g. `j0019-runabout` was NOT matched to `chip-runabout.webp` — different basename/stem/sha, so substituting it would be a guess. Unfixable here ≠ broken in the source repo; per N-744 this tree is an unsynced subset.
3. **No other exact candidates exist locally.** Beyond the 14 chips, basename and stem searches returned zero candidates for every remaining broken ref, so there is no second tier of plausible exact replacements to propose; the only honest fix path for the 1,690 is a full asset sync / Ravi's source tree, after which this same sha256 check can re-classify them.

## Blocker / next
Ravi to approve applying the 14 chip copies (or the `src` repoint alternative) and to sync the full asset tree for the 1,690. `applied: false`; `integrated/` untouched. No self-review; reviewer: ravi.
