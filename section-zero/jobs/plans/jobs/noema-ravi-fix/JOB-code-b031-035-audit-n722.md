---
id: N-722
beat: B031-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
claims: 3
json_writes: 1
verified: 0
wrong: 0
---
# N-722 CODE B031-B035 Ravi-only audit

Method: python json read only of `integrated/section-zero/b031-035.json` (no project code run, integrated not edited). Every `audio_runs` entry checked: default=`asset`, `voices.hadi`, `voices.ravi`. Strict = asset==ravi AND hadi null AND ravi non-null. Trap = asset/hadi = Hadi take despite ravi present (fallback/default plays Hadi = hard FAIL in Ravi-only).

Counts: audio clips 11 = voice entries 10 + sfx 1 (`sfx-shutter-b033`, no voices). Strict 1/10, trap 9/10. No `default` key anywhere in file (0 occurrences) — `asset` is the default.

| id | asset(default) | voices.hadi | voices.ravi | verdict |
|---|---|---|---|---|
| voice-b032-01 | line-b032-01 | line-b032-01 | ravi-b032-01 | TRAP |
| voice-b032-02 | line-b032-02 | line-b032-02 | ravi-b032-02 | TRAP |
| voice-b032-03 | line-b032-03 | line-b032-03 | ravi-b032-03 | TRAP |
| voice-b032-04 | line-b032-04 | line-b032-04 | ravi-b032-04 | TRAP |
| voice-b032-05 | line-b032-05 | line-b032-05 | ravi-b032-05 | TRAP |
| voice-b033-01 | line-b033-01-ravi | None | line-b033-01-ravi | STRICT |
| voice-b033-02 | line-b033-02 | line-b033-02 | ravi-b033-02 | TRAP |
| voice-033b | line-b033b | line-b033b | ravi-b033b | TRAP |
| voice-034 | line-b034 | line-b034 | ravi-b034 | TRAP |
| voice-035 | line-b035 | line-b035 | ravi-b035 | TRAP |

Patch: `patch-B031-035-strict-n722.json` — before/after for all 9 traps (asset→ravi asset, hadi→null; time/gain/why/ravi/previous unchanged), applied:false, Ravi integrates.

## CLAIMS (max 3)
1. 9/10 voice entries are default-asset traps: voice-b032-01..05, voice-b033-02, voice-033b, voice-034, voice-035 each asset==voices.hadi (Hadi line) with voices.ravi present but not default; only voice-b033-01 is strict (asset=line-b033-01-ravi, hadi:null). Ravi-only on this file as-is = hard FAIL if selection unset/fallbacks, despite ravi takes existing for all 10.
2. B031 is referenced but undefined in this file: beats[0].audio.clips=[voice-031], yet no audio_runs entry and no line-b031/ravi-b031 asset (voice-031 occurs once). Unpatchable here — no Ravi asset to point to; Ravi-only PASS for B031-B035 cannot be proven from this file alone.
3. Fix is mechanical for the 9 traps (patch file, before/after exact) but not applied and not self-reviewed; plan_ready stays no until Ravi reviews/integrates and B031 definition/asset is located or created.

Blocker: Ravi review/integration of patch + B031 voice-031 definition/Ravi asset (or proof defined in another fragment).
verified: 0 (unreviewed, reviewer ravi != owner noema) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
