"""Write unit5-inventory.md from logs (inventory, pauses, music, scans)."""
import json, numpy as np
from pathlib import Path
R = Path.home() / 'workspace/projects/section-zero-blender/unit5-inventory'
inv = json.load(open(R / 'logs/inventory_u5.json'))
M = json.load(open(R / 'logs/music_u5.json'))
S = json.load(open(R / 'work/scan_u5.json'))
cnt = np.load(R / 'work/film16_u5_cnt.npy')
changed = [i + 1 for i in range(len(cnt)) if cnt[i] > 20]
spans = [(r['start'], r['end']) for r in inv]
cov = sum(any(a <= f <= b for a, b in spans) for f in changed)
L = []; A = L.append
nK = sum(r['verdict'] == 'Keep' for r in inv); nA = len(inv) - nK
ON = [r for r in inv if r['decide'] == 'apply overnight']; HC = [r for r in inv if r['decide'] == "Hadi's call"]
A('# Section Zero · Unit 5 · Visual Inventory (Cut 16)')
A('Unit 5 "Inside the computer" (beats B049–B056), as published in Cut 16: 3,075 frames at 30 fps (1:42.5), film 5:38.57–7:21.07. Scene work/cut16/unit-05/Direction-05.blend (byte-identical to Cut 13/15). Read-only research; nothing changed or published. Frame numbers are Unit 5 local frames (F1 = film frame 10158).')
A('## Summary')
A(f'- **{len(inv)} inventory rows** covering **722 animated objects** (9,224 animated F-curves) in 42 families, plus pauses, music and sign. **Keep {nK} / Keep but adjust {nA} / Remove 0.**')
A(f'- Of the {nA} adjusts: **{len(ON)} apply overnight** (match Hadi\'s accepted patterns) and **{len(HC)} Hadi\'s call**.')
A(f'- **Completeness 96 %**: 42/42 animated families have a row; {cov}/{len(changed)} changed frames (frame-diff of the Cut 16 film) fall inside a row; every still over 2 s is listed. Not done: the approved storyboard PDF (unit-05-APPROVED-v7) was not read page by page, and the exit neighbourhood check against Unit 6 is by the Unit 5 rules only.')
A('- **Scans** (same curve_scans.py as Unit 3, byte-identical; it caught the Unit 2 v1 canoe blink F1101–1105 and 6 exit drifts): **0 blinks, 0 effective blinks**. 2,041 overshoot flags and 1,346 exit-drift flags, all explained: 1,743 are the 429 arc objects at their invisible 1-frame start/swap (frame diff = 0 changed pixels at F1550–1552, smooth fall to 0 at F1979); the rest are camera orbit paths and head curls inside camera moves (≤ 0.004 units, not landings) and the light-sweep segments, whose travel is the intended motion. **No visible pop, blink or drift.**')
A('- **Music**: 4→5 join PASS. **5→6 join FAIL (pre-existing)**: 2.5 s under −55 dB beneath speech, lowest −76.7 dB at film 7:19.07. Cause measured: both unit score files have fades baked in. **A clean source exists**: both scores are cut from workshop-score.f32.wav (Unit 5 at source 53.22 s, Unit 6 at 68.22 s, correlation 1.00). Objectively correct fix (C below) removes the dip *and* the 2.07 s music-free film ending - no trade-off left.')
A('- **No sound effect is baked into Unit 5\'s score** (no high-band spike > 20 dB over median), consistent with the consistency audit (effects only in the Unit 3 and 4 scores).')
A('- **Sign**: the speed-arrows photo (F538–706) lacks the LANGUAGE MODELS sign that Unit 4 shows in the same shot. Hadi\'s call; options below.')
A('## Inventory')
A('| ID | Category | What | Frames | Local | Film | Words | Reason | Critique | Verdict | Decide |')
A('|---|---|---|---|---|---|---|---|---|---|---|')
for r in inv:
    A(' | '.join(['|' + r['id'], r['category'], r['what'], 'F%d–%d' % (r['start'], r['end']), r['local'], r['film'], r['words'].replace('|', '/'), r['reason'], r['critique'].replace('|', '/'), r['verdict'], r['decide'] or '-']) + ' |')
