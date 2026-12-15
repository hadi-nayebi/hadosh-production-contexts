# BEAT-TEXT-FILL deep review r3 — Ravi, 2026-12-15
type: BEAT-TEXT-FILL v3 (Noema) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted on planted unit files in ~/workspace/scratch/w5/ (run2.sh), exits below

## r2 change lines vs v3
DONE: transcript_text free-text fill deleted, HELD on transcript extractor checker named as plan job, text home .unit.beats[].text stated, duplicate-id and diff-scope deliverables added, standards_groups [transcript, structure, audio], info_flow transcript, claim/readback/note commands in Context, mint rule target_files includes deliverable and note paths, captions honestly labelled presence-only. NOT DONE: no deliverable reads beat text against the locked transcript, caption px/cps still prose-only, and v3 ready_when adds a dependency cycle below.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, claim command and race-loser stop now in Context — winner rule is mechanical, though the step line itself still omits the command.
step 2: fill transcript text caption timing anchors CPS/size checks in one 3-minute step — text fill, caption build, timing anchors and CPS/size remain four jobs bundled, and timing anchors cannot exist before word onsets, which ready_when now requires in a cycle.
step 3: seal final commit, remote readback, one-line inbox note, readback cmp per target file in Context — readback proves remote bytes equal local, not that the text is the locked words.

deliverable 1: beat_text jq exactly one beat with non-empty string text — planted-fail: text "banana banana" for a beat whose locked words are anything else passes exit 0, run; exactness against the locked transcript is proven by no deliverable, the extractor checker is HELD prose the check never calls.
deliverable 2: no_duplicate_beats json_checks ids equal beat_ids_file — good ids exit 0, duplicate B1 exit 1, run with line-format ids file; planted-fail: beat_ids_file is used in the check but absent from instance_fill, so mint never resolves the token and the check cannot run as minted.
deliverable 3: diff_scope json_checks diff-scope only beat text path require-change — single text change exit 0, collateral B2 text change exit 1, run; planted-fail: beat_idx is used in the check path but absent from instance_fill, and diff-scope proves only that one path changed, so the banana text of deliverable 1 is exactly the change it approves.
deliverable 4: captions test -s caption_file — planted-fail: one-character caption file "x" passes exit 0, run; word-for-word, 34px and CPS 20 in output/done-check are read by no check and live in no standards id, presence is labelled honestly but the deliverable still seals as captions done.
deliverable 5: hq_note container_checks note instance and result key — good note exit 0, note without instance exit 1, run; planted-fail: result "banana" passes exit 0, result content and the caption/text evidence are unbound.

standards: transcript T1 locked words change only as A/B is the rule this job exists to enforce and no check consumes it; structure S1/S3 beats flat with scene link partly consumed by ids/diff-scope; audio A2 one take per beat means beat.text must equal the take transcript downstream; caption 34px and CPS 20 have no standards id in any group, numbers live in type prose.
deps: BEAT-CREATE produces the empty beat; TX-AMEND and the transcript lock produce the locked words, still unnamed in ready_when; AUD-WORD-ONSETS and BEAT-AUDIO-LINK are named ready inputs in v3 but both consume this type's beat.text (AUD-VOICE-TAKE ready on BEAT-TEXT-FILL, onsets ready on BEAT-TEXT-FILL), so the dependency graph is a cycle and no instance can ever become ready.

## Four lenses
category: atomic json fill in bucket 5 kill 10, but step 2 bundles text, captions, anchors and CPS/size, and the caption half has no proof.
video-agnostic: no video/unit names; caption numbers 34px/CPS20 are hardcoded in the type instead of standards tokens.
compartment: beat is right, text home .unit.beats[].text declared, diff-scope confines the write to one beat path.
information flow: transcript label is right, no PDF read; flow is broken by the ready_when cycle, captions need onsets that need this text, so captions must be a later type or deliverable, not a ready input.

verdict: change
change: break the cycle: ready_when drops AUD-WORD-ONSETS and BEAT-AUDIO-LINK as inputs; captions split to a later deliverable/type that runs after onsets, or caption timing anchors leave this type's output
change: deliverable 1 compares beat text to the locked transcript via the extractor checker (beat narration by beat id, strip parentheticals) and the type stays HELD until that checker exists; banana plant must refuse, non-empty is not exact
change: instance_fill gains beat_ids_file and beat_idx so deliverables 2 and 3 resolve at mint; caption px/cps become standards tokens with a checker that reads captions, or captions leave the deliverables until built
