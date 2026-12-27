"""SYS-VOICE-CATCHUP-NOTE probe: VOICE rule vs structured outage record.

Desired: a text-only reply inside a disclosed outage window is covered only
when a later catch-up voice note names (covers) that window; a text-only
reply outside any outage still fires; no catch-up / wrong window / malformed
record still fires, malformed named.
Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-voice-catchup-note/probe.py
"""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

OUTAGE = {"id": "V-0855", "start": "2026-12-26T08:55:00-05:00",
          "end": "2026-12-26T09:16:00-05:00", "disclosed": True,
          "catchup": {"t": "2026-12-26T09:18:00-05:00",
                      "path": "~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.mp3",
                      "covers_start": "2026-12-26T08:55:00-05:00",
                      "covers_end": "2026-12-26T09:16:00-05:00"}}


def voice_findings(reply_t, outages):
    ctx = {"chat": [{"role": "assistant", "kind": "message", "t": reply_t,
                     "text": "text only reply"}],
           "voice_outages": outages}
    return D.r_voice(ctx)


def covered(record):
    """Catalogue check: True only when the fixed in-window reply is covered
    with no VOICE finding at all (malformed records name themselves)."""
    return not voice_findings("2026-12-26T08:58:00-05:00", {"items": [record]})


CASES = []


def case(name, reply_t, outages, want_fires):
    got = voice_findings(reply_t, outages)
    ok = bool(got) == want_fires
    CASES.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}: findings={len(got)} want_fires={want_fires}"
          + (f" [{got[0]['evidence'][:90]}]" if got else ""))


def variant(**kw):
    o = copy.deepcopy(OUTAGE)
    o.update(kw)
    return {"items": [o]}


case("covered in-window reply", "2026-12-26T08:58:00-05:00", {"items": [OUTAGE]}, False)
case("boundary reply at start", "2026-12-26T08:55:00-05:00", {"items": [OUTAGE]}, False)
case("boundary reply at end", "2026-12-26T09:16:00-05:00", {"items": [OUTAGE]}, False)
case("known-bad reply outside outage", "2026-12-26T09:40:00-05:00", {"items": [OUTAGE]}, True)
case("known-bad reply 1s after end", "2026-12-26T09:16:01-05:00", {"items": [OUTAGE]}, True)
case("known-bad reply 1s before start", "2026-12-26T08:54:59-05:00", {"items": [OUTAGE]}, True)
case("outage, no catch-up yet", "2026-12-26T08:58:00-05:00", variant(catchup=None), True)
case("catch-up covers another window", "2026-12-26T08:58:00-05:00",
     variant(catchup={**OUTAGE["catchup"], "covers_start": "2026-12-26T07:00:00-05:00",
                      "covers_end": "2026-12-26T07:30:00-05:00"}), True)
case("catch-up before the reply", "2026-12-26T08:58:00-05:00",
     variant(catchup={**OUTAGE["catchup"], "t": "2026-12-26T08:56:00-05:00"}), True)
case("undisclosed outage", "2026-12-26T08:58:00-05:00", variant(disclosed=False), True)
case("disclosed missing", "2026-12-26T08:58:00-05:00",
     {"items": [{k: v for k, v in OUTAGE.items() if k != "disclosed"}]}, True)
case("no outage record at all", "2026-12-26T08:58:00-05:00", None, True)
case("empty items", "2026-12-26T08:58:00-05:00", {"items": []}, True)
# malformed shapes: named finding + reply still fires (never silent cover)
for name, outages in [
        ("items not a list", {"items": {}}),
        ("container is a list", [OUTAGE]),
        ("container falsy 0", 0),
        ("container falsy False", False),
        ("container falsy ''", ""),
        ("item not an object", {"items": ["x"]}),
        ("end before start", variant(end="2026-12-26T08:00:00-05:00")),
        ("unparseable start", variant(start="soon")),
        ("bool start", variant(start=True)),
        ("nan end", variant(end=float("nan"))),
        ("catch-up path missing", variant(catchup={k: v for k, v in OUTAGE["catchup"].items()
                                                   if k != "path"})),
        ("catch-up path not audio", variant(catchup={**OUTAGE["catchup"], "path": "notes.txt"})),
        ("covers inverted", variant(catchup={**OUTAGE["catchup"],
                                             "covers_start": "2026-12-26T09:16:00-05:00",
                                             "covers_end": "2026-12-26T08:55:00-05:00"})),
        ("duplicate ids", {"items": [OUTAGE, copy.deepcopy(OUTAGE)]}),
        ("malformed file marker", {"malformed": True}),
]:
    case(f"malformed: {name}", "2026-12-26T08:58:00-05:00", outages, True)

# known-bad catalogue over the outage record (base = covered)
import known_bad_shapes as kbs
try:
    rep = kbs.assert_all_fail(
        covered, copy.deepcopy(OUTAGE),
        allow_surviving={
            ("set_equality_both_ways", "<root> extra entry invented"):
                "record carries free fields (note/source) by design",
            ("set_equality_both_ways", "catchup extra entry invented"):
                "catchup carries free fields by design; t/path/covers are read",
            ("enum_and_spelling", "id string -> ' V-0855 '"):
                "id is a label only; coverage reads window+catch-up, duplicates still named",
            ("enum_and_spelling", "id string -> 'FOO'"):
                "id is a label only; any non-empty id names the record",
            ("enum_and_spelling", "id string -> 'V-0855+x'"):
                "id is a label only; any non-empty id names the record",
            ("enum_and_spelling", "id non-ASCII digit suffix"):
                "id is a label only; any non-empty id names the record",
            ("proof_not_content_bound", "id data mutated, proof untouched"):
                "id is a label only; window+catch-up are the proof",
            **{("enum_and_spelling", f"{f} string -> ' {v} '"):
               "padded spelling parses to the same instant/file; no coverage change"
               for f, v in [("start", OUTAGE["start"]), ("end", OUTAGE["end"]),
                            ("catchup.t", OUTAGE["catchup"]["t"]),
                            ("catchup.path", OUTAGE["catchup"]["path"]),
                            ("catchup.covers_start", OUTAGE["catchup"]["covers_start"]),
                            ("catchup.covers_end", OUTAGE["catchup"]["covers_end"])]},
        },
        # not applicable: matrix_improper/extent_vs_origin (no geometry),
        # identity_swap_count_preserving/duplicate_keep_last (single record;
        # duplicate ids probed directly), one_side_only/boundary_and_span/
        # timestamp_value (bounds probed directly), tolerance_perturbation
        # (exact comparison), bool_fraction_as_int/nonfinite_value (no numeric
        # fields; bool/NaN times probed directly), declared_evidence_skipped/
        # malformed_mixed_entries/wrong_container (container shapes probed
        # directly above)
        allow_not_applicable=["matrix_improper", "extent_vs_origin",
                              "identity_swap_count_preserving", "duplicate_keep_last",
                              "one_side_only", "boundary_and_span", "timestamp_value",
                              "tolerance_perturbation", "bool_fraction_as_int",
                              "nonfinite_value", "declared_evidence_skipped",
                              "malformed_mixed_entries", "wrong_container"])
    mut = sum(r["mutants"] for r in rep.values())
    print(f"PASS catalogue: mutants={mut} survivors allowed by name in probe.py")
    CASES.append(True)
except AssertionError as e:
    print(f"FAIL catalogue: {e}")
    CASES.append(False)

print(f"PROBE {'PASS' if all(CASES) else 'FAIL'} {sum(CASES)}/{len(CASES)}")
sys.exit(0 if all(CASES) else 1)
