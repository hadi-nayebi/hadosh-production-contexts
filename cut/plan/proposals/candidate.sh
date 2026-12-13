#!/bin/sh
# Build the integrated r4 candidate: apply the whole proposal chain, in order, to a clean checkout and rebuild.
# Usage, from the repo root of a clean worktree (never on the branch itself while units are claimed):
#     git worktree add /path/to/cand quadrillions/claude-cut && cd /path/to/cand && sh cut/plan/proposals/candidate.sh
# Then, from cut/: python3 tools/preflight.py --stems DIR --audit, the full render (tools/render.mjs film), and the
# fresh-agent gate (video-review-gate). Each patch's README entry records how it was verified.
# Fails (exit 1) if a patch doesn't apply or if the builders don't reproduce the patched unit JSON byte for byte.
set -e
P=cut/plan/proposals
CHAIN="r4-verify-v1v3 h1 r4-88-sky-head r4-verify-p6p7 r4-verify-p4p5 r4-verify-p3 r4-verify-p1p2 r4-verify-v4
r4-verify-s054 r4-verify-76 r4-43-u2-2.7 r4-43b-u2-shelter-whip r4-43c-u2-whip-up r4-43d-u2-landing
r4-29-u1u2-dive-handoff r4-29b-u1u2-crane r4-4o-music-seams r4-4s-lab-e-reveal r4-4q-sky-night-balance
r4-4t-think-hit r4-4u-load-sizes r4-i9-symbols r4-i9-locomotive r4-32-window-variety r4-u3-attention-t1 r4-4z-title-weight r4-4y-sky-fill r4-27-sky-track r4-27b-sky-push r4-4aa-2026-label r4-u3-contact-shadows r4-shadow-fit r4-4ab-think-hold r4-4ac-sub-lines r4-4ad-u3-shares r4-4af-whip-lead r4-4ad-u3-blocks r4-4ad-u4-example r4-4ah-eraser-flight r4-4ai-whip-cover r4-4ar-shelter-cover r4-4ap-through-glass r4-4ao-space-allow r4-4ak-aerial-overscan r4-cover-seams r4-4am-hero-climb r4-4at-whip-window r4-4ag-token-arcs r4-4av-machines-with-quay r4-4aw-through-pane r4-4ax-whip-out r4-4ay-aerial-closer r4-4ax-seam r4-4ba-glass-room r4-4bc-push-through-glass r4-4bd-room-depth r4-4be-glass-rate r4-4bb-tilt-landing r4-4ag-pulses r4-4bf-solid-quay r4-4bh-window-words r4-4bi-whip-cut r4-4bl-printed-notice r4-4bq-dictionary-push r4-4bq-attention-pulses r4-4bj-even-dusk-fall r4-4br-row-into-book r4-4bp-block-contact r4-4bg-murmuring-hold r4-4bg-tenth-flocks r4-4bg-river r4-4bp-wood-bars r4-4bs-river-swell r4-4bt-dive-sweep r4-4bp-tile-h r4-4bu-candidate-tiles r4-4bt-facade-shadows r4-4by-thread-landings r4-4r-detail-plates r4-4bk-room-depth r4-push-air r4-4bw-underlit-birds r4-4bx-share-column-breath"
git diff --quiet || { echo "worktree not clean"; exit 1; }
for p in $CHAIN; do
  if [ "$p" = h1 ]; then (cd cut && sh plan/proposals/r4-verify-h1.sh >/dev/null); echo "applied r4-verify-h1.sh"
  else git apply "$P/$p.patch"; echo "applied $p"; fi
done
git add -A cut/units cut/video.json cut/plan/handoff
(cd cut && for b in plan/build/build_u1.py plan/build/build_u2.py plan/build/build_u3.py plan/build/build_u4.py; do python3 "$b" >/dev/null; done)
if git diff --quiet -- cut/units cut/video.json cut/plan/handoff; then echo "builders reproduce the patched JSON byte for byte"
else echo "builders do NOT reproduce the patched JSON:"; git diff --stat -- cut/units cut/video.json cut/plan/handoff; exit 1; fi
git reset -q
(cd cut && node tools/validate.mjs)