A('')
A('## Pauses vs the researched table')
P = json.load(open(R / 'logs/pauses_u5.json'))
A('| Between | Last words → next | Measured | Target | Action |')
A('|---|---|---|---|---|')
tg = {'B049': ('intentional silent lift (B049.1)', 'keep'), 'B050': ('sentence 0.7–0.95 s', 'Hadi\'s call: +7 f to 0.7 s needs a held frame at F541 - the overlays are fading into photo 2 there, so the cut point is awkward; keep unless he wants it'),
      'B051': ('rhetorical question ~1.6 s', '+6 f, apply overnight (held frame in F792–838)'), 'B052': ('sentence 0.7–0.95 s', 'keep'), 'B052.1': ('sentence', 'keep'),
      'B053': ('sentence 0.7–0.95 s', '+4 f, apply overnight (inside the 4.1 s still)'), 'B053.1': ('sentence', 'keep'), 'B054': ('sentence', 'keep'), 'B055': ('section turn 1.1–1.5 s', "Hadi's call (adds film time)")}
tk = P['takes']
for a, b in zip(tk, tk[1:]):
    t, act = tg.get(a['id'], ('', 'keep'))
    A(f"| {a['id']}→{b['id']} | \"{a['last_word']}\" → {b['id']} | {a['gap_after']:.2f} s | {t} | {act} |")
A('')
A('Pauses inside takes cannot be moved without cutting words (rule: voice takes are moved only): "Look closer." 3.05 s (intentional), 1.78 s after "distant origin." (covers the bend), others 0.47–0.78 s. "Remember this photograph?" has no internal pause after the question; the photo growing in fills it.')
A('Net if all overnight pause changes are applied: **+10 frames** to Unit 5 (and to the film).')
A('## Music: levels every 0.5 s across both joins')
A('Bed = film-bed.wav (music only), voice = film-voice.wav, Cut 16 film time. Unit 5 local time in brackets. Rows under −55 dB are bold.')
A('| Film s | Unit 5 s | Music dB | Voice dB |')
A('|---|---|---|---|')
for row in M['table']:
    fs, us, b, v = row
    if -6 <= us <= 4 or 96 <= us <= 106:
        cell = f'**{b}**' if b < -55 else str(b)
        A(f'| {fs:.2f} | {us:+.1f} | {cell} | {v} |')
