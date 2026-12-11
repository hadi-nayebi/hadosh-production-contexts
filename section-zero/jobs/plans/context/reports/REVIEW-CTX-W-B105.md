# REVIEW-CTX-W-B105 — reviewer ravi (REVIEW-CTX-W-B105-RW), 18:24–18:28
Worker CTX-W-B105 (row 0120, W, ARC-16). Review block written first from report STATS; verification agreed (no amend).
VERDICTS (wc -l + sed -n):
1. ok — INTAKE.md (303 lines) :291 = `B105 | 712.700 | a | grounded/takes/voice91.wav | 713.380`.
2. ok — Grounded-Narration.txt (115 lines) :111 = "Imagine hearing the same word twice. If the words around it change, could its direction change too?" (:109 GPT-3 12,288 line, :113 bank line — neighbours row also consistent).
3. ok — final_script.json (1240 lines) :1198 = "Hear the same word twice. If the words around it change, could its direction change too?" (id B105 :1196, kind changed).
4. ok — continuity/rel/timeline.json (3008 lines) :2661-2665 = clip "91", seconds 7.5333, offset 148.8667, voice_start 0.68 (source 0.0–5.61 at :2666-2667).
5. ok — continuity/rel/README.md (39 lines) :17 = 12:08.600 CRT recap → sill → river; :19 = render stops on bank question 12:24.400.
Result: verified_ok 5, verified_wrong 0, effective yes. Rows cut_timing, chatgpt_narration, take_timing, neighbours_in_cut, picture_in_cut flipped raw→checked; plan_intent + OPEN GAP rows stay raw (not in the 5 claims; five/five timeline half of take_timing not separately checked).
playbook fix: W workers should quote the clock basis (INTAKE vs recut README) inside every timing CLAIM, since B105/B106 rows disagree on which beat holds the 12:08.600 window exit.
