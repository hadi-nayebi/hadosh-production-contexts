#!/usr/bin/env python3
"""Latest-review census for the job-type catalog.

The canonical type path comes from ASSIGNMENT.md (`<group>/<TYPE>.md`), never
from a glob. Shadow files with the same stem elsewhere (for example the stale
`assets/` duplicate tree or superseded reviews in `reviews/`) are reported as
warnings and are never used as the type being checked.

Usage:
  review_census.py [--json]
  review_census.py --selftest

Exit 0 means the census ran; stale latest reviews are data in the output.
Exit 2 means the census input itself is broken (missing assignment/review
directory, an unparseable review name, or a reviewed type with no canonical
assignment row/file).

A file in `_reviews/` whose name carries a delimited `attack` or `probe`
token (e.g. `REVIEW-CHECK-GATE-noema-attack-1213.md`) is a gate
attack/probe note, not a canonical `<TYPE>-<ravi|noema>-r<N>.md` review:
it is listed separately as non-canonical and never counted or refused on.
A named owner note (`<TYPE>-<ravi|noema>-resp-<word>.md`, e.g. resp-legib)
and a run cross-review note (`...-crossreview-<word>.md`) are likewise
non-canonical: listed, never counted, never refused on. Any other unparseable name (e.g. `X-ONE-noema-rX.md`, a canonical-looking
name with a broken round) is still an error: silently ignoring it would
hide a review that was meant to count.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEW_RE = re.compile(r"^(.+)-(ravi|noema)-r(\d+)\.md$")
RESP_RE = re.compile(r"^.+-(ravi|noema)-resp\d+\.md$")  # owner responses, not reviews (dispute_state.py owns them)
NONCANONICAL_RE = re.compile(r"(?:^|-)(?:attack|probe|crossreview)(?:-|$)")
RESP_WORD_RE = re.compile(r"^.+-(ravi|noema)-resp-[a-z]+\.md$")  # named owner note, not resp<N> (dispute_state.py owns resp<N>)
ASSIGNMENT_RE = re.compile(
    r"^\|\s*\d+\s*\|\s*([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*\|\s*([a-z]+)\s*\|",
    re.M,
)
SHADOW_EXCLUDE = {"_reviews", "_writer", "__pycache__"}
# WAKEUP rename (Hadi 2026-12-16 22:19, D61): legacy type kept unlisted
# until phase 4; its old reviews are history, not a census refusal.
# Mirrors RENAMED in producer_check.py / check_types.py. The exemption
# holds only while the renamed target has an ASSIGNMENT row.
RENAMED = {"OPS-LANE-TLDR": "OPS-LANE-WAKEUP"}


def catalog_phrase(written, assigned, reviewed):
    """Denominator rule (Ravi 2026-12-16): counted = ASSIGNMENT row AND
    canonical cross-review; other written files are unlisted drafts."""
    counted = set(written) & set(assigned) & set(reviewed)
    drafts = sorted(set(written) - counted)
    phrase = f"{len(counted)} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return phrase, counted, drafts


def written_types(root):
    out = set()
    for path in sorted(root.glob("*/*.md")):
        if path.parent.name.startswith("_"):
            continue
        match = re.search(r"^type_id:\s*(\S+)", path.read_text(encoding="utf-8", errors="replace"), re.M)
        if match and re.fullmatch(r"[A-Z][A-Z0-9-]*", match.group(1)):
            out.add(match.group(1))
    return out


def assignment_map(root):
    text = (root / "ASSIGNMENT.md").read_text(encoding="utf-8")
    return {type_id: group for type_id, group in ASSIGNMENT_RE.findall(text)}


def latest_reviews(root):
    reviews = []
    errors = []
    noncanonical = []
    for path in sorted((root / "_reviews").glob("*.md")):
        if path.name == "README.md":
            continue
        if RESP_RE.match(path.name):
            continue
        if RESP_WORD_RE.match(path.name):
            noncanonical.append(path.name)
            continue
        match = REVIEW_RE.match(path.name)
        if not match:
            if NONCANONICAL_RE.search(path.stem):
                noncanonical.append(path.name)
            else:
                errors.append(f"unparseable review filename: {path.name}")
            continue
        reviews.append(
            {
                "type": match.group(1),
                "reviewer": match.group(2),
                "round": int(match.group(3)),
                "path": path,
            }
        )
    latest = {}
    for review in reviews:
        current = latest.get(review["type"])
        if current is None or review["round"] > current["round"]:
            latest[review["type"]] = review
    return reviews, latest, errors, noncanonical


def shadow_files(root, reviewed_types, canonical):
    shadows = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if rel.parts[0] in SHADOW_EXCLUDE:
            continue
        if path.stem in reviewed_types and path != canonical.get(path.stem):
            shadows.append(str(rel))
    return shadows


def run_census(root=ROOT, checker=None):
    root = Path(root)
    if not (root / "ASSIGNMENT.md").exists() or not (root / "_reviews").is_dir():
        return {"errors": ["ASSIGNMENT.md or _reviews/ missing"], "noncanonical_files": []}

    groups = assignment_map(root)
    reviews, latest, errors, noncanonical = latest_reviews(root)
    canonical = {}
    results = []

    for type_id in sorted(latest):
        group = groups.get(type_id)
        if group is None:
            if RENAMED.get(type_id) in groups:
                continue  # legacy renamed type: unlisted draft, reviews are history
            errors.append(f"{type_id}: no ASSIGNMENT.md row")
            continue
        type_path = root / group / f"{type_id}.md"
        canonical[type_id] = type_path
        if not type_path.exists():
            errors.append(f"{type_id}: canonical type missing: {group}/{type_id}.md")
            continue

        review = latest[type_id]
        if checker is None:
            proc = subprocess.run(
                [sys.executable, str(root / "review_check.py"), str(review["path"]), str(type_path)],
                text=True,
                capture_output=True,
                check=False,
            )
            passed = proc.returncode == 0
            detail = (proc.stdout + proc.stderr).strip().replace("\n", " | ")
        else:
            detail = checker(review["path"], type_path)
            passed = not detail
            detail = "OK review deep enough" if passed else detail

        results.append(
            {
                "type": type_id,
                "reviewer": review["reviewer"],
                "round": review["round"],
                "review": str(review["path"].relative_to(root)),
                "canonical_type": str(type_path.relative_to(root)),
                "pass": passed,
                "detail": detail,
            }
        )

    reviewed = set(latest) | {RENAMED[r] for r in latest if r in RENAMED}
    phrase, counted, drafts = catalog_phrase(written_types(root), set(groups), reviewed)
    return {
        "review_files": len(reviews),
        "types_reviewed": len(latest),
        "counted": len(counted),
        "unlisted_drafts": drafts,
        "catalog_phrase": phrase,
        "pass": sum(1 for item in results if item["pass"]),
        "stale": [item for item in results if not item["pass"]],
        "results": results,
        "shadow_files": shadow_files(root, set(latest), canonical),
        "noncanonical_files": noncanonical,
        "errors": errors,
    }


def print_noncanonical(census):
    files = census.get("noncanonical_files") or []
    if files:
        print(f"  non-canonical attack/probe files ignored ({len(files)}):")
        for name in files:
            print(f"    {name}")


def print_text(census):
    if census["errors"]:
        print("review_census: REFUSED")
        for error in census["errors"]:
            print(f"  {error}")
        print_noncanonical(census)
        return
    print(
        "review_census: "
        f"{census['review_files']} files, {census['catalog_phrase']}, "
        f"{census['pass']} PASS, {len(census['stale'])} stale"
    )
    for item in census["stale"]:
        print(
            f"  STALE {item['type']} {item['reviewer']} r{item['round']} "
            f"vs {item['canonical_type']}: {item['detail']}"
        )
    if census["shadow_files"]:
        print(f"  shadow files ignored ({len(census['shadow_files'])}):")
        for path in census["shadow_files"]:
            print(f"    {path}")
    print_noncanonical(census)


def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "asset").mkdir()
        (root / "assets").mkdir()
        (root / "reviews").mkdir()
        (root / "_reviews").mkdir()
        (root / "ASSIGNMENT.md").write_text(
            "| 1 | X-ONE | asset | Ravi | Noema | written |\n", encoding="utf-8"
        )
        (root / "asset" / "X-ONE.md").write_text("---\ntype_id: X-ONE\n---\ncanonical\n", encoding="utf-8")
        (root / "tldr").mkdir()
        (root / "tldr" / "TLDR-NOEMA.md").write_text("---\ntype_id: TLDR-NOEMA\n---\ndraft\n", encoding="utf-8")
        (root / "assets" / "X-ONE.md").write_text("stale duplicate\n", encoding="utf-8")
        (root / "reviews" / "X-ONE.md").write_text("superseded review\n", encoding="utf-8")
        (root / "_reviews" / "X-ONE-noema-r1.md").write_text("old\n", encoding="utf-8")
        (root / "_reviews" / "X-ONE-noema-r2.md").write_text("new\n", encoding="utf-8")
        # Planted non-canonical gate notes: must be listed, never counted,
        # and must not refuse the census.
        (root / "_reviews" / "REVIEW-CHECK-GATE-noema-attack-1213.md").write_text(
            "attack\n", encoding="utf-8"
        )
        (root / "_reviews" / "X-ONE-ravi-probe-1.md").write_text("probe\n", encoding="utf-8")
        (root / "_reviews" / "X-ONE-ravi-resp-legib.md").write_text("note\n", encoding="utf-8")
        (root / "_reviews" / "X-ONE-ravi-crossreview-job3.md").write_text("note\n", encoding="utf-8")

        seen = []

        def checker(review, typ):
            seen.append((review.name, str(typ.relative_to(root))))
            return ""

        census = run_census(root, checker=checker)
        checks = [
            census["errors"] == [],
            census["review_files"] == 2,
            census["types_reviewed"] == 1,
            census["counted"] == 1,
            census["unlisted_drafts"] == ["TLDR-NOEMA"],
            census["catalog_phrase"] == "1 counted + 1 unlisted draft (TLDR-NOEMA)",
            census["pass"] == 1,
            seen == [("X-ONE-noema-r2.md", "asset/X-ONE.md")],
            census["shadow_files"] == ["assets/X-ONE.md", "reviews/X-ONE.md"],
            census["noncanonical_files"]
            == ["REVIEW-CHECK-GATE-noema-attack-1213.md", "X-ONE-ravi-crossreview-job3.md",
                "X-ONE-ravi-probe-1.md", "X-ONE-ravi-resp-legib.md"],
        ]

        # Planted malformed canonical-looking name (broken round): still
        # flagged as an error, canonical counts unchanged.
        (root / "_reviews" / "X-ONE-noema-rX.md").write_text("broken\n", encoding="utf-8")
        broken = run_census(root, checker=checker)
        checks += [
            broken["errors"] == ["unparseable review filename: X-ONE-noema-rX.md"],
            broken["review_files"] == 2,
            broken["types_reviewed"] == 1,
            broken["noncanonical_files"] == census["noncanonical_files"],
        ]
        # Planted WAKEUP rename (D61): legacy OPS-LANE-TLDR file + old
        # review beside assigned OPS-LANE-WAKEUP must be an unlisted
        # draft, never a refusal. Without the renamed target assigned,
        # the same legacy review still errors (checked by removal).
        (root / "ops").mkdir()
        (root / "ops" / "OPS-LANE-WAKEUP.md").write_text(
            "---\ntype_id: OPS-LANE-WAKEUP\n---\ncanonical\n", encoding="utf-8")
        (root / "ops" / "OPS-LANE-TLDR.md").write_text(
            "---\ntype_id: OPS-LANE-TLDR\n---\nlegacy\n", encoding="utf-8")
        (root / "_reviews" / "OPS-LANE-WAKEUP-noema-r1.md").write_text("new\n", encoding="utf-8")
        (root / "_reviews" / "OPS-LANE-TLDR-noema-r1.md").write_text("old\n", encoding="utf-8")
        with open(root / "ASSIGNMENT.md", "a", encoding="utf-8") as fh:
            fh.write("| 2 | OPS-LANE-WAKEUP | ops | Ravi | Noema | written |\n")
        renamed = run_census(root, checker=checker)
        checks += [
            renamed["errors"] == ["unparseable review filename: X-ONE-noema-rX.md"],
            renamed["counted"] == 2,
            renamed["unlisted_drafts"] == ["OPS-LANE-TLDR", "TLDR-NOEMA"],
            renamed["catalog_phrase"]
            == "2 counted + 2 unlisted drafts (OPS-LANE-TLDR, TLDR-NOEMA)",
        ]
        (root / "ASSIGNMENT.md").write_text(
            "| 1 | X-ONE | asset | Ravi | Noema | written |\n", encoding="utf-8")
        orphan_legacy = run_census(root, checker=checker)
        checks += [
            "OPS-LANE-TLDR: no ASSIGNMENT.md row" in orphan_legacy["errors"],
            "OPS-LANE-WAKEUP: no ASSIGNMENT.md row" in orphan_legacy["errors"],
        ]
        print(f"review_census selftest {sum(checks)}/{len(checks)}")
        return 0 if all(checks) else 3


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv not in ([], ["--json"]):
        print(__doc__)
        return 2
    census = run_census()
    if argv == ["--json"]:
        print(json.dumps(census, indent=2, sort_keys=True))
    else:
        print_text(census)
    return 2 if census["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
