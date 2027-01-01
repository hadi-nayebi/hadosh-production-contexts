"""Compose city-sheet.jpg (KF16 and KF31 wides with the cloud, the near quay test, painted finish, v1 comparison)."""
import os
import sys
import json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lsheet as SH  # noqa: E402

R = SH.R
t = SH.times()
info = json.load(open(os.path.join(R, 'city_info.json')))


def p(n):
    return os.path.join(R, n)


def cap(key, text):
    s = t.get(key, {}).get('seconds')
    pct = t.get(key, {}).get('pct', 100)
    if s is None:
        return text
    return '%s  (%s s at %d %%, 16 spp)' % (text, s, pct)


rows = [
    dict(kind='panels', items=[(p('city_kf16_cloud.png'), cap('city_kf16_cloud', 'KF16 film camera, v2 (with the cloud)')),
                               (p('city_kf31_cloud.png'), cap('city_kf31_cloud', 'KF31 film camera, v2 (with the cloud)'))]),
    dict(kind='panels', items=[(p('city_quay_cloud.png'), cap('city_quay_cloud', 'Near quay test (KF36 spirit): mid city front across the river')),
                               (p('cmp_kf36.png'), 'Concept KF36 (target)')]),
    dict(kind='panels', items=[(p('city_quay_paint.png'), 'Quay + painted finish (environment setting, 2.4 s)'),
                               (p('city_kf16_paint.png'), 'KF16 + painted finish'),
                               (p('cmp_kf02.png'), 'Concept KF02 (far city as hazy value bands)')]),
    dict(kind='panels', items=[(p('city_kf16_v1.png'), 'KF16 v1 (yesterday): carpet of same-height boxes, lights sprinkled evenly, bare sky'),
                               (p('city_kf31_v1.png'), 'KF31 v1 (yesterday): the park an empty flat plane'),
                               (p('city_street_v1.png'), 'Street test v1 (yesterday): broken (white slabs, flat walls)')]),
    dict(kind='390', items=[(p('city_kf16_cloud.png'), 'KF16'), (p('city_kf31_cloud.png'), 'KF31'), (p('city_quay_cloud.png'), 'quay'),
                            (p('cmp_kf36.png'), 'KF36 concept')]),
    dict(kind='crops', size=540, items=[(p('city_kf16_cloud.png'), (900, 560, 1440, 1080), 'KF16 v2 new town, 1:1'),
                                        (p('city_kf16_v1.png'), (900, 560, 1440, 1080), 'KF16 v1 same crop, 1:1'),
                                        (p('city_kf31_cloud.png'), (1100, 380, 1640, 920), 'KF31 v2 old town, 1:1'),
                                        (p('city_quay_cloud.png'), (1000, 220, 1540, 760), 'quay v2, 1:1')]),
    dict(kind='text', lines=[
        'District kit: 19 building types (old town O1-O5 gables, stepped gable, hipped, corner cornice; mid city M1-M5 mansard with dormers, attic storey, eave gable,',
        'hipped, corner turret; new town N1-N5 slab, setback, balcony bands, terraces, modern mansard; towers T1-T3) + 3 landmarks (spire church, domed hall, clock tower),',
        'trees with trunks (4 designs) on the quays, squares and the park groves, river quays with kerbs, bridges, painted skyline cards, haze by distance.',
        'v2 rules (all on the fixed hash): 90 m blocks step a storey up or down together; mid city 1 flat roof in 7 (was 2), new town 1 plain slab in 7 (was 3);',
        'roof gardens on 45 % of flat roofs; lit windows = one bay group on one floor, chance scaled 0.3x-2.0x by a 220 m neighbourhood field (warm quarters, dark',
        'quarters); warmer, stronger window light (#FFB866 x 1.75); haze scale 0.8 (was 1.7: the painted targets dissolve the far city); key 1.75 / shade 0.30 (more light-side vs shade-side contrast).',
        'Painted sky: stratus streaks in the world shader (noise stretched 12x in height, 3-38 deg band, peach to mauve); costs nothing measurable (28.2 vs 28.8 s).',
        'Quay near test: one tree row at 14 m with clumped crowns (v1 8.5 m hedge of lollipops), river-front lights x3, quay lamps every 24 m, camera at the kerb.',
        '%s buildings, %s trees, %s faces; build %s s.' % (info.get('kf16', {}).get('buildings'), info.get('kf16', {}).get('trees'),
                                                         info.get('kf16', {}).get('faces'), info.get('kf16', {}).get('build_s')),
        'Render time (1920x1080, 16 spp, alone on 4 cores): KF16 30 s, KF31 31 s (v1 without the cloud 21-23 s; the cloud adds about 8 s), quay 60 s (city 26 s,',
        'cloud large in frame about 27 s, its reflection in the river 7 s). All over the 25 s budget; the planned fix is the cloud as its own half-resolution pass.',
        'Weakest: from the air (KF16) the new town still reads as a field of similar boxes; the lawn is a flat plane; trees are one clumped design family up close.',
    ]),
]
out = os.path.join(SH.LOOK, 'city-sheet.jpg')
SH.sheet(out, 'Look development: the far city, v2 (district kit, lights by rule)',
         '2027-01-01. Wides at the KF16 and KF31 film cameras with the cloud, and a near quay test against concept KF36.', rows)
print(out)
