"""Timing: the researched pause table and ONE remap used for picture AND voice (they always move together).

Pause targets: unit1-ravi-v4/pause-research.md (Doukhan 2012, Bailly & Gouvernayre 2012, Fant 1989, Rowe 1986),
with Hadi's override after a rhetorical question (about 1.6 s, Dec 22 2026).
Pauses are made by moving whole voice takes; music is never edited to make room.
"""
FPS = 30
PAUSE_TABLE = {               # seconds (min, max) between the end of one take and the start of the next
    'clause':   (0.25, 0.40),
    'sentence': (0.70, 0.95),
    'idea':     (1.10, 1.50),  # paragraph / idea shift
    'section':  (1.10, 1.50),
    'question': (1.50, 1.70),  # rhetorical question; Hadi: ~1.6 s, not the 3 s classroom wait time
}

def target(kind):
    a, b = PAUSE_TABLE[kind]; return (a + b) / 2

def in_range(kind, seconds, tol=0.0):
    a, b = PAUSE_TABLE[kind]; return a - tol <= seconds <= b + tol

def frames_needed(kind, current_s):
    """Whole frames to add (+) or remove (-) to bring a gap to the middle of its range; 0 if already in range."""
    if in_range(kind, current_s): return 0
    return round((target(kind) - current_s) * FPS)

def remap_fn(pauses):
    """pauses: list of (after_frame, delta_frames). Returns f -> new frame. Same list goes to audio.build_unit_audio."""
    pauses = sorted(pauses)
    def W(f):
        return f + sum(d for p, d in pauses if f > p)
    return W

def shift_scene(scene, pauses):
    """Move every keyframe (with handles), marker and frame custom-prop by the remap; extend frame_end.
    Same idea as Unit 1 apply_v5 pauses() / Unit 2 apply_u2v1 remap(); call with insertion points inside stills."""
    import bpy
    W = remap_fn(pauses)
    for act in bpy.data.actions:
        for c in act.fcurves:
            for k in c.keyframe_points:
                x = k.co.x; d = W(x) - x
                k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
            c.update()
    for m in scene.timeline_markers:
        m.frame = W(m.frame)
    for o in scene.objects:
        for prop in ('arrival_frame', 'launch_frame'):
            if prop in o: o[prop] = W(int(o[prop]))
        if 'contact_frames' in o: o['contact_frames'] = [W(int(f)) for f in o['contact_frames']]
    scene.frame_end = W(scene.frame_end) if pauses else scene.frame_end
    return scene.frame_end
