"""Every RENDER POLICY line in the custom skills carries Hadi's current draft rule
(Dec 25, 2026 16:31 every 3rd frame / 10 fps; 16:37 half size). Known-bad: the
old '15 fps = odd frames' wording (REV-SYS-DRAFT-POLICY-3 hole)."""
import glob, os, sys

def problems(paths):
    out, seen = [], 0
    for p in paths:
        for n, line in enumerate(open(p, encoding="utf-8"), 1):
            if "RENDER POLICY:" not in line or line.lstrip().startswith("- [SUPERSEDED"):
                continue
            seen += 1
            if "every 3rd frame" not in line or "15 fps = odd" in line or "512x288" not in line or "samples 1" not in line or "640x360" in line:
                out.append(f"{p}:{n}")
    if seen == 0:
        out.append("no RENDER POLICY lines found")
    return out

def main():
    root = os.path.expanduser("~/workspace/custom-skills")
    live = problems(sorted(glob.glob(f"{root}/*/SKILL.md")))
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        bad = os.path.join(d, "SKILL.md")
        open(bad, "w").write("- RENDER POLICY: fast DRAFT (half resolution 640x360, 15 fps = odd frames)\n")
        good = os.path.join(d, "G.md")
        open(good, "w").write("- RENDER POLICY: fast DRAFT (every 3rd frame ... 40% resolution 512x288, Cycles samples 1)\n")
        empty = os.path.join(d, "E.md"); open(empty, "w").write("nothing\n")
        kb_ok = bool(problems([bad])) and not problems([good]) and bool(problems([empty]))
    print("live problems:", live or "none"); print("known-bad/known-good:", "OK" if kb_ok else "FAIL")
    sys.exit(0 if (not live and kb_ok) else 1)

if __name__ == "__main__":
    main()
