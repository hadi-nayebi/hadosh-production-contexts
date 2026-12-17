#!/usr/bin/env python3
"""skill_bias_check — one-sided skill bias gate (Hadi 2026-12-16 13:21-13:22, D32).

Hadi: skills/examples are the project's growing memory, but the bias is
ONE-SIDED — it may only exclude bad/low-quality traits; it must never narrow
legitimate variation (composition, metaphor, colour within palette, framing).

Every craft bullet in a skill file must therefore declare which side it is on:

  - [floor: <defect excluded>] <line> [<example/run evidence>]
        Forbids a named defect. Must carry evidence (a bad example or a run
        where the defect shipped). Narrowing language ("copy this look",
        "same composition", "always use <style>") in a floor line refuses:
        that is taste narrowing wearing a floor tag.
  - [decision: <source>] <line>
        A choice Hadi (or an approved stamp) actually made, e.g. 13 arrows.
        Source must name Hadi, an approved/stamped artifact, a standards id,
        or an r-/n- note. An unsourced "decision" is the author's taste
        promoted to law, so it refuses.
  - example: category=workshop|computer-space verdict=good|bad
             trait=<trait shown/excluded> ref=<path or sha>
        Example-set entries. A bad example must name the trait it excludes;
        a good example must name the trait it demonstrates (never "the look").
        Categories are Hadi's two: workshop vs computer space, shown paired
        so shared grammar and real differences are both visible.

Untagged bullets refuse in strict mode. --audit reports counts and exits 0,
for measuring migration debt on skills written before D32 without pretending
they pass.

Usage: skill_bias_check.py [--audit] SKILL.md [SKILL.md ...]
       skill_bias_check.py --selftest
Exit 0 pass / audit, 1 violations, 2 usage.
"""
import os
import re
import sys
import tempfile

BULLET = re.compile(r"^[ \t]*[-*+] (.*\S)\s*$")
FENCE = re.compile(r"^[ \t]*(```|~~~)")
FLOOR = re.compile(r"^\[floor:\s*([^\]]+)\]\s*(.+)$", re.I)
DECISION = re.compile(r"^\[decision:\s*([^\]]+)\]\s*(.+)$", re.I)
EXAMPLE = re.compile(r"^example:\s*(.+)$", re.I)
EVIDENCE = re.compile(r"\[[^\]]+\]\s*$")
SOURCE_OK = re.compile(
    r"(hadi|approved|stamp|standards?\b|\b[TVAS]\d+\b|\br-\d+\b|\bn-\d+\b|unit[- ]?\d+)",
    re.I,
)
NARROWING = re.compile(
    r"(copy (this|the) (look|style|composition)|same (look|style|composition|framing) as"
    r"|match the (look|style)|always use|in the style of|look like the example"
    # TLDR-1337 review plants: narrowing synonyms escaped ("always match the
    # reference framing exactly", "replicate the approved composition panel
    # for panel" both passed). Verb+target and panel-for-panel shapes refuse;
    # a negated verb ("never copy the reference composition") is a floor.
    r"|\b(match|replicate|mirror|copy|reproduce|imitate)\b[^.\]]*\b(reference|approved|example|composition|framing|layout|look|style)\b"
    r"|\b(panel|frame|shot)[- ]for[- ](panel|frame|shot)\b)",
    re.I,
)
NEGATED_NARROWING = re.compile(
    r"\b(never|not|no|avoid|refuse|don'?t|do not)\b[^.\]]*\b(match|replicate|mirror|copy|reproduce|imitate)\b",
    re.I,
)
DEFECT_WORDS = re.compile(
    r"(illegib|unreadab|typed|stock|continuity|split|seam|double|missing|wrong|"
    r"off-brief|noise|covering|covers|overlap|clutter|invisible|unlabelled|unlabeled|"
    r"generic|flat|pretend|repeat|duplicat|break|fail|reject|defect|error|drift)",
    re.I,
)


