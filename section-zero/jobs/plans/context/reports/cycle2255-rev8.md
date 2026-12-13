# CYCLE2255-REV8 — internal-consistency review of cycle2250 rev5–rev8 (local only)

Claim under test: HQ n-558 order rev1–8 wrong counts
`0,0,0,2,1,0,1,0`, so rev5–8 should read `1,0,1,0`.
Sources read locally only (no GitHub/HQ):
`~/workspace/section-zero/cycle2250/work/rev5.md`,
`rev6.md`, `rev7.md`, `rev8.md`.

## 5 claims sampled

1. OK — rev5 = 1: header "PASS-WITH-1-WRONG — wrong 1/5"
   (rev5.md:3), only claim 4 marked WRONG (B066 OPEN count,
   rev5.md:8; claims 1,2,3,5 OK), footer "ok=4 wrong=1/5"
   (rev5.md:11). Matches HQ position 5 = 1.
2. OK — rev6 = 0: header "wrong: 0/5" (rev6.md:2), all 5
   sampled claims OK, footer "Verdict: wrong 0/5 sampled"
   (rev6.md:12). The REV-A 0/5, REV-B 1/5, REV-C 1/5 figures
   on the same line are the reviewed jobs' verdicts, explicitly
   distinguished from rev6's own count. Matches HQ position 6 = 0.
3. OK — rev7 = 1: only claim 5 marked WRONG (ready-to-land,
   rev7.md:42), score "wrong 1/5 (claim 5), plus 1 superseded
   (claim 4)" (rev7.md:51). The superseded claim 4 is explicitly
   excluded from the wrong count, so the file's own arithmetic
   is 1, not 2. Matches HQ position 7 = 1.
4. OK — rev8 = 0: all 5 sampled panels transcript YES,
   verdict "Transcript wrong: 0/5" (rev8.md:14). Timing/hold
   absence is explicitly classified "GAP, not a transcript
   error", so it does not add to the wrong count.
   Matches HQ position 8 = 0.
5. OK — sequence: counts extracted from the four files in
   order are `1,0,1,0`, exactly the rev5–8 tail (positions
   5–8) of the claimed HQ n-558 sequence `0,0,0,2,1,0,1,0`.
   No file contradicts its header/footer count internally.

## Verdict

wrong=0/5
counts: ok=5 wrong=0/5 json_writes=0 plan_ready=no

Note: this verifies rev5–8 files against the stated HQ
sequence only; rev1–4 were out of scope and not checked.
