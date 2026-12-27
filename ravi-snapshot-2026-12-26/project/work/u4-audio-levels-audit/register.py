import os, sys
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime(
    '%Y-%m-%dT%H:%M:%S-05:00')
seg = (" Consumer requirement from U4-AUDIO-LEVELS-AUDIT (Dec 26, evidence "
"work/u4-audio-levels-audit/README.md + levels.csv 13 rows + files.csv 26 rows, known-bad clipped/hot/"
"bed-louder/DC/NaN plants flagged, locked Unit 3 reference PASS): beats 13 PASS 13 ratio_db min 20.41 "
"median 23.70 vs U3-REF min 19.63 median 24.71; predicted GEN mix peak_db -1.67 headroom_db 1.67 "
"clipped 0 vs ref mix peak_db -1.84; joins 3->4 tail_0.5s_db -45.10 head_0.5s_db -44.73, 4->5 "
"tail_0.5s_db -41.07 head_0.5s_db -43.32 crossfade profile min -45.26; census source_count 26 "
"judged_count 7 named_unjudged_count 19. Decide/apply before spec fill: (1) GEN audio exactly "
"u4-v2-voice.wav + u4-v2-effects.wav + clean-music/units/u4-clean-bed.wav summed gain 1.0, prove "
"summed peak/headroom/clipped in GEN audio check, no limiter/normalise/extra duck silently, any gain "
"change re-proves ratio/joins/peak; (2) bed gain as built, GEN check per-beat ratio_db floor 12.0 and "
"reports min/median; (3) exact bed files/in-points preserved for join levels, rebuild from same "
"in-points and re-prove join level/step if length/pause map changes, never stretch/splice; "
"(4) do-not-use census files stay out incl pre-rollout same-basename bed, v1/mix/composite/joined; "
"(5) channel layout as built, voice mono duplicated, music stereo chan_rms_db -40.89/-41.06, no "
"mono fold-down. Limits: RMS not LUFS, sample peak not true peak.")
review = {"id": "REV-U4-AUDIO-LEVELS-AUDIT", "type": "review",
"kind": "video", "unit": ["U4"], "request": "H199", "status": "scheduled",
"est_min": 6, "created": now,
"skills": ["~/workspace/custom-skills/worker_review/SKILL.md",
"~/workspace/custom-skills/worker_research/SKILL.md",
"~/workspace/custom-skills/section_zero_standards/SKILL.md"],
"depends_on": ["U4-AUDIO-LEVELS-AUDIT"],
"reviews": ["U4-AUDIO-LEVELS-AUDIT"],
"task": "Review U4-AUDIO-LEVELS-AUDIT against its task, claim_proof and evidence in work/u4-audio-levels-audit/: census, per-beat ratio vs locked Unit 3, predicted mix peak/headroom, join levels, decisions in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive split, spelling_shape_evidence on close. Read-only; no Blender/spec/pins/delivery.",
"claim_proof": {"scope": "single",
"boundary": "read-only audit evidence vs Unit 4 beds and locked Unit 3 reference; out of scope: spec, Blender, pins, delivery, voice placement, music continuity",
"reference": "locked Unit 3 voice/music bed levels and join behaviour",
"known_bad": "planted clipped voice or bed louder than voice passing classify+measure+judge",
"live_shape": "Unit 4 voice/effects/music wav beds at sample level, beats 13 ratio_db min 20.41, census 26"}}
CMD = "python3 work/u4-audio-levels-audit/audit.py"
def f(d):
    by = {j['id']: j for j in d['jobs']}
    assert 'REV-U4-AUDIO-LEVELS-AUDIT' not in by
    j = by['U4-AUDIO-LEVELS-AUDIT']
    j['status'] = 'code-done'
    j['code_done'] = {"derived": [
     {"claim": "KNOWN-BAD PASS control PASS clipped CLIPPED hot NO-HEADROOM bed-louder BED-TOO-LOUD ratio_db -4.08 dc DC-OFFSET nan NONFINITE; uppercase/composite/mix/pre-rollout spellings do-not-use",
      "source": "synthetic plants through classify+measure+judge in work/u4-audio-levels-audit/audit.py",
      "basis": "same classify+measure+judge code path as live beds",
      "cwd": "PROJ", "command": "nice -n 15 " + CMD + " --known-bad",
      "log": "work/u4-audio-levels-audit/known-bad.log"},
     {"claim": "beats 13 PASS 13 ratio_db min 20.41 median 23.70 max 28.90; U3-REF beats 17 PASS 17 ratio_db min 19.63 median 24.71; gen-mix-predicted peak 0.8248 peak_db -1.67 headroom_db 1.67 clipped 0; gen-voice peak_db -2.21 gen-music peak_db -22.19 dc_max 0.000284",
      "source": "unit4-ravi-v2/work/audio/u4-v2-voice.wav + u4-v2-effects.wav + clean-music/units/u4-clean-bed.wav vs locked unit3-build/audio/u3-gen.wav minus clean-music/units/u3-clean-bed.wav",
      "basis": "sample-level RMS/peak per beat speech window; predicted mix gain 1.0 sum; rerun diff-empty",
      "cwd": "PROJ", "command": "nice -n 15 " + CMD,
      "log": "work/u4-audio-levels-audit/run.log"},
     {"claim": "join 3->4 tail_0.5s_db -45.10 head_0.5s_db -44.73 join_step 0.000564; join 4->5 tail_0.5s_db -41.07 head_0.5s_db -43.32 join_step 0.000244; u5 head profile min -45.26; census source_count 26 judged_count 7 named_unjudged_count 19",
      "source": "clean-music/units/u3-clean-bed.wav, u4-clean-bed.wav, u5-clean-bed.wav + recursive wav census of three audio dirs",
      "basis": "RMS either side of joins, sample step vs typical step, exact rel-path roles",
      "cwd": "PROJ", "command": "nice -n 15 " + CMD,
      "log": "work/u4-audio-levels-audit/run.log"}],
     "hostile": [{"shape": "clipped/hot voice, bed louder than voice, DC offset, NaN sample, or synonym/composite/pre-rollout file judged as GEN input",
      "result": "plants CLIPPED/NO-HEADROOM/BED-TOO-LOUD/DC-OFFSET/NONFINITE by name; variant spellings do-not-use named; census universe every wav recursive in three dirs, difference 0"}]}
    j['prose_count_evidence'] = {"files": [{
     "path": "work/u4-audio-levels-audit/README.md", "cwd": "PROJ",
     "logs": ["work/u4-audio-levels-audit/known-bad.log",
              "work/u4-audio-levels-audit/run.log",
              "work/u4-audio-levels-audit/rerun.log"],
     "exempt": [{"token": "26", "reason": "date"},
                {"token": "2026", "reason": "date"},
                {"token": "4", "reason": "unit number, not a count"},
                {"token": "3", "reason": "unit number or decision number, not a count"},
                {"token": "5", "reason": "unit number or decision number, not a count"},
                {"token": "6", "reason": "unit number, not a count"},
                {"token": "1", "reason": "decision number, not a count"},
                {"token": "2", "reason": "decision number, not a count"},
                {"token": "1.0", "reason": "kit default gain constant, not a count"},
                {"token": "100", "reason": "profile window milliseconds, method constant"},
                {"token": "unit3-build/audio", "reason": "directory path name, not a count"}]}]}
    j['census_evidence'] = {"censuses": [
     {"source": "every .wav recursive under unit4-ravi-v2/work/audio, clean-music/units, unit3-build/audio; exact rel-path GEN/reference/join roles judged, rest named do-not-use/other",
      "source_count": 26, "judged_count": 7, "named_unjudged_count": 19,
      "unjudged_reasons": ["do-not-use 17 v1/mix/composite/pre-rollout/joined/slice/other-unit beds and effect sources",
                           "other 2 reviewfix/v1 files with no judged role"],
      "command": CMD, "cwd": "PROJ",
      "log": "work/u4-audio-levels-audit/run.log"},
     {"source": "every narration beat in unit4-ravi-v2/work/audio/u4-v2.json takes, speech window judged per beat",
      "source_count": 13, "judged_count": 13, "named_unjudged_count": 0,
      "unjudged_reasons": [],
      "command": CMD, "cwd": "PROJ",
      "log": "work/u4-audio-levels-audit/run.log"}]}
    g = by['U4-GEN-INPUTS']
    if 'U4-AUDIO-LEVELS-AUDIT' not in g['task']:
        g['task'] = g['task'].rstrip() + seg
    if 'U4-AUDIO-LEVELS-AUDIT' not in g['depends_on']:
        g['depends_on'] = list(g['depends_on']) + ['U4-AUDIO-LEVELS-AUDIT']
    d['jobs'].append(review)
jobsdb.update(f)
print('ok', now)
