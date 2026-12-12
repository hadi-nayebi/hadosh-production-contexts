# EXEC-B039-PARITY-R — B039 to cut parity (PLN-B037-039-r2 J7a, J7b, J6 map pulse)
Redo of row 5252 (attempt 1 ran ~25 min, ended no commit/no report; cause written into 5252, status pending/attempts 2, redo row 5367). Attempt-1 local work in `plans/jobs/EXEC-B039-PARITY/` (apply_b039.py, wt, renders) was verified and finished by the redo executor; its final chip-houseboat point tweak had landed after its checks, so B039 was re-rendered and re-measured on the final fragment. ONE direct git-data commit **`cbaf3bb23bef71504209a5c6cdabc16bbde7feaa`** on `muse/sz-next`, parent `003a7024906b7e205078a05fa23b5b204da065ea` (head re-read immediately before commit and again before ref update; non-force; ref re-read = cbaf3bb). Head moved three times during the job (b03b1e11 → dacffb7 SKEL-FIX-B040 → 3bff580 SKEL-FIX-B041 → a70474b/003a702 ALT-FORK); commit parents on the then-current head and keeps **B039 end 278.237** (SKEL-FIX-B040 contiguity; validator contiguity error fixed). NOT live.

## Clock
Visual film = cut + 12.25 (kept from B037/B038); prim node = film − 2.1333; cues on live voice onsets. T0 NOT applied (would double-shift). Base fragment at b03b1e11 verified byte-identical to branch before editing; dacffb7's only fragment change (beats B039 end 278.907→278.237) merged in.

## Changes (3 files)
- `section-zero/muse-polish/system/scenes/section-zero/b036-040.json`: J7a both boat sprites + SPEED axis/label + right-angle brackets fade film 272.85–273.85 (cut 260.6–261.6; **houseboat fade-out added, was missing**); lattice exit 272.32–273.82 kept (held-lattice render rejected: our lattice asset far stronger than cut's faint grid). Speedboat/houseboat name plates (new b039-style chips + leaders) fade in film 273.85–274.35, only after the pictures are gone (Hadi 10:15 no tags while pictures on screen) → 13 labels on 13 rays like the cut. J7b carried speedboat/houseboat rays + halos + tipdots opacity 1 from film 273.217 (no re-fade; **no double-fade 273.2–275.0**), vec arrows/leaders/origin dots fade 273.217–273.717 as rays take over same geometry; all 13 rays thinned 14→**8 px ink**, halos 22→**12 px** (plan D2), heads scaled. J6 map pulse cue **274.15** (live MAP onset 274.17, peak onset−20 ms) on map stem width track. B039 end 278.237 kept.
- `.../assets/cut-parity/b036-040/chip_speedboat.png` (575×150) + `chip_houseboat.png` (582×150): cream plates, Noto Sans Bold 92, matched to chip_canoe; sha256 recorded in fragment assets.

## Checks (goal hidden_files/exec/B039/sheet_b039.jpg, checks.json, phone_390w_film277.7.png; plans/jobs/EXEC-B039-PARITY/checks_final.json)
- 0.5 s pairs film 272.7–278.2 vs cut (film−12.25), grey mean-abs before→after: 17.55→17.74, 17.09→17.44 (first two slightly worse: ray thinning/boat fade entering), then improves every pair 273.7–278.2 (17.08→16.56, 17.47→16.91, 17.84→17.55, 19.01→18.08, 19.88→19.35, 21.09→20.43, 22.06→21.42, 23.06→22.35, 39.11→38.43, 33.83→33.56). Baseline ~17 is decided differences (tags/lattice/grade).
- Identity: attempt-1 double render max diff 0 on 12 frames; final fragment rendered cold once (warm server stale-asset decode error, --cold used).
- B036–B038 unchanged: max pixel diff 0 on 21 frames film 251.2–271.2 (attempt-1 measurement; final chip-point tweak touches only B039 chip prims from film 273.85).
- Validator: **0 errors**, 22 warnings. Phone 390 px frame film 277.7: 13 labels present, speedboat/houseboat plates readable, rays legible.
- Visual: film 277.7 frame checked by eye — 13 rays/labels, no boat pictures, no lattice, houseboat plate clear of coracle.

## Follow-ups
Voice-vs-picture ~1.9 s offset = plan P1 (pre-existing). B040 skeleton/contiguity owned by SKEL-FIX rows. Awaiting Ravi phone/ear check before live.
