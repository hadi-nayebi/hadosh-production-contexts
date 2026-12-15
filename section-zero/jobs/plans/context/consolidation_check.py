#!/usr/bin/env python3
"""Refuse stale consolidation evidence (L-299 class, CTXREV-1543).

A consolidation.json item whose evidence says a check/file is "pending"
while that file already exists anywhere under the unit dir is stale-as-
current: the score may be right, the evidence lies. Also flags a fresh_check item whose evidence never cites the newest
fresh_check file that exists (CTXREV-1643: consolidation v8 legitimately
cites v7-series checks; comparing check version to PDF version flagged
6 duplicate defects and hid the 1 real one).
Exit 1 with one line per defect; exit 0 clean.
Usage: consolidation_check.py [unit-dir]  (default units/unit-01)
"""
import hashlib, json, pathlib, re, sys
from pathlib import Path

unit = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "units/unit-01"
# Nonexistent-unit gate (CTXREV-0943): `consolidation_check.py unit-13`
# (bare name, cwd elsewhere) read as "no consolidation*.json, 1 defect",
# masking REF/keepout defects of the real unit. A path that is not a
# directory is a caller error, refused named, never a unit verdict.
if not unit.is_dir():
    print(f"STALE: unit dir does not exist: {unit} "
          f"(pass plans/context/units/unit-NN); no verdict for a missing path")
    print("consolidation_check: 1 defect(s), unit dir missing")
    sys.exit(1)
# Newest consolidation wins, by INTERNAL version (CTXREV-2143): unit-02
# consolidation_v2.json (89.3) sat beside v1 consolidation.json, so reading
# only the unversioned name flagged 2 already-fixed v1 defects; unit-01 is
# the mirror (unversioned = v9 approved, consolidation_v6.json older), so
# filename version also lies. Pick max internal "version" among all.
def _ver_of(q):
    try:
        return int(re.search(r"\d+", json.loads(q.read_text()).get("version", "v0")).group())
    except Exception:
        return -1
# Beat-file gate (CTXREV-2343): unit-06 listed B059.1 (Hadi 23:29 slot
# machine) but no context/B059.1.md existed, so completeness never counted
# the beat and no gate named it — a unit beat with no beat file is invisible
# work. Sentence splits (B021s1) resolve to their beat file; letter aliases
# resolve via BEAT_IDS.md (L-404).
_ctx = Path(__file__).parent
_alias = {}
_beat_ids = _ctx / "BEAT_IDS.md"
if _beat_ids.exists():
    _alias = dict(re.findall(r"^\|\s*(B\d{3}[a-z])\s*\|\s*(B\d{3}\.\d+)\s*\|",
                             _beat_ids.read_text(), re.M))
_beat_defects = []
# Future-stamp gate (CTXREV-0713, widened CTXREV-0813): UNITS.md:15 carried
# "2026-12-13 11:33" at 07:13; the same UTC-as-EST stamp sat in 35 places
# (17 Unit-13 beat files, BEAT_IDS.md, TRANSCRIPT_LOCKED.md) unseen because
# the gate only read UNITS.md. Scan UNITS.md + BEAT_IDS.md + beat files +
# locked transcripts; report first 3 hits + total count.
try:
    import datetime as _dt
    _now = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=-5))).replace(tzinfo=None)
    _hits = []
    _scan = [_ctx / "UNITS.md", _ctx / "BEAT_IDS.md"]
    _scan += sorted(_ctx.glob("B[0-9]*.md"))
    _scan += sorted(_ctx.glob("units/*/TRANSCRIPT_LOCKED.md"))
    for _p in _scan:
        if not _p.exists():
            continue
        for _ln, _line in enumerate(_p.read_text(errors="ignore").splitlines(), 1):
            for _m in re.finditer(r"2026-\d{2}-\d{2} \d{2}:\d{2}", _line):
                _ts = _m.group(0)
                # A future DEADLINE is not a future stamp (CTXREV-1213: dl
                # 13:17 proof deadlines in B095.1-.3 read as 9 future-stamp
                # defects). Skip when dl/deadline/due/check/by governs it.
                if re.search(r"\b(dl|deadline|due|check|by)\s*$", _line[max(0, _m.start()-30):_m.start()].lower()):
                    continue
                if _dt.datetime.strptime(_ts, "%Y-%m-%d %H:%M") > _now + _dt.timedelta(minutes=5):
                    _hits.append(f"{_p.relative_to(_ctx)}:{_ln} future stamp {_ts}")
    for _h in _hits[:3]:
        _beat_defects.append(f"{_h} (now {_now:%Y-%m-%d %H:%M} EST); correct or strike the stale note")
    if len(_hits) > 3:
        _beat_defects.append(f"future stamps total {len(_hits)} (first 3 above); sweep every hit, not only the named file")
