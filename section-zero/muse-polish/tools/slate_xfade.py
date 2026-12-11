#!/usr/bin/env python3
"""P136: rough slate cards never blink to bare room, and the last slate before a built stretch hands over cleanly.

Rules (recomputed from the JSON every run, so gen_slates.py, slate_drop.py and a time insert can all be followed by apply()):
  * Two slates that touch (next.s == this.e): the outgoing group stays on, card fully opaque, until e + XF; the incoming
    group (later in the list = drawn above) fades in as ONE layer (group opacity 0 -> 1 over [s, s + XF]). Its plate is the
    same drifting room on the same shared drift tracks, so plate-over-plate is invisible and the card dissolves straight
    from the old text to the new one. Card coverage never drops (max card opacity 1 at every frame).
  * The last slate before a built stretch (P135 rule, made general): the card still fades out at e, but the PLATE holds
    opaque until the built stretch's background is opaque (built stretches fade their bg in over 0.5 s from their start =
    e, J0182) and then dissolves out over 0.4 s, so nothing beneath the film shows through the built fade-in.
  * A slate's own first entry (after a built stretch) and the film's last slate keep the P110 card fade (FADE).
Beat window e is derived from the card track (no extra fields, so tools/time_insert shifts stay consistent):
card ends at 1 -> e = last key - XF (cross-fade out); card ends at 0 -> e = last key.
usage: python3 tools/slate_xfade.py [<worktree>]     (edits system/scenes/section-zero/slates.json in place)
"""
import json, pathlib, sys

FADE = 0.35       # P110 card fade at a slate run's own start / end
XF = 0.30         # cross-fade between touching slates
BG_IN = 0.5       # built stretch background fade-in from its start (J0182)
PLATE_OUT = 0.4   # slate plate dissolve after that background is opaque (P135/J0210)
EPS = 1e-3
WHY_OUT = ("P135/P136: holds until the next built stretch's bg is opaque (its start + 0.5 s), then dissolves out 0.4 s, "
           "so nothing beneath the film (room / old tray) shows through that stretch's fade-in.")


def window(g):
    card = g['children'][1]['tracks']['opacity']
    s = g['time'][0]
    e = card[-1][0] - XF if card[-1][1] >= 0.5 else card[-1][0]
    return round(s, 6), round(e, 6)


def apply(kids, film_end_local=None):
    """kids: slate groups. film_end_local: film end in the slates' (film-local) time; slates ending before it that are
    not followed by a touching slate hand over to a built stretch."""
    kids.sort(key=lambda g: g['time'][0])
    w = [window(g) for g in kids]
    for i, g in enumerate(kids):
        s, e = w[i]
        prv = i > 0 and abs(w[i - 1][1] - s) < EPS
        nxt = i + 1 < len(kids) and abs(w[i + 1][0] - e) < EPS
        built_after = not nxt and (i + 1 < len(kids) or (film_end_local is not None and e < film_end_local - EPS))
        card, plate = g['children'][1], g['children'][0]
        op = [[s, 1, 'smooth']] if prv else [[s, 0, 'smooth'], [round(s + FADE, 6), 1, 'smooth']]
        op += [[round(e + XF, 6), 1, 'smooth']] if nxt else [[round(e - FADE, 6), 1, 'smooth'], [e, 0, 'smooth']]
        card['tracks']['opacity'] = op
        plate['tracks'].pop('opacity', None); plate.pop('why_out', None)
        end = e
        if nxt: end = round(e + XF, 6)
        elif built_after:
            hold, end = round(e + BG_IN, 6), round(e + BG_IN + PLATE_OUT, 6)
            plate['tracks']['opacity'] = [[hold, 1], [end, 0, 'smooth']]
            plate['why_out'] = WHY_OUT
        g['time'] = [s, end]
        if prv:
            g['tracks'] = {'opacity': [[s, 0, 'smooth'], [round(s + XF, 6), 1, 'smooth']]}
            g['xfade'] = 'P136: fades in as one layer over the previous slate (identical drifting plate); card dissolves old text -> new text'
        else:
            g.pop('tracks', None); g.pop('xfade', None)
    return kids


def apply_wt(wt):
    wt = pathlib.Path(wt); sc = wt / 'system/scenes'
    root = json.loads((sc / 'section-zero-b001-035.final.json').read_text())
    ck = root['root'].get('clock'); off = (ck[-1][0] - ck[-1][1]) if ck else 0.0
    end_local = root.get('duration') - off if root.get('duration') else None
    f = sc / 'section-zero/slates.json'; d = json.loads(f.read_text())
    apply(d['nodes']['slates'][0]['children'], end_local)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    return d


if __name__ == '__main__':
    d = apply_wt(sys.argv[1] if len(sys.argv) > 1 else '.')
    k = d['nodes']['slates'][0]['children']
    print(json.dumps({'slates': len(k), 'crossfaded_in': sum(1 for g in k if g.get('tracks')),
                      'plate_holds': [g['id'] for g in k if 'opacity' in g['children'][0]['tracks']]}))
