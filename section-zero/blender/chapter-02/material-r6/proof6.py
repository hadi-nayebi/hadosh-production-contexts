"""Chapter 2 R6. Check the three wall measurements before any artwork or projection.

Run python -B proof6.py from the kit. Only r4data._FIXTURE supplies numbers.
The comparison uses a repeating patch of wall, ignoring windows, edges and
finishes. Rates average over the start position. A metre need not cross an
integer number of seams on average. Material names enter after fitting.
"""
import sys
sys.dont_write_bytecode = True
from itertools import combinations, product
from pathlib import Path
import json
import numpy as np
import r4data as d


def require(ok, explanation):
    if not ok:
        raise AssertionError(explanation)


def rate(spacing):
    require(spacing >= 0, "A spacing must be positive, or zero for no seams")
    return 1.0 / spacing if spacing else 0.0


def group_cost(x, group):
    part = x[list(group)]
    return float(np.square(part - part.mean(axis=0)).sum())


def independent_ward(x):
    """Recompute every possible merger by summing deviations directly."""
    groups = [(i,) for i in range(len(x))]
    while len(groups) > 3:
        before = {g: group_cost(x, g) for g in groups}
        def extra(pair):
            a, b = pair
            return group_cost(x, a + b) - before[a] - before[b]
        a, b = min(combinations(groups, 2), key=extra)
        groups.remove(a)
        groups.remove(b)
        groups.append(tuple(sorted(a + b)))
    return tuple(sorted(groups))


def fit(values):
    center = values.mean(axis=0)
    spread = np.sqrt(((values - center) ** 2).mean(axis=0))
    require(np.all(spread > 0), "All three measurements must vary")
    coordinates = (values - center) / spread
    groups = independent_ward(coordinates)
    require(groups == d.cluster(d.standardize(values)), "Grouping algorithms disagree")
    return coordinates, groups


def short(v):
    return np.round(v, 6).tolist()


