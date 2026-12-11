# J0057 wording-review-in-context: block spec (story order). Data only.
import json, os
J = '/home/hatch/workspace/section-zero/polish/plans/jobs/J0057-wording-context'
SZ = '/home/hatch/workspace/section-zero'
CD = SZ + '/assets-intake/codex-delivery-2026-12-10'
HQ = SZ + '/polish/plans/jobs/J0045-hq-takes'
PH = SZ + '/polish/plans/jobs/J0048-voice-placeholder'
ORDER = {r['id']: r for r in json.load(open(J + '/order.json'))}
BEATS = {b['id']: b for b in json.load(open(J + '/doc_beats.json'))}

def tc(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"

def T(i):  # cut start of beat
    return tc(BEATS[i]['s'])

CLONE = 'clone'; PLACE = 'place'
def ph(b): return PH + f'/wav/{b}_voice.wav'
def new(b, src, audio, text=None, pre=None):
    return dict(t='new', beat=b, src=src, audio=audio if isinstance(audio, list) else [audio],
                text=text or ORDER[b]['new'], pre=pre)
def m(a, z, labels, end=None):  # master clip beats a..z, labels {beat: CTX|BEFORE|REMOVED|SAME}
    return dict(t='master', a=a, z=z, labels=labels, end=end)
def intro(text): return dict(t='intro', text=text)
def cue(text, kind='cue'): return dict(t='cue', text=text, kind=kind)
def nothing(): return dict(t='nothing', text='A new line goes here. Nothing was said here before.')
def reason(text, beats): return dict(t='reason', text=text, beats=beats)

CUE_CLONE = 'Now the new version, in your cloned voice.'
CUE_PLACE = 'Now the new version. A placeholder in my voice, for the wording only.'
BACK = 'Back to the cut.'

B055B = ("This middle arrow is their average. In concept space, it stands for what "
         "these boats share. We'll call it boatness, a word you rarely hear.")

BLOCKS = [
 dict(name='Start', beats='', cut='', segs=[
   intro('Wording review, in context. Seventeen changes, in story order. '
         'Each one plays the cut before it, then the new version, then the cut after it.')]),
 dict(name='B007 Google line', beats='B007', cut=T('B007'), segs=[
   intro(f'Change one is now no change. At about {T("B007")}, the Google line stays as the cut, as you asked.'),
   m('B004', 'B009', {'B007': 'SAME'})]),
 dict(name='B015 twice yacht', beats='B015', cut=T('B015'), segs=[
   intro(f'Change two. At about {T("B015")}, after the two labels get swapped. Only the second sentence changes.'),
   m('B013', 'B015', {'B015': 'BEFORE'}),
   cue('Now the new second sentence, in your cloned voice.'),
   new('B015', CLONE, HQ + '/B015-02_voice.wav', text='That twice belongs to the numbers, not to the words.',
       pre='First sentence stays: "We could give anything twice yacht\u2019s number by putting its name over eight."'),
   cue(BACK), m('B016', 'B016', {})]),
 dict(name='B027 arrows', beats='B027', cut=T('B027'), segs=[
   intro(f'Change three. At about {T("B027")}, when we draw the arrows on the plane.'),
   m('B025', 'B027', {'B027': 'BEFORE'}),
   cue(CUE_CLONE), new('B027', CLONE, HQ + '/B027_voice.wav')]),
 dict(name='B030 directions', beats='B030', cut=T('B030'), segs=[
   intro(f'Back to the cut. The next change is close, at about {T("B030")}: one number versus directions.'),
   m('B028', 'B030', {'B030': 'BEFORE'}),
   cue(CUE_CLONE), new('B030', CLONE, HQ + '/B030_voice.wav')]),
 dict(name='B032-B033 re-recorded', beats='B032\u2013B033', cut=T('B032'), segs=[
   intro(f'Back to the cut. At about {T("B032")}, canoe and hovercraft. Same words, new clean recording.'),
   m('B031', 'B033', {'B032': 'BEFORE', 'B033': 'BEFORE'}),
   cue('Now the same words, recorded clean, in your cloned voice.'),
   new('B032', CLONE, [CD + f'/B032-0{i}_voice.wav' for i in range(1, 6)] + [CD + '/B033-01_voice.wav'],
       text=ORDER['B032']['old'] + ' Keep that picture for later.'),
   cue(BACK), m('B034', 'B034', {})]),
 dict(name='B055 boatness born', beats='B055', cut=T('B055'), segs=[
   intro(f'Change six. At about {T("B055")}, right after the boats get averaged. Two options.'),
   m('B053', 'B055', {'B055': 'BEFORE'}),
   cue('Option A. A placeholder in my voice.'), new('B055', PLACE, ph('B055')),
   cue('Option B, without the word here.'), new('B055', PLACE, PH + '/alt/B055_B_voice.wav', text=B055B),
   cue(BACK), m('B056', 'B056', {})]),
 dict(name='B075a new line', beats='B075a', cut=tc(BEATS['B075']['e']), segs=[
   intro(f'Change seven. At about {tc(BEATS["B075"]["e"])}, after the other boats give their steps. A new line.'),
   m('B074', 'B075', {}), nothing(), new('B075a', PLACE, ph('B075a')),
   cue(BACK), m('B076', 'B076', {})]),
 dict(name='B079a new line', beats='B079a', cut=tc(BEATS['B079']['e']), segs=[
   intro(f'Change eight. At about {tc(BEATS["B079"]["e"])}, right after "this is our concept space". A new line.'),
   m('B078', 'B079', {}), nothing(), new('B079a', PLACE, ph('B079a'))]),
 dict(name='B082a-d new lines', beats='B082a\u2013d', cut=tc(BEATS['B082']['e']), segs=[
   intro('Back to the cut. These three lines keep their words. Then come four new lines.'),
   m('B080', 'B082', {'B080': 'SAME', 'B081': 'SAME', 'B082': 'SAME'}), nothing(),
   cue('Four new lines. A placeholder in my voice.'),
   new('B082a', PLACE, ph('B082a')), new('B082b', PLACE, ph('B082b')),
   new('B082c', PLACE, ph('B082c')), new('B082d', PLACE, ph('B082d'))]),
 dict(name='B086 shortened + B086a-e', beats='B086, B086a\u2013e', cut=T('B086'), segs=[
   intro(f'Back to the cut, the boat and barco part. The last line, at about {T("B086")}, gets shorter.'),
   m('B083', 'B086', {'B086': 'BEFORE'}),
   cue('Now the shorter version. Same recording, last sentence removed.'),
   dict(t='new', beat='B086', src='short', audio=None, text=ORDER['B086']['new'], pre=None,
        master=(557.9, 561.55)),
   cue('Then five new lines. A placeholder in my voice.'),
   new('B086a', PLACE, ph('B086a')), new('B086b', PLACE, ph('B086b')), new('B086c', PLACE, ph('B086c')),
   new('B086d', PLACE, ph('B086d')), new('B086e', PLACE, ph('B086e'))]),
 dict(name='B090-B091 removed + B092a-b', beats='B090\u2013B091, B092a\u2013b', cut=T('B090'), segs=[
   intro(f'Back to the cut. Three lines keep their words. Then two lines, at about {T("B090")}, are removed.'),
   m('B087', 'B091', {'B087': 'SAME', 'B088': 'SAME', 'B089': 'SAME', 'B090': 'REMOVED', 'B091': 'REMOVED'}),
   reason('Those two lines are removed. The token idea moves into the boatness ride, later.', 'B090\u2013B091'),
   cue(BACK), m('B092', 'B092', {}), nothing(),
   cue('Two new lines. A placeholder in my voice.'),
   new('B092a', PLACE, ph('B092a')), new('B092b', PLACE, ph('B092b'))]),
 dict(name='B094 reword + B094a-d', beats='B094, B094a\u2013d', cut=T('B094'), segs=[
   intro(f'Back to the cut. At about {T("B094")}, the text calculator line gets reworded.'),
   m('B093', 'B094', {'B094': 'BEFORE'}),
   cue(CUE_PLACE), new('B094', PLACE, ph('B094')),
   cue('Then four new lines.'),
   new('B094a', PLACE, ph('B094a')), new('B094b', PLACE, ph('B094b')),
   new('B094c', PLACE, ph('B094c')), new('B094d', PLACE, ph('B094d'))]),
 dict(name='B094e-j boatness ride', beats='B094e\u2013j', cut=tc(BEATS['B094']['e']), segs=[
   intro('Change thirteen, straight after: the boatness ride. Six new lines, placeholder in my voice.'),
   new('B094e', PLACE, ph('B094e')), new('B094f', PLACE, ph('B094f')), new('B094g', PLACE, ph('B094g')),
   new('B094h', PLACE, ph('B094h')), new('B094i', PLACE, ph('B094i')), new('B094j', PLACE, ph('B094j')),
   cue(BACK), m('B095', 'B097', {'B095': 'SAME', 'B097': 'SAME'})]),
 dict(name='B097a new line', beats='B097a', cut=tc(BEATS['B097']['e']), segs=[
   intro(f'Change fourteen. At about {tc(BEATS["B097"]["e"])}, right after the lantern line. A new line.'),
   new('B097a', PLACE, ph('B097a'))]),
 dict(name='B098 removed + B099 reword', beats='B098, B099', cut=T('B098'), segs=[
   intro(f'Back to the cut, at about {T("B098")}. This line is removed, and the next one gets shorter.'),
   m('B098', 'B099', {'B098': 'REMOVED', 'B099': 'BEFORE'}),
   reason('The first of those lines, about the chapters, is removed.', 'B098'),
   cue(CUE_PLACE), new('B099', PLACE, ph('B099'))]),
 dict(name='B100-B101 removed', beats='B100\u2013B101', cut=T('B100'), segs=[
   intro(f'Back to the cut, at about {T("B100")}. These two lines are removed.'),
   m('B100', 'B101', {'B100': 'REMOVED', 'B101': 'REMOVED'}),
   reason('Those two lines are removed. The tree already shows the map.', 'B100\u2013B101')]),
 dict(name='B103-B104 removed + B105 reword', beats='B103\u2013B104, B105', cut=T('B103'), segs=[
   intro(f'Back to the cut. The wooden boat line stays. Then two lines are removed, and the line at about {T("B105")} is reworded.'),
   m('B102', 'B105', {'B102': 'SAME', 'B103': 'REMOVED', 'B104': 'REMOVED', 'B105': 'BEFORE'}),
   reason('The window line and the GPT Three line are removed. The twelve thousand moves earlier.', 'B103\u2013B104'),
   cue(CUE_PLACE), new('B105', PLACE, ph('B105')),
   cue(BACK), m('B106', 'B107', {'B106': 'SAME'}),
   cue('That is the end of the review.')]),
]
