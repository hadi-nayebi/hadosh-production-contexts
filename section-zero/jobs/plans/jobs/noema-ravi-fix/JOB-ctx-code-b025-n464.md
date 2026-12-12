---
id: N-464
row: CTX-CODE-B025
beat: B025
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:43 EST"
attempts: 1
report: JOB-ctx-code-b025-n464.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:41"
end: "17:43"
branch: muse/sz-jobs
---
# N-464 CODE B025 observe (read-only text, no code run)
ARC intended: ARC-3 2D tilt/lift, size×history plane — runabout enters already in 2D, small+modern, proves size separates within one history side, sets up B026 "both size and history". Preflight PASS (local): sz-jobs `section-zero/jobs/plans/context/B025.md` + integrated `ravi-fix/integrated/section-zero/b021-025.json` B025 beat block (152.645-160.112) + plan `jobs/B021-025.md` read as text. Caveat: integrated copy is not proven live head; B025.md itself says live fragment not opened. Distinct from N-242 (W primary wording/position); this audits JSON beat/nodes/signals vs intended.
CLAIMS (3 load-bearing, 0 duplicates):
1. Beat block under-declares what is on screen: `on_screen_text=[]`, `motifs=[]`, purpose + on_screen_text_note both "draft: needs Hadi", status "built in system (batch 5... awaiting Hadi review)", yet visual.layers claim runabout-set landing on yacht's history row + dashed recent-row joining it to yacht, and Size/Longer-history/More-recent labels persist from B022-B023. Decision: do not treat [] as "no text to check" — label legibility/clearance at B025 rest frame (~158s) still gates PASS; ratify purpose/on-screen list before plan_ready.
2. Boundary + motion defect to verify in live JSON, not plan text: plan records runabout x keys 159.16-159.70 and 159.90-160.40 (0.2s near-stop, possible stop-start) and slide ending 160.40, i.e. 0.288s after B025 ends / B026 starts (160.112), owned by b021-025 with B026-030 only referencing it. Decision: any retime locks b021-025, must be one eased path finishing as B026 summary lands; frame/speed check 159.0-160.5 on live head before calling it fixed (F5) — text alone is not PASS.
3. Signal/asset/voice gaps in this copy: fragment signals listed are only pulse-numbers-b021 + pulse-galleon-b024 — no pulse-yacht-b025 (F8: cue 158.210, peak 158.360 on "yacht" 158.380), while beat visual.notes instead say highlight hull on "small motorboat", an entering-object emphasis the plan rejects; runabout art is cer-atlas-speedboat (speedboat.png), same hull later named "speedboat" B034, F12 separate hull not evidenced here; audio.voice names generic B025_where-would-you-put-a-runabout.wav, clip voice-025, no voice_mode in beat block. Decision: confirm on live head whether F8/F12 landed and which emphasis exists, and confirm Ravi-only selector elsewhere — CODE text cannot prove zero non-Ravi voice.
GAPS: live-head b021-025.json sync vs integrated copy, B025.md clock/stable/events (sources_read=0, gaps_open=4, plan_ready=no), 159-160.5 motion check, F8/F12 presence, voice_mode. gaps_closed=0, plan_ready=no. Never self-reviewed.
STATS: `N-464,B025,CODE,17:41,17:43,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
