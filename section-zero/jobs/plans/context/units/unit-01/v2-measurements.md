# Unit 1 comic PDF v2 — cloud measurements (before/after)

Measured from `build_pdf.py` v2 geometry after build (cloud bbox incl.
scallops ÷ panel area; same measure as `cloud-measurements-v1.md`).
Targets: ≤25% typical, 30% hard max, ≤18% short lines; fill cream
#FFF8E7 alpha 0.90 exactly, outline/text opaque; ink #1A1712 on cream
≈16.9:1 solid, ~15:1 composited at alpha 0.90 over a dark frame
(WCAG target 7:1, floor 4.5:1). B 54–56px, keywords 1.28–1.38×B
Kalam Bold (cap 88px), small italic floor 46px, line height 1.5,
tracking 0.03–0.05em, word spacing 0.32–0.38em. Fonts vendored OFL
in `fonts/`: Patrick Hand, Kalam + Bold, Comic Neue + Bold/Italic
(Google Fonts GitHub raw; licence files beside each family).

| panel | words | kw | lines | B px | word px min–max | cloud px | panel px | v1 % | v2 % |
|---|---|---|---|---|---|---|---|---|---|
| 1.1 B001a | 8 | 2 | 2 | 54 | 46–71 | 771×218 | 1260×709 | 34.6% | **18.8%** |
| 1.2 B001b | 4 | 1 | 2 | 56 | 46–74 | 514×224 | 1220×686 | 27.8% | **13.8%** |
| 1.3 B001c | 4 | 1 | 2 | 56 | 50–74 | 536×224 | 1220×686 | 27.1% | **14.3%** |
| 1.4 B002 | 15 | 3 | 3 | 54 | 46–73 | 836×299 | 1230×692 | 39.4% | **29.4%** |
| 2.1 B003a | 9 | 1 | 2 | 56 | 48–73 | 695×224 | 1280×720 | 44.3% | **16.9%** |
| 2.2 B003b | 8 | 2 | 3 | 54 | 46–71 | 692×299 | 1195×672 | 44.3% | **25.8%** |
| 2.3 B004 | 4 | 1 | 2 | 56 | 50–74 | 460×224 | 1240×698 | 28.8% | **11.9%** |
| 2.4 B005 | 14 | 2 | 3 | 54 | 46–71 | 783×299 | 1240×698 | 37.2% | **27.0%** |
| 3.1 B006 | 10 | 2 | 2 | 54 | 46–73 | 787×218 | 1260×709 | 38.2% | **19.2%** |
| 3.2 B007a | 10 | 2 | 3 | 54 | 46–74 | 745×299 | 1220×686 | 53.1% | **26.6%** |
| 3.3 B007b | 11 | 3 | 3 | 54 | 46–72 | 729×299 | 1220×686 | 53.1% | **26.0%** |
| 3.4 B007c | 5 | 1 | 2 | 56 | 48–74 | 518×224 | 1230×692 | 53.1% | **13.6%** |
| 4.1 B008a | 9 | 1 | 2 | 54 | 46–73 | 773×218 | 1260×709 | 49.7% | **18.9%** |
| 4.2 B008b | 9 | 2 | 3 | 56 | 46–77 | 648×308 | 1220×686 | 49.7% | **23.8%** |
| 4.3 B009 hinge | 5 | 1 | 2 | 54 | 47–70 | 665×218 | 1260×709 | 34.5% | **16.2%** |

- V2 cloud % of panel: min 11.9%, median 18.9%, mean 20.2%, max 29.4% (v1: min 27.1%, median 37.2%, mean 37.7%, max 53.1%).
- Splits: B003 v1 44.3% one cloud → 2; B007 v1 53.1% → 3; B008 v1 49.7% → 2.
  V1 % repeats per split panel for comparison.
- Alpha: v1 1.00 opaque white → v2 0.90 cream (230/255), outline/text opaque.
- Font: v1 DejaVu Sans Bold uniform 42–72px → v2 handwriting mix, B 54–56px,
  per-word variation, smallest word ≥46px, largest keyword ≤88px.
