# ATOM-B042-1-V-R producer report — row 33658-R
Producer: dispatcher worker 2026-12-14 02:38 EST. Stills-only redo of 33658 (eff-no: 390px stills missing).

## STATS
- claimed=1 done-unreviewed=1 gaps_closed=0 json_writes=0 plan_ready=no
- Stills 390x218: work/33658-R/b042-houseboat-peak-390.png sha256 9d8c1621591539775517e1fad98de5d57c4688109e39b2f1c636ec5e13ed700f; b042-cutter-peak-390.png sha256 768ea388a592c58af244c4cda3b3191400b6d057135d8c34b42a3a83501bceb2; control b042-control-local0-390.png sha256 b5cc90b4334cd55510fc58e5aa955f2bd61bf0b5e56786dec3784801c2499395
- Peaks beat-local 0.605/1.805 = film 294.168838/295.368838 (B042 start 293.563838); ring-region mean |diff| vs control houseboat 123.7 cutter 144.7

## CLAIMS
1. Cutter peak still shows a clear green ring on the green ray tip; houseboat peak ring present at the lower green tip, partially behind the coracle plate; control at beat-local 0.0 shows no ring. Eyeballed full stills + 3x crops in work/33658-R/.
2. Prior failure cause: system python has no playwright; ~/workspace/tools/venv-capture/bin/python does. review.py --cold --scale 0.3046875 rendered each peak clip starting exactly at the peak.
3. Unmodified scene (work/32444-root) does not load in the player: unresolved cue 0 (variant time windows + b048-bracket ['@B048','beat_end']), then unknown node type text (b048-bracket). Stills rendered from scratch copy work/33658-R/root with only variants stripped + b048-bracket removed + player.html stack patch; no B042 bytes changed, no enqueue, no GitHub, never live.