def check_text(text, name="<text>", known_notes=None):
    errs = []
    counts = {"floor": 0, "decision": 0, "example": 0, "untagged": 0}
    in_fence = False
    for i, raw in enumerate(text.splitlines(), 1):
        if FENCE.match(raw):
            in_fence = not in_fence
            continue
        if in_fence:  # quoted example is not a craft line
            continue
        m = BULLET.match(raw)
        if not m:
            continue
        body = m.group(1).strip()
        # A bold-wrapped tag is still the tag: **[floor: x]** / **example:**
        body = re.sub(r"^\*\*(\[(?:floor|decision):[^\]]+\])\*\*\s*", r"\1 ", body, flags=re.I)
        body = re.sub(r"^\*\*(example:)\*\*\s*", r"\1 ", body, flags=re.I)
        if body.startswith("("):  # placeholder lines like "(none yet...)"
            continue
        ex = EXAMPLE.match(body)
        if ex:
            counts["example"] += 1
            pairs = re.findall(r"(\w+)=([^\s]+(?: [^=\s]+)*?)(?=\s+\w+=|$)", ex.group(1))
            keys = [k for k, _ in pairs]
            for k in sorted(set(keys)):
                if keys.count(k) > 1:
                    errs.append(f"{name}:{i}: example field {k}= given {keys.count(k)} times (last value must not hide the first)")
            fields = dict(pairs)
            cat = fields.get("category", "")
            verdict = fields.get("verdict", "")
            if cat not in ("workshop", "computer-space"):
                errs.append(f"{name}:{i}: example category must be workshop|computer-space, got {cat!r}")
            if verdict not in ("good", "bad"):
                errs.append(f"{name}:{i}: example verdict must be good|bad, got {verdict!r}")
            if not fields.get("trait"):
                errs.append(f"{name}:{i}: example without trait= (a {verdict or '?'} example must name the trait it {'excludes' if verdict == 'bad' else 'demonstrates'}, never 'the look')")
            if not fields.get("ref"):
                errs.append(f"{name}:{i}: example without ref= (path or sha of the page shown)")
            continue
        fl = FLOOR.match(body)
        if fl:
            counts["floor"] += 1
            defect, line = fl.group(1).strip(), fl.group(2).strip()
            if len(defect) < 3 or not DEFECT_WORDS.search(defect):
                errs.append(f"{name}:{i}: floor tag does not name a defect: {defect!r}")
            if not EVIDENCE.search(line):
                errs.append(f"{name}:{i}: floor line without [evidence] (bad example or run where the defect shipped)")
            if NARROWING.search(line) and not NEGATED_NARROWING.search(line):
                errs.append(f"{name}:{i}: floor line narrows legitimate variation (one-sided bias only): {line[:80]}")
            continue
        de = DECISION.match(body)
        if de:
            counts["decision"] += 1
            source, line = de.group(1).strip(), de.group(2).strip()
            if not SOURCE_OK.search(source):
                errs.append(f"{name}:{i}: decision without a sourced origin (Hadi/approved/standards id/r-/n-): {source!r}")
            elif known_notes is not None:
                # r-1094 minor (owner-scored L2xI3, fixed same wake): a cited
                # r-/n- note must exist; r-9999 passed SOURCE_OK before.
                for nid in re.findall(r"\b([rn]-\d+)\b", source, re.I):
                    if nid.lower() not in known_notes:
                        errs.append(f"{name}:{i}: decision source cites nonexistent note {nid}")
            continue
        counts["untagged"] += 1
        errs.append(f"{name}:{i}: untagged craft line (must be [floor: defect], [decision: source], or example:): {body[:80]}")
    return errs, counts


