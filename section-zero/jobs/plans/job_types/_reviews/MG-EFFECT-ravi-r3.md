# MG-EFFECT deep review r3 — Ravi, 2026-12-15
type: MG-EFFECT v3 (Noema) · method: whole type + r2 read; deliverable checks run verbatim on planted preset/still/note in ~/workspace/scratch/tldr1321-main/

## r2 change lines vs v3
DONE: blend exact-match index test (scr plant exit 1), preset schema defined in the check, pulse anchor_word + named_offset required, ready_when names ASSET-PLAN row/MG-ELEMENT|MG-RIG/AUD-WORD-ONSETS, proof still dims+content, ASSET-REGISTER/BEAT consumers named, lead_inbox token. Effect checker mode still does not exist.

step 1: Claim via jobs.py at fresh head, read plan row/target element/onsets at sha, resolve placeholders, verify feather_min < feather_max from standard — mint guards named.
step 2: Build preset to schema, pulse anchor + named_offset from stressed onset, render proof still on target element at frame size — render method unnamed, still tie to element unproven below.
step 3: Run deliverable checks plus planted blend/effect/feather refusals, hand to ASSET-REGISTER, seal, readback remote head, hq note exact lines — planted refusals in the step are good practice.

deliverable 1: preset jq schema — blend scr substring exit 1, bool opacity exit 1, run; planted-fail: colour banana, anchor_word banana, named_offset banana all pass exit 0 (anchor/offset only equal minted tokens, never tied to the onsets record), and extra unknown keys in the preset are allowed.
deliverable 2: effect_proof asset_checks effect --still --spacing-min-s — planted-fail: effect mode does not exist, command exits 2 usage on any preset; ready_when HELD held_on effect-check is honest, but a minted instance's deliverable can never exit 0 until REV-GATE-BUILD lands it, and spacing/feather measurement is entirely that missing mode.
deliverable 3: proof_still still-ext + dims + content — planted-fail: 800x600 random noise still passes all three exit 0; nothing ties the still to target_element or to the preset (no element sha, no before/after), so any noisy image seals as proof on the element.
deliverable 4: hq_note asset_checks note --require result — result: x refused exit 3 run; planted-fail: none in the note gate.

standards: visual effect_blend_allow/effect_feather_px named with missing-key STOP, V8/V10 via frame/content tokens; structure S2 named offset for pulse; audio A2 pulse timing against narration onsets — blend/feather standards are consumed as minted tokens, anchor S2 is not checked against onsets.
deps: ASSET-PLAN row DONE produces kind/target/panel cite; MG-ELEMENT or MG-RIG DONE produces target element; AUD-WORD-ONSETS DONE produces pulse anchor; REV-GATE-BUILD produces asset_checks effect mode; ASSET-REGISTER then BEAT-VISUAL-ADD/BEAT-CHOREO-ADD consume preset.

## Four lenses
category: atomic builder asset/motion bucket 10; one preset per plan row fits.
video-agnostic: effect enum and tokens generic, no video names.
compartment: scene stated, but pulse anchor is beat-level timing inside a scene compartment — scope.beat required in ready_when partially covers it.
information flow: PDF->assets label right; flow breaks at proof still and anchor, both asserted rather than tied to element/onsets producers.

verdict: change
change: preset check refuses unknown keys and colour is an enum/hex pattern; anchor_word/named_offset verified against the AUD-WORD-ONSETS record by a checker command, banana anchor plant refuses
change: proof still tied to target element + preset (element record sha in preset, still rendered from element+preset with a record, or effect mode compares still against element) — noise still plant must refuse
change: keep HELD until asset_checks effect mode lands, and name its required behaviour in the type (spacing measured from onsets, feather measured on still) so REV-GATE-BUILD builds to a spec, not a name
