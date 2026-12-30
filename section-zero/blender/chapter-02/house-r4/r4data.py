"""Chapter 2. Twelve imagined dwellings, two views of the same twelve examples.

HOMES keeps the inherited identity order. START is [height m, total floor area m²].
RAW is [joint length per m² of visible surface, conductivity W/(m·K), density kg/m³].
XYZ and MATERIAL use exactly the same reversed density ordinate. Shorter or
longer arrows are offsets from the local mean, not measurements of words.

Sources and limits
------------------
Thermal reference pairs only. No survey of houses, model weights or semantic
scores were used. The dwellings, dimensions, wall choices, joint layouts
and model example are illustrative. They are not building specifications.
The examples were selected to give a readable comparison. In particular
the first trial used a soft-limestone cave which fell with the timber
examples. The displayed hard-limestone case gives the intended grouping.
The cave alternative below keeps that failure observable. The leave-one-out
check measures repeatability for this selected fixture only.
* Irish SEAI, DEAP v3.2.1 Table 12a (printed p.139; PDF p.140).
  https://www.buildingcontrolregister.ie/assets/DEAP_Manual.pdf#page=140
  Timber, selected rocks, outer clay brickwork. Current table 2.9:
  https://deapguide.seai.ie/en/fabric/heat-loss-u-value/thermal-conductivity
* UK DEEP report 4, Table 4-7, CIBSE Guide A fired-clay examples.
  https://assets.publishing.service.gov.uk/media/6717bd6b38149ce9d09e383f/4._DEEP_Materials_Report.pdf#page=20
  Distinguish fired-clay units from a brickwork assembly. Each specimen
  uses the indicated reference pair; do not infer actual wall U-values.

A bay with parallel full-length strips of pitch h has 1/h m of visible
seams per m². In a repeating w by h masonry pattern with shared edges,
unique joint length per unit area is (w+h)/(w*h). A zero pitch in the
fixture means that family of joints is absent. Ignore perimeter edges,
openings, finishes and small interruptions. The cave face is continuous.
"""
from itertools import combinations, product
import numpy as np

# Fixture order is a permanent key into the previous chapter assets.
# Name, rise, area, bulk density, conductivity, course pitch and cross pitch in m.
_FIXTURE = (
    ('castle',    19, 1350, 2600, 2.30, .45, .90),   # sandstone
    ('cave',       3,   82, 2200, 1.70,   0,   0),   # hard limestone
    ('palace',    16, 4000, 2800, 3.50, .75, 1.4),   # marble
    ('hut',      2.5,   14,  700,  .18, .15,   0),   # hardwood
    ('fortress',  13, 2400, 2600, 2.80, .30, .60),   # granite
    ('villa',      5,   96, 1700,  .77, .10, .25),   # outer clay brickwork
    ('cottage',  7.2,   70,  500,  .13, .18,   0),   # softwood
    ('cabin',      5,   96,  500,  .13, .35,   0),   # softwood
    ('mansion',   10,  750, 1800,  .61, .065,.21),   # fired clay
    ('bungalow', 3.5,  148,  700,  .18, .24,   0),   # hardwood
    ('townhouse', 11,  176, 1200,  .36, .075,.225),  # fired clay
    ('high-rise', 52, 6400, 2000,  .70, .105,.29),   # fired clay
)
HOMES = tuple(q[0] for q in _FIXTURE)
START = np.asarray([q[1:3] for q in _FIXTURE], dtype=float)
RAW = np.asarray([[sum(1/p for p in q[5:] if p), q[4], q[3]] for q in _FIXTURE])


def standardize(v):
    v = np.asarray(v, dtype=float)
    return (v - v.mean(axis=0)) / v.std(axis=0)


# Same numerical scaling for both views. Height and area vary over orders of
# magnitude. Transform only those two columns. Low density is at the top.
XY = np.column_stack((standardize(np.log(START)), np.zeros(len(START))))
MATERIAL = standardize(RAW) * np.array([1., 1., -1.])
XYZ = XY.copy()
XYZ[:, 2] = MATERIAL[:, 2]


