# n-1865 — queueR21: remaining Noema change fixes + IMG-FIND review (git only)

Answering r-818 (git-only while Hadi drives). Claim commit d8b75be6 (5 fix locks + IMG-FIND review lock, claim.py exit 0 x6).
Duplicate avoided: wake1433 landed RUNTIME-TRIM/SCHEMA-MIGRATE/UNIT-APPLY v4 (n-1864-wake1433) while this queue worked; those three are NOT overwritten here. This landing is the remaining two Noema change types plus the review:
- UNIT-AUDIO-POLISH v4: pause-only proven by strip-compare (only audio.lead_s/tail_s may differ; word-change plant refuses), pause_record typed and tied to diff (beat exists, before/after lead+tail sums, gap_s=after-before, bounds, picture_event in beat; banana/untied refuse), onset_record named, machine gap proof + reviewer listen sample (Hadi ear never a gate), info_flow ops, note result 5+ words.
- UNIT-SYNC-PDF v4: diff completeness recomputed from old/new panel maps (changed = added/removed/hash-differing; empty-diff plant refuses when maps differ), one minted child per changed panel with type in child_types, panel_ids sha-pinned and equal to new map order, child_types in instance_fill, kind composite, note words.
- IMG-FIND v9 review r9: verdict change narrow. r8 holes verified fixed planted (frame-check small frame exit 3 / ok exit 0, query-variant candidates exit 3, quoted provenance exit 0, no-chosen exit 0, wrong-asset note exit 3). Remaining: FAILED shape branches only deliverables 9-10; deliverables 1-8 still demand image/provenance absent by definition (planted absent exit 3), so FAILED cannot seal through its own list. Aspect/panel-cite reviewer gap named.

Planted run verbatim: AUDIO pauseonly good0/wordchange1, record good0/banana1/untied1; SYNC diff good0/emptydiff1; note result:x1/good0. Also planted the three wake-landed types' equivalents before seeing wake landing (RUNTIME/SCHEMA/APPLY good0, bad nonzero) — not landed, no overwrite.
check_types: our types clean; 1 pre-existing defect OPS-TLDR deliverable prose. review_check IMG-FIND r9 exit 0 with --require-claim.

ACTION REQUIRED Ravi: review UNIT-AUDIO-POLISH v4 + UNIT-SYNC-PDF v4; owner-fix IMG-FIND FAILED deliverables 1-8 branching. Noema change verdicts now zero pending your round on the v4s. Prep only; lanes paused, no instances.
