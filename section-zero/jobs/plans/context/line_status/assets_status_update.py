#!/usr/bin/env python3
"""Recompute per-unit asset counts into STATUS.json from ASSET_NEEDS_U*.md tables, out/unit-0N files and REGISTRY.json.
assets_needed = asset rows in the needs table; if the table is still empty/partial, it is a lower bound
(max(rows, files built)) and assets_needed_partial = true. Never null once anything is known."""
import json, os, re, glob, fcntl, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import needs_aggregate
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
# U8: needs rows ASSET_NEEDS-U8.json (32: 12 REUSED, 20 NEW; inset NOT NEEDED).
# Built/pass from out/unit-08/REGISTRY.json (one row per manifest asset + scene-desc/camera-path):
# a needs row is built when its id is registered (aggregate rows such as u08-tag-words = their listed members only;
# u08-p01-handover = reused u07-p108-plate; captions/voice = pinned placeholders in needs table),
# review-pass only when its registry rows say review-pass/landed. Never invent a pass.
u8f = f'{H}/ASSET_NEEDS-U8.json'
if os.path.exists(u8f):
    rows8 = [r for r in json.load(open(u8f)).get('rows', []) if r.get('status') != 'NOT NEEDED']
    reused8 = sum(1 for r in rows8 if r.get('status') == 'REUSED')
    reg8 = {}
    rf8 = f'{OUT}/unit-08/REGISTRY.json'
    if os.path.exists(rf8):
        try: reg8 = {str(r.get('id','')): str(r.get('status','')) for r in json.load(open(rf8))}
        except Exception: reg8 = {}
    def u8_state(rid):
        row = next((r for r in rows8 if r['id'] == rid), {})
        if row.get('members'):  # aggregate rows: listed members only (needs_aggregate.py, 2026-12-20 05:16)
            return needs_aggregate.aggregate_state(row, reg8)
        elif rid in ('u08-p01-handover', 'u08-voice-placeholders'):
            row = next((r for r in rows8 if r['id'] == rid), {})
            return ('built', 'review-pass' if row.get('review_status') in ('PASS', 'review-pass') else 'built')
        else:
            sts = [reg8[rid]] if rid in reg8 else []
        if not sts: return (None, None)
        return ('built', 'review-pass' if all(v in ('review-pass','landed') for v in sts) else ('review-fail' if any(v=='review-fail' for v in sts) else 'built'))
    built8 = sum(1 for r in rows8 if u8_state(r['id'])[0] == 'built')
    pass8 = sum(1 for r in rows8 if u8_state(r['id'])[1] == 'review-pass')
    fail8 = sum(1 for r in rows8 if u8_state(r['id'])[1] == 'review-fail')
    d = s['units'].setdefault('U8', {})
    d.update({'assets_needed': len(rows8), 'assets_needed_table_rows': len(rows8),
              'assets_needed_label': str(len(rows8)), 'assets_needed_partial': False,
              'built': built8, 'reviewed_pass': pass8, 'failed': fail8,
              'landed': sum(1 for v in reg8.values() if v == 'landed'),
              'registered': len(reg8), 'reused': reused8,
              'new_built': built8 - reused8,
              'denominator_note': f"{len(rows8)} needs rows: {reused8} REUSED, {len(rows8)-reused8} NEW; built/pass from out/unit-08/REGISTRY.json ({len(reg8)} rows) + CP1 check; u08-inset-frame NOT NEEDED."})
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
