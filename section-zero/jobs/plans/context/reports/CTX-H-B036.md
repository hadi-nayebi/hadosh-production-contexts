# CTX-H-B036 — Hadi direction pass for B036 (row 0160)

Job: CTX-H-B036 · Beat: B036 · Pass: H (legacy Hadi direction, NOT v14 HAND B036>B037 row 1716, already done) · Row: 0160
Start: 13:44:19 EST · End: 13:46:55 EST · Minutes: ~2.6 · Cap: 3 min (met)
Worker: subagent (dispatcher spawn 13:43)

## What I did
- Re-ran `doc_comments.py "third number" "perpendicular"`: re-verified Hadi's 2026-12-07T04:01:46Z Doc comment verbatim — "Camera movement here is very sloopy, not thoroughly clean and smooth," on "Lower the camera in one move. Reveal the perpendicular speed axis and the depth of the reference grid while the same tray and pair remain registered." (33 comments total). The 03:48:34Z comment ("Make sure the camera move is perfect…") was already in B036.md from CTX-H-B036-040; not re-run this pass.
- Re-ran `frag_log.py b036-040.json`: F-MERGE6 baa9857 (B036–B038 picture+voice); 188243d Hadi 09:02 rebuild; P123 pulses; no B036 label/tag/arrow commit since — confirms STABLE.
- Memory search (3 queries): camera rule (L1007/L1056), handwritten labels (L365/L374, P048 merged v45 L479), grid rise.
- Read main-chat transcript (60223047-5f91-44d4-9067-3f85920d3279) newest-first, 20 turns: reached back only to ~12:47 EST (seq 11769). No B036 Hadi wording in the 12:47–13:40 window. The 10:14–10:21 camera-rule and 02:27 handwritten-label exchanges sit further back and were NOT re-read verbatim in this pass — residual gap, needs a dedicated H2 with paging. What IS verified: the same rules are recorded in the standing AGENTS.md (injected context, Hadi's own recorded rules) and in memory with dates.
- Added 3 PROPOSED hadi_direction bullets (pass CTX-H-B036, maturity raw) + 1 HADI section note + updated plan_ready missing list; ticked gaps[0] as partially closed.

## What I added (beat file, after this report)
1. `hadi_direction[4]` camera rule 10:14–10:21: only the cut's camera moves; B036 = lift up to the space above the table with the window behind; add no zoom/drift/push/wobble; never ask Hadi about a cut move. src: AGENTS.md "CAMERA = THE CUT'S MOVES ONLY" + memory/2026-12-11.md#L1007.
2. `hadi_direction[5]` handwritten labels 02:27: Size/History (and any tray axis/area label) must look handwritten on the tray, no plaque/cream box; P048 proved the style live on B021–B035 (merged v45, 03:38, Kalam Bold dark-brown ink, contrast ≥5.9:1). B036's Size/History labels are still missing live, so PLAN applies the same ink style — no plaque decision left open. src: memory/2026-12-11.md#L365, #L374, #L479.
3. `hadi_direction[6]` grid rise 11:04: the ~245 s grid rise is an established cut move — replicate it, do not treat it as a defect. src: AGENTS.md "EVERY HALF-SECOND VS THE CUT BEFORE LIVE".
4. HADI section: chat-read window note (12:47–13:40 checked, nothing B036; 10:14/02:27 verbatim re-read still pending) + Doc comment 04:01:46Z re-verified verbatim.
5. plan_ready line updated: Hadi direction now checked via AGENTS.md + memory + Doc comments (transcript verbatim re-read of the two exchanges still pending); still missing CONCEPTS, P frames, AUD, HAND both edges.

## Gaps closed / opened
- Closed (partial): gaps[0] — H pass read main-chat 12:47–13:40 + memory + Doc comments + frag_log; Hadi direction for B036 now sourced from AGENTS.md standing rules, memory, and Doc comments.
- Still open (residual): verbatim transcript re-read of Hadi's 10:14–10:21 camera-rule exchange and 02:27 handwritten-label exchange (paging back from seq ~11769). H2 job, not this pass.
- No new gaps opened. No playbook defects found (brief + CTX.md v11/v12 followed; the 3-min cap is what limited the chat paging, not the playbook).

## Files changed
- plans/context/reports/CTX-H-B036.md (this report)
- plans/context/B036.md (3 hadi_direction bullets, HADI note, plan_ready line, gaps[0] partial tick, PASSES line)
- plans/CTX_JOBLIST.md row 0160 → done 13:47 CTX-H-B036
- TIMINGS.md + tldr/AGENT_LOG.md (start/end)

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Hadi 2026-12-11 10:14–10:21: camera moves are only the cut's established moves; B036 = lift up to the space above the table with the window behind; add no zoom/drift/push/wobble; never ask about a cut move — src: AGENTS.md "CAMERA = THE CUT'S MOVES ONLY" + memory/2026-12-11.md#L1007
2. Hadi 2026-12-11 02:27: tray axis/area labels must look handwritten on the tray, no white/cream background or plaque — src: memory/2026-12-11.md#L365 + #L374
3. P048 handwritten-label style proved live on B021–B035 and merged as v45 at 03:38 (Kalam Bold dark-brown ink, contrast ≥5.9:1) — src: memory/2026-12-11.md#L479
4. Hadi 2026-12-11 11:04: the ~245 s grid rise is an established cut move, replicate it, do not treat it as a defect — src: AGENTS.md "EVERY HALF-SECOND VS THE CUT BEFORE LIVE"
5. Doc comment 2026-12-07T04:01:46Z, Hadi: "Camera movement here is very sloopy, not thoroughly clean and smooth," on "Lower the camera in one move…" — src: doc_comments.py "third number"/"perpendicular" re-run 13:44
