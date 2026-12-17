#!/usr/bin/env python3
"""TLDR flaw contract check (Hadi 2026-12-16 17:56 via r-1253).

Every TLDR / lead note must make a supervision flaw visible and route it:
exactly one each of
  flaw: <named gap/problem + evidence, or none-found with what was checked>
  action: <mint:<job> | worker:<who> | discuss:<lead> | side-chat:<lane> | direct:<what>>
  owner: <noema|ravi|hadi|lane-name>
A repeated flaw (same slug as a previous report, passed via --prev) must
carry strategy: <what changes> -- repeating a flaw with the same action is
the supervision failure Hadi named. Usage:
  tldr_flaw_check.py <file> [--prev <file>]   exit 0 ok, 1 refused
  tldr_flaw_check.py --selftest
CLI exact (watchdog1048): unknown/duplicate flags, --prev with no value,
extra positionals and unreadable files are usage exit 2, never a
traceback or --selftest extra printing PASS.
Staged rollout: checker + TLDR-NOEMA v3 clause land first (watchdog1758);
batch_gate enforcement after Ravi view (DESIGN_LOG D52), so in-flight
streams are not refused by a contract they have not seen.
"""
import re, sys
OWNERS = {"noema", "ravi", "hadi", "execute", "forward", "reviews",
          "learning", "context", "production", "testb"}
ACTIONS = ("mint:", "worker:", "discuss:", "side-chat:", "direct:")

def unfenced(text):
    # A contract quoted inside a code fence is an example, not the
    # report's own flaw/action/owner lines (objquest136 plant: a fully
    # fenced good block passed with no real lines at all).
    return re.sub(r"(?ms)^[ \t]*(```|~~~).*?(?:^[ \t]*\1[^\n]*$|\Z)", "", text)

def field(text, name):
    # Case/indent/bold variants are the same field (objquest136 plants:
    # "Flaw:", "  flaw:" and "**flaw:**" second lines were invisible,
    # so a duplicate flaw hid behind typography).
    return re.findall(rf"(?mi)^[ \t]{{0,3}}\*{{0,2}}{name}\*{{0,2}}:\*{{0,2}}[ \t]+(.+)$",
                      unfenced(text))

def check(text, prev_text=None):
    errs = []
    vals = {}
    for k in ("flaw", "action", "owner"):
        got = field(text, k)
        if len(got) != 1:
            errs.append(f"needs exactly one {k}: line (found {len(got)})")
        else:
            vals[k] = got[0].strip()
    if "owner" in vals and vals["owner"].lower() not in OWNERS:
        errs.append(f"owner {vals['owner']!r} not a routable owner {sorted(OWNERS)}")
    if "action" in vals:
        if not vals["action"].lower().startswith(ACTIONS):
            errs.append(f"action must start one of {ACTIONS}: {vals['action'][:60]!r}")
        elif not re.search(r"[A-Za-z0-9]", vals["action"].split(":", 1)[1]):
            # watchdog1805 plant: "action: direct:" passed -- a route with
            # no payload routes nothing, same ceremony as no action.
            errs.append(f"action route has empty payload, routes nothing: {vals['action'][:60]!r}")
    if "flaw" in vals and len(vals["flaw"].split()) < 4:
        errs.append("flaw: needs a named gap with evidence (>=4 words), not a label")
    strat_all = field(text, "strategy")
    if strat_all and (len(strat_all) != 1 or len(strat_all[0].split()) < 4):
        # A strategy line present at all must be one real strategy,
        # repeat or not (objquest136: duplicate/one-word strategy
        # passed whenever the flaw did not repeat).
        errs.append("strategy: when present needs exactly one line "
                    "naming what changes (>=4 words)")
    if prev_text and "flaw" in vals:
        prev = field(prev_text, "flaw")
        slug = vals["flaw"].split()[0].strip("[]").lower()
        if prev and prev[0].split()[0].strip("[]").lower() == slug and slug != "none-found":
            strat = strat_all
            if len(strat) != 1 or len(strat[0].split()) < 4:
                errs.append(f"flaw {slug} repeats previous report: needs one strategy: "
                            "line naming what changes, not the same action again")
    return errs

def selftest():
    ok = 0
    good = ("flaw: [gap-stamp-format] first stamp used at/units, parser read ts, "
            "throughput read zero\n"
            "action: direct:normalize stamp + parser alias + malformed RED\n"
            "owner: noema\n")
    assert check(good) == []; ok += 1
    assert check("action: direct:x\nowner: noema\n"); ok += 1          # missing flaw
    assert check(good + "flaw: [x] second flaw line here now\n"); ok += 1  # dup flaw
    assert check(good.replace("owner: noema", "owner: nobody")); ok += 1
    assert check(good.replace("action: direct:", "action: think-about:")); ok += 1
    assert check(good.replace(good.splitlines()[0], "flaw: stuff")); ok += 1
    assert check(good, prev_text=good); ok += 1                          # repeat, no strategy
    assert check(good + "strategy: enforce in batch_gate after one announced wake\n",
                 prev_text=good) == []; ok += 1
    none_found = ("flaw: none-found checked inbox locks census this wake\n"
                  "action: worker:execute drain claimable mirrors\nowner: execute\n")
    assert check(none_found, prev_text=none_found) == []; ok += 1
    assert check(good.replace("action: direct:normalize stamp + parser alias + malformed RED",
                              "action: direct:")); ok += 1       # empty payload refused
    assert check(good.replace("action: direct:normalize stamp + parser alias + malformed RED",
                              "action: worker:  ")); ok += 1     # blank payload refused
    for argv, want in [(["--selftest", "extra"], None), (["f", "--prev"], None),
                       (["f", "extra"], None), (["--bogus"], None),
                       (["f", "--prev", "p", "--prev", "q"], None),
                       (["f", "--prev", "p"], ("f", "p")), (["f"], ("f", None))]:
        assert parse_args(argv) == want, argv; ok += 1
    assert check(good + "Flaw: [other] second flaw hidden by case\n"); ok += 1
    assert check(good + "  flaw: [other] second flaw indented here\n"); ok += 1
    assert check(good + "**flaw:** [other] second flaw bolded here\n"); ok += 1
    assert check("```\n" + good + "```\n"); ok += 1   # fenced example is not the contract
    assert check(good + "strategy: one two three four\n"
                        "strategy: five six seven eight\n"); ok += 1
    assert check(good + "strategy: x\n"); ok += 1
    print(f"tldr_flaw_check selftest {ok}/24 PASS"); return 0

def parse_args(argv):
    """(file, prev_file|None) or None for usage."""
    file, prev, i = None, None, 0
    while i < len(argv):
        a = argv[i]
        if a == "--prev":
            if prev is not None or i + 1 >= len(argv):
                return None
            prev = argv[i + 1]; i += 2; continue
        if a.startswith("-") or file is not None:
            return None
        file = a; i += 1
    return (file, prev) if file else None


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: raise SystemExit(selftest())
    parsed = parse_args(sys.argv[1:])
    if parsed is None:
        print("usage: tldr_flaw_check.py <file> [--prev <file>] | --selftest")
        raise SystemExit(2)
    try:
        prev = open(parsed[1]).read() if parsed[1] else None
        text = open(parsed[0]).read()
    except OSError as e:
        print(f"REFUSED unreadable: {e}"); raise SystemExit(2)
    errs = check(text, prev)
    for e in errs: print(f"REFUSED {e}")
    print("OK" if not errs else f"{len(errs)} refusal(s)")
    raise SystemExit(1 if errs else 0)
