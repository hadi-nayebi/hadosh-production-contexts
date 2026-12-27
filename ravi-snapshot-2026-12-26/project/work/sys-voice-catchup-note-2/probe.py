"""SYS-VOICE-CATCHUP-NOTE-2 probe: huge-int/non-finite numeric times.

Redo of SYS-VOICE-CATCHUP-NOTE (review shortcut Dec 26 2026): a huge-int
time (10**400, valid JSON) in start or catchup.t raised OverflowError out
of r_voice; the record was not named malformed and the whole VOICE rule
died that run. Desired: every time field (start/end/catchup.t/
covers_start/covers_end) refuses huge-int/non-finite/bool by name --
named malformed finding, reply still fires, rule never raises. The
catalogue runs over an epoch-number record so nonfinite_value and
bool_fraction_as_int actually mutate the numeric time fields (round 1
claimed them not applicable over an ISO-string base: wrong, the fields
accept epoch numbers).
Run from PROJ: python3 work/sys-voice-catchup-note-2/probe.py
"""
import copy, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D

EPOCH = 1798293300  # 2026-12-26T08:55:00-05:00
OUTAGE = {"id": "V-0855", "start": "2026-12-26T08:55:00-05:00",
          "end": "2026-12-26T09:16:00-05:00", "disclosed": True,
          "catchup": {"t": "2026-12-26T09:18:00-05:00",
                      "path": "~/workspace/your_files/voice/ravi-2026-12-26-0917-catchup.mp3",
                      "covers_start": "2026-12-26T08:55:00-05:00",
                      "covers_end": "2026-12-26T09:16:00-05:00"}}
EPOCH_OUTAGE = {"id": "V-0855", "start": EPOCH, "end": EPOCH + 1260,
                "disclosed": True,
                "catchup": {"t": EPOCH + 1380,
                            "path": OUTAGE["catchup"]["path"],
                            "covers_start": EPOCH, "covers_end": EPOCH + 1260}}
REPLY = "2026-12-26T08:58:00-05:00"
CASES = []


def findings(outages):
    return D.r_voice({"chat": [{"role": "assistant", "kind": "message",
                                "t": REPLY, "text": "text only reply"}],
                      "voice_outages": outages})


def case(name, outages, want):
    """want = exact finding count; a raise is a FAIL, never a pass."""
    try:
        got = findings(outages)
    except Exception as e:
        CASES.append(False)
        print(f"FAIL {name}: RAISED {type(e).__name__}: {e}")
        return
    ok = len(got) == want
    CASES.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}: findings={len(got)} want={want}"
          + (f" [{got[0]['evidence'][:90]}]" if got else ""))


def variant(field, value):
    o = copy.deepcopy(OUTAGE)
    if field.startswith("catchup."):
        o["catchup"][field.split(".", 1)[1]] = value
    else:
        o[field] = value
    return {"items": [o]}


FIELDS = ["start", "end", "catchup.t", "catchup.covers_start", "catchup.covers_end"]
for field in FIELDS:
    for label, bad in [("huge-int 10**400", 10 ** 400),
                       ("huge-int -(10**400)", -(10 ** 400)),
                       ("inf", float("inf")), ("-inf", float("-inf")),
                       ("nan", float("nan")), ("bool True", True)]:
        # named malformed finding + reply still fires = 2, never a raise
        case(f"{field} {label} named + fires", variant(field, bad), 2)
case("huge-digit string start named + fires", variant("start", "9" * 400), 2)
case("epoch-number window covered", {"items": [EPOCH_OUTAGE]}, 0)
case("covered ISO window still covered", {"items": [OUTAGE]}, 0)
case("reply outside outage still fires",
     {"items": [OUTAGE]}, 0)  # in-window control; outside probed below
try:
    got = D.r_voice({"chat": [{"role": "assistant", "kind": "message",
                               "t": "2026-12-26T09:40:00-05:00",
                               "text": "text only reply"}],
                     "voice_outages": {"items": [OUTAGE]}})
    ok = len(got) == 1