except Exception as _e:
    _beat_defects.append(f"future-stamp gate unparseable ({type(_e).__name__}); stamps unmeasured")
# Exact container only (CTXREV-0113): globbing unit-*.json also read stale
# *.prev-*-map.json containers (unit-06/unit-07.prev-18unit-map.json), so a
# retired boundary could invent or hide beat defects. The live container is
# <unit>/<unit>.json; its beat_count must equal len(beats), and every beat
# row in a table-format TRANSCRIPT_LOCKED must be in its beats (unit-07
# footer said "11 beats" beside 13 table rows / beat_count 13 at lock).
_uj = unit / f"{unit.name}.json"
if _uj.exists():
    try:
        _ud = json.loads(_uj.read_text())
    except Exception:
        _ud = {}
    _beats = _ud.get("beats") or []
    if _ud.get("beat_count") is not None and _ud["beat_count"] != len(_beats):
        _beat_defects.append(f"{unit.name}: beat_count {_ud['beat_count']} != {len(_beats)} beats in {_uj.name}")
    for _b in _beats:
        _canon = _alias.get(_b, re.sub(r"s\d+$", "", _b))
        if not (_ctx / f"{_canon}.md").exists():
            _beat_defects.append(f"{unit.name}: beat {_b} in {_uj.name} has no beat file context/{_canon}.md")
    _locked = unit / "TRANSCRIPT_LOCKED.md"
    if _locked.exists() and _beats:
        _rows = re.findall(r"^\|\s*(B\d{3}(?:\.\d+[a-z]?)?(?:s\d+)?)\s*\|", _locked.read_text(), re.M)
        for _r in _rows:
            if _r not in _beats:
                _beat_defects.append(f"{unit.name}: TRANSCRIPT_LOCKED beat {_r} not in {_uj.name} beats (container drift)")
    # Draft-transcript container drift (CTXREV-0143): unit-08 container still
    # listed old-map B071-B075.1 while TRANSCRIPT_v2 (concept sphere) rows
    # B079.1-B082.6 share 0 beats with it; the locked-only check above never
    # fired, so anchor work would pick the wrong beats. Newest TRANSCRIPT_vN
    # table beats must overlap the container by >=half, else name both sets.
    _drafts = sorted(unit.glob("TRANSCRIPT_v*.md"),
                     key=lambda p: int(re.search(r"_v(\d+)", p.name).group(1)) if re.search(r"_v(\d+)", p.name) else -1)
    if _drafts and _beats and not _locked.exists():
        _drows = re.findall(r"^\|\s*(B\d{3}(?:\.\d+[a-z]?)?(?:s\d+)?)\s*\|", _drafts[-1].read_text(), re.M)
        if _drows and len(set(_drows) & set(_beats)) * 2 < len(set(_drows)):
            _beat_defects.append(f"{unit.name}: {_drafts[-1].name} beats {sorted(set(_drows))} barely overlap "
                                 f"{_uj.name} beats {_beats} (stale container, re-anchor before desc/PDF)")
    # Retired/empty container beside a live transcript (CTXREV-0343): unit-10
    # folder was reused for the new Unit 10 (TRANSCRIPT_v6, 20 rows B087-
    # B094.1) while unit-10.json stayed a RETIRED tombstone with beats=[];
    # both drift checks above require _beats non-empty, so the gate reported
    # only "no consolidation" and the dead container read as current. A
    # retired or empty container with transcript rows is a defect, and every
    # transcript row beat needs a beat file whether or not the container
    # lists it (12 point beats had none, invisible to completeness).
    _tfile = _locked if _locked.exists() else (_drafts[-1] if _drafts else None)
    if _tfile is not None:
        _trows = re.findall(r"^\|\s*(B\d{3}(?:\.\d+[a-z]?)?(?:s\d+)?)\s*\|", _tfile.read_text(), re.M)
        if _trows and (_ud.get("retired") or not _beats):
            _beat_defects.append(f"{unit.name}: {_uj.name} is {'retired' if _ud.get('retired') else 'empty'} "
                                 f"(beats={_beats}) beside live {_tfile.name} rows {sorted(set(_trows))} "
                                 f"(re-anchor container before desc/PDF)")
        for _r in sorted(set(_trows)):
            if re.fullmatch(r"B\d{3}\.\d+[a-z]", _r):
                _beat_defects.append(f"{unit.name}: {_tfile.name} beat {_r} letter suffix breaks BEAT_IDS.md (letters = versions); renumber to point id at lock")
            _canon = _alias.get(_r, re.sub(r"s\d+$", "", _r))
            if not (_ctx / f"{_canon}.md").exists():
                _beat_defects.append(f"{unit.name}: {_tfile.name} beat {_r} has no beat file context/{_canon}.md")
    # Stale LOCKED beside a newer draft (CTXREV-0413): unit-10
    # TRANSCRIPT_LOCKED.md is v7 "LOCK ON HOLD" while TRANSCRIPT_v9
    # (04:11, slow reveal) restructured beats; gates prefer LOCKED, so
    # they checked superseded text and read clean. A draft newer than
    # LOCKED whose table rows differ = LOCKED is stale, named until
    # re-locked; identical rows (re-save) stay clean.
    _locked2 = unit / "TRANSCRIPT_LOCKED.md"
    _drafts2 = sorted(unit.glob("TRANSCRIPT_v*.md"),
                      key=lambda p: int(re.search(r"_v(\d+)", p.name).group(1)) if re.search(r"_v(\d+)", p.name) else -1)
    if _locked2.exists() and _drafts2 and _drafts2[-1].stat().st_mtime > _locked2.stat().st_mtime:
        _rowrx = r"^\|\s*B\d{3}(?:\.\d+[a-z]?)?(?:s\d+)?\s*\|.*$"
        _lrows = [re.sub(r"\s+", " ", l.strip()) for l in re.findall(_rowrx, _locked2.read_text(), re.M)]
        _drows2 = [re.sub(r"\s+", " ", l.strip()) for l in re.findall(_rowrx, _drafts2[-1].read_text(), re.M)]
        if _lrows != _drows2:
            _beat_defects.append(f"{unit.name}: TRANSCRIPT_LOCKED.md stale beside newer {_drafts2[-1].name} "
                                 f"({len(_lrows)} vs {len(_drows2)} rows differ; re-lock or remove LOCKED, "
                                 f"gates prefer LOCKED and would check superseded text)")
