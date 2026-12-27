"""U4-PHOTO02-VIEWFINDER build_fill: census live spec (read-only), copy it, write the fill.
cwd PROJ: python3 work/u4-photo02-viewfinder/build_fill.py
Finding: corners + 02 counter already exist and already draw only 692-701 (SO-2);
the fill therefore carries guard entries (assert was, re-apply same value) plus the
declaration, so the all-Unit-4 build cannot silently lose or retime the moment."""
import copy, hashlib, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo02_lib as L

PROJ = L.PROJ
SPEC = os.path.join(PROJ, 'unit4-build/spec')
COPY = os.path.join(PROJ, 'work/u4-photo02-viewfinder/spec-copy')
FILL = os.path.join(PROJ, 'unit4-build/spec-rows-photo02-fill.json')

def hashes(specdir):
    out = {}
    for n in sorted(os.listdir(specdir)):
        if n.endswith('.json'):
            out[n] = hashlib.sha256(open(os.path.join(specdir, n), 'rb').read()).hexdigest()
    return out

def main():
    before = hashes(SPEC)
    spec = L.load_spec(SPEC)
    # census first: refuse to write a fill over a spec that does not already judge clean
    probe = {'entries': [{}], 'values': {'photo02_existing': {'window': L.WINDOW, 'family': L.FAMILY}}}
    problems = L.judge(spec, probe)
    if problems:
        for p in problems:
            print('REFUSED', p)
        return 2
    os.makedirs(COPY, exist_ok=True)
    for n in before:
        shutil.copyfile(os.path.join(SPEC, n), os.path.join(COPY, n))
    hide = spec['u4-hide-render.json']['objects']
    entries = []
    for n in L.FAMILY:
        entries.append({'row': 'PHOTO02', 'target': 'spec/u4-hide-render.json', 'op': 'replace_runs',
                        'select': {'object': n}, 'was': copy.deepcopy(hide[n]['runs']),
                        'value': [list(L.WINDOW)],
                        'why': 'viewfinder/counter family drawn only in the photo window'})
    for idx in range(3):
        ch = L.channel(spec['anim.json'], 'B040', 'scale', idx)
        entries.append({'row': 'PHOTO02', 'target': 'spec/anim.json', 'op': 'replace_channel',
                        'select': {'owner': 'B040', 'path': 'scale', 'index': idx},
                        'was_keys': [k['co'] for k in ch['keys']], 'value': copy.deepcopy(ch),
                        'why': 'grow on the B040 words, full at flash, gone after window'})
    shutter = spec['sound.json']['mix']['shutter'][0][1]
    fill = {
        'job': 'U4-PHOTO02-VIEWFINDER',
        'basis': '1962-frame build basis; live unit4-build/spec read-only, proof on work/u4-photo02-viewfinder/spec-copy',
        'status': 'guard fill: moment already correct in live spec (SO-2); entries assert was and re-apply the same value, so application is a no-op unless the base drifted, which refuses by name; never written to spec/ by this job',
        'rows': ['PHOTO02'],
        'apply': {
            'schema': 'entries[] like spec-rows-NE1-fill.json; every op checked against was/was_keys',
            'replace_runs': 'u4-hide-render.json objects[select.object].runs: assert == was, set value',
            'replace_channel': 'anim.json channels (owner,path,index): assert key co list == was_keys, replace with value',
            'reference_applier': 'work/u4-photo02-viewfinder/photo02_lib.py apply_fill(spec, fill)',
            'order': 'any time before the all-Unit-4 build; no sibling fill touches this family',
        },
        'values': {'photo02_existing': {
            'window': L.WINDOW,
            'family': L.FAMILY,
            'corners': L.CORNERS,
            'counter': {'tag': 'Tag | 02', 'enamel': '02 | enamel', 'ink': 'Ink | 02', 'body': '02',
                        'font': 'DM Mono Regular', 'style': 'existing readout tag grammar (style B readout), same objects as Unit 3 Tag | 01 with body 02; no new asset needed'},
            'asset_need': None,
            'timing': {
                'b040_take_start': 692, 'b040_words': "Let's keep a picture of this pattern, too",
                'grow': [691, 696], 'full': [696, 701], 'gone': 702,
                'flash': [696, 707], 'shutter_blades': [696, 707],
                'capture_frame': spec['photo.json']['capture_frame'],
                'shutter_sample': shutter, 'shutter_frame': shutter / 1600.0,
                'print': [708, 791],
                'why': 'story order: nothing before the B040 words (SO-2 delayed the v3 f682 entrance); corners+counter full at the flash frame, held through capture and blade close, gone the frame after blade-full; print follows'},
            'grammar': 'declared camera-relative overlay, Unit 3 B033 precedent: B040 root parented to Camera | Wide → Tray at loc z -4.9 (PS-2 declared camera apparatus; a viewfinder belongs to the lens), corners/counter ride it; the print B040 | Photograph is the world object (print-world). No camera-derived placement invented here: existing linked props, existing transforms.',
            'precedent_unit3': {'root': 'B033', 'counter': 'Tag | 01 / Ink | 01 body 01',
                                'corners_runs': [2951, 2970], 'flash_runs': [2965, 2976],
                                'note': 'same family shape; Unit 4 corner material cream Inlay #FFF0CA vs Unit 3 teal Inlay #00595B, as built in v3 and as in ChatGPT R2 still'},
            'reference_still': 'work/chatgpt-ref/stills/sheet-u4.png middle-left: corners at frame edges + 02 top-left during the photo moment',
        }},
        'entries': entries,
    }
    with open(FILL, 'w') as fh:
        json.dump(fill, fh, indent=1, ensure_ascii=False)
        fh.write('\n')
    after = hashes(SPEC)
    print('job U4-PHOTO02-VIEWFINDER family members', len(L.FAMILY), 'corners', len(L.CORNERS))
    print('window', L.WINDOW[0], L.WINDOW[1], 'entries', len(entries))
    print('census judged', len(L.FAMILY), 'unjudged 0')
    print('capture_frame', spec['photo.json']['capture_frame'], 'shutter_sample', shutter,
          'shutter_frame', shutter / 1600.0)
    print('live spec files hashed', len(before), 'live unchanged', before == after)
    print('fill written', FILL)
    return 0 if before == after else 2

if __name__ == '__main__':
    sys.exit(main())
