"""U6-COMPARE-DECLARATIONS: write intended replacements into
unit6-build/spec/intended-differences.json in compare_u6.py consumer
vocabulary. Run from PROJ: python3 work/u6-c1-fixes/declare_compare.py
Idempotent: entries keyed by (object, channel) are replaced, others kept.
Spans/along values are read from spec/arrows.json (drawn_runs, shaft_d);
mean-edge origin_along measured on GEN dump 1-702 vs v5g (constant to
1e-9, perp <=1.4e-7; see README)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = os.path.join(ROOT, 'unit6-build/spec')


def refname(kind, ident):
    if ident == 'mean':
        return 'Mean \u2022 %s' % kind.lower()
    if ident == 'step original':
        return 'Step \u2022 original \u2022 %s' % kind.lower()
    if ident == 'house mean':
        return 'House mean \u2022 %s' % kind.lower()
    if ident.startswith('house '):
        return 'House %s \u2022 %s' % (ident[6:], kind.lower())
    return '%s | %s' % (kind, ident)


def main():
    arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))
    path = os.path.join(SPEC, 'intended-differences.json')
    doc = json.load(open(path))
    new = []
    for t in arrows['tip_arrows']['items']:
        ident, span = t['id'], t['drawn_runs'][0]
        house = ident.startswith('house ') or ident == 'house mean'
        for kind, along in (('Shaft', 0.0), ('Head', -8.5 * t['shaft_d'])):
            e = {'object': '%s | %s' % (kind, ident),
                 'ref_object': refname(kind, ident),
                 'channel': 'kit-geometry', 'kind': 'intended',
                 'span_gen': span, 'axis_gen': 0, 'axis_ref': 2,
                 'origin_along': along, 'origin_tol': 0.0001,
                 'reason': 'MF11 kit tip arrow: GEN local X is the arrow '
                           'direction, v5g local Z; shaft origin is the hub, '
                           'head origin inset 8.5*shaft_d from the v5g head '
                           'origin along the axis; colour judged vs v5g'
                           + ('; alpha exempt MF3 house entrance shift, '
                              'RGB still judged' if house else '')}
            if house:
                e['alpha_exempt'] = True
            new.append(e)
        if 'pin' in t:
            for kind in ('Pin', 'Nucleus'):
                new.append({'object': '%s | %s' % (kind, ident),
                            'ref_object': '%s | %s' % (kind, ident),
                            'channel': 'presence-scale', 'kind': 'intended',
                            'span_gen': span, 'translation_tol': 0.001,
                            'reason': 'MF11 pin/nucleus: GEN scale ~1 (mesh '
                                      'radius) vs v5g scale = radius, so '
                                      'presence is pres not scale>1e-3; '
                                      'translation/colour/Gram judged'})
    # mean edge outline (MF6 fade exit GEN 1341-1353, alpha exempt)
    for name, along in (('Mean \u2022 shaft edge', 0.032871449),
                        ('Mean \u2022 tip edge', 0.029986811)):
        new.append({'object': name, 'ref_object': name,
                    'channel': 'kit-geometry', 'kind': 'intended',
                    'span_gen': [1, 1352], 'axis_gen': 0, 'axis_ref': 2,
                    'origin_along': along, 'origin_tol': 0.0001,
                    'alpha_exempt': True,
                    'reason': 'MF6/MF11 mean edge kit geometry, origin_along '
                              'measured GEN 1-702 vs v5g; alpha exempt MF6 '
                              'fade exit 1341-1353, RGB still judged'})
    # origin grid: gen_only over alpha>0 window (appear 1 alpha 0, leave
    # 1916 alpha 0; sets.json grid window 1-1916)
    for name in ('Origin grid | Grid \u2022 local 1',
                 'Origin grid | Grid \u2022 local 1 | z+ ruler',
                 'Origin grid | Grid \u2022 local 1 | z- ruler'):
        new.append({'object': name, 'channel': 'presence', 'kind': 'gen_only',
                    'span_gen': [2, 1915],
                    'reason': 'MF1/MF2 kit origin grid at fleet hub, window '
                              '1-1916 in sets.json; gen_only span is the '
                              'alpha>0 part so an absent grid FAILs by name'})
    # #2 instance duplicates of declared Follow/ID/Role + drum engraved
    # keys whose duplicate copies the archive colour residual; exact
    # identity judge, base still judged normally
    for base in ('Follow cutter', 'Follow houseboat', 'ID cutter',
                 'ID houseboat', 'Role cutter', 'Role houseboat',
                 'Drum 1 engraved 00 size', 'Drum 1 engraved 01 mass',
                 'Drum 2 engraved 00 age', 'Drum 2 engraved 01 range',
                 'Drum 3 engraved 00 speed', 'Drum 3 engraved 01 crew'):
        new.append({'object': base + '#2', 'base': base,
                    'channel': 'duplicate-of', 'kind': 'intended',
                    'span_gen': [1, 2323],
                    'reason': 'instance-duplicate key, identical to base on '
                              'both sides (measured GEN 1-702); base judged '
                              'normally, its residuals stay visible'})
    keys = {(e['object'], e['channel']) for e in new}
    kept, dropped = [], []
    for e in doc['entries']:
        # superseded inert entries: Mean shaft geometry / edge presence
        # routed to no compare bucket (REV-U6-AXIS-DASH lesson)
        if (e['object'], e.get('channel')) in (
                ('Mean \u2022 shaft', 'geometry'),
                ('Mean \u2022 shaft edge', 'presence')):
            dropped.append((e['object'], e.get('channel')))
            continue
        if (e['object'], e.get('channel')) in keys:
            continue
        kept.append(e)
    doc['entries'] = kept + new
    with open(path, 'w') as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
    from collections import Counter
    print('entries before %d kept %d new %d total %d dropped-inert %s'
          % (len(kept) + len(dropped), len(kept), len(new),
             len(doc['entries']), dropped))
    print('new by channel', dict(Counter(e['channel'] for e in new)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
