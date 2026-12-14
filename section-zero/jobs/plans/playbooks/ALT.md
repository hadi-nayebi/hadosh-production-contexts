Load first: plans/CONTEXT_HUB.md

# ALT — A/B versions in the video (Hadi 2026-12-11 21:29)
Source: Hadi 21:29 "a JSON unit can hold several versions … countdown before the fork … watch the other version from a bit before … then choose". Cite `src: hadi-chat 2026-12-11 21:29 ALT`.
Machinery (generic, on `muse/sz-next`): schema + player + validator in `system/compiler/v2/VARIANTS.md`; first group `system/scenes/section-zero/alt-b040.json` (ALT-ADD-B040). Tier T1 (build from existing context). Expected time ≤ 8 min per row.

## Fork UI (Hadi 2026-12-11 22:23, firm; supersedes the 21:29 "3-2-1 countdown" card — ALT-FORK built a big card over the video, redone by ALT-UX-2223 row 5426)
NO pop-up cards ever. One small lettered circle per option (A, B, C…) in the control row (portrait) or bottom-right letterbox corner (landscape), never over the picture. The default circle carries a 5→1 countdown ring (live.js CUE=5); tap = pick, no tap = default; at the rejoin the circles reappear for 5 s, tapping another option jumps back to fork−4 s (BACK=4). Any ALT job touching live.js UI checks these against a phone still (portrait + landscape) before done. Player stays video-agnostic: fork/rejoin/options only from JSON `variants`.

## Runtime (Hadi 2026-12-11 22:01, plans/context/RUNTIME_BUDGET.md)
**Alternatives add no runtime until sequenced.** Only the default (inline) option is the film; an ALT-ADD costs 0 s of the 20:00 cap, however many options a group holds. Only ALT-SEQUENCE (both versions, one after the other) adds seconds: it spends the ≥3:00 reserve and is logged in the RUNTIME_BUDGET ledger. The validator prints `RUNTIME default-only … | with ALT-SEQUENCE groups in full …`; past 17:00 = WARN (reserve line), past 20:00 = ERROR (cap). Any ALT job that moves either number reports both in its body.

