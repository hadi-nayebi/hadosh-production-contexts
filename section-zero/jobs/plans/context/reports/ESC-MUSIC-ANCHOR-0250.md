# ESC-MUSIC-ANCHOR-0250 producer report (row 35041, 2026-12-14 02:54 EST)
STATS: new_items=4 sourced_items=4 gaps_closed=1 json_writes=0
CLAIMS:
1. One bed whole film incl. B036-B040: asset workshop-score =
   assets/audio/score/workshop-score.mp3 sha256
   e05ebab7e7e14eeb2c9e666b5099a69dd2064fcfdca926ba3992a0d9bd7ff63b,
   file verified present locally, sha matches root asset definition
   (262.03 s). Source: Hadi 2026-12-10 13:55 one bed/bar-line edits/auto-duck
   (root music.why; plans/CONTEXT.md:151).
2. Music is root-level music{} in section-zero-b001-035.final.json, not a
   fragment track: b036-040 tracks={} is correct form; adding fragment music
   would duplicate the one track. Anchors already decided: start_bar 1 at
   B001, B049 bar 9, B078 bar 45, B087 bar 9, B095 bar 45, ending 69-74;
   B036-B040 covered by continuous generated edits, no new anchor.
3. No other/longer score exists; cut looped this file after 4:00
   (plans/observe/OBS_score-after-4min.md section 0). Execute invents nothing;
   only root music.edits regeneration via tools/music_fill.py --write when
   beat times change (root music.plan.rule), never hand-edited.
4. Ruling written into plans/context/reports/SKEL-U03-AUDIO.md
   (Music anchor ruling section) closing 18859 music gap; row 35041
   done-unreviewed. One citegate spacing fix in that report
   (spacing around slashes) to pass the gate, meaning unchanged.
   No GitHub, no live/staging write.