# Keepout gate (CTXREV-0443): desc template for units 08-11 dropped the
# keepout field entirely (0/17, 0/15, 0/25, 0/17 panels) while units 01-07
# descs carry measured keepout boxes; balloon placement then has nothing
# measured to place against and no gate named it. Newest desc only, and
# before the no-consolidation exit so unit-10 is named too.
_descs = sorted(unit.glob("desc_v*.json"),
                key=lambda q: int(re.search(r"desc_v(\d+)", q.name).group(1)))
if _descs:
    try:
        _panels = json.loads(_descs[-1].read_text()).get("panels") or []
        _missing = sum(1 for p in _panels if isinstance(p, dict) and not p.get("keepout"))
        if not _panels:
            _beat_defects.append(f"keepout: {_descs[-1].name} has 0 panels "
                                 f"(balloon placement unmeasured, desc empty)")
        elif _missing:
            _beat_defects.append(f"keepout: {_descs[-1].name} {_missing}/{len(_panels)} panels "
                                 f"missing keepout (balloon placement unmeasured)")
        # Occ-path gate (CTXREV-2313, row 65315): a desc where SOME panels
        # carry occ_path (real panel image for balloon occupancy) and others
        # do not silently falls back to stale groundtruth nocap frames for
        # the rest — U07 v7 P8 balloon covered the incoming line (4498 mask
        # px), P3 1278. Mixed = defect; uniform all-absent is legacy.
        _occ = [p for p in _panels if isinstance(p, dict) and p.get("occ_path")]
        if _panels and 0 < len(_occ) < len(_panels):
            _no = [str(p.get("panel")) for p in _panels
                   if isinstance(p, dict) and not p.get("occ_path")]
            _beat_defects.append(f"occ_path: {_descs[-1].name} mixed occupancy "
                                 f"{len(_occ)}/{len(_panels)} panels have occ_path, "
                                 f"missing on P{',P'.join(_no)} (builder falls back "
                                 f"to stale groundtruth nocap, balloons cover content)")
    except Exception as _e:  # CTXREV-0613: unparseable desc passed keepout clean (except: pass)
        _beat_defects.append(f"keepout: {_descs[-1].name} unparseable ({type(_e).__name__}); "
                             f"balloon placement unmeasured")
