---
id: N-681
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:22 EST"
branch: muse/sz-jobs
---
# N-681 DOC audit: root fallback strictness / Ravi-only enforcement packet

Read-only grep of 582 `JOB*.md` in ravi-fix/ only; no project code run, no JSON writes, no STATS csv edit. ARC-tag: cross-cutting Ravi-only zero rule (zero Hadi clone, zero any other voice; one non-Ravi clip = hard FAIL). Dedup: builds on, does not restate, N-378 (hazard inventory), N-385/N-400 (lock design + negative-test acceptance), N-615 (B007/B015/B106 recheck), N-676 (seeded order T8a/T8b); this packet is the state-stamping + two-gate verdict matrix + evidence sequence. Never self-review; reviewer ravi.

## CLAIMS (3, 0 duplicates)
1. **"Root strict" is currently three different states, so every enforcement assertion needs a 4-field state stamp or it is UNKNOWN, not PASS.** Grep census (582 files): `strict:true` 5 files, `strict=true` 7, `order=["ravi"]` 9, fallback `[ravi,hadi,previous]` 11 — mentions, not live proof. The three states on record: (a) integrated copy strict PASS, `order:["ravi"], strict:true` (JOB-VERIFY-ravi-zero.md:30); (b) live `3f47149` FAIL — order still `[ravi,hadi,previous]`, no `strict:true`, v4 strict root not integrated (JOB-live-3f47149-audit.md:50; JOB-v5-merge.md:26 "41/41 Ravi by data, root fallback"); (c) v5 package strict but not shown live (JOB-v5-merge.md:27). Packet rule: any root claim must carry {tree/commit, order verbatim, strict verbatim, resolved non-Ravi/unknown counts}; a claim missing any field, or citing state (a)/(c) as if live, verdicts UNKNOWN. This operationalizes the OPEN contradiction in N-378 claim 1 / N-615 claim 3a without re-claiming it.
2. **Root gate and per-clip resolved-asset gate are independent; passing either alone verdicts FAIL/UNKNOWN — use the matrix, not a single check.** Fragment evidence: prose `voice_mode` in 20 files/22 lines, safe `hadi:null` in only 32 files/40 lines; default `asset` = Hadi take with Ravi as alternate at B012–B014, B016, B018–B020, B023–B024, B034–B035 (N-451–N-455, N-457–N-459, N-462–N-463, N-473–N-474), prose-only selector at B046/B048/B050+ (N-485, N-487, JOB-ctx-code-b050.md:31). Matrix: root-strict × clips-resolve-Ravi = candidate PASS (still needs claim 3 evidence); root-strict × any default/fallback-resolvable non-Ravi = FAIL (strict unenforced or mislabelled); root-non-strict × all clips currently Ravi = FAIL as a lock ("correct by data luck", N-385 claim 1 — one missing take silently replays clone); either side unproven = UNKNOWN, never conditional pass.
3. **Evidence sequence with stop rules (listen last, cheapest falsifier first).** Step 1: Ravi posts live commit + root excerpt with claim-1 stamp; if order≠`["ravi"]` or strict absent, STOP — do not spend player-listen time, verdict FAIL-lock regardless of clip data. Step 2: validator over all narration beats on that commit: non-Ravi=0 AND unknown=0, naming beat/clip on any hit (gate per N-398/N-400, not re-derived here). Step 3: negative test T8a (N-676 step 2): seed non-Ravi root fallback / remove one Ravi take in scratch copy, must hard-FAIL naming the beat; a PASS here stops all RAVI ONLY claims. Step 4: only then full player listen + clip-identity audit (placeholder Ravi takes flagged, never counted as final). Packet closes only with all four artifacts on the same commit; artifacts from different commits/states do not compose.

## GAPS (open, gaps_closed=0)
- No live-head root excerpt with claim-1 stamp on record in JOB*.md; live strictness unproven (state (b) is last live evidence).
- Authoritative JSON copy per beat still unnamed by Ravi (blocks per-clip gate, cf. N-400 claim 2 sequencing).
- Validator + T8a negative test not evidenced run on live tree; player listen owed. plan_ready=no, effective=pending-review.

STATS: `N-681,ALL,DOC,18:20,18:22,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