## Shape (read VARIANTS.md once)
- A group lives in its own fragment `system/scenes/section-zero/alt-<beat>.json` (`variants` + `assets`), included from the root: `"variants": {"$include": [...]}` and `assets.$include`.
- One option is `inline: true` = the timeline as it is (beats from fork_beat up to rejoin_beat). The final render plays only this.
- Every other option is a COMPLETE container on its own clock (0 = fork): `length`, `beats` (narration = its transcript), `nodes` (its picture: caption card on black now, its own visual layer later), `audio` (its take). `picture: "own"` (draws its own nodes, film holds at the fork) or `"base"` (no own picture: the film's picture is retimed under the new take — use for pure wording/pace changes over finished visuals).
- Everything after the rejoin follows the active option (the player shifts it). Nothing else in the film is edited.
- Whole-unit A/B (`scope: "unit"`, row 8464 UALT-ABUNIT-1): the group spans one unit — `unit: "<id>"`, `fork_beat` = the unit's first beat, `rejoin_beat` = its LAST beat (rejoin time = that beat's end, the next unit's hinge; may be omitted and filled from the unit). Inline option lists exactly the unit's beats; every other option is a full unit container (own beat compartments with transcript/captions/audio, beat `visual.nodes`, unit-local `visual.nodes` with `@beat` anchors into the option, option-local `nodes`; `src` on every beat and layer; no stored fork/rejoin/length seconds). Circle UI unchanged. Full schema: `system/compiler/v2/VARIANTS.md` § `scope: "unit"`; validator refuses a rejoin outside the unit (planted cases in `tools/test_compartments.py`). Unit options come from JSON only (e.g. UALT-U01 rows) — never player code.

## ALT-ADD-<BEAT> — add one alternative option
1. Input: OLD line + NEW line + reason + `src:` (from a TX `change` verdict, a Hadi note, or a pace defect). Never an unsourced line.
2. Take: Ravi TTS (`/opt/hatch/bin/tts speak --text-stdin --format wav --speed <s> --output …`) or an existing Hadi clone take whose words match the NEW line EXACTLY. Never fal for a draft. Generate–measure–regenerate: `--speed` is NOT a pace guarantee (exec1941 measured non-monotonic 4.21/4.49/4.82/4.47/5.44 at speeds 100/112/115/118/121) — generate, measure syllables/s over speech (level-scan at −35 dB), regenerate until in band 4.8–5.4, record per-take numbers; never time-stretch. One in-band take suffices, EXCEPT within 0.10 of either edge (e.g. 4.82): make at most 2 more attempts toward band-centre 5.11 and keep the closest-to-centre in-band take — edge takes flip verdict on tier variance (exec1941 −50 dB read 4.71). WINDOW-FIT CHECK at take-measure time, before convert (topic132, adopted r-393 exec2011-1213): pace in band does NOT mean the take fits its beat window — compute clip_start + speech_end (level-scan speech end + trim lead) against the beat window end (window start + window length); speech_end past window end = TIMING CONFLICT, record both numbers in the job file and option `_timing_conflict`, never time-stretch, never fake the fit — retime/rejoin/trim-silence is a staging decision named with its owner. Case: B002 pace 5.03 in band, window 5.267-9.367 (4.100 s), speech ends 9.967, +0.60 s over (exec2001). Convert to 48 kHz mono 24-bit, trim to speech −0.2/+0.15 s, speech RMS ≈ −19.5 dBFS, peak ≤ −2 dBFS. Name `assets/audio/voice/alt/<BEAT>-<option>_ravi.wav` (the clone swap later = `<BEAT>-<option>_hadi.wav`).
3. Caption card (skeleton look, same generator as SKEL, header "version <X>") under `assets/alt/captions/`. sha256 for every asset.
4. Option: `length` = 0.25 lead + take + 0.2 tail (or the beat's own length if picture "base" and pace allows), beats contiguous 0..length, nodes `[black, caption]` times 0..length, audio clip at 0.25 s, gain 0.891, `voices {"hadi": null, "ravi": <asset>}`. If the group does not exist yet, create it with the current line as inline option `a` (default) and set `fork`/`rejoin` = the beats' start times.
5. `tools/validate_scene.py ROOT --no-smooth` → `SUMMARY 0 errors`; `tools/music_fill.py ROOT --check` current. Identity: player.html default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
6. Land on `muse/sz-next` ONLY via `python3 plans/context/stage_writer.py enqueue ALT-ADD-<BEAT> --root <mirror> --base-from <pristine> --msg "execute/ready: …" <rel paths>` (exit 5 = stale base → rebuild on the named copy). Never live, never a direct git-data commit.
7. Job file: status done-unreviewed, body = group id, option ids, labels, both paces, staging link `https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=<BEAT>&alt=<group>:<option>&full=1`. Create `ALT-SELECT-<group>` (status `waiting-hadi`) if none exists. `jobcommit.py ALT-ADD-<BEAT> "…" --files <job>`.

## ALT-SELECT-<group> — record Hadi's pick (status `waiting-hadi` until he picks)
Trigger: Hadi says which one (chat, or a link with `?pick=<group>:<option>` from the player's "Keep …" buttons). Then:
1. Set `decided: "<option>"` in the group (sz-next commit). Validator WARNs while a decided option is not inline.
2. Splice (same job if ≤ 8 min, else a JSON-M row): make the decided option the timeline — its beats/nodes/audio/assets move into the stretch's fragment at the fork (`time-insert` of `length − (rejoin − fork)` for everything after, music_fill re-run), the old inline content becomes option `a-old` (non-inline) so it stays watchable, until ALT-DROP.
3. Wording decided → the clone take may now be requested (Hadi-approved final wording only); one-for-one swap of `_ravi` → `_hadi`.

## ALT-MERGE-<group> — best parts of two options into one new option
NEW line built only from words already in the options (or with a sourced change); new option id `m1`… made exactly like ALT-ADD; the merged-from options stay until ALT-DROP.

## ALT-SEQUENCE-<group> — keep both, one after the other (spends reserve)
Hadi wants both. Step 1 (plan, same job): set `"sequence": true` on the group (sz-next commit) and run the validator — read the `with ALT-SEQUENCE groups in full` runtime; over 20:00 = stop (ERROR, ask Hadi which to drop instead); over 17:00 = WARN, allowed only if Hadi asked for this sequence, say so in the body. Step 2 (splice): the second option becomes a NEW beat with a suffix id (e.g. `B040a`, NEW LINE = NEW BEAT rule) placed after the first in the timeline (time-insert, units/arc updated, music_fill), the group is removed. Validator 0 errors, identity outside the stretch, default-only runtime now equals the earlier sequence runtime.
Ledger (required, same job): append one row to `plans/context/RUNTIME_BUDGET.md` `## Ledger` — `| <EST time> | <BEAT>a (ALT-SEQUENCE-<group>) | <ARC step> | +<seconds added> | Hadi kept both versions: <quote/link>; reserve left <mm:ss> |` — and pass that file with `--files` in the job's jobcommit. A sequence with no ledger row is not done.

## ALT-DROP-<group>:<option>
Remove one non-inline option (its assets stay in git history; delete files only if no other option uses them). When only the inline option is left, remove the group and its root includes.

## Effective (reviewer)
Does-not-prove line (topic133, adopted 2026-12-13 liaison ALLOC-2020): every measured gate in this playbook names the second quantity it does not prove, in the gate itself — pace in band != window-fit; byteSize/sha != audible or correct words; validator 0 errors != identity frames equal; staging link opens != default unchanged. A gate without its does-not-prove line is incomplete; case-by-case lessons do not substitute.
ALT-ADD effective only if: sourced NEW line, take words == narration exactly, pace in band AND window-fit checked (both measured numbers in the body; an unresolved timing conflict = not effective, named owner), validator 0 errors, identity frames equal, staging link opens the option. ALT-SELECT effective only with Hadi's own words/link quoted. ALT-SEQUENCE effective only with its RUNTIME_BUDGET ledger row and both runtime numbers in the body.

## NO WAITING ON HADI FOR PICKS (Hadi 2026-12-11 23:02)
ALT-SELECT rows are parked (status waiting-hadi) and never block anything. Never ask Hadi to choose. Keep adding ALT-ADD alternatives across the film; the default option plays. Hadi reviews many A/B forks in bulk on his own time and drops responses in main chat; only then run ALT-SELECT.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: direct git-data commit + ref PATCH to sz-next → stage_writer enqueue
- 2026-12-13 exec2011-1213 (topic132, adopted r-393): step 2 window-fit check (clip_start+speech_end vs beat window end) before convert; pace-in-band != window-fit (B002 +0.60 s case); conflict recorded, never time-stretched; Effective gate updated.
- 2026-12-13 liaison ALLOC-2020 (topic133, n-1030/n-1035): does-not-prove line per measured gate adopted in Effective; pace!=fit, byteSize!=audible, validator0!=identity.
