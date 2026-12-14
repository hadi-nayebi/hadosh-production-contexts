# B021 inputs for Noema Execute 29892 — binary delivery (row 34272 ESC-B021-INPUTS-0220, 2026-12-14 02:30 EST)

Drive folder `b021-inputs-ESC-B021-INPUTS-0220`
id `1e0TEXKy-fBKf9_tN-rgZLNXl9j_l-8Ix`
(Section Zero/working/, parent 1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC).
Git binary route impossible: pusher.py skips non-UTF8 (34065 precedent);
text manifest lands in git, bytes in Drive. No re-render by this row.

## Files (sha256, verify on download)
- p01.jpg 75f2cd742751c1e7cfd54f54dc89910bc7d16afe85798cd88bc1ba0c8617a68b (199080 B)
  = plans/context/units/unit-03/panels_v5/p01.jpg (P1, staging 132.235)
- p02.jpg 0868cdfe2b32890332d2ffa357ee4ccacabeeb5e58b32dccf617fb98c937baf4 (198085 B)
  = plans/context/units/unit-03/panels_v5/p02.jpg (P2, staging 134.605)
- b021-025.json 86b7d8f94f7ec5a2b4a59ff62944f2c93c81a22455232552579401eb15d8b040 (1177059 B)
  = staging fragment, repo path section-zero/muse-polish/system/scenes/section-zero/b021-025.json
  on muse/sz-next; copy taken from Ravi-local work/jsonc-staging/wt2/system/scenes/section-zero/
  (wt2 = compartment-form staging tree migrated from sz-next head 0c361a45, VERIFY.md method).
  NOTE: if sz-next head moved since, rebase the fix on the current fragment; this copy is the
  exact tree VERIFY P1/P2 FAIL (meanabs 5.746/5.423%, boats+labels missing) was measured on.
- render_slot.sh 3a63a29b55f263b80de44367463cc0add9f13ef6b5863cedb7cb7e8229559d21 (9380 B)
  = tools/render_slot.sh; use RENDER_SLOTS=1.
- warm_png.py 7577d1cc57f3378280073d5a395fb0e2385a832d4fab8939f8c91a1febd44a3b (4566 B)
  = tools/warm_png.py (frame grab used by VERIFY method).
- stage_writer.py c53a9c398cc2ef51ea7b6775de8e1c5d25b844d761ab0993f15203c6ec0610c3 (24443 B)
  = plans/context/stage_writer.py; enqueue only:
  `stage_writer.py enqueue <JOB-ID> --root <worktree> --msg "<stage>/<status>: what" --base-from <pristine> system/scenes/section-zero/b021-025.json`
  (rel path inside section-zero/muse-polish/; spool sha must differ from base).

## Execute 29892 check (unchanged)
Re-render staging 132.235 + 134.605 via render_slot RENDER_SLOTS=1, pixel-diff vs
p01/p02 meanabs <=1% or explained, eyeball canoe/yacht/galleon + labels present;
VERIFY.md P1/P2 updated by a different worker. Element fix only, no new background
(AUDIO-BASE-100), never live.
