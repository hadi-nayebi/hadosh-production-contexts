---
name: explainer-audio-mix
description: Mix and check narration, music and sound effects for explainer or YouTube videos with measured levels: voice-anchored balance, ducking, effect placement, no noise beds, pronunciation checks, loudness delivery.
---

# Explainer audio mix

The voice carries the film. Every other sound is measured against it. Nothing is set by ear alone, and nothing is set by habit.

## 1. Level rules

| Rule | Value | Source |
|---|---|---|
| Delivery loudness | −14 LUFS integrated (YouTube playback reference), measured with ITU-R BS.1770 | YouTube's normalisation reference |
| True peak | ≤ −1 dBTP | Common web-delivery ceiling |
| Anything overlapping speech (music, effects, beds) | ≥ 20 dB below the speech, measured over the overlap | WCAG 2.2 SC 1.4.7 |
| Music under speech | 20–25 dB below the voice. Use 22 dB unless there's a stated reason. | Explainer music guidance (20–25 dB); YouTube voiceover practice (18–24, more for educational content) |
| Ducking | 6–12 dB depth, 30–80 ms attack, 250–700 ms release. Music may rise by the duck depth between lines. | Common ducking practice |
| Hierarchy | voice, then important effects, then music | YouTube sound-design practice |

**Effects.**

- A transition or emphasis effect goes in a gap of at least 0.3 s between spoken words. Its loudest short-term level stays at least 10 dB under the narration's: an effect at speech level competes with the voice even in a gap.
- Within 0.3 s of speech, an effect counts as background and obeys the 20 dB rule.
- A sharp effect can mask a single consonant even when the overall levels pass, so check every effect at the word level.

**No continuous noise beds.** Don't put room tone, hiss, static, vinyl crackle or "air" under narration. Room tone exists for editing recorded dialogue. A synthesized narration doesn't need it, and on an explainer it plays as a fault.

**Effects must be identifiable.** Chalk must sound like chalk, a radio tuning like a radio tuning. Synthesized noise rarely passes. Prefer recorded or generated effects, and test with a blind listener ("what is this sound?"). Replace any effect that gets the wrong answer.

**Check what every delivered effect actually is before using it.** Size, length and level say nothing about content. Measure the spectral flatness (0 = a pure tone, 1 = noise) and the dominant pitch over time. A "static", "sweep" or "wind" that measures as a near-pure tone is a tone, and it will be heard as a beep or a horn. Then listen, or send it to the person to listen.

## 2. Measuring (required before delivery)

Render separate stems: narration, other voices, music, effects. Then:

1. For each voice clip, take its voiced frames (above a −40 dBFS gate) and measure the voice's short-term loudness (3 s window, or RMS over 400 ms).
2. Measure **each other stem separately** over the same frames. Report voice minus music, and voice minus effects. Each must be ≥ 20 dB (music ≈ 22 dB). Measuring music alone isn't compliance.
3. Find every effect onset within 0.3 s of a voiced frame. List it and its level against the voice.
4. Measure the integrated loudness, true peak and loudness range of the final mux. Normalise with `loudnorm` (I = −14, TP = −1) only after the balance passes.
5. Write the numbers into the review file. A mix with any failing row isn't delivered.

**Listening.** Listen on a phone speaker and on headphones. Measurement doesn't replace listening, and listening doesn't replace measurement. If no human listener is available, say so and mark the listen as pending.

## 3. Narration checks

- **Heteronyms.** Before generating a voice, scan the script for words with two pronunciations: read, lead, live, tear, wind, close, record, present, minute, wound, bass, content, object, desert, row. Decide which one is meant, and respell it for the voice engine (for example "red" for past-tense "read") or use its phoneme control. Then check the generated take.
- **Spoken forms.** Expand numbers, units and abbreviations into the words that should be spoken. Keep the display text separate from the voice script.
- **Pauses.** Every pause has a purpose. Measure each gap after a dramatic beat and compare it with the neighbouring gaps. A beat should land, not stall. If the next line starts late, shorten the gap.
- **Openings.** A line that starts in the middle of a thought ("…3.2 quadrillion") needs a lead-in ("Did you know…") or a sound event that clearly frames it.

## 4. Sound-design recipes

The values in these recipes are starting points to tune by listening. Record the final values and the reason for them in the plan.

- **A sound source inside the scene (a radio, a TV, a crowd) is one continuous sound.** Build it the way the thing behaves physically. Never build it as voice, gap, effect, gap, voice: separate clips butted together with silences between sound like a random list of noises, however well each one is levelled.
  - **Radio: a tuner model.** One dial position over time decides what is heard. Use the same keys as the needle on screen.
    - Each station's voice rises out of the static as the dial reaches it, and sinks back, muffled, as the dial leaves. The last word sinks as the dial starts to move.
    - Heterodyne whistles glide only while the dial moves: zero-beat on a station, rising in pitch as the dial moves off.
    - Static (band-limited noise, crackle, slow fading) fills the space between stations, and the set's AGC holds it down on a station.
    - Add a switch click and a valve warm-up at the start.
  - **Level.** The whole source sits at least 10 dB under the narrator ("half as loud" is about −10 dB). It recedes with the camera, by about 6 dB per doubling of distance. Measure it in the mix against the narration; don't assume clip gains add up.
  - **Into the narrator.** The final change, into the narrator, is the most obvious one: the dial sweeps further, the set cuts out, a short silence, then the narrator, full-band and clean.
  - The changes must be audible on a phone speaker.
- **A source receding from the camera.** Level falls by about 6 dB for each doubling of distance (inverse-square law), and high frequencies roll off as it recedes. Tie both to the camera's zoom.
- **Silence as an effect.** Before a key line, pull music and effects out completely. Bring them back only after the line has landed.
- **Physical props** (paper, chalk, sand, stamps). Use short recorded foley, placed on the visual contact frame, inside speech gaps where possible. Keep it at least 20 dB under speech otherwise.

**Check the file you send, not the mix you made.** Every listening copy is measured after export: each section's level against the narration must match the mix within 1.5 dB. Never normalise a preview with one-pass `loudnorm`: its dynamic mode works like an automatic volume control. It lifted a radio fade from −30 dB back to −12 dB, so the person heard no fade. Use a static gain to the loudness target plus a true-peak limiter.

## 5. Delivery

- Keep the stems and the attribution for any licensed music or effects.
- Mux with the video stream copied, so the picture isn't re-encoded.
- Post the final loudness, true peak and per-clip separation table with the render.

## Sources

- WCAG 2.2, Understanding SC 1.4.7 Low or No Background Audio: https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio
- Foxi Music, explainer music mixed 20–25 dB below the voiceover
- OverseerOS, background music under a YouTube voiceover (18–24 dB) and YouTube sound-design hierarchy
- CapCut, ducking settings (6–12 dB, attack 30–80 ms, release 250–700 ms)
- Netflix Sound Mix Specifications (dialogue-gated loudness: dialogue is the anchor)
- Joseph Nilo, dialogue loudness and true peak for web video (−1 dBTP)
