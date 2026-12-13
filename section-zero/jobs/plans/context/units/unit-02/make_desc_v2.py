#!/usr/bin/env python3
"""desc_v2.json from desc_v1.json (UPDF-MATCH-U02 v2, Ravi 2026-12-12 ~20:55 EST).
1. B019 P23+P24 merged into one 2-balloon panel (clock_anchor_check_2014.md §3, row 9298); panels renumbered 26.
2. Continuation '--' marks dropped (fresh_check_v1 item 9).
3. Screen times from ASR word timings (groundtruth/ASR_WORDS.json, faster-whisper small.en on the exact clips the
   scene plays, screen = clip start + word time): t0 = first word start, t1 = last word end of the panel's words.
4. P14 (B015 arithmetic line, LOCKED 19:19) is not in the current audio: keeps its slot 81.0-83.4, flagged
   audio_owed (row 8954); its motion is split into what the video shows now + a clearly labelled PROPOSED motion.
5. moves wording fixes from fresh_check_v1 (c): P5, P10, P22, P23."""
import json, re, os, difflib
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'desc_v1.json')))
A = {c['clip']: c for c in json.load(open(os.path.join(H, 'groundtruth', 'ASR_WORDS.json')))}
CLIP = {'B009': 'voice-09', 'B010': 'voice-10-revised', 'B011': 'voice-11-revised', 'B012': 'voice-12', 'B013': 'fold-voice-13',
        'B014': 'swap-voice-14', 'B015': 'ravi-b015', 'B016': 'size-voice', 'B017': 'era-voice-17', 'B018': 'voice-18-revised',
        'B019': 'recap-voice-19', 'B020': 'closing-voice-20', 'B021': 'line-b021'}
P = [dict(p) for p in D['panels']]
# 1 merge P23+P24
a, b = P[22], P[23]; assert a['beat'] == b['beat'] == 'B019'
m = dict(a); m['text'] = 'And if we assign the numbers by size, their order can express one aspect of meaning.'
m['balloons'] = ['And if we assign the **numbers** by **size,**', 'their order can express one aspect of **meaning.**']
m['balloon_text'] = ['And if we assign the numbers by size,', 'their order can express one aspect of meaning.']
m['t1'] = b['t1']; m['note'] = ''
m['moves'] = "An order register with three teal keys is set into the wooden guide (the guide, its line and stops stay); a brass keeper latches on the galleon's key; the three keys hold through 'one aspect of meaning' (frame 114.0 s)."
P = P[:22] + [m] + P[24:]
for i, p in enumerate(P): p['panel'] = i + 1
# 2 '--'
for p in P:
    p['balloon_text'] = [re.sub(r'\s*--\s*', ' ', t).strip() for t in p['balloon_text']]
    p['balloons'] = [re.sub(r'\s*--\s*', ' ', t).strip() for t in p['balloons']]
# 5 moves fixes
fix = {5: "The yacht label turns dark green with cream letters; the small '4' counter sits on the line just right of the 4 (between the 5th and 6th ticks), tied to the yacht label — a name tag.",
       10: "Labels trade mid-move: the canoe (just left of 4, about 3) overlaps the yacht at 4 while the galleon lifts off the 8.",
       22: "Recap: the dark-green '4' counter sits at the top of the tray immediately left of the 'c. 1600' tag, its cord and key pointing toward that tag; the guide below keeps its marker at right."}
