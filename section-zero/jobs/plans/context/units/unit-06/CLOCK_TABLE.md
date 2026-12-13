# Unit 6 clock table (v1, 2026-12-13 ~00:20 EST)

One clock = screen seconds of our staging film (work/u04-staging; fragments b056-060/b061-065 blob-exact to muse/sz-next fc85c6d). Beat windows = staging scene JSON beats[].start/end; speech = faster-whisper small.en words on each placed Ravi take (screen time = audio_runs time[0] + word time; groundtruth/words.json). Lead = speech start - window start; tail = window end - speech end. B059.1 has no window yet (row 10372); B060 plays the pre-lock take (AUDIO OWED). Fragment node times = film - 2.133333 (stated in every b056-065 node why); all times here are film/screen times.

| beat | JSON window (s) | speech first-last word (s) | lead | tail | first / last word |
|---|---|---|---|---|---|
| B057 | 369.82-375.55 | 370.07-375.07 | +0.25 | +0.48 | Our / speed. |
| B058 | 375.55-382.62 | 375.80-382.16 | +0.25 | +0.46 | One / axes? |
| B059 | 382.62-389.35 | 382.87-388.85 | +0.25 | +0.50 | We / once. |
| B060 | 389.35-396.06 | 389.60-395.54 | +0.25 | +0.52 | Here / uses. |
| B061 | 396.06-403.93 | 396.31-403.45 | +0.25 | +0.48 | Some / aboard. |
| B062 | 403.93-411.06 | 404.18-410.60 | +0.25 | +0.46 | Look / from? |
| B063 | 411.06-418.73 | 411.31-418.25 | +0.25 | +0.48 | Let's / way. |
| B064 | 418.73-426.14 | 418.98-425.64 | +0.25 | +0.50 | That / on. |
| B065 | 426.14-433.12 | 426.39-432.61 | +0.25 | +0.51 | As / average. |
| B059.1 | (none: new beat, row 10372) | (no take) | | | |

Check: every panel frame time (panels_v1.json frame_t) lies inside its beat window; B059.1 sits at its proposed moment (B059/B060 seam).
Panels outside their window: none
