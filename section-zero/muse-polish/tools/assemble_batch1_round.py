"""One-off builder for the batch-1 edit round (writes JSON only; no pixels).
Input: _bounce.json (tidied + bounce), set.json (Blender export), story.json (story layer draft).
Output: section-zero-b001-005.json (final)."""
import json, sys, hashlib, os, copy
SC = os.path.expanduser('~/workspace/section-zero/polish/push/section-zero/muse-polish/system/scenes/')
s = json.load(open(os.path.expanduser('~/workspace/section-zero/polish/scratch-b1/scenes_intermediate/_bounce.json')))
setd = json.load(open(os.path.expanduser('~/workspace/section-zero/polish/scratch-b1/set.json')))
story = json.load(open(os.path.expanduser('~/workspace/section-zero/polish/story/section-zero.story.json')))

def sha(p):
    return hashlib.sha256(open(SC + p, 'rb').read()).hexdigest()

# ---- assets ----
A = s['assets']
for k in ('arrow-head', 'centered-workshop'):
    A.pop(k, None)
A['room'] = {'src': 'assets/opening/muse/set/room.webp', 'sha256': sha('assets/opening/muse/set/room.webp')}
A['table'] = {'src': 'assets/opening/muse/set/table.webp', 'sha256': sha('assets/opening/muse/set/table.webp')}
A['curl-arrow'] = {'src': 'assets/opening/muse/curl-arrow-atlas.webp', 'sha256': sha('assets/opening/muse/curl-arrow-atlas.webp')}

# ---- root layers ----
root = s['root']
old = {p['id']: p for p in root['children']}
NAMES = {'element-computer': 'computer', 'element-crt-text': 'crt-text', 'element-crt-light': 'crt-light',
         'element-book': 'book', 'element-words': 'words', 'element-numbers': 'numbers', 'element-english': 'english',
         'element-count': 'count', 'element-arrow': 'arrow', 'element-writing': 'writing'}
CHILD = {'words': 'words-label', 'numbers': 'numbers-label', 'english': 'english-label', 'numbers-dot': 'numbers-dot-window',
         'numbers-dot-2': 'numbers-dot', 'english-shadow-silhouette-2': 'english-shadow-held',
         'numbers-shadow-2': 'count-shadow', 'numbers-shadow-silhouette-2': 'count-shadow-silhouette', 'numbers-2': 'count-label',
         'numbers-dot-3': 'count-dot-window', 'numbers-dot-4': 'count-dot',
         'crt-bezel-spill': 'flash1-bezel-spill-window', 'crt-bezel-spill-2': 'flash1-bezel-spill',
         'crt-glow': 'flash1-glow-window', 'crt-glow-2': 'flash1-glow', 'crt-glare': 'flash1-glare-window', 'crt-glare-2': 'flash1-glare',
         'crt-bezel-spill-3': 'flash2-bezel-spill-window', 'crt-bezel-spill-4': 'flash2-bezel-spill',
         'crt-glow-3': 'flash2-glow-window', 'crt-glow-4': 'flash2-glow', 'crt-glare-3': 'flash2-glare-window', 'crt-glare-4': 'flash2-glare',
         'dictionary-2': 'dictionary-open'}
def ren(n):
    if n.get('id') in CHILD:
        n['id'] = CHILD[n['id']]
    for c in n.get('children', []):
        ren(c)

layers = [
    {'id': 'room', 'why': 'Back plate: walls, windows, shelves and floor, with no work table (clean plate). Never moves in this batch.',
     'type': 'image', 'asset': 'room', 'box': [0, 0, 1280, 720]},
    {'id': 'table', 'why': 'The big work table as its own prop, so it can later move or parallax by JSON alone. x/y/scale here move it.',
     'type': 'group', 'tracks': {'x': 0, 'y': 0, 'scale': 1}, 'origin': [0, 0],
     'children': [{'id': 'table-cutout', 'type': 'image', 'asset': 'table', 'box': [0, 0, 1280, 720]}]},
]
for k, new in NAMES.items():
    p = old[k]
    p['id'] = new
    for c in p.get('children', []):
        ren(c)
    if new == 'arrow':
        p['why'] = 'Curl arrow from WORDS to "1, 2, 3...": one Blender-rendered asset; the JSON only picks its growth pose over time.'
        p['children'] = [{
            'id': 'curl-arrow', 'type': 'atlas', 'asset': 'curl-arrow', 'time': [9.6, 11.6],
            'box': [470, 415, 150, 195], 'grid': [8, 4],
            'tracks': {
                'pose': [[9.6, 0], [9.8, 7.75, 'linear'], [9.933, 13.95, 'linear'], [10.067, 19.22, 'linear'],
                         [10.2, 24.18, 'linear'], [10.4, 31, 'smooth']],
                'opacity': [[11.0, 1], [11.5, 0]]}}]
    layers.append(p)
root['children'] = layers
root['id'] = 'film'

