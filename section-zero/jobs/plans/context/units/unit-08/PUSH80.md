# Unit 8 push80 (2026-12-17) — worker notes

## Output
72d839e3354a2148d965add9a512dbd958d6fdf6b3abe65d9761b34c19a83c4b  unit-08-push80-20261217.pdf
dd2052a255e4a152b06439b8bd2143c3b79ccf400402ac43b6937541815c0b67  push80-pages/page-01.png
93419fd7b90e07c7fed07e9d9a68f8deb975c3fd0f67573f34062005ee3ee913  push80-pages/page-02.png
ea1455b25b59ec83591cf2f9238a2a4d7acb5741d71228d146ce94cf92257b72  push80-pages/page-03.png
ec9d2b6d6b5e66c7240a211a005ec4c90bae9df0d3da8f11e2e07d330304e137  push80-pages/page-04.png

## Sources
e82e52929242358b36795ad95f5824b4b3412738056e60ae73ed99a6f5a16df0  TRANSCRIPT_LOCKED.md
42b3162084d867638ee87e589c15035bd0ce98dc6e3d108f096e86766951caef  /home/hatch/workspace/section-zero/polish/plans/context/units/PDF_IMAGE_PROMPT.md
0f173b3e6cb6d1af25babf7f0057c5ac4ee11f9992b0469bb817e967ef4ad0fc  /home/hatch/workspace/section-zero/polish/plans/context/units/unit-01/fonts/PatrickHand-Regular.ttf
477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf
29f46ad89d4da3e7a72b6a2320bc91ddc268e7520a5469d77af3d097d5db1e2a  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S1-ravi-PROD/draft.json
41ce5bb5a68eb345e3ae6bc96b20d65961d723c8c1f785ab30abc088072cdeba  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S2-ravi-PROD/draft.json
dc6260ad441caae46f50414c5e4c3b8140aa7a51ce8705864bba0c1f308e820d  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S3-ravi-PROD/draft.json
ccb2605c9835d6f0f34093811171c18cf43bd856a4f7f4ddeecd2b938ea2ed6e  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S4-ravi-PROD/draft.json
7f2101550a6f7925e6517a0b793f581bd4a482def69beec898a2d874121734fd  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S5-ravi-PROD/draft.json
e71cff329505becef57768a2bae1b37d6ac9fcfba9c7f5ee0d671382944eeae1  /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-DRAFT-U8S6-ravi-PROD/draft.json

## Panel plates (PANEL-IMAGE re-run, all 15, stable PDF_IMAGE_PROMPT text, no AI lettering)
df86cb880ff33e479ae629c37e7b41d5dbd97b27139fb8857d84473597c8a2f8  push80-panels/P01.png
2d8d4be5b93b4266ee160ce63c2f64527929fa15d4fd626a13ac592248b1b04c  push80-panels/P02.png
61f8b0c503a8577a94eff872ef07e43d77fa49efbeb32f56796f0c2bb54d4154  push80-panels/P03.png
5c70eec29b52cc830f17b1e875ff02c883244504a50fa5d16544cc3d70566d6b  push80-panels/P04.png
c358c1b73fbb3776bfb4529c019c39e58a06628d196a955ac4094ae033fa074a  push80-panels/P05.png
11593d0c38b134598bcfd6ef18e9a8604043ca93f8c70a499bed0f515262e062  push80-panels/P06.png
de07a3501cddb706b73d1bcdd02a6e75ab4ec08784701c4af57ee8db76cf7186  push80-panels/P07.png
38fc6128ed2a8e54889794d7bfc3743ca2fa47f90d9a4dda0602523a38b3f92c  push80-panels/P08.png
376042350beac1ac8704483c8d091a6562b7e7a305941e6e4fee46d67269c47d  push80-panels/P09.png
b2bb6be996e3539be6ff656227d9694dc6f66c7db38033fb6ddee21b1ff72a81  push80-panels/P10.png
c03b4709284f7526512226e60530ab6a2b1a6eda751b88ad1075517873f215cb  push80-panels/P11.png
00b847496f898695036e981f3d8ab2bcdc5ac8d5bafcdf5f75c84bfb465381a4  push80-panels/P12.png
b2273906b09a6d7174c0ca3df561170c437c83b18e5a40b2433620e7d8100fd6  push80-panels/P13.png
df43d7831b87209999242f790e85bf7f2641a3f452515aa5b430829cabd8bf44  push80-panels/P14.png
98140b1e14da65780887a2a2c55091f2abfc43322291a81e35322229151b1f35  push80-panels/P15.png

