# REVIEW-EXEC-B040-REPLACE-SKEL — effective yes (5 ok / 0 wrong)

1. Mirror sha256 exact: b036-040 626dd2c6…, b040-045 0943cdea…, snapshot c384f1aa…; git blobs 5265ca8f/f61b4e3f/fe661865 = current stage state.json rem — replacement LANDED on muse/sz-next batch 032d079 23:33:20 (ledger stage-20261211-233320.json, 3 files, 0 conflicts), not just queued. Base blobs a3ca2ea8/5496c492 as reported (rem has since advanced to the new blobs; 0-conflict landing proves base matched).
2. Root untouched: mirror root blob 0767b66e = rem root blob; ledger lists only the 3 fragment/asset files (ALT union preserved).
3. Clock exact: B039 end 278.237, B040 278.237–281.173, voice 278.487–280.523. WAV 20 ms RMS re-scan: "picture" /p/ burst at clip 0.48 s → film 278.967; flash node peak 276.7+2.1333=278.833 = round((278.967−0.12)·30)/30; shutter 278.7613+0.062 click = peak−0.010. Skeleton black node 279.039667+2.1333=281.173 (B041 start); skel-cap-b040 gone.
4. Boat tags after pictures: boat sprites opacity 0 at node 271.7167 (film 273.85); chip-speedboat/houseboat tags start exactly node 271.7167, other chips later; 13-ray map+chips persist through B040.
5. Validator on mirror root: 0 errors, 39 warnings, 124 beats; music_fill --check: edits current.
FIX-2155: effective yes — measurable outcome closed the blank-B040 gap (skeleton caption/black removed, held print/flash/shutter landed on staging, shutter retimed from 1.71 s early to picture−0.13). Phone/ear + r2-D6/r2-A1 still owed, named in report.
playbook fix: EXEC reports should state node→film offset (+2.1333 s here) explicitly; reviewer had to derive it from apply.py.
