---
id: N-384
row: DOC-CLOCK-RULING
beat: B049-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-clock-ruling-n384.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:28"
end: "17:31"
branch: muse/sz-jobs
---

# N-384 DOC authoritative-copy/clock ruling PROPOSAL for Ravi (from N-377, read-only, no code run)

This is a proposal, not a ruling: Ravi signs/amends each line. Source: `JOB-doc-clocks-n377.md` only. Until signed: no absolute-time copying between copies, no PLAN/integrate on affected beats.

3 load-bearing proposals, 0 duplicates:
1. **B083–B109: split content authority from clock authority.** Adopt J0125 `frag_new/` as authoritative *content* (it carries `voices:{hadi:null,ravi:…}`; J0118 work128/sc carries hadi-variant `voice_mode` text = Ravi-only hard-FAIL risk, N-377 claim 1), but do NOT silently adopt its clock: frag_new = J0118 −6.547s, same durations. Ravi picks one: (a) rebase frag_new +6.547s onto J0118 clock, or (b) declare frag_new clock canonical and re-check both splices (B082→B083 entry, B109 end/total runtime). Recommended (a) unless live root already sits on frag_new clock — smallest blast radius, keeps upstream/downstream absolute times valid. Either way the signed ruling names file + clock origin per fragment (`b083-086a`, `b086b-087`, `b088-092b`, `b093-094d`+`b094e-094j`, `b095-099`, `b102-107`).
2. **B059–B064 (+B109 timeline): J0118 clock is authoritative; staged/J0107 material is rebased, never copied.** Staged→J0118 = +10.490s at B059, B062–B064 with lengths/voice offsets preserved; J0107 B109 sits −10.49s vs J0118 (N-377 claim 2). Proposal: any staged picture/pulse/label imported into J0118 fragments gets +10.490s, verified per beat against placed voice; J0107 timeline values are rejected or +10.49s if used. Pin canonical fragment + clock + conversion in each B0xx.md (currently absent, e.g. B062/B063) so the next worker cannot re-derive it wrong.
3. **Everywhere else: no global rebase constant — relative anchoring only, recorded per beat.** Plan→JSON offsets run +2.703s (B061) to ~+49.6s (B086), final_script ~+9.85…+10.43s after JSON (B066–B080) yet matches neither copy at B081/B083/B085, B050 hides a −2.1333s node/track-only dual clock, B052 note embeds −11.7s, B066–B071 scene→JSON drifts 0.269s (N-377 claim 3). Proposal: integrators anchor cues/nodes relatively to placed Ravi voice/cues per beat and write the conversion used into the job doc; plan/final_script absolute times are never imported. Ruling form for Ravi to sign, one row per beat range: `range | authoritative file/copy | clock origin | conversion to canonical | voice lock (hadi:null?) | splice neighbours checked`. Unsigned row = blocked for integrate.

Gaps: Ravi signature/amendment, live-root clock comparison (not in N-377), placed-take word onsets, plan_ready=no, json_writes=0, gaps_closed=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-384,B049-B109,DOC,17:28,17:31,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
