#!/usr/bin/env python3
"""Land the generic compartment resolver/mapping into a staging tree's player (row 51645).

Canonical player (system/compiler/v2/player.js) lives on the staging branch, not in this
sz-jobs checkout, so the generic code is kept here as compartment_player.js and spliced in
by this idempotent patcher (same pattern as compartment_visual_wire.py patch-staging):
  python3 plans/context/patch_player_compartments.py patch-staging <staging-tree>
Refuses if the splice anchors moved. A scene without units is untouched at runtime:
compartmentsToScene returns it unchanged and load() only converts compartment docs.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SNIPPET = (HERE / "compartment_player.js").read_text()
START = "  // ---- compartments: generic timing-chain resolver"
EXPORT_OLD = "window.MuseScene = { _space3d: { Space3D, curveSamples, bundleRoads }, load, sample, mapClock, resolveIncludes };"
EXPORT_NEW = ("window.MuseScene = { _space3d: { Space3D, curveSamples, bundleRoads }, load, sample, mapClock, "
              "resolveIncludes, resolveCompartments, compartmentsToScene };")
LOAD_OLD = "    const spec = await resolveIncludes(await (await fetch(sceneUrl)).json(), sceneUrl);"
LOAD_NEW = ("    const raw = await resolveIncludes(await (await fetch(sceneUrl)).json(), sceneUrl);\n"
            "    const spec = raw.units || (raw.unit && raw.unit.beats) ? compartmentsToScene(raw, raw.standardsTable) : raw;")


def patch(player: pathlib.Path) -> str:
    src = player.read_text()
    if START in src and EXPORT_NEW in src and LOAD_NEW in src:
        return "already patched"
    if EXPORT_OLD not in src or LOAD_OLD not in src:
        raise SystemExit(f"refusing: splice anchors moved in {player}")
    src = src.replace(LOAD_OLD, LOAD_NEW, 1)
    src = src.replace(EXPORT_OLD, SNIPPET.rstrip() + "\n  " + EXPORT_NEW, 1)
    player.write_text(src)
    return "patched"


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "patch-staging":
        raise SystemExit(__doc__)
    tree = pathlib.Path(sys.argv[2])
    player = tree / "system/compiler/v2/player.js"
    if not player.exists():
        raise SystemExit(f"no player at {player}")
    print(patch(player), player)