# REF gate (CTXREV-0913): PIPELINE v2 REF is the verification source, but
# units 12-14 locked with no REF.md and no gate named it (dash-flag-0844-2
# REF skeleton U03-U09; U12-U14 absent entirely). Locked transcript with no
# REF.md, or REF line1 without ok/missing/mismatch counts, is a defect.
# CTXREV-1013: gate keyed only on TRANSCRIPT_LOCKED.md, so unit-01/02 REF.md
# (no locked file) was never checked and unit-01 line1 has no ok count at
# all; substring "ok" also matched inside words. Check any REF.md that
# exists, with numeric counts.
_ref = unit / "REF.md"
if (unit / "TRANSCRIPT_LOCKED.md").exists() and not _ref.exists():
    _beat_defects.append(f"REF: {unit.name} TRANSCRIPT_LOCKED.md exists but REF.md missing "
                         f"(pipeline v2 verification source absent)")
elif _ref.exists():
    _l1 = _ref.read_text(errors="ignore").splitlines()[:1]
    _l1 = _l1[0] if _l1 else ""
    if not all(re.search(rf"\b{k}(_rows|_cells)?[= ]?\d", _l1) for k in ("ok", "missing", "mismatch")):  # ok13/ and ok=13 both machine-readable (CTXREV-1913)
        _beat_defects.append(f"REF: {unit.name} REF.md line1 lacks numeric ok/missing/mismatch counts "
                             f"(header not machine-readable): {_l1[:80]!r}")
    # CTXREV-1113: REF headers u11/u12/u14 carried ok/missing/mismatch rows
    # but no missing_cells, so cell completeness was unmachine-readable and
    # skeleton-vs-filled indistinguishable (R24b); require numeric count.
    if not re.search(r"\bmissing_cells[= ]\d", _l1):
        _beat_defects.append(f"REF: {unit.name} REF.md line1 lacks numeric missing_cells "
                             f"(cell completeness unmeasured): {_l1[:80]!r}")
    # CTXREV-1243: missing_cells numeric alone passed skeleton REF headers
    # (unit-13 35/136, unit-01/02/03/09 no unchecked count at all) as filled;
    # dash-flag-1244-1 REF ok=0 13/14. Filled = unchecked 0/M (either order).
    _unc = re.search(r"\bunchecked[= ](\d+)/(\d+)", _l1)
    if _unc and int(_unc.group(1)) > 0:
        _beat_defects.append(f"REF: {unit.name} REF.md unchecked {_unc.group(1)}/{_unc.group(2)} "
                             f"(skeleton, fill owed)")
    elif not _unc and not re.search(r"\bmissing_cells[= ]0/\d+ (unchecked|unfilled)\b", _l1):
        _beat_defects.append(f"REF: {unit.name} REF.md line1 lacks unchecked 0/M "
                             f"(skeleton-vs-filled unmeasured): {_l1[:80]!r}")
    # CTXREV-1343: REF denominator drift (unit-01 9/72 = 8 cols, unit-14
    # 26/66 = 6 cols, unit-03 136 = 8x17) made missing_cells incomparable
    # across units. Filled REF = 6 measured cols x rows: missing_cells
    # denominator must equal unchecked denominator and divide by 6.
    _mc = re.search(r"\bmissing_cells[= ](\d+)/(\d+)", _l1)
    if _unc and int(_unc.group(1)) == 0 and _mc:
        if int(_mc.group(2)) != int(_unc.group(2)) or int(_unc.group(2)) % 6:
            _beat_defects.append(f"REF: {unit.name} REF.md denominator drift "
                                 f"missing_cells {_mc.group(1)}/{_mc.group(2)} vs unchecked "
                                 f"0/{_unc.group(2)} (filled REF = 6 cols x rows, restate)")
    # CTXREV-1413: drift gate above only fired with unchecked present, so
    # 8-col headers without unchecked (unit-02 13/104, unit-03 17/136) were
    # named only for missing unchecked, hiding the column-count drift.
    elif _mc and int(_mc.group(2)) % 6:
        _beat_defects.append(f"REF: {unit.name} REF.md denominator drift "
                             f"missing_cells {_mc.group(1)}/{_mc.group(2)} not divisible by 6 "
                             f"(filled REF = 6 cols x rows, restate)")
    # CTXREV-1543-1213: denominator %6 alone passes a wrong-row-count header
    # (missing_cells 0/60 on an 11-line unit = 10 rows x 6, one row of cells
    # silently uncounted). Filled REF denominator must equal 6 x lines.
    _lines = re.search(r"\blines[= ](\d+)", _l1)
    if _mc and _lines and int(_mc.group(2)) != 6 * int(_lines.group(1)):
        _beat_defects.append(f"REF: {unit.name} REF.md denominator "
                             f"missing_cells {_mc.group(1)}/{_mc.group(2)} != "
                             f"6 x lines {_lines.group(1)} "
                             f"(rows of cells uncounted, restate)")
    # CTXREV-1043: REF citing a superseded storyboard/desc version read clean
    # (unit-07 REF sat on v1 OFF verdicts after v2 landed 20/20; unit-06 same
    # class, filled 10:24). Newest landed version in the unit dir wins.
    for _pat, _glob in ((r"storyboard-v(\d+)", "unit-*-storyboard-v*.pdf"),
                        (r"desc_v(\d+)", "desc_v*.json")):
        _cited = [int(x) for x in re.findall(_pat, _l1)]
        _landed = [int(re.search(r"v(\d+)", f.name).group(1)) for f in unit.glob(_glob)
                   if re.search(r"v(\d+)", f.name)]
        if _cited and _landed and max(_cited) < max(_landed):
            _beat_defects.append(f"REF: {unit.name} REF.md cites {_glob.split("*")[0].rstrip("v")}v{max(_cited)} "
                                 f"but v{max(_landed)} landed (REF superseded, re-fill owed)")
    # CTXREV-2113-1214: header counts recounted in a note while the table
    # below kept older cells (unit-11 header ok89/missing0 vs table
    # ok63/missing32; unit-01 same class) read clean. When the table is
    # 10-col and line1 carries cells okN/mismatchN/missingN, recount the
    # table cells and name any drift; 8-col legacy tables are skipped.
    _cells_hdr = re.search(r"cells ok(\d+)/mismatch(\d+)/missing(\d+)", _l1)
    if _cells_hdr:
        _rows = [l for l in _ref.read_text(errors="ignore").splitlines()
                 if l.startswith("| B")]
        _cnt = {"ok": 0, "mismatch": 0, "missing": 0}
        _parsed = 0
        for _r in _rows:
            _parts = [x.strip() for x in _r.strip().strip("|").split("|")]
            if len(_parts) != 10:
                continue
            _parsed += 1
            for _c in _parts[3:9]:
                _m = re.match(r"(ok|missing|mismatch)\b", _c)
                if _m:
                    _cnt[_m.group(1)] += 1
        if _parsed and (_cnt["ok"], _cnt["mismatch"], _cnt["missing"]) != tuple(
                int(_cells_hdr.group(i)) for i in (1, 2, 3)):
            _beat_defects.append(
                f"REF: {unit.name} REF.md header cells ok{_cells_hdr.group(1)}/"
                f"mismatch{_cells_hdr.group(2)}/missing{_cells_hdr.group(3)} != "
                f"table recount ok{_cnt['ok']}/mismatch{_cnt['mismatch']}/"
                f"missing{_cnt['missing']} (table re-fill owed)")
