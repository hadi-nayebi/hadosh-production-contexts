# VID-FIND deep review r3 — Ravi, 2026-12-15
type: VID-FIND v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: non-existent asset_checks video subcommand gone as deliverable check (HELD on video checker plan job instead, section 4 honestly notes it does not exist); ready_when pins ASSET-PLAN row (medium video, source find, panel cite, planned length) plus visual/structure standard keys; subgroup found; standards_groups [visual, structure]; ARC residue gone; candidates_file/clip_min_s/clip_max_s fills; step 2 source pool only, >=3 rejected candidates with reasons, strip audio, provenance with clip_sha/licence/duration, no reuse, no real-3D substitute; step 3 hands to ASSET-REGISTER; note greps instance_id. Not landed: side_chats still [builder, reviewer]; candidates_file is a fill but no deliverable, so the reject log is never checked; licence allowlist hard-coded pixabay.com/pexels.com in the jq instead of resolved from licence_allow standard (section 4 admits "draft names current hosts"); author/licence name/url/proof keys not required; storage location and size cap still unnamed; sizing estimated 6 vs steps 1+8+1=10, bucket 10 kill 20.

step 1: claim fresh-head first-commit-wins and resolve placeholders is right, but target_files only required to include hq note, not clip/provenance/candidates, and no claim-deciding command is named.
step 2: search named source pool only, log rejects, strip audio, record provenance, no reuse or real-3D substitute — correct work instruction, but "named source pool" is named nowhere in fills and audio stripping is verified by no check.
step 3: run checks, hand to ASSET-REGISTER, seal, readback, note — hand-off landed; readback command unnamed.

deliverable 1: clip test -s — planted-fail: text file "not a clip" named clip.mp4 exit 0 (run), empty file exit 1; any non-empty bytes seal as footage until the HELD video checker exists, so dims/aspect/duration/content/audio-strip rest entirely on that plan job.
deliverable 2: provenance jq licence_host allowlist/clip_sha/duration/candidates_rejected — planted-fail: {"licence_host":"pixabay.com","clip_sha":"deadbeef","duration_s":5,"candidates_rejected":99} exit 0 (run) with no such clip, good record exit 0, evil.example host exit 1; host refusal now works but clip_sha is format-only and unbound to clip bytes, duration self-reported, candidates count self-reported with candidates_file unchecked, author/licence/proof absent.
deliverable 3: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: V8 minimum frame, V11 sampled content, V10 frame std, V2 no footage for real 3D — keys named in ready_when, none reaches a check yet; structure S4 licence_allow and S5 found_provenance_keys named but allowlist hard-coded in type and provenance keys only partly required; S1 timing stays in JSON, not cut into clip.
deps: ASSET-PLAN produces the row, ASSET-REGISTER registers and VID-EDIT consumes a clip whose licence/size/duration/content are still self-reported.

## Four lenses
category: atomic builder, found subgroup right; sizing estimate vs steps incoherent, side_chats reviewer residue.
video-agnostic: ARC gone, but pixabay/pexels literals in the check are per-video values inside a reusable type — exactly what licence_allow standard exists to prevent.
compartment: scene asserted for a registry asset until placed; clip/provenance/candidates have no required target_files home.
information flow: PDF->assets, pinned row in and register hand-off out; candidates and licence truth flow as self-reported numbers, clip bytes never meet provenance.

verdict: change
change: 1. video checker plan job (dims/aspect/duration from row, content samples, no audio stream, record-sha binding provenance to clip bytes) built before minting, type HELD until then — test -s passing a text file (planted exit 0) must not seal; candidates_file becomes a deliverable proving >=3 rejects with reasons
change: 2. licence allowlist resolved from licence_allow standard into instance_fill, literals removed from type; provenance requires full S5 keys (author, licence name/url, proof)
change: 3. storage location + size cap named, step 1 target_files includes clip/provenance/candidates/note, sizing fixed to one story, side_chats [builder], compartment none-or-scene per row
