# STILL-REREVIEW-0924 (row 14893) 2026-12-13 10:26-10:35 EST
Different-worker still verdicts: 3267/3268/3289/9221 all effective:no, flipped done-unreviewed with 19-key review blocks; redos 15753/15754/15755 minted, 9221 redo 12701 already pending. Still renders attempted twice and failed (fast rc124 killed 120s; heavy rc1 warm-queue-timeout + cold scene-error source-image-decode, load 8.79).
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. 3267 _landed 09:26:47 validator 61->61 json_write true — plans/stage_inbox/_landed/LAYER-B065-3.json; mirror dolly keys 498.056584 x481.14/y333.3/scale3.2 label scale0.3125 — work/inbox-val/system/scenes/section-zero/b061-065.json
2. 3268 pulse peak 499.793251 x2 shaft+head decay 499.993251, proof 500.176085 not 449.027295, _landed validator 68->68 — b061-065.json + _landed/LAYER-B065-4.json; B066 nodes lag beats 7.733333s, expected peak 502.818981 absent — b066-071.json
3. 3289 b071-void [519.620856,525.599899] vs B071 [527.104189,532.983356] gap 1.504290s covers 0s, _landed validator 1->1 error unnamed — b066-071.json + _landed/LAYER-B071-1.json
4. 9221 ledger stage-20261213-043707 57 files 55json+2wav, ident4 e190d55 not done + ear owed, redo 12701 pending — plans/jobs/ctx/9221.md, 12701.md
5. render fails rc124 (fast, 120s kill) and rc1 (heavy, queue timeout 5s, RuntimeError source image cannot be decoded) — review.py runs 10:28-10:34 EST, work/14893/ empty
