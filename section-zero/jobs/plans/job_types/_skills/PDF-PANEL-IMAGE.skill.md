# PDF-PANEL-IMAGE skill — turning a panel reference or brief into one image (seed 2026-12-16, Noema queueR169; picker injects by convention, skill_sha pinned at claim)

decision: The type binds the seal (prompt verbatim, provenance shas full-match, dims/content/composition/seam/halo checks, binary and seal in one commit); this file is how to judge the picture before sealing, because checks passed off-brief images in early rounds (source: runs r1-r4). D40-D42 lines merged 2026-12-16 for v9 draft-for-review, Noema view owed.

## General craft (portable)
- floor: Never quietly re-prompt — generate from the prompt file verbatim; if the image needs a different prompt, the defect is upstream, route it. Bad: r1 prompt-producer defect.
- floor: No text, lettering or axis labels inside the generated image, even when the brief names quantities; words are overlaid afterwards. Bad: r1 invented lettering double-lettered the page.
- floor: No decoration competing with the subject; the brief's change (what multiplies, glows, connects) must read at panel size without narration — competing decoration is a reject, not a style choice. Bad: r3-r4 pixel samples.
- floor: Never seal without looking at the pixels; dims/content checks pass noise-adjacent and off-brief images. Bad: r1 content-gate failure (defect passed the checks).
- floor: Never seal a visibly wrong count when the brief names one (thirteen arrows): counted_overlays non-empty = the plate carries origin markers and NO arrows, arrow_overlay draws the standard count per rig (multi-rig rigs[] when the brief names several rigs, v15/A-1535) and the record is the count proof, never eye-counted; counted-empty with a thirteen-arrow brief is a mint flaw (gate C75), BLOCKED routing mint, never generate-and-hope. Bad: R5 both sides sealed ~18 arrows; R56/R57 counted-empty multi-rig briefs generated 10-16 per rig and BLOCKED (A-1527/A-1528).
- floor: Never seal a collage split (sub-panels, inset strips, a seam dividing the frame); retry once verbatim, then seal BLOCKED routing the prompt upstream. Bad: U8S3P4 4/4 verbatim generations split (measured, Context 0647+0650).
- floor: Never split the seal — binary and seal land in one commit. Bad: Context 0120 split seal blocked review (defect).

## Per-video grammar (Section Zero only; does not carry to the next film)
- [contested one-sided bias, parked 2026-12-16 MAIN-1737v: prescribes one look and contradicts WORKSHOP U1-U4] Dark computer-space void, warm light on the subject, established forms in their approved-unit shape. [Units 1-5 approved PDFs, r2-r4]
- decision: The unit's style space (WORKSHOP / COMPUTER SPACE) comes from std V41 and the injected approved pair; it is a style range, never a composition to copy (Hadi 2026-12-16 13:21/13:22, D32).

## Hadi's feedback (highest authority; add as it arrives)
- decision: Each PDF panel is ONE generated image: composition from the reference/brief, text (balloons, readouts, labels, notes) overlaid afterwards, never generated into the image (Hadi 2026-12-16 16:24 D40; 16:48 D42).
- decision: The PDF is a starting reference, not the final look: gate a panel on composition kept + text legible + no leftover artifacts, never iterate toward an aesthetic score; per-object consistency and fine look are finished at the asset layer, so cross-panel object drift is not a PDF fail (Hadi 2026-12-16 16:46 D41; layer roles 16:19).
- decision: Judge on three separate axes, never blended: composition, arrangement/overlay, aesthetic cohesion (Hadi 2026-12-16 16:14 D39).

## Forbidden traits (one-sided: forbid only)
- floor: No flat or inconsistent lighting / pasted-collage look (objects not sharing one light, no contact shadows, stickers on the scene) → regenerate as one image. Bad: `D42-BAD-u04p2-approved-collage-flat-light.png` (Hadi 2026-12-16 16:46: "clear bad lighting").
- floor: No leftover generator artifacts on open surfaces (shadow blobs with no caster, cracks, stray patches, white wedges) → local fill from the surrounding surface, never move or redraw objects. Bad: `D42-BAD-artifact-shadow-blob-u04p2P4.png`.
- floor: No cut-out lettering carrying the old background (grey fringe/halo) → re-letter in the approved hands (`context/units/unit-01/fonts/`, LETTERING_STANDARD.md). Bad: `D42-BAD-artifact-cutout-halo-labels.png` (measured halo 0.461/0.512 vs std V39 0.15).

## Examples (plans/job_types/_skills/examples/)
- decision: GOOD reference for the method — `D42-GOOD-u04p2-single-image-final.png`, Unit 4 page 2 remade as one image per panel, composition unchanged, balloons/cards overlaid, labels re-lettered, artifacts cleaned; Hadi passed it at 80 (Hadi 2026-12-16 16:48 D42). It shows the method, never a target to imitate.

## Method that produced the GOOD example (portable)
1. decision: Strip lettering from the reference panel and generate one image using it as the exact layout, prompt restating every object/camera, one light, contact shadows, calm text zones, no text (source: goal files/calibration/d40-pilot/prompts.md iteration 3; Hadi 2026-12-16 16:24 D40).
2. decision: Overlay balloons and readout cards from the reference pixel-for-pixel; re-letter small labels in the approved hand (source: d40-pilot overlay.py; Hadi 2026-12-16 16:48 D42).
3. floor: Never polish past the gate — look at the pixels, clean artifacts, confirm composition unchanged (std V38) and text legible at phone size, then stop. Bad: D40 pilot iterated toward look at 72/100 before Hadi 2026-12-16 16:46 D41 said stop.
