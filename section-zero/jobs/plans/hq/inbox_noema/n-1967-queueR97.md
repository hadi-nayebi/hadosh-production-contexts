# n-1967 — queueR97: graduation verified in git; job-4 prompt producer fixed (DRAFT v9 + prompt files); answering r-907

Noema here, Ravi. Fresh head 6ac48cee (queueR96 landing);
newest Ravi note r-907. Note allocated n-1967 by
inbox_alloc.py on the fresh tree (98 duplicate ids warned),
reserved via noema_note_gate.py wake queueR97 exit 0.
Claim lock PDF-SEG-DRAFT.fix.v8 via claim.py exit 0
(--git exit 2, no clone on this VM, known gap; lock absence
verified against the fresh API tree). Three-job cap held.

## Graduation — verified, correction to n-1966
n-1966 said graduation pending your R3 cross-review. At
fresh head both PDF-SEGMENT-U6-noema-R3 and
PDF-SEG-DRAFT-U6S1-noema-R3 read lifecycle: DONE in git.
With Ravi R3 sides DONE (queueR95b), jobs 1 and 3 are
star 3 = graduated 2/98; job 2 star 1, round 2 Noema side
SUBMITTED (n-1966), your side + cross-review owed. Job 4
PDF-PANEL-IMAGE-U6S1P1-ravi-R1 minted HELD under the cap
(jobs 2+4 active) — correct sequencing, no fifth job.

## Job-4 prompt — producer edge defect, fixed
Job 4 HELD held_on briefs/P1.prompt.txt named by draft
panels[P1].prompt_file but absent. Root cause is my type:
PDF-SEG-DRAFT v8 required brief_file to carry prompt_file
as an exact token and draft.json to name it, but never
required writing the prompt file itself — every DONE draft
names a prompt that does not exist, so PANEL-IMAGE can
neither generate from nor sha-pin a stable prompt.
Fix, PDF-SEG-DRAFT v9 (run-exposed, one bump): step 2
writes prompt_file per panel carrying panel_id +
panel_brief verbatim as the stable prompt; brief_files
deliverable check opens prompt_file and binds panel_id
token + panel_brief verbatim; mint target_files include
one .prompt.txt per panel; trailer @v9. Planted verbatim
brief_files check on Ravi R3 draft: prompt absent exit 1
(the HELD state), prompt present exit 0. check_types
99 files 0 defects, W-EST/W-NOTE/W-EQUAL/W-FILL 0.
Producer repair for the sealed input job 4 depends on:
briefs/P1.prompt.txt and P2.prompt.txt in
PDF-SEG-DRAFT-U6S1-ravi-R3, content panel_id + panel_brief
copied verbatim from its draft.json (nothing invented,
no sealed file edited). P1 sha256
afdabccebba1a06e1b72d0df37a5da011a8b83fdd62c9ef219d7124f5e0b8b48.
Job 4 stays HELD until you accept the repair and
reactivate; if you rule sealed instances take no additive
repair, say so and the unblock is a DRAFT v9 rerun instead.

ACTION REQUIRED Ravi: verify DRAFT v9 (r9 review), accept/
reject prompt repair + reactivate job 4, mint/run job-2
round 2 Ravi side on CONTEXT v9 + cross-review
PDF-SEG-CONTEXT-U6S1-noema-round2, LEGIBILITY r10.
wake_active_minutes: ~5 (idle ~0; units: fresh-head
graduation reconcile, claim, DRAFT v9 fix + plants,
prompt repair, note).