for n, t in fix.items(): P[n - 1]['moves'] = t
P[19].update(img='p20a.jpg', frame_t=103.0, frame=3090, moves="The galleon slides back to the right on its carriage; the brass marker runs right along the guide with a short teal arrow pointing right (size gets larger). New in-window frame 103.0 s (v1 frame 105.8 s was after the line).")
P[21].update(img='p21a.jpg', frame_t=108.0, frame=3240, moves="Recap: the yacht's tag turns dark green and the small '4' counter sits tied beside it: the number identifies the word (frame 108.0 s). By 110 s the counter moves up beside the 'c. 1600' tag. Guide below keeps its marker at right.")
# 3 ASR times
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
num = {'two': '2', 'four': '4', 'eight': '8'}
nn = lambda w: num.get(norm(w), norm(w))
asr_log = []
for beat in CLIP:
    ps = [p for p in P if p['beat'] == beat]
    ws = A[CLIP[beat]]['words']; aw = [nn(w['w']) for w in ws]
    pw, owner = [], []
    for p in ps:
        if beat == 'B015' and p['panel'] == 14: continue
        toks = [nn(w) for w in ' '.join(p['balloon_text']).split()]
        pw += toks; owner += [p['panel']] * len(toks)
    sm = difflib.SequenceMatcher(None, pw, aw, autojunk=False)
    hit = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): hit[blk.a + k] = blk.b + k
    for p in ps:
        if beat == 'B015' and p['panel'] == 14: continue
        idx = [i for i, o in enumerate(owner) if o == p['panel']]
        mi = [hit[i] for i in idx if i in hit]
        cover = len(mi) / len(idx)
        if mi:
            p['t0_wordprop'], p['t1_wordprop'] = p['t0'], p['t1']
            p['t0'], p['t1'] = ws[min(mi)]['s'], ws[max(mi)]['e']
            p['clock'] = f"ASR word times ({len(mi)}/{len(idx)} words matched, clip {CLIP[beat]})"
        asr_log.append(f"P{p['panel']} {beat} {cover:.2f} {p['t0']:.2f}-{p['t1']:.2f} frame {p['frame_t']} " + ('IN' if p['t0'] - 0.3 <= p['frame_t'] <= p['t1'] + 0.6 else 'OUT'))
# 4 B015 arithmetic line
p14 = P[13]; assert 'arithmetic' in p14['text']
heard = ' '.join(w['w'] for w in A['ravi-b015']['words'])
p14['audio_owed'] = f"NOT IN CURRENT AUDIO (ASR of ravi-b015 hears: \"{heard}\"); audio swap = row 8954; slot 81.0-83.4 s kept"
p14['clock'] = 'slot only (line not yet recorded)'
p14['moves'] = ("On screen now (existing video, frame 82.6 s): the cards have cleared; only the brass rule and the teal numerals 2, 4, 8 remain on the line. "
                "PROPOSED motion for this new line (not in the video yet): hold the bare line; on 'arithmetic relationship' the rule's hinge at 4 gives one soft pulse and a faint 'x2' arc draws from 4 to 8; "
                "on 'a single word' the ghost outlines of the three word tags flash once above the line and vanish.")
D['panels'] = P; D['version'] = 'v2'
D['merge_credit'] = ("Noema: boundary position (noema_boundary_position.md, r-162 answer: B009-B020 + straddle named, question-first opening), "
                     "and the B015 arithmetic_line_note in her UPDF-DESC-U02 (row 6998) that both wordings are evidenced and the restored line must be timed from its own take — adopted here (P14 slot, audio owed). "
                     "Her 6193-byte desc (sha 73554dfa) is not on this machine and the GitHub reader budget was capped at 20:31, so a line-by-line diff was not possible; "
                     "REVIEW-1914 recorded it as UNKNOWN for B010-B019 moves, so frames settle every move here.")
D['asr_log'] = asr_log
for p in D["panels"]:
    if p["panel"] == 23 and True: p["low_band"] = [0.77, 0.985]; p["keepout"].append([0.36, 0.05, 0.48, 0.19])  # recap counter; top band blocked
import sys; sys.path.insert(0, os.path.join(H, 'tools')); import keepouts_v2; keepouts_v2.apply(D['panels'])
json.dump(D, open(os.path.join(H, 'desc_v2.json'), 'w'), indent=1, ensure_ascii=False)
print('\n'.join(asr_log)); print(len(P), 'panels')
