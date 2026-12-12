---
id: N-758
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

# N-758 CODE B001-B035 patch-conflict / apply-order

Method: Python `json.load` parse of `patch-captions-root-n741.json`,
`patch-root-include-n742.json`, `patch-B001-035-consolidated-n743.json`,
`patch-B015-twice-n746.json` in this dir; compared target, operation paths,
beats/ids, before/after. `integrated/` NOT edited. No self-review; Ravi
reviews/applies. Ravi-only: zero non-Ravi, one clip = hard FAIL.

## Claim 1 — no direct write-write conflict; overlaps are beat/semantic only

- N-741: target root `integrated/section-zero-b001-035.final.json`, adds ONE
  top-level `captions` key (`enabled:false`, 35 entries B001-B035), no chunk
  edited.
- N-742: same root target, but `operations: []`, `explicit_none_needed:true`
  (56 includes, 7 chunks, none missing/dangling) — a verified no-op, so it
  cannot conflict with N-741 or anything else.
- N-743: 38 chunk-level entries (37 effective, 1 no-change), all
  `audio_runs.*` voice entries (`asset`/`voices.hadi` strict fixes), beats
  B001-B006, B008-B030, B032-B035; internal `conflicts:[]`,
  `duplicates_dropped:0`. No root key, no `written.*`, no nodes/cues touched.
- N-746: target chunk `integrated/section-zero/b011-015.json`, 3 ops only:
  add `"twice"` to `beats[4].written.on_screen_text`, add node
  `twice-word-token` (NEW asset `arithmetic-twice-word-glazed`), add a split
  caption cue. No `audio_runs` touched.
- Only shared beat across chunk patches is B015, and fields are disjoint:
  N-743's B015 `voice-15` is the sole no-change entry (already strict,
  `after:null`); N-746 touches written/nodes/cue only. N-741's B015 root
  entry (74.945-83.412, hash `24ace8a79ca22aca`, source
  `b011-015.json#/beats/4/written/caption`) references the same caption
  N-746 proposes to split — semantic overlap, not a write conflict.

## Claim 2 — ordering hazards are verification/timing, and N-743 alone ≠ PASS

- N-741 entries carry caption hashes + beat start/end derived from current
  text/timing, and `enabled:false` with 4 Ravi decisions + fail-closed gates
  outstanding (render source, per-clip split, player reads root `captions`
  at all, style/default). Applying it before N-746's caption-cue split (or
  before any caption/timing change) bakes a stale B015 entry; enabling it
  before Ravi's decisions/gates violates its own proposal terms.
- N-746's cue/node onset must be measured on the `ravi-b015` take; that clip
  is already strict and unchanged by N-743, so N-746 does not depend on
  N-743 — but its new glazed asset must exist before the node op applies.
- N-743 carries unresolved defects: `strict_failures_in_after:1` (B010
  `voice-10`, asset `voice-10-revised` != `ravi-b010`), B031 `voice-031`
  unpatchable/no entry, B007 no entry. Applying N-743 in any order does not
  reach Ravi-only PASS until Ravi rules on B010/B031; do not report PASS
  from apply success alone. Player voice-identity audit still required.

## Claim 3 — safe apply order + rollback

1. Snapshot + hash root and all 7 chunk files; record pre-state. Abort any
   patch whose `before` (N-743) or target path (N-746) doesn't match live.
2. N-742 first or anytime: apply = no-op; re-verify 56 includes after any
   root edit (step 5) to confirm nothing dangles.
3. N-743 next (voice strictness is the hard gate): apply 37 effective
   entries, skip the B015 no-change; then validator + in-player voice audit
   every clip. Hold/rollback rather than proceed to "done" if B010/B031
   remain unresolved — they are Ravi rulings, not order problems.
4. N-746 after its `arithmetic-twice-word-glazed` asset exists: on_screen
   token, node, caption cue; render B015 frames + check cue onset vs spoken
   2nd "twice" and collisions per its `verify_for_reviewer`.
5. N-741 last: regenerate/re-verify all 35 entries (hashes, timings, B015
   split) against post-N-743/N-746 state, apply with `enabled:false` only;
   flip to `true` solely after Ravi's 4 decisions + 4 gates pass in player.
- Rollback (reverse order, from snapshot preferred): delete root `captions`
  key (N-741); remove `twice-word-token` node + `"twice"` on_screen token +
  caption cue + new asset (N-746); restore N-743 `before` values per entry
  (37 entries); N-742 needs nothing. Snapshot restore of root+chunks is the
  clean rollback if any step partially applies — never leave a half-applied
  N-743 (mixed voice modes) in the tree.
