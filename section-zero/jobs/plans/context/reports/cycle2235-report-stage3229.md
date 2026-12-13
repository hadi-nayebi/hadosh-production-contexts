# STAGE3229 — LAYER-B059-1 (row 3229, B059, LAYER-space, ARC-8)

Producer report only. No GitHub calls made (dispatcher owns GH budget); no
fragment contents invented; current staging state unverified by this worker.

## What the space/background change should be

Row instruction: replace the skeleton black with the beat's settled
background or shared space. For B059 that settled background is already
identified, and — on the staging copy cited in the beat file — already
present, so the honest change is verify-and-retain, not add-a-second-plate:

- Settled background = the computer void plate: inpainted
  `Computer-void-start.png` (centre dot removed), staging file
  `assets/computer/void.png`, declared in b046-050.json:278-280, centre
  pixel (9,15,20) proving the inpainted plate rather than the raw intake
  file — plans/context/B059.md:471.
- It matches the cut ground: cut background pixel (0,0,3) at cut 388.0 —
  plans/context/B059.md:471; cut picture is the 13-arrow fan on near-black
  — plans/context/B059.md:59.
- Staging status on the cited copy: PRESENT as node `b059-void`,
  b056-060.json:176-188, node time 380.490854–387.218333 = film
  382.624–389.352 — plans/context/B059.md:471; same window as the live
  computer void under B059 matching the cut near-black ground —
  plans/context/B059.md:358.
- The only other B059 layers on that copy were `skel-cap-b059` +
  `b059-void` (b056-060.json:97,101) — plans/context/B059.md:472 — with
  `skel-black` also listed among the fragment's nodes —
  plans/context/B059.md:357. So if any skeleton black still covers the
  B059 window in the current fragment, removing/disabling only that black
  (so `b059-void` is the visible background) is the whole LAYER-B059-1
  change. The caption card is a different layer, not this row:
  `skel-cap-b059` present — plans/context/B059.md:479.
- No transition/re-entry at the in-edge: B058→B059 is seamless at scene
  386.745 (cut 384.600), no visual event at the edge —
  plans/context/B059.md:104. The background must simply already be there
  under the static fan hold, cut 384.600–391.267 —
  plans/context/B059.md:54.
- Naming guard for any label work nearby (not this layer): still called
  DIRECTIONS at ARC-8, never "concept space" — plans/context/B059.md:84.
- Style sheet is only cited, not reproduced, in the beat file:
  b056-060.style.md — plans/context/B059.md:197. No style values are
  derivable from the inputs given to this worker.

## Fragment that likely holds B059 (inferred, unverified)

`system/scenes/section-zero/b056-060.json` — inferred solely from beat-file
cites: collection b056-060 — plans/context/B059.md:3; staging copy read as
system/scenes/section-zero/b056-060.json — plans/context/B059.md:348;
`b059-void` node inside b056-060.json:176-188 — plans/context/B059.md:471.
UNVERIFIED against current muse/sz-next: this worker made no GitHub calls,
so the fragment's current contents, head commit, and base_blob are unknown
here. Per the stage-inbox how-to, the dispatcher must read that fragment on
muse/sz-next, keep its sha as base_blob, make the surgical edit, and commit
the full edited fragment + meta.json + row file to muse/sz-jobs under
LAYER-B059-1 (never the player, never b036-040.json).

## Exact proposed JSON keys/values — honest blocker

Derivable values (from cites above): node id `b059-void`; asset
`assets/computer/void.png`; node window 380.490854–387.218333 (film
382.624–389.352); background role under the fan, matching cut bg (0,0,3).

NOT derivable, therefore not fabricated:

1. Node schema keys (type/asset/start/end/layer/z-order/opacity/transform
   field names and nesting) — the beat file cites b056-060.json:176-188
   but does not reproduce the node body (plans/context/B059.md:471).
2. Whether `void.png` is declared as an asset inside b056-060.json itself
   or only in b046-050.json:278-280, and its full sha256 (only the prefix
   afc5c7a8… is recorded) — plans/context/B059.md:471.
3. `skel-black`'s node id scope, timing, and layer order relative to
   `b059-void` — named only in a node list (plans/context/B059.md:357),
   so it is unknown whether it covers B059, sits behind the void, or
   belongs to another beat in the fragment.
4. Current sz-next state: whether `b059-void` is still present exactly as
   cited, and the base_blob needed for the stage inbox.

## Dispatcher decision tree (one fragment read settles it)

- If current b056-060.json already has `b059-void` over the B059 window
  and no skeleton black covering it: LAYER-B059-1 is already landed —
  mark duplicate/no-op honestly, json_writes=0, do not commit a fake edit.
- If `b059-void` is present but a skeleton-black node covers the window:
  remove/disable only that black node for the B059 window; keep
  `b059-void` times/asset exactly as cited; validator 0 errors; 390px
  still at the change per the row.
- If `b059-void` is missing: add it by mirroring a sibling void node's
  exact schema in the same fragment (not invented keys), with id
  `b059-void`, asset `assets/computer/void.png`, node window
  380.490854–387.218333, behind all picture layers, no in-edge transition
  (plans/context/B059.md:104); declare the asset in-fragment only if
  sibling fragments show that is required.

Counts: json_writes=0 (report only), gaps_closed=0, GH calls=0.
