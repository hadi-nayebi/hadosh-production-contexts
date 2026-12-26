"""Append 'Ravi v2 changes' to the Unit 3 Doc in ONE batchUpdate at the end of the body (same method as v1)."""
import json, subprocess as sp, sys, os
DOC = '1ypbxVs3zEJXfmlUQ57d2WShgp6kas9xApQZqMM0d7hg'; H1, H2, N = 'HEADING_1', 'HEADING_2', 'NORMAL_TEXT'
p = [(H1, 'Ravi v2 changes (built Dec 23, 2026, for Hadi\'s review, not published)'),
 (N, 'Unit 3 · Ravi v2 = Ravi v1 plus your approved items 1–5 (Dec 23, 04:30) and the clean-music sound. Still 4,084 frames (2:16.1); nothing else moves. "Local" = time inside Unit 3; "film" = time in the film (Unit 3 starts at 2:16.8).'),
 (H2, 'Galleon arrow glows on "direction"'),
 (N, 'Local 0:50.2 (film 3:07.0), "…two numbers start to point in a direction." The galleon arrow glows amber once (12 frames: up, peak, hold, back), through its own material, the same glow-up-and-back as Unit 2.'),
 (H2, 'Matching arrowheads on "both"'),
 (N, 'Local 1:36.4 (film 3:53.2), "Yet both are boats." The canoe and hovercraft arrowheads ramp to one honey colour over 10 frames (Unit 2\'s colour ramp), then return to neutral with the existing return.'),
 (H2, 'Photo flash and shutter on "keep"'),
 (N, 'Local 1:39.0 (film 3:55.8), "Let\'s keep that picture for later." The whole photo moment moved 14 frames later as one block: the flash peaks on "keep". The packed photo is still the last clear frame before the shutter.'),
 (H2, 'Shimmer on "perpendicular"'),
 (N, 'Local 2:11.0 (film 4:27.8), "So speed needs its own direction, perpendicular to both." A cream band (#FFD694) runs tail to head along the speedboat arrow, about half a second, like Unit 1\'s numeral glint.'),
 (H2, 'Sound: clean music, shutter as its own sound'),
 (N, 'The old Unit 3 music file had the camera shutter mixed into it, and (since Cut 13) a hidden loop jump inside the unit at about local 1:41, because the recording is only 4:22 long. Both are gone. The music is now one continuous run of the clean recording (workshop-score, from 0:42.5), with Unit 3\'s own volume curve, so it ducks under the voice exactly as before. It enters with a 1-second crossfade from Unit 2\'s music in Unit 3\'s first second; the in-point was chosen by measuring which part of the recording sounds most like the music it takes over from.'),
 (N, 'The shutter is the original clean shutter sample at its original level, as its own sound, placed on the moved flash with the same flash-to-sound timing as Cut 13 (audible 5.7 frames after the flash starts, on "keep"). It can be moved freely without touching the music.'),
 (H2, 'QA'),
 (N, 'Picture: only the four intended moments changed (pixel check against v1); no shift; no blink elsewhere. Sound: shutter on the flash within 1 frame; nothing left at the old wrong spot; music = recording × volume curve to 1 LSB on every sample; −14.5 LUFS, true peak −1.8 dBTP; voice identical to v1; music never below −55 dB for 1 s or more; joins 2→3 and 3→4 pass.'),
 (H2, 'Still your calls'),
 (N, 'Label size and boat-name style: one test frame shows Oswald 16 px, Oswald 24 px and Unit 2\'s lowercase Lora side by side (label-three-styles-one-frame-v2.png). Not applied to the unit.')]
if '--send' not in sys.argv: print(len(p), 'paragraphs (dry run)'); sys.exit()
doc = json.loads(sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'get', '--params', json.dumps({'documentId': DOC})], stdout=sp.PIPE, check=True).stdout)
txt = ''.join(e['textRun']['content'] for b in doc['body']['content'] if 'paragraph' in b for e in b['paragraph']['elements'] if 'textRun' in e)
if 'Ravi v2 changes (built' in txt: print('already present; not appended'); sys.exit()
end = doc['body']['content'][-1]['endIndex'] - 1; u16 = lambda s: len(s.encode('utf-16-le')) // 2
full, idx, spans = '', end, []
for st, t in p:
    t += '\n'; spans.append((st, idx + 1, idx + 1 + u16(t))); full += t; idx += u16(t)
reqs = [{'insertText': {'location': {'index': end}, 'text': '\n' + full}}] + [{'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b}, 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}} for st, a, b in spans]
body = {'writeControl': {'requiredRevisionId': doc['revisionId']}, 'requests': reqs}
r = sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'batchUpdate', '--params', json.dumps({'documentId': DOC}), '--json', json.dumps(body, ensure_ascii=False)], stdout=sp.PIPE, stderr=sp.PIPE)
print('rc', r.returncode, r.stderr.decode()[:300])
