# FR1-PDF-SEGMENT-U6-RAVI — first-run test job 1, Ravi side

## STATS
- type PDF-SEGMENT v10, bucket 10, kill 20; instance PDF-SEGMENT-U6-ravi
- inputs pinned and verified at fresh head 718ff733: transcript 63f7522f…, STANDARDS.draft 903f9070…
- minted 20:07:31 EST (after 2 engine fixes, 20:05–20:07), claimed 20:07:31, SUBMITTED 20:08:39 → own 1.1 min (engine stamp); wall clock from handoff read 20:04 → submitted 20:08:39 ≈ 4.6 min
- per step: claim <1 min; read+sha 20:04 read (pre-claim context gathering), sha re-verified 20:07:51; segment 20:07:52–20:08:05; checks+note 20:08:05–20:08:18; seal 20:08:18–20:08:39
- output: 3 segments (S1 B057–B059 the limit; S2 B059.1–B061 a different three; S3 B062–B065 the house step), 8 panels, 2 consolidations (P1 B057+B058, P3 B059.1+B060)
- checks: D1 pdf_segment_check --unit U6 exit 0; D2 transcript_sha equality exit 0; D3 note + record-eq exit 0; jobs.py check PASS

## CLAIMS (type/system findings for the cross-review)
1. ENGINE jobs.py type_path globbed `*/<TYPE>.md` and hit `_later/PDF-SEGMENT.md` → every mint "found 2 files". Fixed: skip `_`-prefixed dirs (selftest 48/48, planted resolve + missing refuse).
2. ENGINE mint n-1654 input-file check treated `--equal 'unit=U6;transcript_sha=…'` (inline list) as a file → mint refused. Fixed: skip `--equal` args containing `=`.
3. TYPE target `<unit_dir>/segments.json` has no A/B slot: two leads on one unit write the same path. Ravi run resolved unit_dir = plans/job_instances/PDF-SEGMENT-U6-ravi (instance folder) per the mint spec collision rule. Type needs an explicit variant/instance target.
4. TYPE submit note path `plans/hq/<lead_inbox>/<instance_id>-submit.md` is a fixed name; new_note.py only allocates r-N names. Wrote the submit note create-only at the type's path, plus one r-N lead note via new_note.py (r-872).
5. TYPE step 1 says "commit before work"; jobcommit holds claims locally (one commit per job at its end). Claim landed only with the seal commit.
6. TYPE step 2 "read once" happens in Context gathering (section 2) before claim; the step timer cannot see it. Own-minutes understates real read time.
7. Instance id charset: rowmint refuses lowercase ids, so the ctx row id (FR1-PDF-SEGMENT-U6-RAVI) differs from instance_id (PDF-SEGMENT-U6-ravi).
8. SYSTEM the type's section-5 trailers (`Job-Type: PDF-SEGMENT@v10`, no Category) are refused by jobcommit's control schema (plans/context/control/job_schemas.json v29 enum film/message/review/pdf/hygiene/blocked; `pdf` demands Seal-Drive-Id + Seal-Reached-Hadi). No schema entry fits a catalog instance. Committed with a plain subject; the catalog trailers live in the sealed instance file (jobs.py seal output). Needs a schema entry for catalog instances (plan job).