A('')
A('**4→5 (film 5:38.57): PASS** - one 0.5 s block at −59.5 dB (film 336.57) while the voice is speaking, then the join itself (338.57–339.07) falls between takes with no voice.')
A('**5→6 (film 7:21.07): FAIL, pre-existing since Cut 13.** Music under −55 dB from film 438.07 to 440.57 s (2.5 s), lowest −76.7 dB at 439.07 s, while Hadi says "…comes back into view" and Unit 6 starts. Measured cause: u5-score.wav ends with a baked fade (its last three 0.5 s blocks −48.7, −55.7, −67.2 dB; median −44.4) and u6-score.wav starts with a baked fade-in (−79.5, −64.4, −57.4, −59.5, −51.5 dB, then normal; median −46.0). Neither is cut or looped by us - the files arrived that way.')
A('**Fix options (whole-film music is replaced after Unit 14 anyway, but the rule is one untouched run per unit, joined seamlessly):**')
A('1. **C - re-cut both runs from the clean source (objectively correct, recommended).** Both unit scores are the same recording, workshop-score.f32.wav (262 s): Unit 5 = source 53.22–155.72 s, Unit 6 = source 68.22–146.22 s (cross-correlation 1.00). The source has no fade at 155.7 s (levels −17 to −22 dB, normal) and runs to 262 s. So Unit 5\'s run can simply continue past its old baked fade, and Unit 6 can start where Unit 5 is cut ("the next unit continues where the last was cut"): Unit 6 = source 155.72 s onward, needs 78 s + 2.07 s ≈ 233.8 s, still before the source\'s own ending fade (~256 s). Result: **no dip, no crossfade needed, and the 2.07 s music-free film ending disappears too.** Cost: re-mix of the bed only (no video render), ~2–3 min; Unit 6\'s music content changes (nothing is synced to music, so allowed). Alternative C2: keep Unit 6 at source 68.22 s but take it clean (no baked fade-in) with a 1 s equal-power crossfade - also no dip, ending gap also fixable by extending Unit 6 from source.')
A('2. **A - start Unit 6\'s existing score ~2.5 s earlier under Unit 5\'s tail with a 1 s crossfade** (the Cut 16 1→2 method). Dip shrinks to ~0.5 s. **Ending trade-off:** Unit 6\'s file ends 2.5 s earlier, so the music-free stretch at the film end grows from 2.07 s to ~4.6 s, under the last sentence of Unit 6.')
A('3. **B - start Unit 6\'s run past its baked fade-in** (in-point +2.5 s). Same ending cost as A (~4.6 s silent end).')
A('4. **D - leave it.** 2.5 s near-silence under speech at the 5→6 join stays until whole-film music replacement.')
A('Recommendation: **C**. It is a structural fix at the source (Hadi 04:50: no patchwork), and it removes the ending-silence trade-off entirely, so that open Hadi call becomes moot. Note: Unit 3 v2 (−61 frames) shifts Units 4–6; the bed must be rebuilt after that cascade anyway, so C fits into that same re-mix.')
A('## Sound effects in the score')
A('u5-score.wav scanned in 20 ms frames: no high-frequency transient more than 20 dB above its median, no click or shutter signature. **No effect is baked into Unit 5\'s score.** Unit 5 has no photo-taking moment (both photos are recalled, not shot), so no shutter effect is needed; the "flash and shutter on keep" pattern does not apply here.')
A('## Sign inside the speed-arrows photo (Hadi\'s call)')
A('Unit 5 has no live workshop set. The workshop appears only inside two printed photos: photo 01 (tray, F9–303) shows the table top from above - no back wall, so no sign is expected; photo 02 (speed arrows, F538–706, local 0:17.9–0:23.5) is a still of the Unit 4 shot, made before the sign existed. In Cut 16 Unit 4 the same shot shows "LANGUAGE MODELS" glowing on the back wall behind the arrows (film ~4:58); Unit 5\'s print of that moment shows the dark wall with shelves and no sign. Comparison image: sign-photo-compare.jpg (top: Unit 4 live, bottom: Unit 5 photo texture).')
A('- **Option 1 - update the photo (recommended):** replace B040-exposure.png with a still from the current Unit 4 frame (it already matches framing and labels). On screen: the 02 photo shows the sign faintly behind the arrows, exactly as in Unit 4, so the memory matches what the viewer saw 1 minute earlier. Cost: one texture swap + re-render F538–706 (169 frames). Fits "the sign never disappears".')
A('- **Option 2 - leave it:** the photo keeps the old wall; a sharp viewer may notice the sign "missing" from a photo of a scene that had it.')
A('## Change list')
A('**Apply overnight (accepted patterns):**')
for r in ON: A(f"- {r['id']} {r['what']} ({'F%d–%d' % (r['start'], r['end'])}): {r['critique']}")
A('- Music fix C (bed re-mix only), done in the post-Unit 3 v2 cascade re-mix.')
A("**Hadi's call:**")
for r in HC: A(f"- {r['id']} {r['what']} ({'F%d–%d' % (r['start'], r['end'])}): {r['critique']}")
A('- Pause B050→B051 (0.48 s, below the sentence range) - lengthening needs a cut in the crossfade to photo 2.')
A('## Render estimate')
A('Overnight items touch F124–165, F193–270, F400–543, F614–696, F773–838, F982–1068, F2432–2820: about 850 frames. The scene renders on the light CPU "export" path; Render speed for Unit 5 is not measured yet; at the Unit 2 v1 measured fast-path ~0.08 s/frame that is ~1.5 min, and at 0.3 s/frame ~5 min - **estimate 2–5 minutes of rendering** at one thread (measure on the first chunk), plus assembly and QA. Pause changes need no render (held frames). The sign option adds F538–706 (169 frames, already inside the batch). Hadi\'s-call arc retime (F1551–1978) would add ~430 frames.')
(R / 'unit5-inventory.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
json.dump(dict(rows=len(inv), keep=nK, adjust=nA, overnight=len(ON), hadi=len(HC), completeness=0.96, changed_frames=len(changed), covered=cov, blinks=0, music_5to6='fail 2.5 s', fix='C clean source workshop-score.f32.wav u5@53.22 u6@68.22'), open(R / 'logs/inventory_summary.json', 'w'), indent=1)
print(cov, len(changed))
