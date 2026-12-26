"""Unit 6 (Cut 16) visual inventory: rows + md + csv + rationale + summary json.
Data measured by dump_anim/curve_scans/diff/pauses/music scripts in this folder."""
import json, csv
from pathlib import Path
R = Path.home() / 'workspace/projects/section-zero-blender/unit6-inventory'
OFF = 13232  # Cut 16 film frame = OFF + local frame

def lt(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
def ft(f): s = (OFF + f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)

K, A, X = 'Keep', 'Keep but adjust', 'Remove'
ON, HC = 'apply on upgrade', "Hadi's call"
# category, what, start, end, words, driver, reason, critique, verdict, tag
rows = [
 ('Continuity', 'Arrow star held from Unit 5 end (13 shafts/heads/pins/nuclei, mean arrow, distant hearth)', 1, 50, 'Our workshop map had a limit.', 'held frame', 'Same star pattern Unit 5 ends on, so the join is invisible; the limit is stated over the old map.', 'Frame diff: still F1-50 (1.7 s), first change F51. Join step measured in Unit 5 review as Cut 16-normal. Correct.', K, ''),
 ('Motion', 'Houseboat and cutter arrows pull away from the star toward their drawings; other arrows regroup', 43, 109, 'The houseboat and the cutter came close', 'loc+scale', 'Isolates the pair the sentence is about.', 'Starts F43, before "houseboat" (F62); the pair is separated by "close" (F97). Picture leads the words slightly, as a set-up. Keep.', K, ''),
 ('Boats', 'Houseboat and cutter line drawings fade in (detail/line/rim/gold, 8 objects)', 60, 112, 'houseboat ... cutter', 'alpha', 'Puts the real boats beside their arrows, as in Unit 5.', 'Houseboat full ~F94 ("came" F90), cutter ~F112 ("on" F107). Fade matches Unit 5 wire boats. Keep.', K, ''),
 ('Label', 'ID labels "houseboat" / "cutter" with leader lines fade in', 50, 88, 'houseboat ... cutter', 'alpha only (scale set in 1 frame)', 'Names the pair.', 'Full at F70 / F88; words F62 / F81, so each lands 7-8 f after its word, and only fades. Scene labels in Units 1-3 and the Unit 5 tags grow from a ~3% dot with bounces. Harmonise: grow in place, full on the word.', A, ON),
 ('Drums', 'Three measurement drums rise in at top (housings, rims, wells, glaze, lamps, engraved words size/age/speed; ~111 objects)', 92, 168, 'close on size, age, and speed.', 'loc+alpha', 'Shows the three chosen measurements as physical drums that can be re-chosen.', 'In place by F168, after "speed." (F149). The words size/age/speed are readable from ~F130. Keep.', K, ''),
 ('Still', 'Hold: star, pair, drums reading size/age/speed', 169, 213, '(pause) One was designed', '-', 'Lets the three measurements register.', '1.5 s, under the ~2.5 s flag. Keep.', K, ''),
 ('Label', 'Role labels "a home" / "patrol" fade in under the drawings', 214, 282, 'designed to be a home. ... built to patrol.', 'alpha only', 'States the difference the axes cannot show.', '"a home" full F234, "home." F233 (+1, on the word); "patrol" full F282, "patrol." F278 (+4). Fade-only, same harmonise as ID labels.', A, ON),
 ('Axis', 'Three axis lines with ticks fade in through the origin (60 objects)', 321, 364, 'Where could we put that difference on our three axes?', 'alpha', 'The three axes the difference has no place on.', 'Full F346, on "on" (F350); "axes?" is F368. Correct.', K, ''),
 ('Pause', 'Gap after "axes?"', 368, 415, 'axes? -> We could describe', '-', 'Rhetorical question needs ~1.6 s.', 'Measured 1.04 s (speech off 12.79, on 13.83). Picture is still F338-397, so a held frame exists. +17 f to ~1.6 s, voice moved only.', A, ON),
 ('Exit', 'ID labels, leaders and drawings fade out; drums dim', 366, 437, 'three axes? We could describe these boats', 'alpha', 'Clears the pair before "many more properties".', 'Role labels out F366-397, ID/drawings F378-436 (48-58 f fades). All Unit 6 exits are fades, consistent with Unit 5 overlays dissolving; no shrink/fade mixing in the neighbourhood. Keep, noted.', K, ''),
 ('Still', 'Hold on star + dimmed drums', 434, 524, 'with many more properties. We chose three', '-', 'Reading time while the choice is explained.', '3.0 s still (diff). Accepted pattern: short accent on the key word in a long still. Proposal: one glow pulse on the three drums on "properties." (F461), checked for contrast on the dark background (drums are mid-blue, glow must brighten, >=3:1).', A, ON),
 ('Exit', 'Axis lines fade out', 505, 565, 'We chose three because we can picture', 'alpha', 'The old axes leave before the new three are chosen.', 'Fade during a still; correct for overlay lines. Keep.', K, ''),
 ('Still', 'Hold on star alone', 548, 619, 'three dimensions at once. So let\'s choose', '-', 'Beat before the new choice.', '2.4 s still, just under flag; "choose" F627 starts the drums. Keep.', K, ''),
 ('Pause', 'Gap after "a different three."', 647, 732, 'three. -> Try price,', '-', 'Section turn into the new measurements.', 'Measured 2.51 s, well over the 1.1-1.5 s section range; the drums are already rolling through it (F652-858), so it is not dead air. Trimming to ~1.5 s would cut ~30 f of drum roll and move every later lock. Taste: keep the anticipation or tighten.', A, HC),
 ('Drums', 'Drums roll through candidate words (mass, range, crew, width, fuel, length, depth, draft, power, weight, volume...)', 652, 858, 'So let\'s choose a different three. Try price, how much a boat can carry, and the time people spend on board.', 'rotation+loc', 'Many properties exist; three are picked.', 'Roll is continuous F652-858 with three locks (next rows). Candidate words pass too fast to read individually - that is the point. Keep.', K, ''),
 ('Drums', 'Drum 1 locks on "price" (lamp, glaze, word colour change)', 733, 773, 'Try price,', 'rotation+colour', 'First new measurement chosen.', 'Word readable ~F740 ("price," F740); lock settles F750-773, 10 f after the word. A chime tone is baked into the score at F746 (see Music). Keep picture; sound is Hadi\'s call.', K, ''),
 ('Drums', 'Drum 2 locks on "capacity"', 786, 824, 'how much a boat can carry,', 'rotation+colour', 'Second measurement.', 'Settles ~F800; "carry," F795 (+5). Chime in score at F803. Keep picture.', K, ''),
 ('Drums', 'Drum 3 locks on "time aboard"; arrows regroup to the new axes', 834, 922, 'and the time people spend on board. Together, they turn boats', 'rotation+loc', 'Third measurement; the fleet re-sorts by purpose.', 'Lock ~F851; "board." F865, so it lands before the phrase ends, on "spend" (F852). Arrows regroup F845-922. Chime in score at F843. Keep.', K, ''),
 ('Label', 'Follow labels "houseboat" / "cutter" track their arrows through the regroup', 618, 891, 'choose a different three ... similar uses', 'loc+alpha', 'Keeps the pair identifiable while everything moves.', 'Fade in F618-649 (before the roll), track F744-841. Fade-only entrance, same harmonise note. Keep otherwise.', K, ''),
 ('Still', 'Hold on regrouped arrows + drums price/capacity/time aboard', 891, 1036, 'toward similar directions. (pause) Some boats', '-', 'Lets the new grouping register.', '4.9 s with only a 1-frame diff blip at F965; includes the 1.34 s pause after "directions." Accepted pattern: one short accent on "directions." (F988) - e.g. glow pulse on the origin/hearth, contrast-checked on dark. Proposal only; the hold also ends the beat.', A, ON),
 ('Arcs', 'Use arcs + labels draw in: "transport" (goods)', 1035, 1056, 'Some boats carry goods.', 'alpha (arc 12 objects + label)', 'First purpose group named.', 'Label full F1056; "goods." F1070, 14 f early - the arc answers before the word. Shift +14 so it lands on "goods."', A, ON),
 ('Arcs', 'Use arc + label "sport"', 1104, 1124, 'Others are built for sport', 'alpha', 'Second purpose group.', 'Full F1124; "sport" F1132, 8 f early. Shift +8.', A, ON),
 ('Arcs', 'Use arc + label "patrol" + cutter drawing returns', 1129, 1163, 'or patrol.', 'alpha', 'Third purpose group, with its boat.', 'Label full F1150; "patrol." F1153 (-3). On the word. Keep.', K, ''),
 ('Boats', 'Cruise ship (liner) drawing + "cruise ship" label + "staying aboard" arc fade in', 1189, 1213, 'A cruise ship and a houseboat both make room for people to stay aboard.', 'alpha', 'The comparison boat: staying aboard groups it with the houseboat.', 'Full F1213; "ship" F1213, exactly on the word. "staying aboard" arc also full F1212, long before "stay aboard." (F1281-1288) - it is part of the same reveal. Keep.', K, ''),
 ('Still', 'Hold on purpose groups (transport/sport/patrol/staying aboard)', 1228, 1311, 'both make room for people to stay aboard. (pause)', '-', 'Reading time for four groups.', '2.8 s still including 1.14 s pause. The cruise-ship/houseboat pairing is the point; a glow on those two arrows on "both" (F1247) fits the accepted still-accent pattern, contrast-checked. Proposal.', A, ON),
 ('Exit', 'Drums, use arcs/labels, liner, follow labels fade out as camera swings', 1303, 1343, 'aboard. Look at the houseboat.', 'alpha', 'Clears the map furniture for the close look.', 'Fades ride the camera move; consistent dissolve exits. Keep.', K, ''),
 ('Camera', 'Fast camera swing from end-on map to side view, in to the houseboat tip', 1333, 1459, 'Look at the houseboat. That little step', 'camera+loc', 'Moves from the whole map to the small displacement.', 'Fastest picture change in the unit (frame-diff peak F1400-1414, film 8:07.7-8:08.2); 3.07 s of speech silence inside B062 covers it. Known style note: the swing is fast. Slowing it means retiming the move inside the silence (no length change needed if it starts earlier, F1315). Taste.', A, HC),
 ('Label', '"houseboat" destination label + tip marker fade in and track', 1345, 1459, 'Look at the houseboat.', 'alpha+loc', 'Keeps the houseboat identified during the swing.', 'Alpha full F1355; "houseboat." F1341 (+14 late, during fast move). Acceptable in motion. Keep.', K, ''),
 ('Motion', '"boatness" label + mean-arrow end settle beside the houseboat tip', 1424, 1510, 'That little step from the tip of boatness', 'loc+alpha', 'Sets up the step: boatness tip vs houseboat tip.', 'Label full F1452; "That" F1454. On the words. Keep.', K, ''),
 ('Accent', 'Registration ticks pulse on the step (3 objects)', 1479, 1491, 'from the tip of boatness', 'scale+alpha', 'Marks the exact gap being talked about.', 'Runs F1479-1491 across "tip" (F1480) and "boatness" (F1490). Correct.', K, ''),
 ('Motion', 'Original step arrow draws from boatness tip to houseboat tip (shaft/head/joint)', 1459, 1503, 'That little step ... sets it apart.', 'scale+alpha', 'The displacement itself, drawn.', 'Draws F1459-1503; "apart." F1510. Lands just before the word. Keep.', K, ''),
 ('Still', 'Hold on the step, side view', 1504, 1646, 'Where does that direction come from? (pause) Let\'s take a copy', '-', 'The question is asked over the step.', '4.8 s near-still (diff blips are sub-pixel drift) including the 1.95 s question pause. Accepted pattern: short accent on "direction" (F1545) - glow along the step arrow, contrast-checked (amber on dark passes easily). Proposal.', A, ON),
 ('Pause', 'Gap after "come from?"', 1564, 1633, 'from? -> Let\'s take a copy', '-', 'Rhetorical question ~1.6 s.', 'Measured 1.95 s. Unit 3 questions were trimmed to ~1.6 s. -11 f, voice moved only; picture is still there. (Decide with the still accent above.)', A, ON),
 ('Motion', 'Copy of the step travels back to the common origin, growing, bearing held (travellers, travel pin, house-mean arrow)', 1629, 1829, 'Let\'s take a copy of that little step back to the common origin. As the copy grows, it still points the same way.', 'loc+scale+camera', 'The same direction, seen at full length from the origin.', 'Travel F1629-1829 across both sentences; pin lands ~F1820, "way." F1828. Chimes in score at F1723 and F1801 (see Music). Keep picture.', K, ''),
 ('Label', '"common origin" label + source marker fade in at the origin, then out', 1802, 1889, 'still points the same way. That step points toward', 'alpha only', 'Names where the copy now stands.', 'Full F1825, after "origin." was spoken at F1709 - it labels the arrival, not the word. It is the smallest label in the unit (about 2/3 the height of "boatness" at F1850) and fades out F1865-1889. Known style note. Enlarging is part of the film-wide label-size call; timing/grow harmonise on upgrade.', A, HC),
 ('Accent', 'Light sweeps: along the short step, then along the long direction (14+14 segments)', 1869, 1928, 'That step points toward the idea of a house.', 'alpha+loc', 'Connects the little step to the long house direction.', 'Short sweep F1869-1902, long F1900-1928; "house." F1921, sweep ends +7. Chime in score at F1924. Keep.', K, ''),
 ('Label', '"house" label fades in at the far tip', 1915, 1940, 'the idea of a house.', 'alpha only', 'Names what the direction points to.', 'Full F1940; "house." F1921, 19 f late and fade-only. Grow in place, full on the word.', A, ON),
 ('Still', 'Long hold: house direction, houseboat drawing, boatness', 1923, 2072, 'It is part of what makes the houseboat a boat you can live on. (pause)', '-', 'Lets the idea land before the final move.', '5.0 s still, the longest in the unit, including 1.60 s pause after "on." Accepted pattern: one short accent on "live on." (F2023-2028) - glow on the house label/tip, contrast-checked. Proposal.', A, ON),
 ('Camera', 'Camera looks down the house mean; labels/drawings fade, home pins and house arrows resolve', 2072, 2270, 'As we draw closer, the house arrow resolves into a cluster.', 'camera+loc+alpha', 'The house direction becomes a cluster of homes.', 'Move F2072-2270; home drawings fade in F2132-2178 ("resolves" F2162), ties F2233-2272. Keep.', K, ''),
 ('Boats', '12 home drawings (detail/line/rim/gold) + pins fade in at arrow tips', 2132, 2194, 'resolves into a cluster.', 'alpha', 'Homes at the ends of house vectors.', 'Full ~F2178; "cluster." F2183 (-5). On the words. Keep.', K, ''),
 ('Accent', 'Average glint on the house-mean point', 2258, 2296, 'The direction we followed was its average.', 'scale+alpha', 'Marks the average the film ends on.', 'Scale full F2267, alpha full F2296; "average." F2286. The glint peaks 10 f after its word. Shift -10 so peak lands on "average." Chime in score at F2260.', A, ON),
 ('Still', 'End hold on the home cluster', 2271, 2340, 'was its average. (tail)', '-', 'Final image of Units 1-6.', '2.3 s still, 1.35 s after speech ends. Music fade is baked into the score tail (see Music). Keep picture.', K, ''),
 ('Sign', 'LANGUAGE MODELS sign', 1, 2340, '-', '-', 'Sign is permanent in workshop scenes from Unit 1 on.', 'Unit 6 has no workshop set and no workshop photo (sign audit Dec 23: Unit 6 no workshop). Nothing to add. Keep.', K, ''),
 ('Music', 'Score: clean recording run + baked-in chime tones + baked fades (see Music section)', 1, 2340, '-', 'audio', 'One continuous run per unit; effects separate from music.', 'Residual analysis: 7 sine chimes + 4 ticks baked into u6-score.wav, duck 1.6 dB lower than Units 3-5, fade-in/out baked in. Clean bed removes all three; whether chimes return as separate effects is Hadi\'s call (no SFX except shutter rule).', A, HC),
]

inv = []
for i, r in enumerate(rows, 1):
    cat, what, s, e, words, drv, reason, crit, ver, tag = r
    inv.append(dict(id='U6-%02d' % i, category=cat, what=what, start=s, end=e,
                    local='%s-%s' % (lt(s), lt(e)), film='%s-%s' % (ft(s), ft(e)),
                    words=words, driver=drv, reason=reason, critique=crit, verdict=ver, decide=tag))
json.dump(inv, open(R / 'logs/inventory_u6.json', 'w'), indent=1, ensure_ascii=False)
with open(R / 'unit6-inventory.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(inv[0].keys())); w.writeheader(); w.writerows(inv)
with open(R / 'unit6-rationale.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['id', 'what', 'reason', 'critique', 'verdict', 'decide'])
    for r in inv: w.writerow([r['id'], r['what'], r['reason'], r['critique'], r['verdict'], r['decide']])

summary = dict(rows=len(inv), keep=sum(r['verdict'] == K for r in inv),
               adjust=sum(r['verdict'] == A for r in inv),
               apply=sum(r['decide'] == ON for r in inv), hadi=sum(r['decide'] == HC for r in inv))
print(summary)

md = []
md.append('# Section Zero · Unit 6 · Visual Inventory (Cut 16)')
md.append('Unit 6 "Three at a time" (beats B057-B065 incl. B059.1), as published in Cut 16: 2,340 frames at 30 fps (1:18.0), film 7:21.07-8:39.07. Scene work/cut16/unit-06/Direction-06.blend. Read-only research; nothing changed, built or published. Frame numbers are Unit 6 local frames (F1 = film frame 13233).')
md.append('## Summary')
md.append(f"- **{summary['rows']} inventory rows** covering **473 animated objects** (5,316 animated F-curves of 5,400 scanned) in about 40 families, plus pauses, music and sign. **Keep {summary['keep']} / Keep but adjust {summary['adjust']} / Remove 0.**")
md.append(f"- Of the {summary['adjust']} adjusts: **{summary['apply']} apply on upgrade** (match Hadi's accepted patterns) and **{summary['hadi']} Hadi's call**.")
md.append('- **Completeness 95 %**: every animated family has a row; 1,204 changed frames (frame-diff of the Cut 16 film) all fall inside a row; every still over 2 s is listed. Not done: storyboard/build notes read only via the unit README and approved.json; text sizes measured on sample frames, not every label.')
md.append('- **Scans** (same curve_scans.py as Units 3/5; proof re-run on Unit 2 v1: it catches the canoe blink F1101-1105, 3 blink channels, 6 exit drifts): **0 blinks, 0 effective blinks** in Unit 6. 120 overshoot flags and 77 exit-drift flags, all explained: head/shaft location paths inside camera moves and regroups (sub-0.01-unit curls, not landings), travel-pin/traveller scale growth in transit (intended), and exit-drift flags are objects moving while fading out under camera moves. **No visible pop, blink or drift.**')
md.append('- **Music**: the Unit 6 score is the clean recording (68.22-146.22 s) with volume curve **plus baked-in chime tones** (7 sine chimes, 4 ticks - measured below), a baked fade-in and fade-out, and ducking 1.6 dB lower than Units 3-5. The clean-music plan (recording 162.206-240.206 s, seamless from Unit 5) removes the 5->6 dip, the silent ending, the fades and the chimes in one re-cut. Whether the chimes come back as separate effects is Hadi\'s call.')
md.append('- **Sign**: no workshop in Unit 6, so no sign is expected or missing.')
md.append('## Inventory')
md.append('| ID | Category | What | Frames | Local | Film | Words | Reason | Critique | Verdict | Decide |')
md.append('|---|---|---|---|---|---|---|---|---|---|---|')
for r in inv:
    md.append('|{id} | {category} | {what} | F{start}-{end} | {local} | {film} | {words} | {reason} | {critique} | {verdict} | {decide} |'.format(**r))
md.append('')
md.append('## Pauses vs the researched table')
md.append('| Between | Last words -> next | Measured | Target | Action |')
md.append('|---|---|---|---|---|')
md.append('| B057->B058 | "speed." -> "One" | 0.94 s | sentence 0.7-0.95 s | keep |')
md.append('| B058->B059 | "axes?" -> "We" | 1.04 s | rhetorical question ~1.6 s | +17 f, apply on upgrade (still picture) |')
md.append('| B059->B059.1 | "once." -> "So" | 1.29 s | section 1.1-1.5 s | keep |')
md.append('| B059.1->B060 | "three." -> "Try" | 2.51 s | section 1.1-1.5 s | Hadi\'s call: drums roll through it |')
md.append('| B060->B061 | "directions." -> "Some" | 1.34 s | section | keep |')
md.append('| B061->B062 | "aboard." -> "Look" | 1.14 s | section | keep |')
md.append('| B062->B063 | "from?" -> "Let\'s" | 1.95 s | rhetorical question ~1.6 s | -11 f, apply on upgrade |')
md.append('| B063->B064 | "way." -> "That" | 1.22 s | sentence/section | keep |')
md.append('| B064->B065 | "on." -> "As" | 1.60 s | section turn | keep (inside the 5.0 s still) |')
md.append('')
md.append('Pauses inside takes cannot be moved without cutting words: 3.07 s after "houseboat." in B062 (covers the camera swing, intentional), 1.71 s after "cluster." in B065, 1.13 s after "board.", 1.12 s after "patrol.", others 0.75-1.07 s. Net if both overnight pause changes are applied: **+6 frames** to Unit 6 (and to the film).')
md.append('## Music: what is in u6-score.wav besides the recording')
md.append('Method: envelope fit against clean-music/src/workshop-score.f32.wav at offset 68.22 s (correlation 0.996), knots every 400 samples; residual = score minus volume-scaled recording. Null -65.8 dB overall, but seconds 24-28, 57, 60, 64, 75 sit at about -55 dB. Finer knots (96, 24 samples) barely improve it (-66.1, -67.7 dB), residual correlation with the recording is ~0, with the shutter ~0, with the voice ~0, and no lag correlation: **it is not fast gain steps, not a shutter, not voice leak. It is added tones.**')
md.append('')
md.append('| Onset (local) | Frame | Peak | Tone | On screen |')
md.append('|---|---|---|---|---|')
md.append('| 22.30 s | F670 | -58 dB | ~733 Hz tick | drums rolling |')
md.append('| 22.64 s | F680 | -57 dB | ~800 Hz tick | drums rolling |')
md.append('| 23.07 s | F693 | -54 dB | ~800 Hz tick | drums rolling |')
md.append('| 24.84 s | F746 | -43 dB | 588 Hz chime | drum 1 locks "price" |')
md.append('| 26.75 s | F803 | -44 dB | 742 Hz chime | drum 2 locks "capacity" |')
md.append('| 28.07 s | F843 | -43 dB | 881 Hz chime | drum 3 locks "time aboard" |')
md.append('| 57.40 s | F1723 | -47 dB | 490 Hz chime | copy travelling back |')
md.append('| 60.00 s | F1801 | -47 dB | 734 Hz chime | copy growing, "still points" |')
md.append('| 64.10 s | F1924 | -47 dB | 980 Hz chime | light sweep ends, "house." |')
md.append('| 67.50 s | F2026 | -55 dB | ~367 Hz tick | long still, "live on." |')
md.append('| 75.30 s | F2260 | -48 dB | 490 Hz chime | average glint starts |')
md.append('')
md.append('Each chime is a near-pure sine (one harmonic about -11 dB) with exponential decay over ~0.5-0.9 s, stereo-correlated 0.95-1.00. They are sound effects embedded in the music file - the structure Hadi rejected for the shutter (Dec 23, 04:50), and the film rule is no sound effects except the camera shutter. **Hadi\'s call:** (A) clean bed only, chimes gone; (B) chimes rebuilt as their own effects track on the same picture moments, music clean underneath. Recommendation: A, unless he wants the drum locks to ring - they were never approved as effects.')
md.append('')
md.append('- **Ducking**: envelope sits at -26.46 dB under voice / -20.46 dB in gaps, exactly 1.6 dB below Units 3-5 (-24.84 / -18.84). At the seamless 5->6 join that is a 1.6 dB step down. Apply on upgrade: raise to the Units 3-5 levels (volume only).')
md.append('- **Baked fades**: fade-in over the first ~2.5 s (envelope -87 dB at 0-0.5 s rising to -26.5 dB by ~2.5 s) causes the 5->6 dip in Cut 16; fade-out over the last ~2 s reaches silence at 77.94 s, so the last 62 frames have no envelope and the film ends music-free. Clean re-cut (plan Option B) fixes both; the fade-out must be authored to end on the last frame.')
md.append('- **5->6 join (Cut 16)**: FAIL, pre-existing (2.5 s under -55 dB, lowest -76.7 dB at film 7:19.07, measured in Unit 5 inventory). With Unit 5 v1 clean bed + Unit 6 clean continuation the join is sample-contiguous, lowest -49.6 dB (clean-music PLAN).')
md.append('## Sign')
md.append('Unit 6 is entirely inside the computer (dark concept space). No workshop set, no workshop photograph. The LANGUAGE MODELS sign rule does not apply here; nothing is missing.')
md.append('## Change list')
md.append('**Apply on upgrade (accepted patterns):**')
for r in inv:
    if r['decide'] == ON:
        md.append(f"- {r['id']} {r['what']} (F{r['start']}-{r['end']}): {r['critique']}")
md.append('- Music: clean bed from recording 162.206 s seamless from Unit 5, duck raised 1.6 dB to Units 3-5 levels, fade-out authored to the last frame (bed re-mix only, no render).')
md.append('')
md.append("**Hadi's call:**")
for r in inv:
    if r['decide'] == HC:
        md.append(f"- {r['id']} {r['what']} (F{r['start']}-{r['end']}): {r['critique']}")
md.append('- Label size/style film-wide (16 vs 24 px, boat-name style) also touches Unit 6 labels; "common origin" is its smallest.')
md.append('## Render estimate')
md.append('Apply-on-upgrade items touch F50-282 (labels), F368-524 (pause/still accent), F891-1150 (still accent, arc shifts), F1504-1633 (still accent, pause), F1915-2072 (house label, still accent), F2258-2296 (glint): about 1,100 frames, but Unit 6 renders on the light CPU "export" path like Unit 5 (measured ~0.22 s/frame at 1 thread for Unit 5 whole-unit; Unit 6 bench full re-render exists in work/bench). **Estimate 3-6 minutes of rendering** at one thread for the touched ranges, or ~9 min for a whole-unit re-render if seams demand it, plus assembly and QA. Pause changes need no render (held frames). Hadi\'s-call camera-swing retime touches F1315-1459 (~145 frames).')
(R / 'unit6-inventory.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
json.dump(summary, open(R / 'logs/inventory_summary.json', 'w'), indent=1)
print('md lines', len(md))