def check():
    rows = d._FIXTURE
    names = tuple(r[0] for r in rows)
    require(len(set(names)) == len(rows) == 12, "Expected twelve distinct homes")
    raw = np.array([[rate(r[5]), rate(r[6]), r[3]] for r in rows], dtype=float)
    require(np.isfinite(raw).all() and (raw[:, 2] > 0).all(), "Invalid wall data")
    z, groups = fit(raw)
    require(np.allclose(z.mean(0), 0) and np.allclose(z.std(0), 1), "Unexpected scaling")
    require(np.unique(z, axis=0).shape[0] == 12, "Two examples are identical")

    # Compare what emerged with the examples in the story.
    original = {
        "brick": {"villa", "high-rise", "mansion", "townhouse"},
        "wood": {"hut", "bungalow", "cottage", "cabin"},
        "stone": {"castle", "fortress", "palace", "cave"},
    }
    labels = {frozenset(v): k for k, v in original.items()}
    def members(indices):
        return [names[i] for i in indices]
    require({frozenset(members(g)) for g in groups} == set(labels),
            "Measurements give different groups than the named examples")
    group = {labels[frozenset(members(g))]: list(g) for g in groups}
    middle = z.mean(axis=0)
    steps = {label: z[g].mean(axis=0) - middle for label, g in group.items()}
    for label, g in group.items():
        # Center is the mean of all four, not a chosen representative.
        residual = z[g] - middle - steps[label]
        require(np.allclose(residual.sum(axis=0), 0), "Mean residual must vanish")
        err = np.square(residual).sum()
        require(all(err < group_cost_at_member(z[g], z[i]) for i in g),
                "Center should fit all four better than any one member")
    require(np.linalg.matrix_rank(np.stack(list(steps.values()))) == 2,
            "These three steps should occupy a plane and have distinct headings")
    require(np.allclose(sum(steps.values()), 0), "Equal group sizes should balance")

    # Check the pair in both directions, without using the artwork.
    pair = ("villa", "high-rise")
    near = {}
    for word, other in (pair, pair[::-1]):
        i = names.index(word)
        ranking = sorted((float(np.linalg.norm(z[j]-z[i])), n)
                         for j, n in enumerate(names) if j != i)
        require(ranking[0][1] == other and ranking[0][0] < ranking[1][0],
                "The proposed pair must be mutual nearest neighbors")
        near[word] = [{"home": n, "distance": round(distance, 6)}
                      for distance, n in ranking[:2]]
    villa, tower = (names.index(n) for n in pair)
    require(rows[tower][1] > rows[villa][1] and rows[tower][2] > rows[villa][2],
            "The two homes should differ in height and area")
    require(raw[group["brick"], 0].min() > raw[group["stone"], 0].max()
            and raw[group["brick"], 1].min() > raw[group["stone"], 1].max(),
            "Brick examples should cross more seams than stone in both directions")
    require(raw[group["wood"], 2].max() < raw[group["brick"], 2].min()
            and raw[group["brick"], 2].max() < raw[group["stone"], 2].min(),
            "Equal-sized pieces should be lighter for wood, then brick, then stone here")

    # Omit one home, refit the scaling and groups, then place it by nearest group center.
    stayed, missed = [], []
    for i, name in enumerate(names):
        keep = [k for k in range(len(names)) if k != i]
        train = raw[keep]
        t, reduced = fit(train)
        point = (raw[i] - train.mean(axis=0)) / train.std(axis=0)
        closest = min(reduced, key=lambda g: np.linalg.norm(t[list(g)].mean(0) - point))
        def full(g):
            return frozenset(names[keep[j]] for j in g)
        if {full(g) for g in reduced} == {g - {name} for g in labels}:
            stayed.append(name)
        if full(closest) | {name} not in labels:
            missed.append(name)
    trials = list(product((0.9, 1.0, 1.1), repeat=3))
    stable = sum(independent_ward(z * w) == groups for w in trials)
    # Make the castle out of smaller stones but leave the stone's weight unchanged.
    alternate = raw.copy()
    castle = names.index("castle")
    alternate[castle, :2] = [rate(.15), rate(.30)]
    _, result = fit(alternate)
    companions = next(set(g) - {castle} for g in result if castle in g)
    require(companions == set(group["brick"]), "Counterexample no longer holds")
    return {
        "scope": "Twelve chosen examples. Only the measurements below enter the grouping. Three groups were requested in advance.",
        "measurements_in_order": [
            "How often a line crosses seams going up the wall, on average per metre",
            "How often a line crosses seams going across the wall, on average per metre",
            "How heavy an equal volume is, in kilograms per cubic metre"
        ],
        "measurements": dict(zip(names, short(raw))),
        "method": "Give each column mean zero and standard deviation one. Merge the two groups that add the least to the sum of squared distances to their centers. Stop at three groups. Check by a second calculation directly from all the points in each proposed merger.",
        "groups_named_after_fitting": {k: members(g) for k, g in group.items()},
        "nearest_two_by_measured_wall_features": near,
        "distance_units": "Euclidean distance after scaling all three columns, before any drawing or camera projection.",
        "axis_orientation": "The drawing places lighter samples higher. Reverse the sign of the third standardized measurement to match the chapter before the display transform. This preserves distances and groups.",
        "steps_from_all_homes_to_each_group": {k: short(v * [1., 1., -1.]) for k, v in steps.items()},
        "spoken_checks": [
            "The villa and high-rise differ in height and area but are each other's closest match on these wall measurements.",
            "These brick examples have more seams per metre in both directions than the stone examples.",
            "For equal volumes, wood weighs less than brick and brick weighs less than stone in this selection.",
            "Each group has four homes. The group average is closer to all four collectively in squared distance than choosing any one member."
        ],
        "leave_one_home_out": {
            "trials": len(names), "remaining_groups_unchanged": len(stayed),
            "returned_to_original_group_by_nearest_center": len(names) - len(missed),
            "misses": missed
        },
        "scale_each_axis_by_0.9_1_or_1.1": {"trials": len(trials), "unchanged": stable},
        "counterexample": {
            "change": "Give the same castle smaller stones. Change the repeated row height from 45 to 15 cm and width from 90 to 30 cm. Keep the same stone weight per unit volume.",
            "new_castle_measurements": short(alternate[castle]),
            "castle_now_groups_with": members(sorted(companions)),
            "lesson": "Smaller stones put the castle among the brick homes. Similar walls can have different materials."
        },
        "limits": "These checks concern this example. They do not establish material recognition for other homes, transfer to boats, or any property of a trained language model."
    }


def group_cost_at_member(points, member):
    return float(np.square(points - member).sum())


if __name__ == "__main__":
    report = check()
    path = Path(__file__).resolve().parent / "final6/qa/partition.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(path.name, report["leave_one_home_out"], report["counterexample"])
