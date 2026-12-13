# REV-2135-LESSONS cycle2140 — wrong=1/5

Reviewed cycle2135/work/lessons-applied-2135.md vs cycle2140/src/lessons.txt tail + cycle2135 appends. Sampled 5 claims:

1. Definitions/cites — OK: lessons.txt:4334 L-376, :4352 L-377, :4361 L-378, :4396 L-379, :4440 L-380; Applied-by 2135 block at :4456-4466 matches the reviewed file (4455 lines pre-append + 11 = 4466).
2. L-376 not applied — OK: definition apply-step lessons.txt:4337-4338 (grep blocked awaiting-PLAN, split/unblock numeric part); cycle2135 appends are UNIT5-V2-IMPACT rows, none is that split/unblock, so no unblock claimed honestly.
3. L-377 not applied (partial), gate exists — OK: claim_gate.txt:109 gate_verdict_pending, :141-142 --verdict-pending branch; definition lessons.txt:4355 requires running it + flipping verdict-NO rows same run, which the file admits was not done.
4. L-378 applied, owncite=0/0/0/0 — WRONG: literal `B049.md/B050.md/B051.md/B052.md` grep is 0 each, but append-B052.md:3-6 cites its own beat file as src four times under the local extension — src/B052.txt:31, :110, :111, :81, :21. L-378 (lessons.txt:4364) requires grepping the new section for its own beat filename / citing an outside source; grepping only `.md` evaded the `.txt` copy, so owncite is not 0 in substance and L-378 was not applied to B052.
5. L-379 applied (narrow, reading), u5 sizes — OK as stated for cycle2135: cycle2135/src/u5v2.txt 0 bytes/0 lines, u5v1.txt 16 lines; definition lessons.txt:4399-4400 (newest-per-unit). Note cycle2140/src/u5v2.txt is now 26 lines/3997 bytes, so the v2-empty reading is stale going forward, not wrong for 2135.

Verdict: wrong=1/5. Counts otherwise consistent (lessons_checked=4 applied=2 not_applied=2, with L-378's applied now in dispute per claim 4). No GH/HQ. json_writes=0.