_cfiles = list(unit.glob("consolidation*.json"))
if not _cfiles:  # CTXREV-2143: unit-04/05 crashed FileNotFoundError; refuse cleanly, no score exists
    for _d in _beat_defects:
        print("STALE:", _d)
    print(f"consolidation_check: {1 + len(_beat_defects)} defect(s), no consolidation*.json in {unit} (no score to quote)")
    sys.exit(1)
_cfile = max(_cfiles, key=_ver_of)
# Copied-forward consolidation gate (CTXREV-0513): unit-07 consolidation_v2.json
# was byte-identical to v1 (internal "version": "v1", score 84.5, desc_v1-era
# evidence) beside desc_v2; max-internal-version selection read it as v1 and
# only the keepout defect showed, so the v1 score could be quoted as v2.
# A versioned filename whose internal version differs, or two consolidation
# files with identical bytes, is a defect named until re-scored.
for _q in _cfiles:
    _m = re.search(r"consolidation_v(\d+)\.json$", _q.name)
    if _m and _ver_of(_q) != int(_m.group(1)):
        _beat_defects.append(f"{_q.name}: internal version v{_ver_of(_q)} != filename v{_m.group(1)} "
                             f"(copied-forward consolidation, score is not this version's)")
_hashes = {}
for _q in _cfiles:
    _h = hashlib.sha256(_q.read_bytes()).hexdigest()
    if _h in _hashes:
        _beat_defects.append(f"{_q.name}: byte-identical to {_hashes[_h]} (copied-forward consolidation)")
    _hashes[_h] = _q.name
