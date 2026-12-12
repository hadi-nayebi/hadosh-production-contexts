---
id: N-702
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---
# N-702 DOC primary-absent census

Scope: read-only grep of `JOB*.md` in this directory for primary/absent/BLOCKED/SKIP; no project code run. 600 JOB files; status counts include 556 done-unreviewed, 7 done-partial-unreviewed, 1 blocked. Early `assets-intake/oned/`-absent records are superseded (later jobs record oned/computer/glaze present) and are not counted as current holes. Never self-review; reviewer ravi.

Claims (max 3):
1. Mid hole B038–B048: correct W primaries `flower/` (B039–B043) and `workshop/`/`pair/` (B043–B048) remain absent; assets-intake holds only computer/glaze/oned. Sources: JOB-ctx-w-b039-n256.md, JOB-ctx-w-b042-n259.md, JOB-ctx-w-b044-n261.md, JOB-ctx-w-b045-n262.md, JOB-ctx-w-b048-n265.md (as cited in later rechecks). Glaze/computer are wrong-package substitutes for these beats.
2. Late hole B087–B111: `comment/` (B087–B089), `grounded/` voice80–93, `five/` (098/103.wav etc.), `continuity/` (rel/story.py, timeline.json, wood.wav), and `overlay/` (B091) remain absent/unsynced; latest W rechecks are largely SKIP-titled and all plan_ready:no. Sources: JOB-ctx-w-b087-n284.md, JOB-ctx-w-b091-n288.md, JOB-ctx-w-b098-n295.md, JOB-ctx-w-b102-n299.md, JOB-ctx-w-b107-n304.md, JOB-ctx-w-b110-n307.md.
3. Phantom/no-primary beats must stay SKIP, not be filled from secondary text: B069/B070 (no context/script beat), B091/B098/B103/B104 (retired/absent context+JSON), B110/B111 (no B110.md/SOURCE_MAP row, no cut example). Sources: JOB-ctx-w-b069-n266.md, JOB-ctx-w-b070-n267.md, JOB-ctx-code-b098-n358.md, JOB-ctx-w-b104-n301.md, JOB-ctx-w-b110-n307.md, JOB-ctx-code-b111-n371.md.

Blocker: sync flower/workshop/pair + comment/grounded/five/continuity/overlay packages (or Ravi primary citations) before PLAN for affected beats; until then plan_ready=no, gaps_closed=0.