def cluster(x):
    """Three unlabeled groups, deterministic Ward minimum-variance merge.

    At every step merge the two clouds that increase within-cluster SSE least.
    Only numerical coordinates enter. Neither membership nor group size is
    supplied. Asking for three clusters is a modeling choice.
    """
    x = np.asarray(x, dtype=float)
    groups = [(i,) for i in range(len(x))]
    while len(groups) > 3:
        c = {g: x[list(g)].mean(axis=0) for g in groups}
        def cost(pair):
            a, b = pair
            delta = c[a] - c[b]
            return (len(a)*len(b)/(len(a)+len(b))) * np.dot(delta, delta)
        a, b = min(combinations(groups, 2), key=cost)
        groups.remove(a)
        groups.remove(b)
        groups.append(tuple(sorted(a + b)))
    return tuple(sorted(groups))


# The names below annotate an already complete partition by inspecting one
# familiar specimen from each group. They never influence the grouping.
PARTITION = cluster(MATERIAL)
_NAMES = {'cabin': 'wood', 'castle': 'stone', 'villa': 'brick'}
GROUPS = {tag: tuple(HOMES[i] for i in group)
          for anchor, tag in _NAMES.items() for group in PARTITION
          if HOMES.index(anchor) in group}
CENTERS = {tag: MATERIAL[[HOMES.index(k) for k in keys]].mean(axis=0)
           for tag, keys in GROUPS.items()}


def validate():
    # Existing art identities are checked only after the group calculation.
    expected = {
        'wood': {'cabin', 'cottage', 'bungalow', 'hut'},
        'brick': {'villa', 'mansion', 'townhouse', 'high-rise'},
        'stone': {'castle', 'cave', 'palace', 'fortress'},
    }
    assert {k: set(v) for k, v in GROUPS.items()} == expected
    assert set(sum(GROUPS.values(), ())) == set(HOMES)
    assert len(np.unique(XY, axis=0)) == 11
    assert len(np.unique(MATERIAL, axis=0)) == len(np.unique(XYZ, axis=0)) == 12
    assert np.array_equal(XY[5], XY[7]) and RAW[5,2] != RAW[7,2]
    assert np.array_equal(MATERIAL[:,2], XYZ[:,2])
    assert np.array_equal(XY[:,:2], XYZ[:,:2])
    for a in (XY, XYZ, MATERIAL):
        assert np.allclose(a.mean(axis=0), 0)
    assert np.linalg.matrix_rank(np.array(list(CENTERS.values()))) == 2

    # Leave one example out. Refit both scaling and unlabeled groups, then
    # locate the unseen sample by nearest centroid. No labels enter the fit.
    loo_stable, loo_recovered = [], []
    for j in range(len(RAW)):
        keep = np.delete(np.arange(len(RAW)), j)
        x = RAW[keep]
        z = standardize(x)
        test = (RAW[j] - x.mean(axis=0)) / x.std(axis=0)
        groups = cluster(z)
        seen = tuple(sorted(tuple(sorted(keep[list(g)])) for g in groups))
        target = tuple(sorted(tuple(i for i in g if i != j) for g in PARTITION))
        if seen == target:
            loo_stable.append(HOMES[j])
        near = min(groups, key=lambda g: np.linalg.norm(z[list(g)].mean(axis=0)-test))
        if set(keep[list(near)]) | {j} in [set(g) for g in PARTITION]:
            loo_recovered.append(HOMES[j])
    # Test display-axis sensitivity as a separate question from held-out fits.
    weights = list(product((.9, 1., 1.1), repeat=3))
    stable = sum(cluster(MATERIAL * w) == PARTITION for w in weights)
    # A different plausible specimen is enough to alter this toy grouping.
    soft = RAW.copy()
    soft[HOMES.index('cave'), 1:] = [1.10, 1800]
    cave_alt = cluster(standardize(soft))
    assert cave_alt != PARTITION
    cave_siblings = [HOMES[i] for g in cave_alt if HOMES.index('cave') in g
                     for i in g if HOMES[i] != 'cave']
    assert len(loo_stable) == len(loo_recovered) == len(HOMES)
    assert stable == len(weights)
    return dict(soft_limestone_trial_companions=cave_siblings, held_out_groups_stable=len(loo_stable), recovered=len(loo_recovered),
                missed=sorted(set(HOMES)-set(loo_recovered)), weight_trials=len(weights),
                stable=stable)


if __name__ == '__main__':
    print(GROUPS, CENTERS, validate(), sep='\n')
