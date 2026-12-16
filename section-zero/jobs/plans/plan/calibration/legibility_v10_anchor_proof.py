#!/usr/bin/env python3
"""D31 proof: PDF-LEGIBILITY v10 pass clauses refuse a truthful all-pass checklist on a
raster-lettered Hadi-approved PDF. Approved U1-U5 PDFs carry 0 fonts / 0 extractable words,
so caption_px and lettering_font read "from PDF text operators" are null; the v10 checklist
check (clauses copied verbatim) then refuses every pass. Expected: prints false, exit 1."""
import json, subprocess, sys
CHECKLIST = {"pdf_sha": "3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98",
             "reader_run": "cal-reader", "render_width_px": 400,
             "panels": [{"panel_id": "P4", "verdict": "pass", "rule": "V22", "caption_px": None, "lettering_font": None},
                        {"panel_id": "P5", "verdict": "pass", "rule": "V22", "caption_px": None, "lettering_font": None}]}
EXPR = ('([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number" or .caption_px<$minpx)]|length==0) and '
        '([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string" or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)')
r = subprocess.run(['jq', '-e', '--argjson', 'minpx', '5', '--argjson', 'banned', '["Helvetica"]', EXPR],
                   input=json.dumps(CHECKLIST), capture_output=True, text=True)
print(r.stdout.strip(), 'exit', r.returncode)
sys.exit(r.returncode)
