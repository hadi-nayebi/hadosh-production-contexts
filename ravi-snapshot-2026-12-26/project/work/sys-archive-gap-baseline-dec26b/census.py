"""SYS-ARCHIVE-GAP-BASELINE-DEC26B census: the three gap keys x
{source fix landed in worker_build, census-bound baseline recorded}.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26b/census.py
"""
import collections, json, os, re, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
SKILL = os.path.expanduser("~/workspace/custom-skills/worker_build/SKILL.md")
KEYS = {
    "worker build rule 1": "one entry per command and the log is that command's output alone",
    "checked copy vs live source": "A check that reads a copy",
    "worker review critical boundary value": "probed at the boundary value itself",
}


def canon(k):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", k.lower()).split())


def main():
    arch = [json.loads(l) for l in
            open(os.path.join(OPS, "review-archive.jsonl")) if l.strip()]
    baselines = json.load(open(os.path.join(
        OPS, "review-method", "gap-baselines.json")))
    skill = open(SKILL).read()
    print(f"archive items {len(arch)}")
    ok = True
    for key, marker in KEYS.items():
        rows = [r for r in arch if canon(r.get("repeat_key", "")) == key]
        disp = collections.Counter(r.get("disposition") for r in rows)
        base = baselines.get(key)
        fix = marker in skill
        at_fix = [r for r in rows if not base
                  or (r.get("t") or "") <= base.get("t", "")]
        bound = bool(base) and base.get("count_at_fix") == len(at_fix) \
            and base.get("fix_job") == "SYS-ARCHIVE-GAP-BASELINE-DEC26B"
        print(f"{key}: total {len(rows)} at_fix {len(at_fix)} "
              f"{dict(sorted(disp.items()))} "
              f"source_fix_in_worker_build={fix} baseline={base} bound={bound}")
        ok = ok and fix and bound
    print("CENSUS PASS" if ok else "CENSUS FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
