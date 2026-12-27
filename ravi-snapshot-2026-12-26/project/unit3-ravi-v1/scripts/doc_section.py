"""Build the 'Ravi v1 changes' section (paragraph list) and append it to the Unit 3 Doc in ONE batchUpdate at the end of the body.
Also writes deliver/Unit-03-Ravi-v1-taste-items.md (same taste text)."""
import json, os, subprocess as sp, sys
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-ravi-v1/')
DOC = '1ypbxVs3zEJXfmlUQ57d2WShgp6kas9xApQZqMM0d7hg'
qa = json.load(open(W + 'logs/qa_kit.json'))['rows']
H1, H2, N = 'HEADING_1', 'HEADING_2', 'NORMAL_TEXT'
p = [(H1, 'Ravi v1 changes (built Dec 23, 2026, for Hadi\'s review, not published)'),
     (N, 'Unit 3 · Ravi v1 = Cut 15/16 Unit 3 with the six measured changes below. Narration is word for word; pauses move whole voice takes only; the music is one untouched run. '
         'Times: "local" = time inside Unit 3 v1; "film" = time in the film once Units 1–2 come first (Unit 3 starts at 2:16.8). Frames in brackets are the original Unit 3 frames.'),
     (N, 'Unit 3 is now 4,084 frames (2:16.1), 61 frames (2.03 s) shorter. Units 4–6 move 61 frames earlier.'),
     (N, 'Whole unit re-rendered: the published Unit 3 picture was made before the permanent LANGUAGE MODELS sign, so its base was missing at the top of the frame. v1 is rendered with the current workshop set, matching Unit 2 FINAL.'),
     (H2, 'C1 · Word tags fly from the dictionary'),
     (N, 'Twelve tags now leave the dictionary (left edge), fly a 16-frame arc 80–90 px high, grow from a 3 % dot to full size at the top of the arc, land on their word and bounce three times (23, 10, 4.5 px), like Unit 2 FINAL\'s word cards. Before, they grew in place.'),
     (N, 'GALLEON lands on "galleon" in "Think about the galleon." (local 0:07.3, film 2:24.1). Before, it appeared 0.9 s later on "On our line". YACHT on "yacht?" (0:22.8, film 2:39.6). RUNABOUT on "runabout?" (0:29.6, film 2:46.4). CANOE on "canoe" (0:56.5, film 3:13.3). KAYAK on "kayak." (0:57.2, film 3:14.0).'),
     (N, 'The seven vessel words (coracle, longship, trireme, carrack, hovercraft, houseboat, speedboat) fly one after another during "Let\'s add a few more vessel words." and land at their arrow tips, every 1/3 s, from local 1:23.9 to 1:25.9 (film 3:40.7–3:42.7).'),
     (H2, 'C2 · Exits use the kit 14-frame shrink'),
     (N, 'Nine exit groups that took 16–24 frames now shrink in 14 frames, the same curve as Unit 2 FINAL: Unit 2 props (era ticket, word cards, bookmark) and the ordinal plaques at local 0:02.4 (film 2:19.2), the [8, −5] readout and shelf boats at 0:05.9–0:07.5, the folded era ticket at 0:19.1, the 3D boats at 1:21.4–1:22.7, the houseboat and speedboat at 2:00.9. Accent rings, projections, labels and the photograph keep their own lengths (each consistent inside Unit 3). Every exit in Unit 2 FINAL and Unit 3 is a shrink, so no mixed exits near the join.'),
     (H2, 'C3 · Accent rings land at 100 %'),
     (N, 'On "compare both size and history" (local 0:40.7–0:41.2, film 2:57.5) the rings used to pop to 110 % before settling. They now land at exactly 100 %. The later pulse is kept.'),
     (H2, 'C4 · Projections on "in size and in history"'),
     (N, 'Canoe and kayak size drops now land on "size" (local 1:21.1, film 3:37.9), history drops and the EARLIER pulse peak on "history." (1:21.8, film 3:38.6). Before, they came 19–26 frames early.'),
     (H2, 'C5 · Pauses (voice takes moved whole; still frames removed or held)'),
     (N, '"…move it to show its history?" 1.91 → 1.61 s (local 0:14.0). "…Where would it go?" 2.01 → 1.61 s (0:28.2). "…toward the smaller boats." → "On the line…" 0.44 → 0.81 s (0:35.9). "…better than a single value." 1.84 → 1.51 s (0:54.6). '
         '"…point in similar directions?" 1.87 → 1.60 s (1:47.1). "…move faster?" 2.12 → 1.59 s (1:55.0). "…Can you find it?" 2.17 → 1.60 s (2:14.2). Net −61 frames. Every cut point was proven pixel-still in the picture.'),
     (H2, 'C6 · Sound'),
     (N, 'Unit 3 sound built with the kit: the Unit 3 score is one unbroken run, sample-exact, volume only, entering where Unit 2\'s ends (as in Cut 16). Unit 3 v1: −14.5 LUFS, true peak −1.7 dBTP. Stitch Unit 2 FINAL → Unit 3 v1 → Unit 4: music never drops at either join (lowest bed −47 dB, 0 s below −55 dB under voice).'),
     (H2, 'QA (kit checklist)')]
