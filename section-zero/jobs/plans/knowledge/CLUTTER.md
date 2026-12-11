# CLUTTER — elements in one frame and visual clutter (read before any plan, observe, review or label job)
Knowledge doc · source study `plans/knowledge/obs/OBS_clutter_2026-12-11.md` (learning loop topic 3, 2026-12-11) · edit in place when a delivery teaches something new.

## The rules (numbers first)

| # | Rule | Number |
|---|---|---|
| 1 | **At a glance: ≤4 separately meaningful items.** Up to ~4 items are grasped instantly (40–100 ms/item); a 5th forces serial counting at 250–350 ms/item, effortful and error-prone. The items that must be taken in *together* — the new labels, the cued objects — number ≤4. | ≤4 items per glance |
| 2 | **Total in one frame: ≤8 chunks.** Count distinct meaningful items (props + labels + arrows + axes), grouping identical/repeated items as one chunk (rule 7). A frame over 8 chunks is flagged; over 12 is a defect. Persistent set pieces (room, table, computer, book) read as one scene, not one item each. | ≤8 chunks/frame; >12 = defect |
| 3 | **Text items in one frame: ≤4–6 labels.** More than 6 simultaneous labels is a flag unless they are one established set in a fixed layout, cued one at a time (rule 7). 13–15 simultaneous new labels is a defect (B031 15, B041 13 chips). | ≤6 labels/frame |
| 4 | **Simultaneously moving objects: ≤4–5.** Fewer when they move fast or close together (at fast speeds the limit drops toward 1). A fleet moving as one formation counts as one. | ≤4–5 moving objects |
| 5 | **Spacing (crowding): neighbours ≥ one label-height apart, and nothing inside the safe area.** Objects recognisable alone become a jumble when flankers sit within ~0.5× their eccentricity (Bouma). On the phone the whole frame is near-foveal, so the working rule is: adjacent labels separated by at least one label cap-height of clear space edge-to-edge, and every label inside the 5% safe area (x 64–1216, y 36–684) and out of the bottom 12% (y > 634). | ≥1 cap-height clear space; 5% safe area |
| 6 | **Keep local feature variance low.** Clutter is local variance of colour, luminance contrast and orientation: a frame where every neighbouring element differs in colour, size and orientation is congested, whatever the count says. One light-dark hierarchy, aligned edges, ≤3 hues in one frame (palette size is topic 12). Measure on rendered frames when the scorer exists (rule 9). | low local variance |
| 7 | **A grouped set counts as ONE chunk — only if** it arrives as one group, stays in a fixed arrangement, and the narration names it as one thing (a fleet of boats, a row of ticks, a rack of word cards). If items arrive one by one, move independently, or are cued separately, each counts. | 1 chunk per grouped set |
| 8 | **Opening establish is the one exception: ≤5 new, staged.** The first beat of a scene may introduce up to 5 new elements, but as a sequence (one arrives, then the next), never simultaneously. The set itself counts as one scene chunk. | ≤5 new, staged |
| 9 | **Clutter is measured, not felt.** Before a stretch plan is approved, run the census (below). A beat over the cap is a defect in the plan, not a taste question. | census before plan |

## Why (one line each)
- Four is the shared limit of subitizing, tracking and visual working memory (Trick & Pylyshyn 1994; Pylyshyn & Storm 1988; Cowan 2001) — the same "four" shows up three ways, so it is one bottleneck, not three rules.
- Beyond four, the viewer counts serially (250–350 ms/item) or scans — and change blindness means unscanned items are never registered (Wolfe 2006; Rensink et al. 1997).
- Clutter is not the count: a frame of evenly spaced same-coloured items is calm, a frame where every neighbour differs in colour, light and angle is congested at the same count (Rosenholtz et al. 2007).
- Crowding is a cortical spacing limit, not acuity: spacing, not size, decides whether a label can be read without a fixation (Bouma 1970; Whitney & Levi 2011).
- Grouping is the escape hatch: the film can hold a dozen boats if they are one fleet, one rack, one map — chunked by proximity, similarity and a single name (Gestalt; DENSITY.md rule 1).

## How to check (before any plan, observe, review or label job is done)
1. Frame-elements census: `python3 plans/knowledge/obs/frame_elements_census.py` (reads the live working tree `pipeline/wt`). Target: **0 beats with ≥9 elements, 0 beats with ≥7 text items, median ≤5 elements/frame**. The census counts layers + on-screen text per beat; it does not count moves, camera moves, or node-driven beats (B036+, B040+ not in the wt yet) — read those beats' visual notes instead.
2. Chunk recount: for any beat over the cap, recount by hand with rule 7 — group the set as one scene chunk, group identical/repeated items as one. If it is still over 8, it is a defect: stagger arrivals into groups of ≤4, each cued by its narration phrase, or hold the finished state longer.
3. Crowding check on the phone: on the 412×915 screenshot of the beat's densest frame, check adjacent labels have ≥1 cap-height of clear space and none sits inside the 5% margin or under the caption band.
4. Congestion check (until the scorer exists): look at the densest frame and ask whether every neighbouring element differs in colour, size and orientation — if yes, it is congested whatever the count says; simplify by unifying colour/size or aligning edges.
5. Fix clutter in JSON placement only: stagger arrivals ≥0.5 s apart, group into one chunk, or remove the element. Never fix clutter by shrinking labels below the 34 px floor (STANDARDS §6) or by speeding the narration up.

## Sources
- Trick & Pylyshyn (1994), *Psychological Review* 101(1), 80–102 — subitizing ≤4, 40–100 ms/item vs counting 250–350 ms/item — https://pubmed.ncbi.nlm.nih.gov/8121961/
- Kaufman, Lord, Reese & Volkmann (1949) — subitizing named
- Pylyshyn & Storm (1988), *Spatial Vision* 3(3), 179–197 — multiple-object tracking 4–5 — doi 10.1163/156856888X00122
- Alvarez & Franconeri (2007) — tracking limit is a flexible resource: slow ≈8, fast ≈1
- Rosenholtz, Li & Nakano (2007), *Journal of Vision* 7(2):17, 1–22 — feature congestion; edge density (Mack & Oliva 2004); subband entropy — https://pubmed.ncbi.nlm.nih.gov/18217832/
- Treisman & Gelade (1980); Wolfe, Cave & Franzel (1989) — pop-out vs serial search; Beck, Lohrenz & Trafton (2010); Neider & Zelinsky (2011) — clutter slows search
- Bouma (1970), *Nature* 226, 177–178 — critical spacing ≈0.5× eccentricity; Whitney & Levi (2011), *Trends in Cognitive Sciences* 15(4), 160–168 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3070834/ ; Pelli (2008), *Current Opinion in Neurobiology* 18, 445–451
- Cowan (2001) 4 ± 1; Wolfe (2006) visual STM <4 (DENSITY.md); EBU R 95 v1.1 (2017) safe area (STANDARDS §6)
- House measurement: frame-elements census 2026-12-11 (B001–B039: 39 beats, median 5 elements/frame, max 18 at B031; 8 beats with ≥5 text items) — see OBS doc §"What our video actually does"

## Loaded by
STANDARDS.md §3 · playbooks PLAN, OBSERVE, REVIEW, CTX.md, WORKER_BRIEF.md · pending job P143 (B031/B041 staging — no new job; the census confirms it).
