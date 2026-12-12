---
id: N-475
beat: B036
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc: ARC-4
---

# N-475 CODE observe B036 (read-only text/grep, no code run)

Preflight: PARTIAL PASS, not SKIP. Read `sz-jobs/.../plans/context/B036.md`
(plan_ready no, passes_done 14, gaps_open 26, sources_read 6, updated
2026-12-11 16:34), prior W job N-253 + ARC-tag N-235 (dedup), and the only
local fragment copy on host:
`jobs/J0118-values-merge/work128/sc/section-zero/b036-040.json` (151 lines).
Live polish fragment/root absent on host — B036.md STABLE (synced 12:04 from
muse/section-zero-polish @ cc698c6, blob d36ccde) is the only live record;
Ravi must confirm on live head. ARC-4 (3D above tabletop, background blurs)
per N-235 / HADI_ARC; not a GAP beat. Lock `locks/b036-040/owner` = J0223.

## Claims (3, 0 duplicates vs N-253/N-235)

1. **Local CODE copy is an empty skeleton that contradicts the live record.**
   J0118 b036-040.json: `"nodes": {}, "signals": {}, "cues": {}, "tracks": {}`
   — beat B036 (250.635–258.135) is metadata only, `audio.voice` = "Hadi
   cloned-voice take as recorded in the cut", status "cut only (polish
   scope)", timing "estimate 7.5 s (est)". B036.md STABLE says live has
   prims/nodes and voice-b036 = Ravi TTS placeholder
   (`placeholder-ravi/B036_ravi.wav`, film 250.733–257.922, gain 0.891), not
   Hadi clone. Integrating the local copy ships voice-over-nothing and, if
   its Hadi-clone declaration were honoured, breaks Ravi-only zero. No
   `voice_mode`/`voices` structure exists in the local copy to prove
   Ravi-only; proof rests entirely on the STABLE transcription.
2. **Beat record under-declares the screen it claims.** `on_screen_text: []`
   ("draft: needs Hadi… not frame-verified"), purpose "draft: needs Hadi",
   motifs M01/M06/M14 with no legend in fragment, while visual notes demand
   chart-clear, 3D graph, two highlighted boats, camera orbit — none
   executable from this copy. Any PASS gate built on the beat record alone
   checks nothing pictured (labels/tags/arrows live-absent per B036.md
   sources table is a separate, already-recorded gap — not re-claimed).
3. **Clock/copy divergence is unverifiable from CODE on this host.** Local
   beat end 258.135 vs B036.md live 250.635–258.122; live node/prim/camera
   keys use NODE time = film − 2.1333 (b036-world node 248.5997 = film
   250.733), but the local copy has zero nodes, so the offset, grid fade
   (film 251.033–252.783) and cue alignment cannot be checked here.
   Fragment is lock-held (J0223); Noema proposes only, Ravi integrates.

gaps_closed: 0. plan_ready: no. Never self-reviewed; reviewer ravi.

STATS: `N-475,B036,CODE,17:44,17:46,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 local copy only (live polish fragment absent on host)`