except Exception as e:
    ok, got = False, []
    print(f"FAIL outside-outage raised {e!r}")
CASES.append(ok)
print(f"{'PASS' if ok else 'FAIL'} known-bad reply outside outage fires: findings={len(got)} want=1")


def covered(record):
    return not findings({"items": [record]})


# Catalogue over the epoch-number record: time fields ARE numeric, so
# nonfinite_value (nan/inf/-inf per field) and bool_fraction_as_int
# (True / +0.5 per field) mutate real sites. Fractional epoch is a
# legitimate time, so +0.5 mutants survive by name; True must refuse.
import known_bad_shapes as kbs
try:
    rep = kbs.assert_all_fail(
        covered, copy.deepcopy(EPOCH_OUTAGE),
        allow_surviving={
            ("set_equality_both_ways", "<root> extra entry invented"):
                "record carries free fields (note/source) by design",
            ("set_equality_both_ways", "catchup extra entry invented"):
                "catchup carries free fields by design; t/path/covers are read",
            **{("enum_and_spelling", f"id string -> '{v}'"):
               "id is a label only; coverage reads window+catch-up"
               for v in (" V-0855 ", "FOO", "V-0855+x")},
            ("enum_and_spelling", "id non-ASCII digit suffix"):
                "id is a label only; coverage reads window+catch-up",
            ("proof_not_content_bound", "id data mutated, proof untouched"):
                "id is a label only; window+catch-up are the proof",
            ("enum_and_spelling", f"catchup.path string -> ' {OUTAGE['catchup']['path']} '"):
                "padded spelling parses to the same file; no coverage change",
            **{("bool_fraction_as_int", f"{f} int -> +0.5"):
               "fractional epoch is a legitimate time; window still covers"
               for f in ("start", "end", "catchup.t",
                         "catchup.covers_start", "catchup.covers_end")},
            # window semantics: small shifts of a covering window still
            # cover the reply; coverage, not the exact instant, is judged
            **{("proof_not_content_bound", f"{f} data mutated, proof untouched"):
               "mutated instant still forms a covering window"
               for f in ("start", "end", "catchup.t",
                         "catchup.covers_start", "catchup.covers_end")},
            **{("boundary_and_span", lbl):
               "shifted span still covers the reply instant"
               for lbl in ("start span start -1", "start span start 0",
                           "end span end shifted +500")},
            **{("tolerance_perturbation", f"{f} value x(1+{d})"):
               "later end/catch-up instant still covers the reply"
               for f in ("end", "catchup.t", "catchup.covers_end")
               for d in ("0.0005", "0.004")},
        },
        # not applicable: matrix_improper/extent_vs_origin (no geometry),
        # identity_swap_count_preserving/duplicate_keep_last (single record;
        # duplicate ids probed round 1), one_side_only/boundary_and_span/
        # timestamp_value (bounds probed directly), tolerance_perturbation
        # (exact comparison), declared_evidence_skipped/
        # malformed_mixed_entries/wrong_container (container shapes probed
        # round 1). nonfinite_value and bool_fraction_as_int DO apply:
        # the time fields accept epoch numbers.
        allow_not_applicable=["matrix_improper", "extent_vs_origin",
                              "identity_swap_count_preserving", "duplicate_keep_last",
                              "one_side_only", "timestamp_value",
                              "declared_evidence_skipped",
                              "malformed_mixed_entries", "wrong_container"])
    mut = sum(r["mutants"] for r in rep.values())
    nf = rep.get("nonfinite_value", {}).get("mutants", 0)
    print(f"PASS catalogue: mutants={mut} nonfinite_mutants={nf} "
          "survivors allowed by name in probe.py")
    CASES.append(True)
except AssertionError as e:
    print(f"FAIL catalogue: {e}")
    CASES.append(False)

print(f"PROBE {'PASS' if all(CASES) else 'FAIL'} {sum(CASES)}/{len(CASES)}")
sys.exit(0 if all(CASES) else 1)
