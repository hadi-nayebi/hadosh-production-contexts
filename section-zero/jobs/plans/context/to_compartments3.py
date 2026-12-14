#!/usr/bin/env python3
"""Convert a legacy visual-compartments/1|2 doc into compartments/3 unit file(s) (Hadi 2026-12-14 13:56).

compartments/3 = ONE FILE PER UNIT: {"schema": "compartments/3", "unit": {id, visual, sfx, beats}};
each beat holds its speech audio block (words INLINE), its SFX and its visual layers.

What the conversion does (deterministic, no hand edits):
  - one output file per unit in the input (units list -> unit object)
  - background: the background every beat shares moves to unit.visual.background; a beat keeps an
    override only when it differs (no repeated unit-wide void in every beat)
  - beat.audio: kept once; words_ref is read and written INLINE into beat.audio.words
    (a v1 beat with no audio block gets one generated from its take via visual_audio_block.py when
    --gen-audio is given; otherwise it is left missing and the validator refuses it)
  - no film time is introduced; anchors are untouched (cross-unit anchors are refused by the validator)
Usage:
  python3 plans/context/to_compartments3.py <legacy.json> --out <dir_or_file> [--gen-audio]
  then: python3 plans/context/validate_visual_compartments.py <out unit file>
"""
import collections
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def convert_unit(u, gen_audio=False):
    u = copy.deepcopy(u)
    beats = u.get('beats', []) or []
    bgs = [json.dumps((b.get('visual') or {}).get('background'), sort_keys=True) for b in beats
           if (b.get('visual') or {}).get('background') is not None]
    uv = u.setdefault('visual', {})
    if bgs and 'background' not in uv:
        common, _ = collections.Counter(bgs).most_common(1)[0]
        uv['background'] = json.loads(common)
    ubg = json.dumps(uv.get('background'), sort_keys=True)
    for b in beats:
        vis = b.get('visual') or {}
        if 'background' in vis and json.dumps(vis['background'], sort_keys=True) == ubg:
            vis.pop('background')
        elif 'background' in vis and isinstance(vis['background'], dict) and isinstance(uv.get('background'), dict) \
                and vis['background'].get('asset') == uv['background'].get('asset'):
            vis.pop('background')   # same asset, different src wording: the unit default carries it
        vis.pop('audio', None)      # a copy of speech inside the visual is never kept
        blk = b.get('audio')
        if isinstance(blk, dict) and blk.get('words') is None and blk.get('words_ref'):
            rp = blk['words_ref'] if os.path.isabs(blk['words_ref']) else os.path.join(HERE, '..', '..', blk['words_ref'])
            blk['words'] = json.load(open(rp))
            blk.pop('words_ref')
        if blk is None and gen_audio:
            sys.path.insert(0, HERE)
            import visual_audio_block as vab  # noqa: E402
            try:
                d = vab.unit_beats(u['id'])
            except OSError:
                d = {}            # units still in stretch files: generator defaults (lead from the clip)
            timing = next((x.get('timing') or {} for x in d.get('beats', []) if x.get('id') == b['id']), {})
            b['audio'] = vab.block(b['id'], timing)
        # key order: id, audio, sfx, visual (speech is the time source, read first)
        order = {k: b[k] for k in ('id', 'audio', 'sfx', 'visual') if k in b}
        order.update({k: v for k, v in b.items() if k not in order})
        b.clear()
        b.update(order)
    return {"schema": "compartments/3",
            "_readme": "compartments/3 unit file (plans/context/COMPARTMENT_HIERARCHY.md): unit level + its "
                       "beats; each beat = speech audio block with words inline + SFX + visual layers. "
                       "Music lives at video level (root). Anchors resolve only inside this file.",
            "unit": u}


def main(argv):
    if len(argv) < 3 or argv[1] != '--out':
        print(__doc__)
        return 2
    src, out = argv[0], argv[2]
    gen = '--gen-audio' in argv
    doc = json.load(open(src))
    units = doc.get('units') or ([doc['unit']] if 'unit' in doc else [])
    for u in units:
        res = convert_unit(u, gen)
        p = out if out.endswith('.json') and len(units) == 1 else os.path.join(out, f'{u["id"]}.json')
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        with open(p, 'w') as f:
            json.dump(res, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print(f'wrote {p}: {len(u.get("beats", []))} beats')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
