# Word timing for Units 1–4

The 49 beats contain 951 default-narration markers in 55 voice clips. Move a clip by changing its `at`. Move one cue by changing its `markers[].offset_s`. Keep the marker ID stable so an attached effect follows the same word.

The beat-local onset is `clip.at + marker.offset_s`. Add the compiled beat start once to get film time. To check a marker against the original WAV, use `asset.speech_s[0] + marker.offset_s`. The clip's trim controls what plays from the recording. It does not change this speech-relative clock.

## Sources and checks

The [reference cut](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/3e59ba8293cb35f8f9df57c37a19308080eed8bc/section-zero/muse-polish/system) supplied the narration and active WAV files. The original 28 word tables retain their editorial timing, including four shared onsets in B013, B017 and B029. The following beats gained 383 markers across 23 clips.

| Runtime unit | Beats with new markers |
| --- | --- |
| U02 | B009, B011, B016, B018, B019 |
| U03 | B023, B026, B027, B028, B031, B033 |
| U04 | B034, B035.1, B036, B040, B043, B044, B045, B046, B047, B048 |

Each new marker uses the displayed transcript token and a stable ID. B033 spans three voice clips. Its word numbering continues at w07 and w12. The shutter effect has no words. The [prior per-take exports](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/dad34d96d8450c65085eb7320f8833fc18701fe8/section-zero/jobs/plans/context/audio/onsets) helped identify clips and takes. Their older timeline placements and per-clip numbering were excluded.

The alignment check matched all 70 active WAVs against the asset registry by SHA-256. The first marker in each new clip uses its registered speech onset, checked against 10 ms waveform windows. For later words, the alignment used the first letter's nonblank CTC frame from torchaudio 2.6.0 WAV2VEC2_ASR_BASE_960H, with mono audio resampled to 16 kHz and a 20 ms frame stride. A second pass added 155 ms of leading silence and 200 ms of trailing silence before analysis. After subtracting the leading padding, corresponding frame times differed by at most 25 ms. This measures repeatability. Exact acoustic boundaries still need human review for critical cues.

[The test fixture](tests/word-takes.json) records 440 measured word starts in the original WAVs of the 27 active takes for the 23 newly aligned clips. Each `wav_s` value counts seconds from the start of its file. Read the array in transcript order. The four alternate Ravi recordings cover B009, the second and third narration clips of B033, and B034. These 57 timings and the 126 measured on earlier lines supply the 183 alternate offsets across 15 recordings.

## Before a timing-sensitive change

- The active markers follow the default mix. The two voice modes share a picture clock. All 18 current pulse anchors use the same take in both modes. New word pulses follow the selected take automatically when a measured offset is available.
- B018 retains a source trim of 0.175 s on a recording whose registered speech starts at 0.050 s. This cuts into “Move.” Its first marker describes the original speech onset. The inherited trim and audio are unchanged.
- B028.w17 is “would.” The prior Whisper export and transcript agree, while the unprompted CTC decode heard “with.” Both forced alignments locate the initial consonant within 5 ms of one another. Listen before using this word for a precise cue.
- Run `python3 capture/test_words.py` and `node tests/editing.mjs` from this directory. The tests check the reference transcript, word ownership, active recording hashes, trim windows, shared pulse takes, and a split that preserves B047's word IDs and timing.


## Alternate readings

Use `markers[].take_offsets_s` for exceptions to the default onset. Keys are asset IDs. Each value is in seconds from the speech onset of that recording. A replacement take needs its own measurement. A missing override uses the shared marker offset.

For example, the marker for “One” in B009 has `offset_s` of 2.11 and `take_offsets_s` of `{"ravi-b009": 1.52}`. A pulse with `at` set to `{"beat":"B009","word_id":"B009.w06"}` would peak at 2.3137 seconds into the beat in the mixed voice and 1.7237 in Ravi only. Moving `clip.at` by 0.125 seconds moves both peaks by that amount. The example runs in a test without adding a visible pulse to the film.

Run `node tests/voice-pulses.mjs` to check fallback, individual and grouped pulses, repeated switches, and a local edit. Both players accept `?voice=ravi`. Offline capture accepts `--voice ravi`. During a live voice switch, only word-anchored pulse times change. Shot timing, shared markers and caption timing stay on the common edit.