# ---- cues for bounces already set; signals already set ----
# ---- story layer ----
beats_full = copy.deepcopy(story['beats'])
LAYERS_B = {
    'B001': [
        {'layer': 'room', 'why': 'establish the workshop; static wide (U01 camera rule)'},
        {'layer': 'table', 'why': 'the stage every prop lands on'},
        {'layer': 'computer', 'why': 'motif M03 set-up: the machine that will hold the numbers'},
        {'layer': 'crt-text', 'why': 'LLM appears on the screen as "language model" is spoken'},
        {'layer': 'crt-light', 'why': 'screen flash ties the word "language model" to the CRT'},
        {'layer': 'book', 'why': 'motif M02 set-up: the dictionary = all the words'},
        {'layer': 'words', 'why': 'WORDS rises out of the book and lands with a physical bounce (U01 motion rule)', 'signal': 'words-bounce', 'entrance': True},
        {'layer': 'numbers', 'why': 'NUMBERS comes out of the computer and bounces to rest (U01 motion rule)', 'signal': 'numbers-bounce', 'entrance': True}],
    'B002': [
        {'layer': 'book', 'why': 'pages turn: "every word in English"'},
        {'layer': 'english', 'why': 'ENGLISH rises out of the book and bounces to rest (U01 motion rule)', 'signal': 'english-bounce', 'entrance': True},
        {'layer': 'numbers', 'why': 'NUMBERS leaves to make room'}],
    'B003': [
        {'layer': 'count', 'why': '"1, 2, 3..." comes out of the computer and bounces to rest (U01 motion rule)', 'signal': 'count-bounce', 'entrance': True},
        {'layer': 'arrow', 'why': 'motif M04: the curl arrow carries WORDS into numbers'},
        {'layer': 'english', 'why': 'ENGLISH leaves; WORDS stays as the subject'},
        {'layer': 'crt-light', 'why': 'second screen flash on "a computer could understand"'}],
    'B004': [{'layer': 'writing', 'why': 'card and pencil arrive: "Where would you begin?" invites the viewer to try'}],
    'B005': [{'layer': 'writing', 'why': 'the pencil route forks: "where that idea runs into trouble"'}],
}
AUDIO_B = {'B001': ['voice-01', 'sfx-words', 'sfx-numbers', 'sfx-meaning-1', 'score-bed'], 'B002': ['voice-02', 'sfx-english', 'score-bed'],
           'B003': ['voice-03', 'sfx-meaning-2', 'score-bed'], 'B004': ['voice-04', 'score-bed'], 'B005': ['voice-05', 'score-bed']}
for b in beats_full:
    if b['id'] in LAYERS_B:
        b['visual']['layers'] = LAYERS_B[b['id']]
        b['audio']['clips'] = AUDIO_B[b['id']]
units = copy.deepcopy(story['units'])
for u in units:
    if u['id'] == 'U01':
        u['theme_rules']['entrance_rule'] = {
            'applies_to': 'every word prop that comes out of the book or the computer',
            'signal_type': 'bounce', 'min_hops': 1, 'max_hops': 2,
            'why': 'Hadi 2026-12-09: "bounce like one or two times... then resting, in a natural way"; physical, not cartoonish'}
        u['draft'] = 'needs Hadi (purpose/theme wording); entrance_rule is Hadi\'s instruction of 2026-12-09'

readme = [
    'Section Zero, Beats 001-005 (0:00.000-0:20.300). This one file is the directorial/editorial layer: every decision about the video lives here.',
    'How to read it, from the top down (higher levels give the reasons for the lower ones):',
    '  objective  - what the whole video must achieve, for whom, core idea, tone.',
    '  story      - the arc, and motifs: things set up early and paid off later (setups -> payoffs, by beat).',
    '  units      - chapters (opening, tabletop, camera lift, inside the computer, language space, text calculator...): purpose, how each serves the objective, beat range, and theme rules (e.g. U01 motion style: bouncy, physical).',
    '  beats      - the atomic unit, B001-B107 for the whole film. Each beat weaves three strands: written (narration + on-screen text), visual (notes + the layers it uses, each with a why), audio (voice, music, sfx). Only B001-B005 have layers in this file.',
    'Anything marked "draft: needs Hadi" was inferred by Muse and waits for Hadi.',
    'Rendering sections (the only part the HTML player reads; it ignores everything above):',
    '  set     - the Blender set this shot was built on (camera, tabletop plane, lights), exported by tools/blender/export_set.py. Reference for perspective; the player does not read .blend files.',
    '  assets  - every image, video and sound, by id -> file under assets/ (sha256 pins the exact file).',
    '  cues    - named moments in seconds (e.g. words-land). Times anywhere can use a cue name.',
    '  signals - reusable motion curves, e.g. a bounce (height of first hop, how much each next hop shrinks, gravity). Tracks add them on top of their base keys.',
    '  tracks  - shared animation curves used by several layers.',
    '  audio   - each voice line, sound effect and the music bed, with its start/end time and gain.',
    '  grade   - the colour grade over the whole picture.',
    '  root    - the layers, painted back to front: room -> table -> computer -> crt-text -> crt-light -> book -> words -> numbers -> english -> count -> arrow -> writing. Each layer holds its whole 0-20.3 s timeline.',
    'Track keys are [time, value, ease]; ease names how the motion ARRIVES at that key: smooth (default), linear, hold.',
    'Edit rule: every change is made either here (JSON) or by re-rendering an asset. Nothing about this video lives in the HTML.',
]

out = {'_readme': readme, 'format': s['format'], 'fps': s['fps'], 'size': s['size'], 'duration': s['duration'],
       'background': s['background'], 'title': s['title'],
       'objective': story['objective'], 'story': story['story'], 'units': units, 'beats': beats_full,
       'provenance': s['provenance'] + ' Edit round 2026-12-09: tidied to one entry per prop (tools/tidy_scene.py), bounce signals, Blender curl arrow, room/table split (tools/make_room_table.py).',
       'set': setd, 'grade': s.get('grade'), 'assets': A, 'cues': s['cues'], 'signals': s['signals'],
       'tracks': s.get('tracks', {}), 'audio': s['audio'], 'root': root}
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/push/section-zero/muse-polish/tools'))
import tidy_scene
open(SC + 'section-zero-b001-005.json', 'w').write(tidy_scene.dumps(tidy_scene.rnd(out)) + '\n')
print('ok')
