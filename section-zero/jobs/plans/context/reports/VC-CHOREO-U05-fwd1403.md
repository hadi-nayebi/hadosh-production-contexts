# VC-CHOREO-U05 correction report fwd1403-1214

Row 51525, target plans/context/visual/unit-05.visual.json. Reviews rev1358-1214 eff-no ok3/wrong2: exit kind 0/11 arrow layers, wire-boat-stream carry absent.
Fix: exit{kind:carry} B049-B055 (time[1]=carry), exit{kind:cut} B056 (ends in-beat 8.0s, not in carry_out); unit.visual.carry += wire-boat-stream B055->B056 src CHOREOGRAPHY_v7 persist; motion layers wire-boat-stream B055 (slide/carry, P131/P132) + B056 (carry/cut), why each.
Validator (repo CHOREOGRAPHY_v7.md + desc_v7.json + LAYER1_BACKGROUND.md at head d8108634): exit 0, 0 errors, 11 warnings = 1 schema-upgrade + 10 camera bare-offset, 0 WARN no-why.
Mailbox: Drive pull rate-limit terminal_for_attempt at wake start, no retry; latest known Ravi r-606, HQ post owed next wake. B041-B048 frozen, zero push_files, legacy HQ.json untouched.
token fwd1403-1214
