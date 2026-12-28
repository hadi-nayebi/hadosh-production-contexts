"""Stage a fresh local Unit 10 edit from its original archive and this checkout.

    python3 stage_local.py /private/Word-Sphere.zip /private/new-stage

Python 3.11+. No network or Blender execution. The two locations must be
local. Use a fresh output outside the checkout in an existing private folder.
Read archived dependencies and the pinned grid helper. No guide, score,
prior scene or old render is copied. The trusted checkout supplies the code.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import zipfile


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
ARCHIVE_SHA256 = "970728bc3ecfe9a0ac6150a70d89a47a48bc66865370b0a0dc288771af55eb0c"
MANIFEST = "unit10-build/dependencies.json"
MANIFEST_BLOB = "3c2a0b83de7efe48dea65a95a1430ec4ccb30144"
TREE_BLOB = "9f1d533b358326b460965fe1b8c3aca2667c6b34"
# Exact checkout inputs. Never glob arbitrary recordings, autosaves, generated
# clocks, user scripts or output folders into the staged build.
SOURCES = (
    "render10.py", MANIFEST,
    *(f"unit10-build/spec/{n}.json" for n in ("camera", "entrance", "map", "render", "route")),
    *(f"kit/{n}.py" for n in ("approach10", "map_study", "space10", "word_sphere")),
    *(f"r2/{n}" for n in ("README.md", "build_r2.py", "english.cjs", "join_r2.py", "layout.cjs")),
    *(f"r3/{n}" for n in (
        "README.md", "auto_marks.py", "build_r3.py", "check_contacts.py", "clock.cjs",
        "motion.cjs", "motion_test.cjs", "outward.py", "portable_scene.py",
        "preview_movie.py", "preview_sound.py", "proof_movie.py", "review_r3.py",
        "sound_r3.py", "sound_r3_test.py", "test_auto_marks.py", "test_prior.py",
        "test_scoreclock.py", "tree_data.json", "tree_r3.cjs", "tree_r3.py", "tree_tests.cjs",
    )),
)
OPTIONAL = ("r3/check_type.py", "r3/render_local.py", "r3/test_render_local.py")
LIMIT = 512 * 1024**2


def check(value, reason):
    if not value:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as reader:
        return hashlib.file_digest(reader, "sha256").hexdigest()


def blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw, usedforsecurity=False).hexdigest()


def local_file(root, name):
    path = root / name
    check(path.is_file() and path.resolve(strict=True) == path,
          f"Missing or indirect checkout file: {name}")
    return path


def inspect_checkout():
    raw = local_file(WORK, MANIFEST).read_bytes()
    check(blob(raw) == MANIFEST_BLOB, "Wrong production dependency manifest")
    manifest = json.loads(raw)
    check(isinstance(manifest, dict) and len(manifest) == 45, "Expected 45 dependencies")
    for name, expected in manifest.items():
        check(re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*\.(?:py|blend|ttf)", name)
              and re.fullmatch(r"[a-f0-9]{64}", expected), "Invalid dependency entry")
    check({"sources/Concepts.blend", "sources/Yacht05.blend", "kit/assets/grid.blend",
           "hubgrid.py", "origin-grid/stability/dashes/gn_screen_dash.py"} <= manifest.keys(),
          "Incomplete production libraries")
    names = list(SOURCES)
    names.extend(p for p in OPTIONAL if os.path.lexists(WORK / p))
    check(not manifest.keys() & set(names), "Overlapping source and dependency paths")
    inputs = {name: sha(local_file(WORK, name)) for name in names}
    tree = (WORK / "r3/tree_data.json").read_bytes()
    check(blob(tree) == TREE_BLOB, "Wrong word tree data")
    data = json.loads(tree)
    check(len({w["word"] for w in data["words"]}) == len(data["words"]) == 500
          and sum(w["visual_priority"] > 0 for w in data["words"]) == 313
          and len(data["nodes"]) == 648 and len(data["spurs"]) == 775, "Incomplete word tree")
    return manifest, inputs


def select(z, manifest):
    """Allow a wrapper directory. Archive names are never output paths."""
    names = {}
    for item in z.infolist():
        name = item.filename
        parts = name.removesuffix("/").split("/")
        mode = stat.S_IFMT(item.external_attr >> 16)
        check(name == item.orig_filename and "\\" not in name and ":" not in name
              and all(c not in ("", ".", "..") for c in parts), "Unsafe archive member")
        check(mode in (0, stat.S_IFREG, stat.S_IFDIR) and not item.flag_bits & 1,
              "Special or encrypted archive member")
        check(name not in names, "Duplicate archive member")
        names[name] = item
    anchor = "kit/assets/grid.blend"
    roots = [name[:-len(anchor)] for name in names
             if name == anchor or name.endswith("/" + anchor)]
    check(len(roots) == 1, "Expected one original filmwork folder")
    root, = roots
    metadata = names.get(root + MANIFEST)
    if metadata:
        check(metadata.file_size < 65536 and json.loads(z.read(metadata)) == manifest,
              "Archive manifest differs from checkout")
    chosen = {}
    for path in manifest:
        item = names.get(root + path)
        # The original export lists this module but omits the member.
        # Allow this exact omission only. A present member must still verify.
        if path == "hubgrid.py" and item is None:
            continue
        check(item and not item.is_dir() and not stat.S_ISDIR(item.external_attr >> 16)
              and 0 < item.file_size <= LIMIT,
              "Missing or invalid production dependency: " + path)
        chosen[path] = item
    check(sum(i.file_size for i in chosen.values()) <= LIMIT, "Oversize production inputs")
    return chosen


def copy_assets(source, work, manifest):
    with source.open("rb") as reader:
        check(hashlib.file_digest(reader, "sha256").hexdigest() == ARCHIVE_SHA256,
              "Expected the verified original Word-Sphere ZIP")
        reader.seek(0)
        with zipfile.ZipFile(reader) as z:
            archived = select(z, manifest)
            for path, item in archived.items():
                target = work / path
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(item) as src, target.open("xb") as dst:
                    shutil.copyfileobj(src, dst, length=1024*1024)
                check(target.stat().st_size == item.file_size and sha(target) == manifest[path],
                      "Dependency hash mismatch: " + path)
            if "hubgrid.py" in manifest and "hubgrid.py" not in archived:
                source_grid = local_file(WORK, "hubgrid.py")
                check(sha(source_grid) == manifest["hubgrid.py"], "Wrong checkout grid helper")
                with source_grid.open("rb") as src, (work / "hubgrid.py").open("xb") as dst:
                    shutil.copyfileobj(src, dst)
                check(sha(work / "hubgrid.py") == manifest["hubgrid.py"], "Grid changed during staging")
                return ["hubgrid.py"]
            return []


def geometry(root):
    node = shutil.which("node")
    if not node:
        return "Node 18+ missing"
    node = str(Path(node).resolve(strict=True))
    env = {k: v for k, v in os.environ.items() if k not in ("NODE_OPTIONS", "NODE_PATH")}
    def run(*args):
        return subprocess.run([node, *args], cwd=root, env=env, check=True, timeout=120,
                              stdout=subprocess.PIPE, text=True).stdout
    if int(run("-p", "process.versions.node.split('.')[0]")) < 18:
        return "Node 18+ required"
    run("tree_r3.cjs", "--check")
    run("tree_tests.cjs")
    run("motion.cjs")
    run("motion_test.cjs")
    rail = json.loads((root / "blocking.json").read_text(encoding="utf-8"))
    check(rail["fps"] == 30 and rail["checks"]["totalFrames"] == 5700
          and len(rail["frames"]) == 5280, "Wrong survey clock")
    return "passed"


def stage(source, output):
    check(sys.version_info >= (3, 11), "Python 3.11+ required")
    check(source.is_file() and not source.is_symlink(), "Supply the original ZIP as a local file")
    source = source.resolve(strict=True)
    check(not os.path.lexists(output), "Use a fresh stage directory")
    parent = output.parent.resolve(strict=True)
    dest = parent / output.name
    repo = next((p for p in WORK.parents if (p / ".git").exists() or p.name == "section-zero"),
                WORK.parent)
    if repo.name == "section-zero":
        repo = repo.parent
    check(not dest.is_relative_to(repo), "Stage outside the checkout")
    manifest, inputs = inspect_checkout()
    with TemporaryDirectory(dir=parent, prefix=".direction10-") as tmp:
        work = Path(tmp) / "filmwork"
        supplied = copy_assets(source, work, manifest)
        for name in inputs:
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with local_file(WORK, name).open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            check(sha(target) == inputs[name], "Changed checkout file: " + name)
        status = geometry(work / "r3")
        for name, expected in {**manifest, **inputs}.items():
            check(sha(local_file(work, name)) == expected, "Staged file changed: " + name)
        check(sha(source) == ARCHIVE_SHA256 and inspect_checkout() == (manifest, inputs),
              "Source changed while staging")
        needed = [n for n in ("ffmpeg", "ffprobe") if not shutil.which(n)]
        if not shutil.which(os.getenv("BLENDER") or "blender"):
            needed.append("Blender 4.3.2")
        if status != "passed":
            needed.append("Node 18+")
        if importlib.util.find_spec("numpy") is None:
            needed.append("NumPy")
        for name in ("r3/render_local.py", "r3/check_type.py"):
            if name not in inputs:
                needed.append(name)
        report = dict(archiveSHA256=ARCHIVE_SHA256, dependencies=manifest, checkout=inputs,
                      checkoutDependencies=supplied, geometry=status, missing=needed, freeBytes=shutil.disk_usage(parent).free,
                      blockingSHA256=sha(work/"r3/blocking.json") if status == "passed" else None,
                      next="Check Blender 4.3.2 and verify the private performance separately",
                      renderVerified=False)
        # Reserve the destination exclusively. Never replace an existing folder.
        dest.mkdir(mode=0o700)
        work.rename(dest / "filmwork")
        with (dest/"Stage.json").open("x", encoding="utf-8") as f:
            json.dump(report, f, indent=2, sort_keys=True)
            f.write("\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        result = stage(args.archive, args.destination)
    except (ValueError, OSError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Staging failed: {exc}\n")
    print("Verified", len(result["dependencies"]), "assets and",
          len(result["checkout"]), "checkout files. Geometry:", result["geometry"])
    if result["missing"]:
        print("Missing prerequisites:", ", ".join(result["missing"]))
    print("Free GiB:", round(result["freeBytes"]/1024**3, 1))
    print("Next:", result["next"])
    print("For automatic marks also check CPU torch and torchaudio 2.7.1 and the model cache.")
    print("No private performance or production render has been verified.")


if __name__ == "__main__":
    main()

