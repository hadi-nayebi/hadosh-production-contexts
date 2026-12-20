#!/usr/bin/env python3
"""Recompute per-unit asset counts into STATUS.json from ASSET_NEEDS_U*.md tables, out/unit-0N files and REGISTRY.json.
assets_needed = asset rows in the needs table; if the table is still empty/partial, it is a lower bound
(max(rows, files built)) and assets_needed_partial = true. Never null once anything is known."""
import json, os, re, glob, fcntl
from datetime import datetime
from zoneinfo import ZoneInfo
H = os.path.dirname(os.path.abspath(__file__))
# One writer at a time: refresh loop, dashboard and manual runs must not race.
_lock = open(f'{H}/.status_update.lock', 'w'); fcntl.flock(_lock, fcntl.LOCK_EX)
OUT = os.path.expanduser('~/workspace/section-zero/assets_line/out')
s = json.load(open(f'{H}/STATUS.json'))
for n in range(1, 8):
    u = f'U{n}'; d = s['units'].setdefault(u, {})
    rows = {}
    zero_declared = False
    nf = f'{H}/ASSET_NEEDS_{u}.md'
    if os.path.exists(nf):
        for ln in open(nf):
            if re.search(r'new assets needed(?: for u\d)?\s*[=:]\s*\**\s*0\b', ln, re.I): zero_declared = True
            m = re.match(r'^\|\s*`?(u0%d-[^|`\s]+)`?\s*\|' % n, ln, re.I)
            if m:
                cells = [c.strip() for c in ln.strip().strip('|').split('|')]
                rows[m.group(1).lower()] = cells[-1].lower() if cells else ''
    files = {os.path.splitext(os.path.basename(f))[0].lower() for f in glob.glob(f'{OUT}/unit-0{n}/*.png')}
    reg = []
    rf = f'{OUT}/unit-0{n}/REGISTRY.json'
    if os.path.exists(rf):
        try: reg = json.load(open(rf))
        except Exception: reg = []
    st = {str(r.get('id', '')).lower(): str(r.get('status', '')) for r in reg}
    rp = sum(1 for v in st.values() if v == 'review-pass')
    rfail = sum(1 for v in st.values() if v == 'review-fail')
    landed = sum(1 for v in st.values() if v == 'landed')
    # Variant renders (top/34/push-in/hinge frames) are not distinct assets:
    # built counts registry ids when a registry exists (2026-12-19 U3/U4 review:
    # png-stem counting inflated U3 25->27, U4 100->108).
    built = len(st) if st else len(files)
    table_done = len(rows) > 0 and all(v not in ('',) for v in rows.values())
    d['assets_needed_table_rows'] = len(rows)
    d['assets_needed'] = max(len(rows), built) if (rows or built) else (0 if zero_declared else None)
    d['assets_needed_label'] = (str(len(rows)) if rows and built <= len(rows) else (f'>={built}' if built else ('0' if zero_declared else 'table pending')))
    d['assets_needed_partial'] = (len(rows) == 0 and not zero_declared) or built > len(rows)
    d['built'] = built
    d['reviewed_pass'] = rp + landed
    d['failed'] = rfail + sum(1 for v in st.values() if v == 'built-awaiting-review')
    d['landed'] = landed
    d['registered'] = len(st)
    # Honest denominator (2026-12-19 reconciliation): needs-table rows include
    # stacked-layer, duplicate-of and cross-unit rows that are not distinct
    # assets this unit needs (U5 144 rows -> 124 distinct, U6 90 -> 83,
    # U7 120 -> 114; all distinct review-passed, genuinely_missing 0).
    # Census pct must use distinct needed/passed, never rows vs registry.
    rec = (s.get('reconciliation_20261219') or {}).get(u)
    if rec and rec.get('real_distinct_needed'):
        d['assets_needed_rows_raw'] = len(rows)
        d['built_registry_raw'] = built
        d['reviewed_pass_registry_raw'] = rp + landed
        d['assets_needed'] = rec['real_distinct_needed']
        d['assets_needed_label'] = str(rec['real_distinct_needed'])
        d['assets_needed_partial'] = False
        d['built'] = rec['real_distinct_needed'] - rec.get('genuinely_missing', 0)
        d['reviewed_pass'] = rec['review_pass_distinct']
        d['denominator_note'] = (
            f"{len(rows)} table rows = {rec['real_distinct_needed']} distinct needed "
            f"(+{rec.get('stacked_layer', 0)} stacked-layer, +{rec.get('duplicate_of', 0)} duplicate-of"
            + (f", +{rec['cross_unit']} cross-unit" if rec.get('cross_unit') else '')
            + f"); distinct review-pass {rec['review_pass_distinct']}/{rec['real_distinct_needed']}. "
            "Counting correction, not new progress.")