data = json.loads(_cfile.read_text())
# Score-arithmetic gate (CTXREV-0613): unit-07 consolidation_v2 updated items
# (frames 0.9->0.6, fresh_check 1.0->0.0) but raw/total stayed v1's 84.5;
# weights x done recomputes 65.25, below the 80 gate, and no gate compared
# them. A stated raw/total that disagrees with its own items is not quotable.
_items = data.get("items") or []
# CTXREV-1913: builders wrote the status FILENAME into done (unit-02 v5
# fresh_check done='fresh_status_v5.json', unit-05 v7 noema done=
# 'noema_status_v7.json'; both status files hold done=1.0) and float()
# crashed the gate with a traceback instead of naming the defect.
_calc = 0.0
for _i in _items:
    _w, _d = _i.get("weight", 0), _i.get("done", 0)
    if not isinstance(_w, (int, float)) or not isinstance(_d, (int, float)):
        _beat_defects.append(f"score: {_cfile.name} item {_i.get('id')} weight={_w!r} done={_d!r} "
                             f"not numeric (status filename in done? read it, write the number)")
        continue
    _calc += float(_w) * float(_d)
for _k in ("raw", "total"):
    _v = data.get(_k)
    if isinstance(_v, (int, float)) and _items and abs(_v - _calc) > 0.6 and not (_k == "total" and data.get("cap79") and abs(_v - min(_calc, 79)) <= 0.6):
        _beat_defects.append(f"score: {_cfile.name} {_k}={_v} but weights x done = {_calc:.2f} "
                             f"(stale copied score, do not quote)")
ver = int(re.search(r"\d+", data.get("version", "v0")).group())
existing = {p.name for p in unit.rglob("*") if p.is_file()}
canonical = {p.name for p in unit.iterdir() if p.is_file()}
def _check_key(name):
    m = re.match(r"fresh_check_v(\d+)([a-z]*)\.md", name)
    return (int(m.group(1)), m.group(2)) if m else (-1, "")
