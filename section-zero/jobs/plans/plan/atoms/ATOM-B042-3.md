# ATOM-B042-3 — B042 space/background → ALREADY APPLIED (LAYER-B042-1), no EXECUTE row
- Asked: replace B042 skeleton black with the cited background/space under the caption, in the B042 compartment of system/scenes/section-zero/b040-045.json (muse/sz-next).
- Source: plans/context/B042.md:116 concept.C041-045-2 (ARC-4, houseboat+cutter near pair, checked REVIEW-CTX-CPT-B041-B045-RW); locked line src units/unit-04/TRANSCRIPT_LOCKED.md:15.
- Space decision: no new plate/void — B042 inherits the settled workshop space (b036-world space3d + b039-map) handed in from B041, fixed camera, selection state only (B042.md:147 NEIGHBOURS, :222 asset.no_new_plate).
- Already applied: B042.md:294 layer1.space ✅ (LAYER-B042-1, done-unreviewed) — the last skeleton-black sliver inside B042 was moved to start at the B043 boundary; still check showed settled flower/workshop, validator 0 errors, identity renders equal.
- Beat-local form (compartment rule): space layer spans the whole B042 compartment (lead→tail), inherited anchor ["@B041", 0], hand-out anchor ["@B043", 0]; no absolute film second is stored or needed; caption card stays above the space.
- JSON change from this atom: none — a second space layer would duplicate LAYER-B042-1. Any future background change waits for AUDIO-BASE-100 and re-uses this plan.
- Verify: grep B042.md:294 layer1.space; in b040-045.json confirm no skel-black node overlaps the B042 compartment and validate_compartments.py + validate_scene.py report 0 errors.
