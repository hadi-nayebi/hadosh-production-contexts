"""blender -b Picture-02-FINAL.blend -P make_u2_production.py -- OUT.blend
Cut 16 Unit 2 production scene: the locked FINAL picture + packed sound at Cut 16 positions.
Ch1 Unit 2 score: one untouched run, starts local frame -95 (film 42.0 s, 96 frames before Unit 2) with a 1 s
equal-power fade-in that completes before frame 1; ends local 2686 (its natural end).
Ch3 Unit 3 score head: local 2687-2748 (Unit 3's score enters 62 frames before the picture join), gain as film mix.
Ch2 the 13 voice takes, whole, at their FINAL frames (same as Unit 2 FINAL / v1)."""
import bpy, sys, json, math, os, wave
from pathlib import Path
OUT = sys.argv[sys.argv.index('--')+1]
H = Path(os.path.expanduser('~/workspace/projects/section-zero-blender'))
S = H/'unit1-final/work/snd/02'; S3 = H/'unit1-final/work/snd/03'
G = json.load(open(H/'cut16-build/logs/audio_build.json'))['runs']
s = bpy.context.scene
assert (s.frame_start, s.frame_end) == (1, 2748), (s.frame_start, s.frame_end)
assert not bpy.data.sounds
ed = s.sequence_editor_create()
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
def frames(p):
    with wave.open(str(p),'rb') as w: return w.getnframes(), w.getnchannels()
# music: Unit 2 score
n, ch = frames(S/'u2-score.wav'); assert n == 2782*1600 and ch == 2
m = ed.sequences.new_sound('Music · Unit 2 score (one run)', str(S/'u2-score.wav'), 1, -95)
assert (m.frame_final_start, m.frame_final_end) == (-95, 2687), (m.frame_final_start, m.frame_final_end)
m.volume = 1.0
for k in range(31):   # equal-power fade-in over film 42.0-43.0 s = local -95..-65
    m.volume = math.sin(math.pi/2*k/30); m.keyframe_insert('volume', frame=-95+k)
m.color_tag = 'COLOR_05'
# Unit 3 score head
n3, ch3 = frames(S3/'u3-score.wav'); assert ch3 == 2
m3 = ed.sequences.new_sound('Music · Unit 3 score (head, continues in Unit 3)', str(S3/'u3-score.wav'), 3, 2687)
m3.frame_final_end = 2749
assert (m3.frame_final_start, m3.frame_final_end) == (2687, 2749)
m3.volume = G['3']['gain']; m3.color_tag = 'COLOR_05'
# voices
strips = json.load(open(H/'work/cut13/opening/sound/u2-strips.json'))['strips']
for st in strips:
    p = S/(st['id']+'.wav'); nf, c = frames(p); assert c == 1
    first = shift(st['start'])
    a = ed.sequences.new_sound(st['id']+'  /  Voice', str(p), 2, first)
    a.volume = 2**.5; a.sound_offset = -0.5/48000; a['beat_id'] = st['id']; a.color_tag = 'COLOR_03'
    if a.frame_final_end > 2749: a.frame_final_end = 2749
for i, nm in [(1,'Music · Unit 2 score'),(2,'Narration'),(3,'Music · Unit 3 score head')]: ed.channels[i].name = nm
s.render.use_sequencer = True; s.use_audio = True; s.sync_mode = 'AUDIO_SYNC'
s['Edition'] = 'Cut 16 · Unit 2 FINAL (locked by Hadi Dec 23, 2026)'
t = bpy.data.texts.new('CUT 16 SOUND README')
t.write("Unit 2 FINAL, Cut 16. Sound strips are packed.\nCh1: Unit 2 score, ONE untouched run (volume only). It starts at local frame -95 (film 42.0 s), fades in over 1 s (equal power) under Unit 1's own fade, and ends at local 2686 = its natural end.\nCh3: Unit 3's score starts at local 2687, 62 frames before the Unit 3 picture, and continues into Unit 3.\nCh2: the 13 original voice takes, whole, at the FINAL frames.\nNothing is synced to music.\n")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    assert snd.packed_file and snd.packed_file.size > 44, snd.name
    snd.filepath = '//sound/'+Path(bpy.path.abspath(snd.filepath)).name
for f in bpy.data.fonts:
    if f.filepath != '<builtin>': assert f.packed_file, f.name
assert not bpy.data.libraries
for im in bpy.data.images:
    assert im.packed_file or im.source in ('GENERATED','VIEWER') or not im.filepath, im.name
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=False)
print('PACKED', OUT, len(ed.sequences), len(bpy.data.sounds), os.path.getsize(OUT))
