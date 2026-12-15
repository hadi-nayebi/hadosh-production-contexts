# LIVE-PROMOTE deep review r3 — Ravi, 2026-12-15
type: LIVE-PROMOTE v3 (Noema) · method: whole type + r2 read; deliverable checks run verbatim on planted record/note + unserved URL in ~/workspace/scratch/tldr1321-main/

## r2 change lines vs v3
DONE: deliverable 1 fetches live_sha_url and compares served sha to reviewed_sha, record carries fetch evidence; promote mechanism named via promote_tool token with rollback_ref; compartment video; reviewed_sha provenance from UNIT-FINAL100 approval log; REV-PHONE-WATCH named consumer; standards add structure. Live_url itself is still never fetched by a check.

step 1: Claim one-open scope.video exit 0, then claimed_by/at commit pinning reviewed_sha + live_ref — second promote for a different sha is HELD not raced, good.
step 2: Promote source_ref to live_ref only via promote_tool, test -x at claim, rollback via same tool on proof failure, never hand-edit live ref — mechanism honestly tokenised.
step 3: Fetch live_sha_url + live_url HTTP 200, write fetch evidence, seal, read back live ref via ls-remote equals reviewed_sha — step fetches live_url but no deliverable check does.

deliverable 1: live_served_sha curl live_sha_url equals reviewed_sha + record-eq + fetched_at grep — unserved URL plant correctly exit 1, record-eq on a fake record exit 0 in isolation; planted-fail: fetched_at 2099-99-99T99:99 passes the grep exit 0, live_url in the record is never fetched so a sha endpoint serving reviewed_sha beside a broken or different player at live_url seals, and reviewed_sha_source approval entry is checked by no deliverable.
deliverable 2: hq_note asset_checks note --require result — result: x note refused exit 3 run; planted-fail: none found in the note gate, but the note need not carry live_sha/live_url lines for the consumer.

standards: visual V1 player-safe build and audio A1 narration timing govern what was promoted, structure S1 live-proof criteria named as injected with missing key STOP at mint; no V1/A1/S1 id is cited in the body.
deps: UNIT-FINAL100 DONE for every unit produces reviewed_sha via its approval log; promote_tool producer is unnamed (token resolved at mint, HELD if absent); REV-PHONE-WATCH consumes record live_sha.

## Four lenses
category: atomic builder delivery bucket 10; one promote one proof fits.
video-agnostic: refs/urls are tokens, no video names.
compartment: video is right for a live ref move.
information flow: JSON->live label right; flow breaks between sha endpoint and player URL — the thing Hadi watches is live_url, the thing proven is live_sha_url.

verdict: change
change: deliverable 1 also fetches live_url (HTTP 200 + a served marker tying it to reviewed_sha, e.g. sha in page or same-origin sha endpoint) so sha-beside-broken-player cannot seal
change: fetched_at validated as a real timestamp not after now (checker mode or date parse), 2099-99-99 plant refuses
change: reviewed_sha checked against reviewed_sha_source approval entry by a deliverable command (record-eq/grep exact), and note carries live_sha + live_url lines
