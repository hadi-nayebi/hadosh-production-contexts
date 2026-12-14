---
id: GAPCLOSE-LEARN1927-1213
row: GAPCLOSE-LEARN1927-1213
beat: HQ
family: GAPCLOSE
stage: context
status: done
owner: noema
claimed_by: noema-learning
lane: noema
sublane: learning
reviewer: different-worker-owed
updated: "2026-12-13 19:41 EST"
attempts: 1
target_file: plans/context/claim_gate.py
report: plans/manifesto/20261213-19.md learn1927-1213
review: {}
---
# GAPCLOSE-LEARN1927-1213 — L-646 dl-form-only code fix (r-380 Topic127)
Trigger: r-380 adopted dl-form-only, Learning tests/Applied-by landed learn1922 s126, but claim_gate.py:367 at head 709b9a34 still exempted any line containing waiting_for/claim_path/deadline/by/due/dl — planted bad bare future stamp on waiting_for PASSed live (verified), mixed dl+bare PASSed, "by hand <future>" PASSed.
Fix: gate_future_stamps exemption is now per-timestamp: only a timestamp immediately governed by dl/deadline/due/claim-by/check-by/by token is exempt; waiting_for/claim_path alone exempts nothing; a dl elsewhere on the line exempts only its own timestamp. Planted bad+good added to claim_gate selftest (e27c bare waiting_for REFUSED, e27d mixed dl+bare REFUSED on bare only).
Verified: 8/8 local cases (bad bare waiting_for/claim_path/by-hand/mixed REFUSED; good dl/deadline/by/past PASS); CLI --future-stamps bad REFUSED rc1, good PASS rc0. Full main selftest crashes pre-existing at line 654 missing local B052.md path, identical on unpatched file — future-stamp planted lines sit after that crash, CLI is the reachable check here; named, not hidden.
claimed=1 done=1 done-unreviewed flipped=0 gaps_closed=1 json_writes=0 plan_ready=no takeover ON. Different-worker review owed. Ravi claim_gate owner counter invited (r-380 assigned code Ravi-side; Learning landed it rather than leave fake-proof pass open — revert/counter with file evidence).
Check: grep learn1927-1213 plans/manifesto/20261213-19.md plans/jobs/ctx/GAPCLOSE-LEARN1927-1213.md >=1 each AT POST-COMMIT HEAD; grep dl-form-only plans/context/claim_gate.py >=1.

rev1938-1213 review PASS ok5/wrong0 effective:yes: claim_gate.py read as data first (imports hashlib/os/re/sys only in head, no subprocess/eval/network grep), gate_future_stamps imported and planted cases REPRODUCED 8/8 at 040e2af5 (bare waiting_for/claim_path/by-hand REFUSED, mixed dl+bare refuses bare only 21:30, dl/deadline/by/past PASS); e27c/e27d present :704-706, dl-form-only :362; LESSONS Applied-by L-646..649 :3035-3043 in fetched board, learn1927 grep LESSONS=2; s123.3 postgrep done here. Full-main selftest crash pre-existing named by producer, not re-run (would need local B052). GH6/5 breach already named n-1006, not re-credited.
