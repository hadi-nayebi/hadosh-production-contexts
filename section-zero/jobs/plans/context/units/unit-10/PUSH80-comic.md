# Unit 10 push80 COMIC variant (2026-12-17 ~22:46 EST)

PDF: unit-10-push80-comic-20261217.pdf sha256 6f1e4e8c712fd1ff866b039a79ef4b3c875ab7c3480169db8079aa94e054a62f; pages: push80-comic-pages/ (-r 80). REG6 chain copy unit-10-push80-20261217.pdf untouched.

Builder: ~/workspace/scratch/push80/u10/comic_build.py — adapted OFF-CHAIN builder (the official PDF-ASSEMBLE builder only makes typed captions). fpdf2 (installed to ~/workspace/tools/pylib), vector cream balloons with tails, PatrickHand embedded (only font), 14 pt balloons / 13 pt labels / 9 pt footer. No new image generation (429 stop).

Layout: comic title cover (B088.7 panel full-bleed, title balloons, no score) + 12 pages × 2 full-height panels, no gutters. 24 push80 panels (generated 22:35–22:36, prompts in panels.py) used as PDF-PANEL-IMAGE reruns, one per beat; B094.1 has no own panel — its balloon sits on the B088.7 panel (page 13). No REG6 panels reused, so no style mix.

## Panels used (panel index, beat, source)
- 0 B087 img/p00/media-generation-hand-drawn-comic-book-panel-ma-0-2d944b01-8c23-4653-90ae-6a30e4e092a3.webp
- 1 B087.1 img/p01/media-generation-hand-drawn-comic-book-panel-ma-0-27116150-0773-4945-b3a7-62adccee6d6a.webp
- 2 B087.2 img/p02/media-generation-hand-drawn-comic-book-panel-ma-0-d98100f5-6af5-4808-a5c0-f5053bbaffe5.webp
- 3 B087.3 img/p03/media-generation-hand-drawn-comic-book-panel-ma-0-55b1b74b-bc17-4b76-9f24-be2d36dd4e6b.webp
- 4 B087.4 img/p04/media-generation-hand-drawn-comic-book-panel-ma-0-89699dce-059e-4a0d-8255-57d68a8ac34f.webp
- 5 B090 img/p05/media-generation-hand-drawn-comic-book-panel-ma-0-24a4dc37-4a31-4929-b302-a1ade51914a1.webp
- 6 B090.1 img/p06/media-generation-hand-drawn-comic-book-panel-ma-0-5c5980dc-6271-46a4-b55b-3e7baa88b557.webp
- 7 B091 img/p07/media-generation-hand-drawn-comic-book-panel-ma-0-e7fa7d09-a109-416c-b94f-86ced32cd19d.webp
- 8 B091.1 img/p08/media-generation-hand-drawn-comic-book-panel-ma-0-0d9248b4-9700-422a-919f-19760876e67b.webp
- 9 B091.2 img/p09/media-generation-hand-drawn-comic-book-panel-ma-0-c91daa58-5b9c-4ea7-ae4e-26b943ddf0f3.webp
- 10 B091.3 img/p10/media-generation-hand-drawn-comic-book-panel-ma-0-0da760ab-93ef-4d6a-9811-8d5b599e3df6.webp
- 11 B091.4 img/p11/media-generation-hand-drawn-comic-book-panel-ma-0-e1e42c91-7a0f-40bb-bab6-ac18e2cba318.webp
- 12 B091.5 img/p12/media-generation-hand-drawn-comic-book-panel-ma-0-a5215ce4-65a5-490f-92bf-f17677472936.webp
- 13 B094 img/p13/media-generation-hand-drawn-comic-book-panel-ma-0-e75cb124-61a3-4476-8afe-970cfa5a0fe0.webp
- 14 B094.3 img/p14/media-generation-hand-drawn-comic-book-panel-ma-0-a03cc6fa-2636-45b7-81a5-250d29f92fb1.webp
- 15 B094.2 img/p15/media-generation-hand-drawn-comic-book-panel-ma-0-1409ad0d-3492-416c-b0d7-2188ebdcf2ac.webp
- 16 B088 img/p16/media-generation-hand-drawn-comic-book-panel-ma-0-7d817ab3-1072-4678-a72c-b792b82f759d.webp
- 17 B088.1 img/p17/media-generation-hand-drawn-comic-book-panel-ma-0-e62add50-5cd7-4f2a-8d02-4c9abf4eeb3c.webp
- 18 B088.2 img/p18/media-generation-hand-drawn-comic-book-panel-ma-0-394128a3-51e0-4b79-9885-588246fcf188.webp
- 19 B088.3 img/p19/media-generation-hand-drawn-comic-book-panel-ma-0-5a486b21-33b8-4212-b1c3-0c7807a9cca3.webp
- 20 B088.4 img/p20/media-generation-hand-drawn-comic-book-panel-ma-0-684be015-13f3-4477-8eae-d75b7967aa13.webp
- 21 B088.5 img/p21/media-generation-hand-drawn-comic-book-panel-ma-0-f38dc6a2-447f-44b7-a08e-874bd2d53c04.webp
- 22 B088.6 img/p22/media-generation-hand-drawn-comic-book-panel-ma-0-55b6735f-7e81-44e7-ba0b-e3ca4187f512.webp
- 23 B088.7 img/p23/media-generation-hand-drawn-comic-book-panel-ma-0-28c0a34c-aae3-45c4-941a-b23672326c5f.webp

## Checks
- All 21 narrated beats verbatim from TRANSCRIPT_LOCKED.md (pdftotext match); 4 silent beats lettered (silent).
- pdffonts: PatrickHand only, embedded. Min lettering 9 pt (footer), body 14 pt ⇒ V43 floor 9 / typical 11 met. ≈ glyph present in font; → not used.
- Not run: the official PDF-LEGIBILITY instance (no records written per task).

## v2 no-image fixes (2026-12-17 22:51 EST)
v1 kept as unit-10-push80-comic-v1-20261217.pdf (sha 6f1e4e8c…). Builder v1 kept as scratch/push80/u10/comic_build_v1.py.
- Cover: B087 13-direction fan (cover-only crop, zoom 1.25); token tree no longer on the cover (it stays for the p13 reveal).
- Cream page frame, 14pt margins, 12pt gutter, ink border on each panel (like approved U4 v7).
- Balloon tails now point at the boat's x position per panel (BOATX table).
- p4 B090: boat/ness tags moved to arrow tips, with leader lines. p5 B091: "inventions" ring tag. p6 B091.2: boatness tag moved onto its arrow, with a leader line.
- p8 B091.5: crop zoomed 1.7x on the violet merge, "(silent)" kept.
- p10 B088/B088.1: faint gold line (45% opacity) along the highlighted path.
- p13: B094.1 in its own amber caption box, apart from the B088.7 balloon.
- Global warm grade: shadows lifted, 8% amber overlay.
Words still come from TRANSCRIPT_LOCKED.md (no text edits).