for r in qa: p.append((N, '%s: %s. %s' % (r[0], r[1].upper(), r[2])))
TASTE = [
 ('1 · Motion during the end-of-unit still', 'Local 2:08.3–2:16.1 (film 4:25.1–4:32.9). Words: "So speed needs its own direction, perpendicular to both. Can you find it?" then "You guessed it again."',
  'Now: the picture holds still for about 7.8 s (8.4 s before the pause trim); nothing moves.',
  'Option A, keep it still: the question gets the viewer\'s full attention. Option B, a faint shimmer runs along the speedboat\'s arrow on "perpendicular" (local 2:11.0, film 4:27.8), about half a second, then still again.',
  'Recommend B: the storyboard asked for it, and it marks the key word without answering the question.'),
 ('2 · A small accent on "direction"', 'Local 0:47.9–0:54.6 (film 3:04.7–3:11.4). Words: "Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value."',
  'Now: the longest still with speech in Unit 3, about 6.7 s; nothing moves.',
  'Option A, keep it still. Option B, on "direction" (local 0:50.2, film 3:07.0) the galleon\'s arrow glows once (about 12 frames), then settles.',
  'Recommend B: one small accent on the word the whole unit is about.'),
 ('3 · Arrowhead colours on "Yet both are boats"', 'Local 1:36.2–1:37.2 (film 3:53.0–3:54.0). Words: "Their arrows point almost opposite ways. Yet both are boats."',
  'Now: canoe and hovercraft arrows hold still in their own colours; the picture does not change on "Yet both are boats".',
  'Option A, keep it. Option B, on "both" (local 1:36.4) both arrowheads take one matching colour for the rest of the line.',
  'Recommend B: it shows "both are boats" with the picture, not only with words.'),
 ('4 · Photo-flash timing', 'Local 1:38.3 (film 3:55.1). Words: "Let\'s keep that picture for later."',
  'Now: the viewfinder flash and shutter (two cream frames plus the shutter sound) fire 14 frames before "Let\'s" and 32 frames before "picture".',
  'Option A, keep it before the line, so the snap comes first and the sentence explains it. Option B, move flash and shutter sound together onto "keep" (local 1:39.0, film 3:55.8).',
  'Recommend B: the snap then happens on the word that asks for it.'),
 ('5 · [6, 2] digits from the CRT', 'Local 2:01.8 (film 4:18.6), in the pause before "Slide the speedboat across the tray."',
  'Now: the readout [6, 2] grows in place under the speedboat.',
  'Option A, keep it in place. Option B, the digits pop out of the CRT (right edge) and fly a 16-frame arc to the readout, like Unit 1\'s numbers.',
  'Recommend B only if you want numbers always to come from the CRT; it needs a clear path past the tray rim. Otherwise keep it.'),
 ('6 · Label size', 'Whole unit; measured at local 1:39.3.',
  'Now: word tags have capitals about 16 px tall at 720p; "smaller" on the axis about 8–10 px; readout digits about 14 px. The kit\'s phone rule asks for 24 px.',
  'Option A, keep the current size (same as Units 1–2). Option B, raise tags to about 24 px capitals across Units 2–6 together, so nothing changes size between units.',
  'Recommend A for now, and decide B once for the whole film, because changing one unit alone would break the match with Unit 2 FINAL.')]
p.append((H2, 'Your calls (taste items, not applied)'))
md = ['# Unit 3 · Ravi v1 — taste items for Hadi (not applied)', '']
for t, when, now, opts, rec in TASTE:
    p += [(N, t), (N, 'When: ' + when), (N, now), (N, opts), (N, rec)]
    md += ['## ' + t, '', '- When: ' + when, '- ' + now, '- ' + opts, '- ' + rec, '']
open(W + 'deliver/Unit-03-Ravi-v1-taste-items.md', 'w').write('\n'.join(md))
json.dump(p, open(W + 'logs/doc_section.json', 'w'), indent=1, ensure_ascii=False)
if '--send' not in sys.argv: print(len(p), 'paragraphs (dry run)'); sys.exit()
doc = json.loads(sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'get', '--params', json.dumps({'documentId': DOC})], stdout=sp.PIPE, check=True).stdout)
txt = ''.join(e['textRun']['content'] for b in doc['body']['content'] if 'paragraph' in b for e in b['paragraph']['elements'] if 'textRun' in e)
if 'Ravi v1 changes (built' in txt: print('already present; not appended'); sys.exit()
end = doc['body']['content'][-1]['endIndex'] - 1
u16 = lambda s: len(s.encode('utf-16-le')) // 2
reqs, idx, full = [], end, ''
spans = []
for st, t in p:
    t = t + '\n'; spans.append((st, idx, idx + u16(t))); full += t; idx += u16(t)
reqs.append({'insertText': {'location': {'index': end}, 'text': '\n' + full}})
spans = [(st, a + 1, b + 1) for st, a, b in spans]
for st, a, b in spans:
    reqs.append({'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b}, 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}})
body = {'writeControl': {'requiredRevisionId': doc['revisionId']}, 'requests': reqs}
r = sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'batchUpdate', '--params', json.dumps({'documentId': DOC}), '--json', json.dumps(body, ensure_ascii=False)], stdout=sp.PIPE, stderr=sp.PIPE)
open(W + 'logs/doc_append.out', 'w').write(r.stdout.decode()[:3000] + r.stderr.decode()[:3000]); print('rc', r.returncode, r.stderr.decode()[:300])