def selftest():
    cases = [
        # (text, should_pass, label)
        ("- [floor: typed captions under art] Lettering lives in balloons, never typed under the picture. [U6 draft r2]\n", True, "floor ok"),
        ("- [decision: Hadi 13:21, V1] Every local space is an object with 13 arrows.\n", True, "decision ok"),
        ("- example: category=computer-space verdict=bad trait=typed-caption-under-art ref=plans/x/p3.png\n", True, "bad example ok"),
        ("- example: category=workshop verdict=good trait=hand-lettered-balloon-clear-of-art ref=unit-01/p2.png\n", True, "good example ok"),
        ("- Use a warm palette and centred composition.\n", False, "untagged taste refused"),
        ("- [floor: style] Copy this look for every panel. [r1]\n", False, "floor without defect + narrowing refused"),
        ("- [floor: illegible lettering] Balloons must stay readable at phone width.\n", False, "floor without evidence refused"),
        ("- [floor: split frame] Always use the same composition as the example. [U8S3P4]\n", False, "narrowing floor refused"),
        ("- [decision: my preference] Arrows are always gold.\n", False, "unsourced decision refused"),
        ("- example: category=computer-space verdict=bad ref=plans/x/p3.png\n", False, "bad example without trait refused"),
        ("- example: category=space verdict=good trait=glow ref=x.png\n", False, "bad category refused"),
        ("- [floor: illegible captions] Always match the reference framing exactly. [U6 v4]\n", False, "narrowing synonym match-reference refused (TLDR-1337)"),
        ("- [floor: illegible captions] Replicate the approved composition panel for panel. [U6 v4]\n", False, "narrowing synonym replicate/panel-for-panel refused (TLDR-1337)"),
        ("- [floor: split frame] Never copy the reference composition; vary framing freely. [U6 v4]\n", True, "negated narrowing is a floor, passes (TLDR-1337)"),
        ("- (none yet; lines here carry Hadi-Ref)\n", True, "placeholder skipped"),
        ("# heading\n\nprose is not a craft line\n", True, "prose skipped"),
    ]
    cases += [
        ("- [decision: r-1085] Thirteen arrows.\n", True, "decision existing note ok"),
        ("- [decision: r-9999] Thirteen arrows.\n", False, "decision nonexistent note refused (r-1094)"),
        ("  - Always use the same composition as the example.\n", False, "indented untagged refused"),
        ("* Always use the same composition as the example.\n", False, "star bullet untagged refused"),
        ("+ Always use the same composition as the example.\n", False, "plus bullet untagged refused"),
        ("\t- [floor: illegible captions] Balloons stay readable. [U6]\n", True, "indented floor ok"),
        ("```\n- Always use the same composition.\n```\n", True, "fenced example is not a craft line"),
        ("- example: category=space category=workshop verdict=bad trait=x ref=y\n", False, "duplicate example field refused"),
        ("- **[floor: illegible captions]** Always match the reference framing. [U6]\n", False, "bold floor tag narrowing refused"),
    ]
    ok = 0
    for text, should_pass, label in cases:
        errs, _ = check_text(text, "plant", known_notes={"r-1085"})
        passed = not errs
        if passed == should_pass:
            ok += 1
        else:
            print(f"FAIL {label}: expected pass={should_pass} errs={errs}")
    cli = [main(["--selftest", "extra"]) == 2, main(["--bogus", "x.md"]) == 2,
           main(["--audit", "--audit", "x.md"]) == 2]
    ok += sum(cli)
    total = len(cases) + len(cli)
    print(f"selftest {ok}/{total}")
    return 0 if ok == total else 1


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    audit = argv[:1] == ["--audit"]
    files = argv[1:] if audit else argv
    if not files or any(a.startswith("--") for a in files):
        print(__doc__)
        return 2
    known = set()
    hq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hq")
    for lead in ("inbox_ravi", "inbox_noema"):
        d = os.path.join(hq, lead)
        if os.path.isdir(d):
            for fn in os.listdir(d):
                m = re.match(r"([rn]-\d+)", fn, re.I)
                if m:
                    known.add(m.group(1).lower())
    all_errs = []
    for f in files:
        if not os.path.isfile(f):
            print(f"{f}: not a file")
            return 2
        try:
            text = open(f, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"{f}: unreadable ({exc.__class__.__name__})")
            return 2
        errs, counts = check_text(text, f, known_notes=known or None)
        print(f"{f}: floor={counts['floor']} decision={counts['decision']} "
              f"example={counts['example']} untagged={counts['untagged']} violations={len(errs)}")
        all_errs += errs
    for e in all_errs:
        print(" ", e)
    if audit:
        print(f"audit: {len(all_errs)} violation(s) across {len(files)} file(s) (exit 0, migration debt)")
        return 0
    return 1 if all_errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