Prompts: push80 prompts.py (BASE = PDF_IMAGE_PROMPT.md stable prompt, labels = none; SCENE per panel). Lettering/layout: build.py (PatrickHand, 27 px at 144 dpi page = 13.5 pt balloons, 12 pt tags; arrows in tags drawn with DejaVu glyph since PatrickHand lacks →).

## Chain mapping (honest)
- Reused: PDF-SEGMENT U8 (S1–S6), SEG-CONTEXT, SEG-DRAFT panel list P1–P15 and beat mapping (P11, P14 silent), REG6 panel_map ids.
- Re-run PANEL-IMAGE on all 15 panels: REG6 plates were dark cinematic photoreal (wrong class vs U1–U5 comic standard).
- SEG-IMAGE lettering + ASSEMBLE done by push80 build.py, NOT core/pdf/build_unit_pdf.py: that entry renders typed captions under thumbnails (the REG6 look the brief bans). Gap: ASSEMBLE entry needs a balloon-overlay layout mode.
- SEG-DRAFT fault found: draft balloons drop transcript text — P3 loses "Language models like GPT, the model behind ChatGPT, give every word, or piece of a word, about twelve thousand."; P8 loses "Somewhere else, king to queen." Push80 letters the full locked transcript. SEG-DRAFT S2/S4 (whichever owns P3/P8) needs a re-run.
- Not run: provenance files, pages.json, LEGIBILITY deliverable check (records after delivery).

## Self-critique per page (maker; non-maker scores)
- p1 (B079.1–4): clean comic plates, sphere build readable; P3 has two balloons crowding the axes, "12,000" tag floats.
- p2 (B079.5–B080.1): P5 interior path tease good; P6 stray arrows around sphere read as noise; P8 steps are tiny dots — the gender steps are hard to see, tags carry it.
- p3 (B082.1–B082.5): P9 parallel steps clear; P10 boat/house pairs clear; P11 silent rise ok; P12 scattered arrows good.
- p4 (B082.6–8): P13 already looks aligned (spoils the surprise of P14); P14 reveal ok; P15 second-language cluster too faint.
- Weakest: p2 (P8 gender steps tiny; P6 noisy).

## Fix pass 22:47 EST (after non-maker 63/100) — SEG-IMAGE lettering + ASSEMBLE only, no new images
394a12c319997f2958bbfeb4c7c3dfe6f368b760b4d2863df3cb333c19ae1229  unit-08-push80-20261217.pdf (4 pp, A4 landscape, 2 px/pt)
17e5f5919bdbb0bc66c02c24a202893aa20ad8713b7912eb6aa4cbb34f758edd  build.py (rewritten; reads push80-panels/ directly)
- Every caption is a cream (255,248,224) rounded balloon with an inked tail aimed at its subject; PatrickHand 25–32 px = 12.5–16 pt; silences are small balloons.
- B079.3 (P03) split into three balloons + an intro balloon: "Remember…", "Language models like GPT, the model behind ChatGPT," / "give every word, or piece of a word, about twelve thousand." (tail to sphere), "Each number is its own direction…".
- Tags 14–17 pt with leader lines to what they name: "12,000 directions" beside the sphere; P08 man→woman / brother→sister / king→queen at each glowing pair; P09 same three under the three parallel arrows; boat→boats / house→houses; P15 "English" under the English bundle, "another language" under the grey cluster (cluster brightened with a soft mask so it reads).
- p4 rebalanced: P13 + P14 on top, P15 full page width below (1604 px wide, contain-fit with extended backdrop, nothing cropped); P14 zoomed 1.6× so the white arrow fills the panel.
- REG6 (ravi+noema) checked: both copies identical style, dark photoreal thumbnails with typed captions underneath; no REG6 panel beats the push80 comic plate for any beat, none reused.
- Self-critique: p1 strongest; p2 P06 stray arrows still noise, P08 pairs small (tags carry it); p3 P11 silent panel thin; p4 P13 already shows alignment, pre-empting P14. Weakest now: p2.
- Needs new images (blocked by 429): P08 larger visible gender steps; P06 without stray arrows; P13 truly scattered (aligned only at distance); P15 second-language bundle as a full-colour twin.