# U8: real needs table ASSET_NEEDS-U8.json (33 rows: 12 REUSED pins, 21 NEW).
# No out/unit-08 registry yet, so built = reused pins only, reviewed_pass = 0
# (pins are not an asset review pass). Never invent a pass.
u8f = f'{H}/ASSET_NEEDS-U8.json'
if os.path.exists(u8f):
    rows8 = json.load(open(u8f)).get('rows', [])
    reused8 = sum(1 for r in rows8 if r.get('status') == 'REUSED')
    d = s['units'].setdefault('U8', {})
    d.update({'assets_needed': len(rows8), 'assets_needed_table_rows': len(rows8),
              'assets_needed_label': str(len(rows8)), 'assets_needed_partial': False,
              'built': reused8, 'reviewed_pass': 0, 'failed': 0, 'landed': 0,
              'registered': 0, 'reused': reused8, 'new_built': 0})
    # Blender library is a different basis from the needs table (CP1): report it
    # beside the counters, never folded into built/reviewed_pass.
    libf = os.path.expanduser('~/workspace/your_files/section-zero-pdfs-ravi/unit-08/build/lib/LIB_MANIFEST.json')
    if os.path.exists(libf):
        try:
            lib = json.load(open(libf))
            d['lib_assets'] = len(lib.get('assets', []))
            d['lib_not_needed'] = [x.get('id') for x in lib.get('not_needed', [])]
        except Exception:
            pass
    d['lib_review'] = ('24 PASS / 3 FAIL on the 27-asset manifest (non-maker review '
                       'reviews/U8-asset-review-20261219-2006.md, 20:06 EST); manifest has '
                       'since grown, re-review owed before any pass is counted here')
    d['cp1_sheet'] = 'unit-08/build/CP1-assets.png (vs v36)'
    d['denominator_note'] = (f"{len(rows8)} needs rows: {reused8} REUSED pins (built), "
                             f"{len(rows8) - reused8} NEW not review-passed on the needs-table basis; "
                             f"u08-inset-frame NOT NEEDED (libfix 20:08); CP1 sheet build/CP1-assets.png vs v36.")
s['registry_entries_per_unit'] = {u: s['units'][u].get('registered', 0) for u in s['units']}
s['registry_total'] = sum(s['registry_entries_per_unit'].values())
s['owner'] = 'assets line: whoever builds/reviews/lands/reclassifies assets rewrites this file in the same run (ASSET_BRIEF.md); refresh_loop.sh + dashboard census are the backstop'
s['refresh_rule'] = 'run python3 hidden_files/assets_line/status_update.py on every count change; never hand-edit counts or updated_est'
s['updated_est'] = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
s['counts_source'] = ('status_update.py: needs-table rows, out/unit-0N/*.png, REGISTRY.json statuses; '
                      'U5/U6/U7 distinct denominators from reconciliation_20261219; U8 from ASSET_NEEDS-U8.json')
json.dump(s, open(f'{H}/STATUS.json.tmp', 'w'), indent=1); os.replace(f'{H}/STATUS.json.tmp', f'{H}/STATUS.json')
for u, d in s['units'].items():
    print(u, 'need', d['assets_needed_label'], '(partial)' if d['assets_needed_partial'] else '', 'rows', d['assets_needed_table_rows'],
          'built', d['built'], 'pass', d['reviewed_pass'], 'fail', d['failed'])
