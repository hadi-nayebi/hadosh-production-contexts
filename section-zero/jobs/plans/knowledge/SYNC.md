# SYNC — audio-visual sync offsets (read before any pulse, cue, SFX, entry or review-caption job)
Knowledge doc · source study `plans/knowledge/obs/OBS_sync_2026-12-11.md` (learning loop topic 4, 2026-12-11) · edit in place when a delivery teaches something new.

Sign convention (ITU-R BT.1359): **+ = sound early** (audio leads picture); **− = sound late** (audio lags picture). A pulse offset is peak − stressed-syllable onset, so a **positive pulse offset means the picture is late**.

## The rules (numbers first)

| # | Rule | Number |
|---|---|---|
| 1 | **Pulse peak vs the stressed syllable it cues: −40..0 ms (target −20 ms).** The peak lands on the stressed syllable's first consonant (burst/frication/nasal onset, measured on the waveform — never the Vosk word start, which was 0–70 ms off here), 0–40 ms before it. | **−40..0 ms, target −20** |
| 2 | **Lip-sync detectability (the outer fence): +45 / −125 ms.** A pulse, entry or SFX outside this is noticeable to the average viewer. Acceptability (bothersome): +90 / −185 ms — outside that is a defect by every standard. | **detect +45 / −125; accept +90 / −185** |
| 3 | **The window is asymmetric: late sound is forgiven ~3× more than early sound.** In nature vision always leads (light is instant, sound ~3 ms/m), so the brain expects visual-first and the point of subjective simultaneity sits at vision leading sound by ~100–120 ms for speech. Never let sound lead the picture by more than the picture leads the sound. When in doubt, err late, never early. | **err late, never early** |
| 4 | **Per event type — speech (narration, pulses): use rule 1.** The speech sync band is wide (judged synchronous from 131 ms audio lead to 225 ms visual lead), but a cue is an *emphasis*, not lip-sync: it must land inside −40..0 ms, not merely inside the lip-sync window. | **pulse: rule 1, not rule 2** |
| 5 | **Per event type — impact SFX (the shutter): within ±1 frame (33 ms) of the flash, sound never more than 75 ms before it.** A predictable impact is caught sooner than speech: audio-lead detected at 75 ms, audio-lag at 188 ms (hammer). The shutter click sits 10 ms before the flash. | **SFX ±33 ms; audio-lead ≤75 ms** |
| 6 | **Per event type — entries and moves: start ≥0.2 s before the word that names them, settle before it is spoken.** The eye is faster than the ear (~13 ms vs 50–100 ms to parse a speech sound): show first, confirm with the word second. An entry that lands after its word reads as a delayed reaction. | **entry start ≤ word − 0.2 s** |
| 7 | **Per event type — review captions (proxy only): in on the first frame of speech, out 0.5 s after it ends, never >2 s late.** The final has no captions; this binds the review renders only. If speech starts within 0.5 s after a cut, the caption starts on the cut. | **in at first frame; out +0.5 s** |
| 8 | **Production budget (for chains that accumulate error): each stage +5 / −15 ms; end-to-end +40 / −60 ms.** Our chain is short (one JSON, one player, one render), so the house window (rule 1) is the binding number; rule 2 is the fence no stage may cross. | **stage +5 / −15; overall +40 / −60** |
| 9 | **One pulse per onset, never two at once; peaks ≥0.5 s apart.** Three pulses at one instant (B011–B015, 55.488) is a breach even if each peak is in window. | **≥0.5 s between peaks** |
| 10 | **Sync is measured, not felt.** Before a stretch plan is approved, run the census (below). A pulse outside −40..0 ms is a defect in the plan, not a taste question. | **census before plan** |

## Why (one line each)
- The window is off-centre because physics is off-centre: light arrives instantly, sound crawls at 343 m/s, so every real event in a viewer's life has been visual-first (Dixon & Spitz 1980) — sound-before-picture never happens in nature, and the brain flags it at a third of the offset.
- A pulse is not lip-sync: lip-sync tolerates +45 ms because a mouth moves continuously; a pulse is a single sharp peak tied to a single syllable, so it needs the tighter −40..0 ms window Hadi set (DECISIONS.md:173).
- Impact sounds are the tightest case because the moment is predictable — the viewer knows exactly when the hammer lands, so a 75 ms early click is already caught (S6), while continuous speech hides the same offset.
- Showing first and confirming second is the low-effort order: the visual is parsed in ~13 ms, the word in 50–100 ms, so a visual that arrives with its word is already understood when the word lands (S11).