_checks = [n for n in existing if _check_key(n)[0] >= 0]
newest_check = max(_checks, key=_check_key) if _checks else None
defects = list(_beat_defects)
for item in data.get("items", []):
    ev = item.get("evidence", "")
    for name in re.findall(r"([\w.-]+\.(?:md|json|pdf|txt))\s+(?:pending|running)", ev):
        if name in existing:
            defects.append(f"{item['id']}: evidence says {name} pending/running but it exists under {unit}")
    # Negated-existence evidence (CTXREV-2014): unit-02 clock item said
    # "no CLOCK_TABLE for B009-B021 yet" 30 min after CLOCK_TABLE.md landed
    # (row 9166); the pending/running pattern above never matched "no X yet",
    # so the stale 0.3 score read clean. Flag "no <NAME> ... yet" when a
    # file with that stem exists under the unit dir.
    for stem in re.findall(r"\bno\s+([A-Z][A-Z0-9_]{2,})\b[^.;]*\byet\b", ev):
        hit = [n for n in existing if n.rsplit(".", 1)[0] == stem]
        if hit:
            defects.append(f"{item['id']}: evidence says no {stem} yet but {hit[0]} exists under {unit} (stale negation)")
    for name in re.findall(r"(fresh_check[\w.-]*\.md)", ev):
        if name in existing and name not in canonical:
            defects.append(f"{item['id']}: {name} exists only in a subdir, no canonical copy at {unit}/{name} (buried check, CTXREV-1613)")
    cited = set(re.findall(r"(fresh_check[\w.-]*\.md)", ev))
    # Superseded-evidence applies only to the fresh_check item: other items
    # (comic, collage) cite older checks as historical provenance for work
    # done at that version; flagging them buried the real defect (v9 comic
    # citing fresh_check_v7k while fresh_check item cites v9, CTXREV-1713).
    if item.get("id") == "fresh_check" and cited and newest_check and newest_check not in cited:
        defects.append(f"{item['id']}: evidence cites {sorted(cited)} but newest check is {newest_check} (superseded evidence)")

# Approved-unit gate (L-339, CTXREV-1843): an approved unit is the standard
# only if its PDF is openable from the repo at the recorded sha. A local-only
# or sha-drifted reference must refuse, not read as 100%.
for uj in sorted(unit.parent.glob("unit-*/unit-*.json")):
    try:
        u = json.loads(uj.read_text())
    except Exception:
        continue
    if u.get("approved"):
        ap = u.get("approved_pdf") or {}
        pdf = uj.parent / pathlib.Path(ap.get("path", "")).name
        if not ap.get("path") or not pdf.is_file():
            defects.append(f"{uj.parent.name}: approved but approved_pdf {ap.get('path')!r} not in repo dir {uj.parent}")
        elif ap.get("sha256") and hashlib.sha256(pdf.read_bytes()).hexdigest() != ap["sha256"]:
            defects.append(f"{uj.parent.name}: approved_pdf sha256 drift: file != recorded {ap['sha256'][:12]}")
# Transcript gate (CTXREV-1944): desc_v1 edited 19:33 dropped a B019 sentence;
# transcript_check.py caught it (exit 1) but nothing forced the builder to run
# it, and this check still exited 0 on the same unit. A unit with a locked
# transcript + desc must pass transcript coverage before its score is quoted.
if list(unit.glob("TRANSCRIPT_v*.md")) and list(unit.glob("desc_v*.json")):
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).parent / "transcript_check.py"), str(unit)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        bad = [l for l in r.stdout.splitlines() if l.startswith("DEFECT")]
        defects.append(f"transcript: desc does not cover locked transcript ({len(bad)} defect(s)): "
                       + "; ".join(bad[:3]))
defects = list(dict.fromkeys(defects))
for d in defects:
    print("STALE:", d)
print(f"consolidation_check: {len(defects)} defect(s), version v{ver}")
sys.exit(1 if defects else 0)
