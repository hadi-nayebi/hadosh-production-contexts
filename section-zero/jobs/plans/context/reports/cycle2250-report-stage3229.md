# STAGE3229 — LAYER-B059-1 (row 3229) rebuild on current sz-next

Base: current sz-next b056-060 fragment, blob d59f1bab74b59e20f983c502f50da414f034ed53,
commit 43c3301f5fb19c102166a61da8e39c9e8a16a703. Local only; no GH/HQ calls.

## What the row asks vs what was already there
Row: replace skeleton black with the beat's settled background/shared space.
Already present in base, verified, not re-added:
- B059 visual.layers[0] = b059-void, "computer void background, first layer".
- Node b059-void (asset computer-void, box 1280x720) node time
  380.490854-387.218333 = film 382.624187-389.351666, exactly the B059 beat
  window [382.624187, 389.351666]; abuts b058-void end and b060-void start,
  so no black gap at either seam. Skeleton black remains behind the void.
- Settled background is the computer void plate on near-black:
  plans/context/B059.md:358 (live void under B059, node window),
  plans/context/B059.md:471 (void plate identity),
  plans/context/B059.md:735 (space/background row: fan hold on near-black,
  background = computer void plate), plans/context/B059.md:59 (fan on near-black).

## Only change (1 key)
Added beats[B059].visual.space_layer recording the settled coverage above,
citing plans/context/B059.md:358, plans/context/B059.md:471,
plans/context/B059.md:735. Nothing else changed: all beat start/end times,
nodes, assets and audio_runs are byte-identical to base (asserted in code);
no asset references added, no times moved.

## Diff vs the rejected entry (cycle2245 work, entry de982fa2b1cd)
Rejected entry vs current base differed in 2 places: the same space_layer
key (film window rounded to 382.624-389.352) plus skeleton.next rewritten to
claim "1 space + 2 main assets landed". This rebuild drops that skeleton.next
claim (left byte-identical to base) and keeps only the single settled
space_layer key with exact film times. The 23 validator errors on rejection
(B056/B061 contiguity, missing b057/b058/b060 asset files) are not introduced
by this change: those beat times and asset entries already exist unchanged
in the current base fragment, and this entry adds no times and no asset
references, so it introduces zero new errors of either kind relative to base.
Fixing neighbour contiguity or landing those asset files belongs to their
own rows, not this background/space row.

## Verification
- work/b056-060.json parses as JSON.
- Unified diff vs base: 12 lines total (1 hunk: `]` -> `],` + 1 added key line).
- Beats times, assets, nodes, audio_runs asserted identical to base.