## How to check (before any pulse, cue, SFX, entry or review-caption job is done)
1. Sync census: `python3 plans/knowledge/obs/sync_census.py` (reads the live working tree `pipeline/wt`). Target: **0 measured pulses outside −40..0 ms, 0 signals off the 0.10/0.15/0.20 shape, 0 peak pairs < 0.5 s apart**. The census compares peaks against waveform-measured onsets (`observe/PULSE_ONSETS_B021-035.md`, `plans/PLN-PULSE-RETIME.md` §2/§3); a pulse whose onset is unmeasured is reported UNMEASURED, never assumed in window — the AUD pass owns the onset.
2. Onset method: first consonant of the stressed syllable on the waveform/spectrogram of the placed clip (burst, frication or nasal onset), ±10 ms for bursts/fricatives, ±20 ms for /n/, /j/, /h/. Vosk word starts were 0–70 ms off here and cannot see stress — never pulse from a Vosk start without the waveform check.
3. Shape check: amount 0.10, attack 0.15, release 0.20, no colour/brightness change; peak = `at` + attack, so `at` = onset − 0.17.
4. Shutter check: the click (file 0.0891 s into `camera-shutter.wav`) lands ≤33 ms from the flash's first bright frame, on the early side by ≤10 ms, in the gap between speech lines so no word is covered.
5. Entry check: each entry's start key ≤ its word's onset − 0.2 s (join with the events census until a joint entry-offset measurement exists).
6. Fix sync in JSON placement only: move the cue (`at`), never time-stretch a take, never shift the voice clip to fit a picture.

## Sources
- ITU-R BT.1359-1 (1998), *Relative timing of sound and vision for broadcasting* — detect +45/−125 ms, accept +90/−185 ms — https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf
- EBU R37-2007 — per stage +5/−15 ms, overall +40/−60 ms — https://tech.ebu.ch/docs/r/r037.pdf
- ATSC IS-191 (2003) — encoder +15/−45 ms, end-to-end +30/−90 ms — via https://www.tvtechnology.com/opinions/managing-lip-sync-265013
- ITU-R BR.265-9 — film ±0.5 frame ≈ ±22 ms (quoted in BT.1359-1)
- Dixon & Spitz (1980), *Perception* 9(6), 719–721 — speech detect 131/258 ms, hammer 75/188 ms, PSS video-leads 120/103 ms — https://psycnet.apa.org/record/1981-31739-001
- Conrey & Pisoni (2006) — speech judged synchronous −131..+225 ms; van Wassenhove et al. (2007) / Vroomen & Stekelenburg (2011) — integration window ~150 ms visual lead to ~50 ms audio lead; simple flash/click 25–50 ms
- van Eijk et al. (2009), *J. Exp. Psychol. Hum. Percept. Perform.* 35(4), 1254–1263 — SJ range −50..+150 ms — https://eric.ed.gov/?id=EJ860097
- BBC Subtitle Guidelines v1.2.5 (2026); Netflix Timed Text Style Guide — captions in at first frame of audio, out +0.5 s, ≤2 s late
- Potter et al. (2014) — image recognised in ~13 ms; speech sound 50–100 ms to parse (secondary via https://yukaichou.com/behavioral-design/cognitive-ease-visuals-before-audio-200ms-rule/)
- Motion-graphics practice: land on/before the trigger word within ±3 frames; entrances lead a few frames to 0.25 s (https://open-design.ai/skills/openmotion-motion-graphic-placement/ ; https://blackzerolabs.com/guides/time-animation-to-narration/)
- House measurement: sync census 2026-12-11 (B001–B040: 24 firings, 5 in window, 3 outside ITU acceptability, 11 onsets unmeasured; shutter click 10 ms before flash) — see OBS doc §"What our video actually does"

## Loaded by
STANDARDS.md §1 · playbooks PLAN, OBSERVE, REVIEW, PULSE-ADD, CUE-RETIME, AUD-V, CTX.md, WORKER_BRIEF.md · pending: PLN-PULSE-RETIME P1/P2/P5 execution + B029 yacht pulse add (proposed to HQ, 2026-12-11).
