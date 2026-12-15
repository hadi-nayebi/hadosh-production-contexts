#!/usr/bin/env python3
"""Section Zero — CONTEXT COMPLETENESS score (read-only). Draws one phone PNG + COMPLETENESS.json.

  completeness.py            -> ~/workspace/your_files/section-zero/context-completeness-<HHMM>.png + context/COMPLETENESS.json
  completeness.py --json     -> also print the JSON summary
  completeness.py --json --no-png --no-hub -> summary only, no PNG/hub (CTXREV-1517)
  completeness.py --gaps B013 B014 [--fix-fm] -> counted gap lines per beat, exit1 on stale fm gaps_open/plan_ready/owner/duplicate; --fix-fm rewrites fm gaps_open+plan_ready to computed (CTXREV-1743/1813, GATE-PLANREADY-FM-1013 row 48506)
  completeness.py --test-planready-fm -> planted stale/matching fm plan_ready test (row 48506)

SCORING RULES v2 — 11 requirement rows, keys = Dashboard tree.py REQ keys (every number computed here at run time):
  Beat files = plans/context/B*.md (BLOCKERS.md excluded). Sections = '## NAME ...' headings;
  several headings with the same first word are joined. A "row" = a markdown table data row
  (not header / --- separator) or a '- ' bullet; rows containing TODO / TBD / 'pending CPT' are
  not counted. A heading alone NEVER counts. Each row: True (met) / False / None (n/a).
    clock     CLOCK.md (the authority) has a row for this beat id with a measured cut start AND end, and the beat's
              CLOCK section cites CLOCK.md; CLOCK.md 'not in cut - no cut clock' = n/a (neither met nor blocking);
              a beat-file line naming CLOCK.md + any number never passes on its own (CTX-SCORER-CLOCK 2026-12-12)
    cut       EVENTS section has >=5 table rows                         (cut every 0.5 s)
    frames    >=3 lines citing our player frames (CTX-P- / P frame / ours@ / jobs/CTX-P)
              n/a after B040 (nothing of ours built to frame)
    live      STABLE section has >=3 rows citing the live JSON (prim/node/nodes./beats[/camera/fragment/.json/
              b0NN- node id) AND a node id or a time (ddd.dd); 'Not in the live video' rows never count
              n/a after B039 (not in the live film)
    chatgpt   >=3 rows with an intake/code src (assets-intake folder names, *.py[:line], INTAKE*), 'src: none'
              never counts, taken from PICTURE (from code) + PROPOSED + any row tagged pass: CTX-W / W2.
              B010-B020 and B108-B109 (no picture script / no package): PICTURE excluded, only PROPOSED + W rows.
    hadi      HADI section with a dated row (2026-12-..) or an explicit 'none found'
    style     context/<collection>.style.md exists AND the beat file cites it
    concepts  CONCEPTS section holds a C### concept id (names only = not met)
    audio     AUDIO section with >=3 rows
    assets    ASSETS section with >=3 rows
    handoff   HANDOFF section with >=2 rows
  Beat score = met / applicable (0-1). Unit/group score = mean of its beats. Overall = mean of all beats.
  plan_ready = COMPUTED here (GATE-1854, 2026-12-11): every NEEDED row met AND no needed gap open.
    NEEDED vs CEREMONY is explicit in needed_rows(n):
      built beats (<= B040, parity plan of something already built): clock, cut, frames, live, chatgpt,
        hadi, style, audio are NEEDED; concepts (final C### ids), assets, handoff = CEREMONY (GAP-1848).
      unbuilt beats (> B040, the plan builds them): every applicable row is NEEDED.
    needed gap = an open GAPS bullet saying it blocks the plan ('BLOCKS PLAN' / 'before PLAN' /
      'needs Hadi decision'), unless the beat has a '## STATE' section with a DECIDED line (the condense
      pass is where such decisions are recorded). H2 re-reads and EVENTS ⚠ deltas are not blockers.
    beat_fm.py writes this computed value into each beat's front matter and body 'plan_ready:' line.
  Quality bonus (shown, NOT added to the score): rows marked 'maturity: checked' (reviewer-verified).
API (stable, importable):  from completeness import score_beat
  score_beat(path_or_id) -> {'rows': {key: True|False|None}, 'score': float 0-1, 'plan_ready': bool, 'gaps_open': int,
                             'needed_missing': [keys], 'needed_gaps': int}   ('B036' or a path both work)
UNITS: the 15 live context units of plans/context/UNITS.md (units 1-8 + 11-17; 9/10 absorbed/pending, CTXREV-0213 row 10920) (units/unit-NN/unit-NN.json); was 6 merged groups until 2026-12-12 14:55
  talking-point units: U01+U02, U03, U04, U05, U06, U07+U08 (B108-B109 sit after U08's range -> unit 6).
  Live film = B001-B039 (muse/section-zero-polish cc698c6); B040 built and held.
"""
import os, re, sys, glob, json, datetime, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beatids  # BEAT-IDS-2308: B###.N point ids, letters = versions, old aliases via BEAT_IDS.md
from zoneinfo import ZoneInfo

B = os.path.expanduser('~/workspace/section-zero/polish/plans/')
CTX = B + 'context/'
OUTDIR = os.path.expanduser('~/workspace/your_files/section-zero/')
LIVE_LAST = 39
BUILT_LAST = 40

# UNITS = live context units in plans/context/UNITS.md (units/unit-NN/unit-NN.json; absorbed containers retired, CTXREV-0213 row 10920;
# Hadi 14:53: "why are you still grouping them in six"). Boundaries still to be agreed with Hadi.
# Tuple shape kept for importers: (short name, unit id, first beat number, last beat number).
# Keyed by unit NUMBER, not list position: absorbed units (9/10) leave gaps, and a
# positional list silently renames every later unit (CTXREV-0213, row 10920, L-436).
UNIT_SHORT = {1: 'Opening and the task', 2: '1D: one number', 3: '2D: direction to speed',
              4: '3D: speed, purpose, step inside', 5: 'Inside: distant origin, boatness',
              6: 'Three at a time: purpose', 7: 'House local map', 8: 'Concept sphere',
              11: 'Language space', 12: 'Phrases, definitions', 13: 'Ball bursts',
              14: 'Reverse ness highway', 15: 'Sentences to book', 16: 'Bank', 17: 'Attention, prediction'}
# UNIT-ANCHOR-2303: 17 units — Hadi locked units 1-5 (old unit-06/07/08 absorbed), confirmed Unit 6 = B057–B065 + B059.1 at 23:29 (old unit-10 absorbed); later old units renumbered -4


UNIT_RANGE = []  # (first beat id, last beat id) per unit, as written in unit-NN.json


def _load_units():
    units, beat_unit = [], {}
    UNIT_RANGE.clear()
    for i in range(1, 100):
        f = CTX + 'units/unit-%02d/unit-%02d.json' % (i, i)
        if not os.path.exists(f):
            break
        d = json.load(open(f))
        if d.get('retired') or not d.get('beats'):  # UNIT-ANCHOR-2303: retired old-map unit tombstone (kept so sync never resurrects it)
            continue
        bs = [b for b in d.get('beats', []) if re.match(r'B\d', b)]
        nums = [int(re.match(r'B(\d+)', b).group(1)) for b in bs]
        # UNIT-ANCHOR-2303: sentence-split entries. 'B036s1' / 'B021(s1)' = a closing hinge sentence only; the beat
        # FILE belongs to the unit holding s2 ('B036s2' -> B036). Hinge entries never own a file.
        own = []
        for b in bs:
            m = re.match(r'^(B\d{3}(?:\.\d+)?[a-z]?)\(?s(\d)\)?$', beatids.canon(b))
            if m:
                if m.group(2) != '1':
                    own.append(m.group(1))
            else:
                own.append(beatids.canon(b))
        name = UNIT_SHORT.get(i, d.get('title', 'Unit %d' % i))
        units.append((name, d.get('unit_id', 'unit-%02d' % i), min(nums), max(nums)))
        UNIT_RANGE.append((bs[0], bs[-1]))
        for b in own:
            if '-ALT' in b:  # letters/ALT are versions, never beats (BEAT_IDS.md, row 10920)
                continue
            beat_unit[b] = len(units) - 1  # index into UNITS list; retired containers leave gaps
    return units, beat_unit


UNITS, UNIT_OF_BEAT = _load_units()
# keys + order = Dashboard tree.py REQ (hidden_files/dashboard/tree.py)
REQS = ['clock', 'cut', 'frames', 'live', 'chatgpt', 'hadi', 'style', 'concepts', 'audio', 'assets', 'handoff']
REQ_LABEL = {'clock': 'Clock', 'cut': 'Cut 0.5 s', 'frames': 'Our frames', 'live': 'Live sync',
             'chatgpt': 'ChatGPT files', 'hadi': 'Hadi words', 'style': 'Style', 'concepts': 'Concepts',
             'audio': 'Audio', 'assets': 'Assets', 'handoff': 'Hand-off'}
INTAKE_RX = re.compile(r'assets-intake|INTAKE|\.py\b|\b(oned|opening|twod|twodrev|radial|glaze|spatial|flower|workshop|computer|entry|voidblend|grounded|comment|review|five|continuity|overlay|house_copy|cont-takes|pair)/', re.I)
LIVE_RX = re.compile(r'prims?\b|prims?\[|node|nodes\.|beats\[|camera|fragment|\.json|\bb0\d\d-|audio_runs|spaces\.', re.I)
TIME_OR_ID_RX = re.compile(r'\d{3}\.\d+|prims?\s*\[?\d+|\bb0\d\d-[a-z]|nodes\.|beats\[')
BAD = re.compile(r'TODO|TBD|pending CPT', re.I)


def num(beat):
    return int(re.match(r'B(\d+)', beat).group(1))


def sections(text):
    out, cur = {}, None
    for ln in text.splitlines():
        if ln.startswith('## '):
            # FIX-2155-1: combined / alias headings were scored under their first word only
            # ('## CLOCK / EVENTS' rows never reached EVENTS; '## LIVE SYNC' never reached STABLE).
            h = ln[3:].split('(')[0].split(' — ')[0].upper()
            keys = [re.sub(r'[^A-Z]', '', (part.split() or [''])[0]) for part in re.split(r'[/+]', h)]
            if re.match(r'\s*(CUT FRAMES|C PASS)\b', h):
                keys.append('EVENTS')
            if re.match(r'\s*LIVE SYNC\b', h):
                keys.append('STABLE')
            cur = [k for k in dict.fromkeys(keys) if k]
            for k in cur:
                out.setdefault(k, [])
        elif cur:
            for k in cur:
                out[k].append(ln)
    return out


def rows(lines):
    n = 0
    for ln in lines:
        s = ln.strip()
        if BAD.search(s):
            continue
        if s.startswith('|') and not re.match(r'^\|[\s\-:|]+\|?$', s) and not re.match(r'^\|\s*event\s*\|', s, re.I):
            n += 1
        elif s.startswith('- '):
            n += 1
    return n


def frontmatter(text):
    fm = {}
    if text.startswith('---'):
        for ln in text.split('---', 2)[1].splitlines():
            if ':' in ln:
                k, v = ln.split(':', 1)
                fm[k.strip()] = v.strip().strip('"')
    return fm


def _rowlines(lines):
    out = []
    for ln in lines:
        t = ln.strip()
        if BAD.search(t):
            continue
        if (t.startswith('|') and not re.match(r'^\|[\s\-:|]+\|?$', t) and not re.match(r'^\|\s*event\s*\|', t, re.I)) or t.startswith('- '):
            out.append(t)
    return out


CEREMONY_BUILT = {'concepts', 'assets', 'handoff'}
BLOCK_RX = re.compile(r'BLOCKS PLAN|before PLAN|needs Hadi decision', re.I)
CLOSED_RX = re.compile(r'\[x\]|(?<!un)(?<!not )\b(closed|resolved)\b|✅|DECIDED', re.I)


def resolve(path_or_id):
    p = str(path_or_id)
    if not p.endswith('.md') and re.match(r'^B\d', os.path.basename(p)):
        p = CTX + os.path.basename(p) + '.md'
    return p


def needed_rows(n):
    """Rows a PLAN genuinely needs. Built beats: a parity fix of what is live/built; unbuilt: all applicable."""
    return [k for k in REQS if not (n <= BUILT_LAST and k in CEREMONY_BUILT)]


# FIX-0026-PLANREADY (Hadi 2026-12-12 00:23 "which number is garbage"): the old gate only counted
# lines inside '## GAPS' that said 'BLOCKS PLAN|before PLAN|needs Hadi decision', so 13 of 15
# 'plan-ready' beats still had 4-13 open gaps[]/open_questions[]/OPEN lines elsewhere in the file,
# and the hand-kept front-matter gaps_open (27 for B036) matched nothing. Now: every unclosed gap
# line anywhere in the file blocks, unless it explicitly hands the choice to PLAN or says non-blocking.
# TLDR-0642 lens: '**gap**: OPEN' / '**gap_c**: OPEN' / '**gap_open**: OPEN' were invisible (OPEN outside
# the bold key), so 14 beats read plan-ready over real OPEN lines (B043 axis drift, B077 13-arrow x8).
# gap_closed/gaps_closed keys are accounting, not gaps, and stay excluded.
# CTXREV-0043: gaps[0..2] is a summary reference to gaps above, not a gap
# itself — B059.1 counted 4 for 3 real gaps. Only gaps[<digit>] defines one.
GAP_LINE_RX = re.compile(r'^\s*[-*]\s*(\[ \]\s*)?(\*\*)?(gaps\[\d+\]|gaps\*{0,2}\s*:|open_questions(\[[^\]]*\])?|OPEN\b)'
                         r'|^\s*[-*]\s*\[ \]|^\s*[-*]\s*\*\*[^*]*\bOPEN\b[^*]*\*\*'
                         r'|^\s*[-*]\s*\*\*(?:gap(?!_closed|s_closed)[^*]*|open[^*]*)\*\*\s*:\s*OPEN\b', re.I)
# TLDR-0842 (2026-12-12): 'PLAN must pick/decide' is UNDECIDED, not a waiver — removed from NONBLOCK_RX.
# Census: 50 OPEN waiver lines/35 beats; removing it: plan-ready scorer 46->37, gaps 466->481 (9 beats ready only via undecided wording).
# A decided default stamps 'PLAN decides: <choice>' + outside source (CORE R9); an open choice stays counted.
NONBLOCK_RX = re.compile(r'PLAN decides|decide with PLAN|flag for PLAN|non-blocking|\bH2\b|chat wording verified in transcript', re.I)
# FIX-COMPLETENESS-NONBLOCK row 6174 (2026-12-12, from 6108 XCHK): a bare waiver word ('non-blocking',
# 'PLAN decides', ...) used to exempt any gap line, so self-sourced waivers marked beats plan-ready. A waiver now
# exempts only when it carries (a) a reason: >=3 words after the phrase, and (b) a source that is not the claim
# itself: another file[:line], a path, a row/job id, or a message id. Stripped first as self-claims: 'pass: <job>'
# stamps, GAPCLOSE-* ids, and refs to the beat's own file (B042.md:36 cited from B042 = circular, 6108 verdict).
# A bare 'src:' with only internal keys ('src: clock.live', 'src: rows above') is not a source. CLOSED rules untouched.
_SELF_CLAIM_RX = re.compile(r'\bpass:\s*[\w./-]+|\bGAPCLOSE-[\w-]+', re.I)
_WAIVER_SRC_RX = re.compile(r'\b[\w.-]+\.(?:md|json|py|txt|js|html|csv|ya?ml|mp4|wav|png|pdf|blend)\b(?::\d+)?'
                            r'|\b(?:plans|context|jobs|assets|system|review|frames|units|workshop|assets-intake)/[\w.-]'
                            r'|\b(?:row|rows|job)\s*#?\d{3,5}\b|\bblob\s+[0-9a-f]{7,}|@[0-9a-f]{7,}', re.I)
_WAIVER_ID_RX = re.compile(r'\b[nrtLm]-\d{2,4}\b|\b(?:CTX|CTXREV|XCHK|REVIEW|RECIPE|FIX|SKEL|ATOM|TX|ALT|PLN|VERIFY|OBSERVE|CONDENSE|EXEC|LAYER|SWEEP|P\d{3})-[A-Z0-9][\w-]*')  # case-sensitive job/msg ids (n-079, r-051, CTX-C-B012); OPEN-2 / beat ranges are not sources


# TLDR-1032: a REOPENED / STILL OPEN marker AFTER the last waiver/closure stamp reopens the line.
# Census: lines like B008.md:88 / B014.md:81 (PLAN decides ... OPEN (REOPENED by REVIEW-...)) and
# B082c.md:68 (✅ CLOSED ... OPEN (REOPENED by REVIEW_1675)) scored closed on the earlier stamp;
# dispatcher LOG 10:27 had to write REVIEW_1675 with an underscore to dodge it. Last marker wins:
# a later re-close stamp after the reopen still closes (B041/B043/B044 pattern).
_REOPEN_RX = re.compile(r'\bREOPENED\b|\bSTILL OPEN\b')

def _reopened_after(line, pos):
    return any(m.start() > pos for m in _REOPEN_RX.finditer(line))

def waiver_ok(line, beat=None):
    """row 6174: True only for a reasoned, independently sourced waiver."""
    ms = list(NONBLOCK_RX.finditer(line))
    if not ms:
        return False
    m = ms[-1]
    if _reopened_after(line, m.start()):
        return False
    reason = re.sub(r'^[\s:;,\-\u2013\u2014(]+', '', line[m.end():])
    if len(re.findall(r'[A-Za-z]{2,}', reason)) < 3:
        return False
    return _outside_source(_strip_self_claims(line, beat), beat)


def _strip_self_claims(line, beat=None):
    """row 6174 (shared with the 6184 CLOSED rule): drop pass: stamps, GAPCLOSE-* ids, the beat's own file, its own job id."""
    rest = _SELF_CLAIM_RX.sub(' ', line)
    if beat:
        # row 6184: whole tokens only, so a path that merely contains the id (plans/jobs/CTX-P-B036-R3/, plan/PLN-B041.md)
        # is no longer mangled; src/<beat>.md (job source snapshot of this beat file) counts as the beat's own file.
        rest = re.sub(r'(?<![\w/.-])(?:src/|(?:plans/)?context/)?%s\.md(?::[\d,;\- ]*\d)?' % re.escape(beat), ' ', rest)
        rest = re.sub(r'(?<![\w/.-])[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*-%s(?:[->][\w>-]*)?(?![\w/.-])' % re.escape(beat), ' ', rest)  # the beat's own pass/job (CTX-C-B012 on B012, CTX-C-B039-PASTE, CTX-HAND-B041>B042)
    return rest


# FIX-COMPLETENESS-CLOSED-WORD row 6184 (2026-12-12, REVIEW-6174 caveat): a cited file counts as a source only if it
# EXISTS. Path tokens are tried against polish/, plans/, plans/context/, section-zero/, section-zero/assets-intake/ and ~;
# bare file names against a basename index of plans/context, plans/knowledge|plan|review|verify, polish top level,
# section-zero/assets-intake, the live mirror pipeline/wt, .sz_jobs_base P062 (final_script.json) and ~/memory (jobs/, _archive*, work/ not indexed).
# Unresolvable file names are not sources, except scene fragment names bNNN-NNN.json (they live on the GitHub
# branches sz-next / section-zero-polish, not always in a local checkout).
_HOME = os.path.expanduser('~/')
_SZ = os.path.expanduser('~/workspace/section-zero/')
_POLISH = _SZ + 'polish/'
_SRC_ROOTS = [_POLISH, B, CTX, _SZ, _SZ + 'assets-intake/', _HOME]
# row 6201 (REVIEW-6184): evidence images .jpg/.jpeg/.webp count too (sheet-R3.jpg, o_06.jpg).
_FILE_TOK_RX = re.compile(r'(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.(?:md|json|py|txt|js|html|csv|ya?ml|mp4|wav|png|jpe?g|webp|pdf|blend))\b', re.I)
_IMG_EXT_RX = re.compile(r'\.(?:png|jpe?g|webp)$', re.I)
# row 6201: a dated AND timed Hadi message (REVIEW-6184 false reopens). Accepted, after the self-claim strip:
#   (a) the name 'Hadi' (or hadi-chat) + an adjacent '2026-MM-DD HH:MM' pair  ('per Hadi 2026-12-11 16:47', 'Hadi Doc … 2026-12-10 23:07');
#   (b) 'hadi-chat 2026-MM-DD' + HH:MM times elsewhere in the same line   ('(02:27/10:14/…) — src: hadi-chat 2026-12-11');
#   (c) an adjacent date-time pair naming Hadi's dictated arc step       ('2026-12-11 16:35 ARC-12').
# Not accepted: a date alone; the all-caps '## HADI' section pointer as the name; a date-time that is the closing job's own
# stamp ('CLOSED 2026-12-12 00:54 by …', 'CTX-H-B032-R 2026-12-11 23:36').
_HADI_NAME_RX = re.compile(r'\bHadi\b|\bhadi-chat\b')
_HHMM = r'(?:[01]\d|2[0-3]):[0-5]\d(?![\d:])'
_HHMM_RX = re.compile(r'(?<![\d:.-])' + _HHMM)
_DT_RX = re.compile(r'(?<![\w-])(?<!CLOSED )(?<!closed )(?<!RESOLVED )(?<!resolved )(?<!DECIDED )2026-\d\d-\d\d\s+' + _HHMM)
_HADI_CHAT_DATE_RX = re.compile(r'\bhadi-chat\s+2026-\d\d-\d\d\b', re.I)
_DT_ARC_RX = re.compile(r'(?<![\w-])2026-\d\d-\d\d\s+' + _HHMM + r'\s+ARC-\d')
_CLOSE_DT_RX = re.compile(r'\b(?:CLOSED|RESOLVED|DECIDED|closed|resolved|decided)\s*\(?\s*2026-\d\d-\d\d\s+' + _HHMM)  # 'CLOSED (<own job, stripped> 2026-12-11 23:36)'
_JOB_STAMP_RX = re.compile(r'\b[A-Z][A-Z0-9]*(?:-[\w>]+)+\s+(?=2026-\d\d-\d\d\s)')


def _hadi_dated_timed(rest):
    """row 6201: True when the line cites a dated, timed Hadi message (rules a-c above)."""
    if _DT_ARC_RX.search(rest):
        return True
    if not _HADI_NAME_RX.search(rest):
        return False
    if _HADI_CHAT_DATE_RX.search(rest) and _HHMM_RX.search(re.sub(r'2026-\d\d-\d\d', ' ', rest)):
        return True
    rest = _CLOSE_DT_RX.sub(' ', _JOB_STAMP_RX.sub('JOBSTAMP_', rest))  # the closing job's own stamp is not Hadi's message
    return bool(_DT_RX.search(rest))
_DIR_TOK_RX = re.compile(r'(?<![\w/.-])((?:plans|context|jobs|assets|system|review|frames|units|workshop|assets-intake)/[\w./-]*[\w-])', re.I)
# hadi-chat <date> <HH:MM> = a timestamped main-chat message (primary, checkable); a src: field naming the cut with a
# timecode (src: cut @281.5 / cut frames 537-570) = a measurement on review-cut-2e35928.mp4.
_OTHER_SRC_RX = re.compile(r'\bhadi-chat\s+2026-\d\d-\d\d\s+\d\d:\d\d|\bsrc:[^\u2014]*?\bcut\b[^\u2014]*?\b\d{3}(?:\.\d+)?\b|(?<![\w/-])b\d{3}-\d{3}\.json\b|\b(?:row|rows|job)\s*#?\d{3,5}\b|\b(?:blob|commit|frag_log|sha)\s+[0-9a-f]{7,}\b|@[0-9a-f]{7,}', re.I)
_BASENAMES = None
_JOB_IMAGES = None


_WALK_CACHE = '/tmp/completeness_walk_cache.json'
def _walk_cache_load():
    # TLDR-TIMEOUT-0120: the two tree walks (context 2.1G, jobs 9G) cost ~14s CPU / far more
    # wall under load, every run. Cache 15 min in /tmp; staleness only makes _exists() say
    # 'not found' for a brand-new file (gap stays open = conservative), never a false closure.
    try:
        import time as _t
        d = json.load(open(_WALK_CACHE))
        if _t.time() - d['t'] < 900:
            return d
    except Exception:
        pass
    return None

def _walk_cache_save():
    try:
        import time as _t
        if _BASENAMES is not None and _JOB_IMAGES is not None:
            json.dump({'t': _t.time(), 'basenames': sorted(_BASENAMES), 'job_images': _JOB_IMAGES},
                      open(_WALK_CACHE, 'w'))
    except Exception:
        pass

def _basenames():
    global _BASENAMES, _JOB_IMAGES
    if _BASENAMES is None:
        _c = _walk_cache_load()
        if _c:
            _BASENAMES = set(_c['basenames'])
            if _JOB_IMAGES is None:
                _JOB_IMAGES = _c['job_images']
            return _BASENAMES
        _BASENAMES = set()
        for root, deep in ((CTX, True), (B + 'knowledge/', True), (B + 'plan/', True), (B + 'review/', True),
                           (B + 'verify/', True), (B, False), (_POLISH, False), (_SZ + 'assets-intake/', True), (_POLISH + 'pipeline/wt/', True), (B + '.sz_jobs_base/jobs/P062-full-video/', True),
                           (_HOME + 'memory/', True)):
            for dp, dns, fns in os.walk(root):
                _BASENAMES.update(fns)
                if not deep:
                    break
        _walk_cache_save()
    return _BASENAMES


def _job_images():
    """row 6201: basenames of evidence images under plans/jobs/** (symlinks not followed; built only when needed).
    row 6207: {basename: [dir paths]} so a name with several copies can be tied to the line's beat."""
    global _JOB_IMAGES, _BASENAMES
    if _JOB_IMAGES is None:
        _c = _walk_cache_load()
        if _c:
            _JOB_IMAGES = _c['job_images']
            if _BASENAMES is None:
                _BASENAMES = set(_c['basenames'])
            return _JOB_IMAGES
        _JOB_IMAGES = {}
        for dp, dns, fns in os.walk(B + 'jobs/'):
            for f in fns:
                if _IMG_EXT_RX.search(f):
                    _JOB_IMAGES.setdefault(f, []).append(dp)
        _walk_cache_save()
    return _JOB_IMAGES


def _job_image_ok(tok, beat=None):
    """row 6207 (REVIEW-6201: o_06.jpg had copies in CTX-P-B037 and CTX-P-B039): a bare image name with ONE copy under
    plans/jobs/** resolves; with more than one copy it resolves only if a copy's path contains the line's beat id."""
    paths = _job_images().get(tok)
    if not paths:
        return False
    if len(paths) == 1:
        return True
    if not beat:
        return False
    brx = re.compile(r'(?<![A-Za-z0-9])%s(?![0-9a-z])' % re.escape(beat))
    return any(brx.search(d[len(B):]) for d in paths)


def _exists(tok, beat=None):
    tok = tok.strip('./') if not tok.startswith('~/') else tok
    if tok.startswith('~/'):
        return os.path.exists(os.path.expanduser(tok))
    if '/' in tok:
        return any(os.path.exists(r + tok) for r in _SRC_ROOTS)
    if tok in _basenames() or any(os.path.exists(r + tok) for r in _SRC_ROOTS[:3] + [_HOME]):  # ~/MEMORY.md etc.
        return True
    return bool(_IMG_EXT_RX.search(tok)) and _job_image_ok(tok, beat)  # row 6201/6207: bare evidence image under plans/jobs/**


# row 6207 (REVIEW-6201): a Hadi time WITHOUT a date is a message reference only when it can be looked up:
#   (d) the line names main-chat / runtime.messages AND gives a message time to the second (B037:259 '10:14:37 … runtime.messages');
#   (e) 'Hadi HH:MM' whose HH:MM appears in the SAME beat file as a dated Hadi message ('2026-12-11 16:47 Hadi …', B082a:127).
# A bare 'Hadi HH:MM' with neither stays open.
_MSG_STORE_RX = re.compile(r'\bmain-chat\b|\bruntime\.messages\b', re.I)
_HHMMSS_RX = re.compile(r'(?<![\d:.-])(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?![\d:])')
_HADI_UNDATED_RX = re.compile(r'\bHadi\b[^\n\d]{0,12}?(?<![\d:.-])((?:[01]\d|2[0-3]):[0-5]\d)(?![\d:])')
_FILE_HADI_TIMES = set()  # HH:MM of dated Hadi messages in the beat file being scored (set by open_gap_lines)


def _set_file_hadi_times(text):
    global _FILE_HADI_TIMES
    ts = set()
    for l in text.splitlines():
        if _hadi_dated_timed(l):
            ts.update(m.group(0)[-5:] for m in _DT_RX.finditer(l))
    _FILE_HADI_TIMES = ts


def _hadi_undated_ref(rest):
    if _MSG_STORE_RX.search(rest) and _HHMMSS_RX.search(rest):
        return True
    return any(m.group(1) in _FILE_HADI_TIMES for m in _HADI_UNDATED_RX.finditer(rest))


def _outside_source(rest, beat=None):
    """True when the (self-claim-stripped) text names a source someone can open: an existing file/path,
    a row/job number, a commit/blob hash, or a message/job id."""
    if _OTHER_SRC_RX.search(rest) or _WAIVER_ID_RX.search(rest):
        return True
    if _hadi_dated_timed(rest) or _hadi_undated_ref(rest):  # row 6201 / 6207
        return True
    return any(_exists(m.group(1), beat) for rx in (_FILE_TOK_RX, _DIR_TOK_RX) for m in rx.finditer(rest))
# SWEEP-0135-D (2026-12-12 01:40): word-bounded close words — the old CLOSED_RX matched 'unresolved' and 'not closed'
# as CLOSED; '[x]' checkboxes count as closed.
CLOSED_WB_RX = re.compile(r'\[x\]|(?<!un)(?<!not )\b(closed|resolved)\b|✅|DECIDED', re.I)
# CTX-SCORER-CLOSED (2026-12-12 02:47): explicit closure stamp wins over any name on the line
# (B048 '- OPEN-2 … ✅ CLOSED …' / '- **OPEN-2 ruling**: …' counted open at 02:37 and dropped B048
# from plan-ready). Standalone RESOLVED only: a literal substring would also close the 13 genuinely
# open 'unresolved' / 'not resolved' lines, undoing SWEEP-0135-D. A '**… ruling**:' key is a decision
# record, not an open gap, even before someone stamps it closed.
EXPLICIT_CLOSED_RX = re.compile(r'✅\s*CLOSED\b|(?<!un)(?<!not )\bRESOLVED\b', re.I)
RULING_KEY_RX = re.compile(r'^[-*]\s*\*\*[^*]*\bruling\*\*\s*:', re.I)
# FIX-COMPLETENESS-CLOSED-WORD row 6184 (2026-12-12, from 6108 XCHK + 6174 RESULT): EXPLICIT_CLOSED_RX/CLOSED_WB_RX
# closed a gap line on ANY close word in prose (B042 L241 '... OPEN-1 anchor resolved final_clock ...'; 'undecided'
# matched DECIDED; 'never worker-resolved' matched resolved). Now closed_ok(): a gap line closes only with
# (a) a closure STAMP — a check mark, a ticked '[x]' box, a capital CLOSED/RESOLVED/DECIDED/SUPERSEDED marker, or a
#     lowercase stamp form 'closed:' / 'closed by …' / 'closed 2026-…' / 'gap closed' — never inside quotes/backticks,
#     never after not/half/partly/un-; AND
# (b) an outside source left after the 6174 self-claim strip (pass: stamps, GAPCLOSE-* ids, the beat's own file,
#     the beat's own job id): an existing file/path, row/job number, commit/blob hash, or message/job id.
# The two old regexes stay defined (unused here) so nothing importing them breaks.
_QUOTED_RX = re.compile(r'`[^`]*`|"[^"\n]*"|\u201c[^\u201d]*\u201d')
_NEG = r'(?<![\w-])(?<![Nn]ot )(?<!NOT )(?<![Hh]alf )(?<!HALF )(?<![Pp]artly )(?<![Pp]artially )(?<![Nn]ever )(?<!none )(?<![Nn]othing )(?<![Tt]he )'
# TLDR-0857: prose 'the DECIDED 1.22 s hold' (B067:444 OPEN line) is a reference, not a stamp — 'the' joins the negations.
_CLOSE_STAMP_RX = re.compile(r'\u2705|^\s*[-*]\s*\[x\]'
                             r'|' + _NEG + r'(?:CLOSED|RESOLVED|DECIDED|SUPERSEDED)\b'
                             r'|' + _NEG + r'(?:closed|resolved|decided)\s*(?::|by\b|\(?\d{4}-\d\d-\d\d)'
                             # row 6207 (REVIEW-6201 B092a:68, B092b:83): markdown-bold stamp key '**closed**:'
                             r'|(?<![Nn]ot )(?<![Nn]ever )(?<![Hh]alf )(?<![Pp]artly )(?<![\w-])\*\*(?:closed|resolved|CLOSED|RESOLVED)\*\*\s*:'
                             # row 6207 (B094i:97/100): 'gaps[1]-CLOSED' / ']CLOSED' / 'x-CLOSED', not after not-/never-/half-/partly-/un-
                             r'|(?<![Nn]ot-)(?<!NOT-)(?<![Nn]ever-)(?<!NEVER-)(?<![Hh]alf-)(?<!HALF-)(?<![Pp]artly-)(?<!PARTLY-)(?<![Uu]n-)(?<!UN-)(?<=[\]-])(?:CLOSED|RESOLVED)\b'
                             r'|\bgaps?[ ._-](?:closed|ticked)\b(?!\s*[=:]?\s*\d)')  # row 6201: 'gaps_closed 0' / 'gaps_closed=0' is a stat, not a stamp


def closure_stamp(line):
    return bool(_CLOSE_STAMP_RX.search(_QUOTED_RX.sub(' ', line)))


def closed_ok(line, beat=None):
    """row 6184: True only for a stamped AND independently sourced closure."""
    stamps = list(_CLOSE_STAMP_RX.finditer(_QUOTED_RX.sub(' ', line)))
    if not stamps or _reopened_after(line, stamps[-1].start()):
        return False  # TLDR-1032: last marker wins, REOPENED after the stamp = open
    return _outside_source(_strip_self_claims(line, beat), beat)  # row 6207: beat passed for image resolution


NOT_A_GAP_RX = re.compile(r'^[-*]\s*(\*\*)?(CORRECTED|PROPOSED|idea\.|verdict|gaps_closed|gap_closed|[A-Z][A-Z0-9-]*-\d{4}-\d{4} governing\b)', re.I)  # CTXREV-0143 PROPOSED; CTXREV-1143-1214 row49380 CONVERGE governing status record inside ## GAPS counted as needed gap B019x2/B020 (precedent row46401 stamped copies; owed items carry own rows)


_OGL_CACHE = {}
def open_gap_lines(text):
    # TLDR-TIMEOUT-0120: detail()+needed_gaps() each ran this over the same text, and hub.build()
    # re-scored every beat in-process: 432 calls / 44,576 closed_ok regex passes. Memoize by content.
    _k = hash(text)
    if _k in _OGL_CACHE:
        return list(_OGL_CACHE[_k])
    _r = _open_gap_lines(text)
    if len(_OGL_CACHE) > 600:
        _OGL_CACHE.clear()
    _OGL_CACHE[_k] = _r
    return list(_r)

def _open_gap_lines(text):
    """SWEEP-0135-D (2026-12-12 01:40): every bullet inside a '## GAPS…' / '## … OPEN QUESTIONS' section
    is a gap line, plus keyed gap bullets anywhere (gaps[N] incl. non-numeric ids like gaps[P-1], 'gaps:',
    open_questions, OPEN, '[ ]', '**key OPEN**'). The old regex only saw gaps[<digits>] / open_questions[<digits>] /
    OPEN, so plain '- C pass … still owed' bullets under ## GAPS were invisible and B049/B050 read plan-ready
    while their own reviews said FAIL. AUDIO 'gaps' = silence measurements, not open items, so skipped there."""
    seen, out, in_gaps, in_audio = set(), [], False, False
    _set_file_hadi_times(text)  # row 6207: dated Hadi message times of this file (rule e)
    _bm = re.search(r'^beat:\s*(B\d{3}(?:\.\d+)?[a-z]?)\s*$', text[:600], re.M)  # row 6174: own-file refs are not waiver sources
    beat = _bm.group(1) if _bm else None
    for l in text.splitlines():
        if l.startswith('## '):
            h = l[3:].split('(')[0].upper()
            in_gaps = (h.strip().startswith('GAPS') and 'CLOSED' not in h) or 'OPEN QUESTION' in h  # TLDR-1313: ## GAPS CLOSED facts are not open gaps (B094i 3 false gaps)  # CTXREV-0237: 'GAP' substring counted ## GAPCLOSE/## STATE (GAP-1848) rows as gaps (B050 7->2, B047 9->5 false gaps)
            in_audio = h.strip().startswith('AUDIO')
            continue
        t = l.strip()
        if not t.startswith(('- ', '* ')) or t.startswith('- {') or NOT_A_GAP_RX.match(t):
            continue
        if closed_ok(l, beat) or RULING_KEY_RX.match(t):  # row 6184: stamped+sourced closure (was EXPLICIT_CLOSED_RX word) / ruling beats the OPEN name
            continue
        keyed = bool(GAP_LINE_RX.match(l)) and not in_audio
        if (in_gaps or keyed) and not waiver_ok(l, beat):  # row 6174: was NONBLOCK_RX.search(l); row 6184: CLOSED_WB_RX word test removed (closed_ok above)
            k = t[:120]
            if k not in seen:
                seen.add(k); out.append(l)
    return out


def needed_gaps(text, sec):
    old = 0 if any(re.match(r'^-?\s*DECIDED', l.strip()) for l in sec.get('STATE', [])) else \
        sum(1 for l in sec.get('GAPS', []) if l.strip().startswith(('-', '*'))
            and BLOCK_RX.search(l) and not CLOSED_RX.search(l))
    return max(old, len(open_gap_lines(text)))


_CLOCK_AUTH = None


def clock_authority():
    """{beat_id: 'measured' | 'na'} from plans/context/CLOCK.md table rows (CTX-SCORER-CLOCK).
    measured = cut start and cut end cells both hold a measured time; na = 'not in cut'. A beat with both
    a measured row and an n/a row counts as measured."""
    global _CLOCK_AUTH
    if _CLOCK_AUTH is None:
        _CLOCK_AUTH = {}
        try:
            lines = open(CTX + 'CLOCK.md', encoding='utf-8', errors='replace').read().splitlines()
        except OSError:
            lines = []
        for l in lines:
            m = re.match(r'^\|\s*(B\d{3}(?:\.\d+)?[a-z]?)\s*\|([^|]*)\|([^|]*)\|', l.strip())
            if not m:
                continue
            bid, start, end = beatids.canon(m.group(1)), m.group(2), m.group(3)
            if re.search(r'not in cut', start, re.I):
                _CLOCK_AUTH.setdefault(bid, 'na')
            elif re.search(r'\b\d{1,3}\.\d+', re.sub(r'~~[^~]*~~', '', start)) and re.search(r'\b\d{1,3}\.\d+', end):  # 1-3 digits: B001-B003 cut times are < 10 s (CTX-CLK-B001-B035)
                _CLOCK_AUTH[bid] = 'measured'
    return _CLOCK_AUTH


_DETAIL_CACHE = {}
def detail(path):
    # TLDR-TIMEOUT-0120: hub.build() re-scores all beats via score_beat in the same process;
    # reuse detail() while the file is unchanged (mtime+size key).
    _rp = resolve(path)
    try:
        _st = os.stat(_rp); _k = (_rp, _st.st_mtime_ns, _st.st_size)
    except OSError:
        _k = None
    if _k and _k in _DETAIL_CACHE:
        return _DETAIL_CACHE[_k]
    _r = _detail(_rp)
    if _k:
        if len(_DETAIL_CACHE) > 600:
            _DETAIL_CACHE.clear()
        _DETAIL_CACHE[_k] = _r
    return _r

def _detail(path):
    path = resolve(path)
    beat = os.path.basename(path)[:-3]
    n = num(beat)
    text = open(path, encoding='utf-8', errors='replace').read()
    fm = frontmatter(text)
    sec = sections(text)
    coll = fm.get('collection', '')
    g = lambda k: sec.get(k, [])
    met = {}
    # CTX-SCORER-CLOCK (2026-12-12): the clock is checked against the AUTHORITY file, not the beat file's wording.
    # Old rule (any line naming CLOCK.md + any decimal) passed B094a on "CLOCK.md covers only B036-B050" + an estimate.
    # met  = CLOCK.md has a row for this beat id with a measured cut start AND end, and the beat's CLOCK section cites CLOCK.md.
    # None = CLOCK.md marks the beat 'not in cut — no cut clock' (clock N/A: neither met nor blocking; clock_note says so).
    # False = anything else (no CLOCK.md row, or the beat file never cites it).
    auth = clock_authority().get(beat)
    cites = any('CLOCK.md' in l and not re.search(r'has no|missing|not measured', l, re.I) for l in g('CLOCK'))
    if auth == 'na':
        met['clock'], clock_note = None, 'not in cut (CLOCK.md) - clock n/a'
    else:
        met['clock'] = auth == 'measured' and cites
        clock_note = 'CLOCK.md measured row' + ('' if cites else ', beat file does not cite CLOCK.md') if auth == 'measured' \
            else 'no measured row in CLOCK.md'
    tab_rows = sum(1 for l in g('EVENTS') if l.strip().startswith('|') and not re.match(r'^\|[\s\-:|]+\|?$', l.strip()) and not re.match(r'^\|\s*event\s*\|', l.strip(), re.I))
    met['cut'] = tab_rows >= 5
    ours = len(re.findall(r'CTX-P-|P frame|ours@|our frames|jobs/CTX-P', text, re.I))
    # MANIFESTO-1800 (L-333): CTX-P citation lines are not frames. B019/B030/B035 scored frames=True
    # (B019 plan-ready) while their own rows say the render was blocked / sheet never produced.
    # An unclosed render-blocked marker refuses the row; a later successful sheet closes that line.
    frames_blocked = any(re.search(r'render[- ]blocked|frames NOT obtained|sheet NOT produced|sheet owed|frames every 0\.5 s still owed', l, re.I)
                         and not re.search(r'✅\s*CLOSED', l) for l in text.splitlines())
    met['frames'] = None if n > BUILT_LAST else (ours >= 3 and not frames_blocked)
    live_rows = [l for l in _rowlines(g('STABLE')) if not re.search(r'not in the live video|nothing stable', l, re.I)
                 and LIVE_RX.search(l) and TIME_OR_ID_RX.search(l)]
    met['live'] = None if n > LIVE_LAST else len(live_rows) >= 3
    no_pic = 10 <= n <= 20 or n >= 108
    cand = _rowlines(g('PROPOSED'))
    if not no_pic:
        cand += _rowlines(g('PICTURE'))
    cand += [l for l in _rowlines(text.splitlines()) if re.search(r'pass:\s*CTX-W2?-', l)]
    cand = list(dict.fromkeys(cand))
    gpt = [l for l in cand if 'src:' in l and INTAKE_RX.search(l.split('src:', 1)[1]) and not re.search(r'src:\s*none', l, re.I)]
    met['chatgpt'] = len(gpt) >= 3
    met['hadi'] = any(re.search(r'2026-12-\d\d|none found', l, re.I) for l in g('HADI'))
    met['style'] = bool(coll) and os.path.exists(CTX + coll + '.style.md') and (coll + '.style.md') in text
    met['concepts'] = any(re.search(r'\bC\d{3}', l) for l in g('CONCEPTS'))
    met['audio'] = len(_rowlines(g('AUDIO'))) >= 3
    met['assets'] = len(_rowlines(g('ASSETS'))) >= 3
    met['handoff'] = len(_rowlines(g('HANDOFF'))) >= 2
    app = [k for k in REQS if met[k] is not None]
    sc = sum(1 for k in app if met[k]) / len(app)
    gaps = len(open_gap_lines(text))  # computed from the file; front-matter gaps_open was a stale hand counter
    need_missing = [k for k in needed_rows(n) if met[k] is False]
    ngaps = needed_gaps(text, sec)
    return {'beat': beat, 'n': n, 'collection': coll, 'score': round(100 * sc, 1), 'score01': round(sc, 3), 'met': met,
            'gaps_open': gaps, 'plan_ready': not need_missing and ngaps == 0,
            'needed_missing': need_missing, 'needed_gaps': ngaps,
            'ceremony_missing': [k for k in REQS if met[k] is False and k not in need_missing],
            'checked': len(re.findall(r'maturity:\s*checked', text)), 'clock_note': clock_note,
            'live': n <= LIVE_LAST, 'built': n <= BUILT_LAST}


def score_beat(path):
    """Stable API for the Dashboard: rows keyed exactly like tree.py REQ, score 0-1."""
    d = detail(path)
    return {'rows': dict(d['met']), 'score': d['score01'], 'plan_ready': d['plan_ready'], 'gaps_open': d['gaps_open'],
            'needed_missing': d['needed_missing'], 'needed_gaps': d['needed_gaps']}


def unit_of(n, beat=None):
    if beat is not None:
        beat = beatids.canon(beat)
        if beat in UNIT_OF_BEAT:
            return UNIT_OF_BEAT[beat]
    for i, u in enumerate(UNITS):
        if u[2] <= n <= u[3]:
            return i
    return len(UNITS) - 1


def colour(p):
    return '#d64541' if p < 40 else ('#f0a500' if p < 70 else '#2e9e5b')


def canonical_beat_ids():
    """Canonical beat universe, same definition the dashboard uses (collect.py
    v100/unitmap): beats listed by the LIVE units in UNITS.md (unstruck
    '| unit-NN |' table rows; struck rows are absorbed/superseded containers
    such as old unit-15/16/17 holding B105/B108/B109), read from each live
    unit's units/unit-NN/unit-NN.json in order. Hinge s1 entries own no beat
    file (the file belongs to the s2 unit); ALT/version ids are never beats.
    Row 10398 (DASH-PLANREADY-DIVERGE-0013): history carried only the
    all-files count unlabelled, so it read as diverging from the dashboard's
    canonical count by the noncanonical ready beats. Both universes are now
    scored and labelled in the summary and every history point."""
    try:
        live = re.findall(r'^\|\s*(unit-\d\d)\s*\|', open(CTX + 'UNITS.md').read(), re.M)
    except Exception:
        live = []
    ids, seen = [], set()
    for uid in live:
        try:
            d = json.load(open(CTX + 'units/%s/%s.json' % (uid, uid)))
        except Exception:
            continue
        if d.get('retired'):
            continue
        for b in d.get('beats', []):
            if not re.match(r'B\d', b) or '-ALT' in b:
                continue
            m = re.match(r'^(B\d{3}(?:\.\d+)?[a-z]?)\(?s(\d)\)?$', beatids.canon(b))
            if m:
                if m.group(2) == '1':  # hinge sentence only; file owned by s2 unit
                    continue
                b = m.group(1)
            else:
                b = beatids.canon(b)
            if b not in seen:
                seen.add(b)
                ids.append(b)
    return ids


def append_history(summary):
    """Append this meter run's point to completeness_history.jsonl (dedupe by t).

    L-559: a meter that runs without appending leaves every trajectory stale;
    manual appends lapsed 3x (dash-flag-0844-4, 1042-1, 1144-2), so the meter
    itself appends. Returns True when a point was appended.
    """
    t = summary['generated'].replace(' EST', '')
    hist = CTX + 'completeness_history.jsonl'
    last_t = ''
    if os.path.exists(hist):
        lines = [l for l in open(hist) if l.strip()]
        if lines:
            last_t = json.loads(lines[-1]).get('t', '')
    if last_t >= t:
        return False
    # Row 10398: label both universes. 'plan_ready' stays the all-files count
    # for trend readers; canonical is the dashboard headline universe. Never
    # subtract one from the other and call it churn.
    pt = {'t': t, 'overall': summary['overall'], 'req': summary['req_overall'],
          'plan_ready': summary['plan_ready'], 'all_rows_met': summary['all_rows_met'],
          'plan_ready_universe': 'all_files',
          'plan_ready_all_files': summary['plan_ready_all_files'],
          'beats_all_files': summary['beats_all_files'],
          'plan_ready_canonical': summary['plan_ready_canonical'],
          'beats_canonical': summary['beats_canonical'],
          'plan_ready_noncanonical': summary['plan_ready_noncanonical']}
    with open(hist, 'a') as f:
        f.write(json.dumps(pt) + '\n')
    return True


def main():
    now = datetime.datetime.now(ZoneInfo('America/New_York'))
    # BEAT-IDS-2308: old letter-alias files (B094j.md tombstones) never count; numeric sort (.10 after .9)
    files = sorted((f for f in glob.glob(CTX + 'B*.md') if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f
                    and not beatids.is_old_alias(os.path.basename(f)[:-3])),
                   key=beatids.sort_key)
    beats = [detail(f) for f in files]
    units = []
    for i, (name, ids, a, b) in enumerate(UNITS):
        bs = [x for x in beats if unit_of(x['n'], x['beat']) == i]
        req = {}
        for k in REQS:
            ap = [x for x in bs if x['met'][k] is not None]
            req[k] = None if not ap else round(100.0 * sum(1 for x in ap if x['met'][k]) / len(ap))
        live = sum(1 for x in bs if x['live'])
        fa, fb = UNIT_RANGE[i] if i < len(UNIT_RANGE) else ('B%03d' % a, 'B%03d' % b)
        units.append({'name': name, 'json_units': ids, 'first': fa, 'last': fb,
                      'beats': len(bs), 'score': round(statistics.mean(x['score'] for x in bs), 1) if bs else 0,
                      'live_beats': live, 'status': 'live' if live == len(bs) else ('part live' if live else 'not built'),
                      'gaps_open': sum(x['gaps_open'] for x in bs), 'checked': sum(x['checked'] for x in bs),
                      'collections': sorted({x['collection'] for x in bs if x['collection']}), 'req': req})
    overall = round(statistics.mean(x['score'] for x in beats), 1)
    reqall = {}
    for k in REQS:
        ap = [x for x in beats if x['met'][k] is not None]
        reqall[k] = round(100.0 * sum(1 for x in ap if x['met'][k]) / len(ap), 1)
    canon_ids = canonical_beat_ids()
    canon_set = set(canon_ids)
    ready_ids = [x['beat'] for x in beats if x['plan_ready']]
    noncanon_ready = sorted(set(ready_ids) - canon_set, key=beatids.sort_key)
    summary = {'generated': now.strftime('%Y-%m-%d %H:%M EST'), 'beats': len(beats), 'overall': overall,
               'schema': 'v2-11rows', 'req_keys': REQS,
               'plan_ready': len(ready_ids), 'all_rows_met': sum(1 for x in beats if x['score'] == 100),
               # Row 10398: both universes labelled, dashboard definitions.
               'plan_ready_all_files': len(ready_ids), 'beats_all_files': len(beats),
               'plan_ready_canonical': sum(1 for b in ready_ids if b in canon_set),
               'beats_canonical': len(canon_ids),
               'plan_ready_noncanonical': len(noncanon_ready),
               'plan_ready_noncanonical_ids': noncanon_ready,
               'canonical_missing_files': sorted(canon_set - {x['beat'] for x in beats}, key=beatids.sort_key),
               'plan_ready_universe_note': ('plan_ready/plan_ready_all_files = every scored beat file '
                                            '(old-alias tombstones excluded); plan_ready_canonical = live-unit '
                                            'beats only (UNITS.md unstruck rows -> unit-NN.json, dashboard '
                                            'unitmap universe); difference = noncanonical ready files, not churn'),
               'req_overall': reqall,
               'req_counts': {k: {'met': sum(1 for x in beats if x['met'][k] is True), 'not_met': sum(1 for x in beats if x['met'][k] is False),
                                  'na': sum(1 for x in beats if x['met'][k] is None)} for k in REQS},
               'weakest': sorted(reqall, key=reqall.get)[:3], 'gaps_open': sum(x['gaps_open'] for x in beats),
               'checked_rows': sum(x['checked'] for x in beats), 'units': units,
               'groups': [{'id': 'U%d' % (i + 1), 'name': u['name'], 'units': u['json_units'].split('+'),
                           'first': u['first'], 'last': u['last'],
                           'beats': [x['beat'] for x in beats if unit_of(x['n'], x['beat']) == i],
                           'score': round(u['score'] / 100, 3), 'score_pct': u['score'], 'status': u['status']}
                          for i, u in enumerate(units)],
               'per_beat': [{k: v for k, v in x.items()} for x in beats]}
    json.dump(summary, open(CTX + 'COMPLETENESS.json', 'w'), indent=1)
    # CTXREV-1643-1213: summary line BEFORE hub/PNG (158s draw); a killed bare run still yields the number
    print('plan_ready %d/%d all-files, %d/%d canonical (+%d noncanonical) gaps_open %d overall %s gen %s' % (
        summary['plan_ready_all_files'], summary['beats_all_files'], summary['plan_ready_canonical'],
        summary['beats_canonical'], summary['plan_ready_noncanonical'], summary['gaps_open'], overall,
        summary['generated']), flush=True)
    # CTXREV-1143 (L-559 recurrence 3, dash-flag-1144-2): the meter appends its own
    # history point; manual appends kept lapsing (history 11:29 vs meter 11:48).
    try:
        append_history(summary)
    except Exception as e:  # never let history break the score
        print('history append skipped:', e, file=sys.stderr)
    # CTX-PLANREADY-MOVE-2310: CONTEXT_HUB.md ("load this first") carried its own plan-ready/average
    # copy, rebuilt only when hub.py ran (23:06: 8 / 39.2% while the scorer said 13 / 40.0%). Rebuild it
    # here from local files + cached GitHub data (0 GitHub calls, ~2.5 s) so every reader sees one number.
    if '--no-hub' not in sys.argv:
        try:
            import hub, contextlib
            with contextlib.redirect_stdout(sys.stderr):  # keep --json stdout pure JSON
                hub.build()
        except Exception as e:  # never let the hub break the score
            print('hub rebuild skipped:', e, file=sys.stderr)
    # CTXREV-1517: PNG draw is most of the ~158 s full run; work-picking runs skip it.
    png = None if '--no-png' in sys.argv else draw(summary, beats, now)
    summary['png'] = png
    if '--json' in sys.argv:
        print(json.dumps({k: v for k, v in summary.items() if k != 'per_beat'}, indent=1))
    else:
        print(png, overall)


def draw(S, beats, now):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties as FP
    from matplotlib.patches import FancyBboxPatch, Rectangle
    F = '/usr/share/fonts/truetype/noto/'
    DISP = FP(fname=F + 'NotoSansDisplay-Black.ttf')
    COND = FP(fname=F + 'NotoSans-ExtraCondensedBold.ttf')
    SEMI = FP(fname=F + 'NotoSans-CondensedSemiBold.ttf')
    LAB = FP(fname=F + 'NotoSans-Medium.ttf')
    AIRY = FP(fname=F + 'NotoSans-Light.ttf')
    W, H = 1080, 3500
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')
    bg, ink, mute = '#f6f1e7', '#1f2a2c', '#6b7476'
    fig.patch.set_facecolor(bg)
    T = lambda x, y, s, fp, sz, c=ink, **k: ax.text(x, y, s, fontproperties=fp, fontsize=sz, color=c, va='top', **k)

    # --- top: one huge number
    T(60, 40, 'CONTEXT  COMPLETE', COND, 34, mute)
    T(60, 85, '%d%%' % round(S['overall']), DISP, 150, colour(S['overall']))
    T(600, 140, 'plan-ready beats', LAB, 22, mute)
    T(600, 175, '%d / %d' % (S['plan_ready'], S['beats']), DISP, 54, ink)
    T(60, 285, 'each beat: how many of 11 kinds of context it has', AIRY, 21, mute)

    T(60, 318, 'units = UNITS.md live containers; boundaries agreed unit by unit with Hadi', SEMI, 19, '#b5651d')

    # --- unit bars: one compact row per unit
    y = 365
    T(60, y, 'UNITS', COND, 30, ink); y += 50
    for i, u in enumerate(S['units']):
        p = u['score']
        tag = {'live': 'LIVE', 'part live': 'PART', 'not built': ''}[u['status']]
        T(60, y + 2, 'U%d' % (i + 1), DISP, 20, mute)
        T(118, y + 1, u['name'], SEMI, 20, ink)
        T(118, y + 29, '%s–%s%s' % (u['first'], u['last'], ('  ·  ' + tag) if tag else ''), LAB, 13, mute)
        by = y + 8
        ax.add_patch(FancyBboxPatch((470, by), 430, 30, boxstyle='round,pad=0,rounding_size=8', fc='#e3dccd', ec='none'))
        if p > 0:
            ax.add_patch(FancyBboxPatch((470, by), max(430 * p / 100, 16), 30, boxstyle='round,pad=0,rounding_size=8', fc=colour(p), ec='none'))
        T(1020, by - 4, '%d%%' % round(p), DISP, 26, colour(p), ha='right')
        y += 56

    # --- beat heat strip, one row per unit
    y += 15
    T(60, y, 'EVERY BEAT', COND, 30, ink)
    for lx, lt, lc in ((700, 'under 40', '#d64541'), (830, 'under 70', '#f0a500'), (960, '70+', '#2e9e5b')):
        T(lx, y + 8, lt, SEMI, 18, lc)
    y += 50
    cell, gap = 28, 4
    for i, u in enumerate(S['units']):
        bs = [b for b in beats if unit_of(b['n'], b['beat']) == i]
        T(60, y + 1, 'U%d' % (i + 1), DISP, 18, mute)
        x = 130
        rowy = y
        for b in bs:
            if x + cell > 1020:
                x = 130; rowy += cell + gap
            ax.add_patch(Rectangle((x, rowy), cell, cell, fc=colour(b['score']), ec='#1f2a2c' if b['live'] else 'none', lw=1.6))
            x += cell + gap
        y = rowy + cell + 8
    T(130, y + 2, 'outlined = in the live film', AIRY, 17, mute); y += 50

    # --- requirement heatmap: units are rows, 11 kinds of context are columns
    T(60, y, 'WHAT IS MISSING', COND, 30, ink); y += 50
    SHORT = {'clock': 'Clock', 'cut': 'Cut', 'frames': 'Frames', 'live': 'Live', 'chatgpt': 'GPT', 'hadi': 'Hadi',
             'style': 'Style', 'concepts': 'Ideas', 'audio': 'Audio', 'assets': 'Assets', 'handoff': 'Hand'}
    cx0, cw, ch = 130, 80, 34
    for j, k in enumerate(REQS):
        T(cx0 + j * cw + cw / 2, y, SHORT[k], SEMI, 16, ink, ha='center')
    y += 32
    for i, u in enumerate(S['units']):
        T(60, y + 5, 'U%d' % (i + 1), DISP, 18, mute)
        for j, k in enumerate(REQS):
            v = u['req'][k]
            x = cx0 + j * cw
            if v is None:
                ax.add_patch(Rectangle((x + 2, y), cw - 4, ch, fc='#e3dccd', ec='none'))
                T(x + cw / 2, y + 8, 'n/a', LAB, 13, mute, ha='center')
            else:
                ax.add_patch(Rectangle((x + 2, y), cw - 4, ch, fc=colour(v), ec='none', alpha=0.25 + 0.75 * (v > 0)))
                T(x + cw / 2, y + 4, '%d' % v, DISP, 18, '#ffffff' if v > 0 else ink, ha='center')
        y += ch + 4
    T(130, y + 8, 'rows = units U1–U21 · cell = % of the unit\'s beats that have it · Ideas = Concepts, GPT = ChatGPT files', AIRY, 14, mute)
    T(130, y + 32, 'B110 (leftover number, no narration, in no unit) is counted under U21 here', AIRY, 14, mute)
    T(60, H - 40, 'source: plans/context/B*.md · completeness.py · %s · gaps open %d · reviewer-checked rows %d' % (
        S['generated'], S['gaps_open'], S['checked_rows']), AIRY, 13, mute)
    os.makedirs(OUTDIR, exist_ok=True)
    out = OUTDIR + 'context-completeness-%s.png' % now.strftime('%H%M')
    fig.savefig(out, dpi=100, facecolor=bg)
    return out


def planready_fm_mismatch(fm_value, computed):
    """GATE-PLANREADY-FM-1013 (row 48506, learn1043-1214): beat fm
    plan_ready is a hand/stale copy of the computed value (B086.2 fm no
    vs score100 plan_ready True, REV-1013-1214 row 3430) and picking
    from it mis-targets work. Returns refusal str or '': fm yes/no must
    equal computed; missing/unparseable fm is also a mismatch (beat_fm.py
    writes it from this scorer, never hand-flip without scorer cite)."""
    v = str(fm_value or '').strip().lower()
    want = 'yes' if computed else 'no'
    if v == want:
        return ''
    return (f'fm plan_ready={v or "missing"} STALE vs computed {want} '
            f'(completeness.py score_beat) -- run --gaps <beat> --fix-fm '
            f'or beat_fm.py, never hand-flip (row 48506)')

def test_planready_fm():
    """Planted: stale fm both directions + missing refused, matching
    passes; live B086.2 fm vs computed reported (the row's example)."""
    cases = [('no', True, True), ('yes', False, True), ('', True, True),
             ('yes', True, False), ('no', False, False)]
    ok = True
    for fm, comp, want_bad in cases:
        bad = bool(planready_fm_mismatch(fm, comp))
        print(f'planted fm={fm or "missing"} computed={"yes" if comp else "no"}: '
              f'{"REFUSED" if bad else "PASS"} want={"REFUSED" if want_bad else "PASS"}')
        ok = ok and bad == want_bad
    try:
        live_fm = frontmatter(open(resolve('B086.2')).read()).get('plan_ready', '')
        live_comp = score_beat('B086.2')['plan_ready']
        print(f'live B086.2 fm={live_fm} computed={"yes" if live_comp else "no"} '
              f'mismatch={planready_fm_mismatch(live_fm, live_comp) or "none"}')
    except Exception as e:
        print('live B086.2 check skipped:', e)
    print('PLANREADY-FM-TEST', 'PASS' if ok else 'FAIL')
    return ok


def test_governing_gap():
    """Planted CTXREV-1143-1214: governing status bullet in ## GAPS is
    not a counted gap; a genuine OPEN bullet still counts."""
    text = ("---\nbeat: B019\n---\n## GAPS\n"
            "- CONVERGE-1135-1214 governing (raw, unreviewed): row 25182 FAIL, re-measure owed dl12:10.\n"
            "- OPEN: per-asset live presence not checked.\n")
    gaps = open_gap_lines(text)
    ok = len(gaps) == 1 and gaps[0].strip().startswith("- OPEN:")
    print(f'planted governing+OPEN counted={len(gaps)} want=1 (OPEN only)')
    print('GOVERNING-GAP-TEST', 'PASS' if ok else 'FAIL')
    return ok


def stale_owner_shape(g):
    """CTXREV-2213-1214: (row, claimed_status) from gap owner phrasings."""
    m = re.search(r'owner row (\d+).*?\(status ([^,\)]+)', g)
    if m:
        return m.group(1), m.group(2).strip()
    m = re.search(r'owned by (pending|parked|claimed|running) row (\d+)', g)
    if m:
        return m.group(2), m.group(1)
    return None


def test_gap_owner():
    """Planted CTXREV-2213: B102 'owned by pending row 12810' (row done)
    escaped STALE-OWNER; both shapes parse, no-owner line returns None."""
    cases = [("- **gap-picture**: OPEN — owned by pending row 12810 TX", ('12810','pending')),
             ("- gap owner row 21595 (status parked, x)", ('21595','parked')),
             ("- **gap**: OPEN — no owner named", None)]
    ok = all(stale_owner_shape(g) == want for g, want in cases)
    print('planted gap-owner shapes', [stale_owner_shape(g) for g,_ in cases])
    print('GAP-OWNER-TEST', 'PASS' if ok else 'FAIL')
    return ok


def gaps_cli(beats, fix_fm=False):
    """CTXREV-1743: counted open gap lines per beat, for work-picking.
    Front-matter gaps_open is a stale hand counter (B010 fm=2 vs counted 7,
    B011 fm=1 vs 4, B012 fm=9 vs 6 at 17:45) — picking from it under- or
    over-targets beats. Print counted lines + fm mismatch, exit 1 on mismatch.
    CTXREV-1813: --fix-fm rewrites the fm gaps_open line to the counted value
    (stale again on B012/B014/B015 at 18:15 despite L-331 prose); exit 0 after fix."""
    bad = 0
    for b in beats:
        p = resolve(b)
        text = open(p).read()
        gaps = open_gap_lines(text)
        fm = frontmatter(text).get('gaps_open', '?')
        flag = '' if str(len(gaps)) == str(fm) else '  <-- fm gaps_open=%s STALE' % fm
        if flag and fix_fm and text.startswith('---'):
            head, rest = text.split('---', 2)[1], text.split('---', 2)[2]
            head2 = re.sub(r'(?m)^gaps_open:.*$', 'gaps_open: %d' % len(gaps), head, count=1)
            if head2 != head:
                open(p, 'w').write('---' + head2 + '---' + rest)
                flag += ' FIXED->%d' % len(gaps)
                fm = str(len(gaps))
        if flag and 'FIXED' not in flag:
            bad += 1
        # GATE-PLANREADY-FM-1013 (row 48506): fm plan_ready vs computed.
        text = open(p).read()  # gaps_open --fix-fm above may have rewritten it
        pr_bad = planready_fm_mismatch(frontmatter(text).get('plan_ready', ''),
                                       score_beat(p)['plan_ready'])
        if pr_bad and fix_fm and text.startswith('---'):
            want = 'yes' if score_beat(p)['plan_ready'] else 'no'
            head, rest = text.split('---', 2)[1], text.split('---', 2)[2]
            if re.search(r'(?m)^plan_ready:.*$', head):
                head2 = re.sub(r'(?m)^plan_ready:.*$', 'plan_ready: %s' % want, head, count=1)
            else:
                head2 = head.rstrip('\n') + '\nplan_ready: %s\n' % want
            open(p, 'w').write('---' + head2 + '---' + rest)
            text = open(p).read(); gaps = open_gap_lines(text)
            pr_bad = planready_fm_mismatch(frontmatter(text).get('plan_ready', ''),
                                           score_beat(p)['plan_ready'])
            flag += ' PLANREADY-FIXED->%s' % want
        if pr_bad:
            bad += 1
            flag += '  <-- ' + pr_bad
        print('%s counted_gaps=%d%s' % (os.path.basename(p)[:-3], len(gaps), flag))
        lines = text.splitlines()
        for g in gaps:
            ln = [i + 1 for i, l in enumerate(lines) if l.strip() == g.strip()]
            print('  %s %s' % (ln[0] if ln else '?', g.strip()[:160]))
            # CTXREV-1513: gap line citing owner row status goes stale when the
            # owner flips (B107.2-.4 said owner 12840 'claimed 14:21' after it
            # flipped done-unreviewed 14:54 and audio went live) — refuse it.
            # CTXREV-1821-1213: duplicate OPEN copy counted while its CLOSED stamp
            # sits on another copy/line (B002 pace-definition, B003 count-pulse-sync,
            # both 18:21) — flag it; stamp every counted copy, never silently dedupe.
            km = re.match(r'\s*[-*]\s*(?:\*\*)?OPEN\s+([a-z][a-z0-9-]{3,})', g)
            if km and 'REOPENED' not in g:
                key = km.group(1)
                hits = [i + 1 for i, l in enumerate(lines)
                        if l.strip() != g.strip() and key in l and '✅ CLOSED' in l]
                if hits:
                    bad += 1
                    print('  <-- DUPLICATE-CLOSED-ELSEWHERE key=%s closed at line %s; stamp this copy'
                          % (key, hits[0]))
            so = stale_owner_shape(g)
            if so:
                rp = B + 'jobs/ctx/%s.md' % so[0]
                real = frontmatter(open(rp).read()).get('status', '?') if os.path.exists(rp) else 'MISSING'
                if real != so[1]:
                    bad += 1
                    print('  <-- STALE-OWNER row %s gap says status=%s, row fm status=%s'
                          % (so[0], so[1], real))
    return 1 if bad else 0


if __name__ == '__main__':
    if any(a in sys.argv[1:] for a in ('-h', '--help')):
        print(__doc__)
    elif '--test-planready-fm' in sys.argv[1:]:
        sys.exit(0 if test_planready_fm() else 1)
    elif '--test-gap-owner' in sys.argv[1:]:
        sys.exit(0 if test_gap_owner() else 1)
    elif '--test-governing-gap' in sys.argv[1:]:
        sys.exit(0 if test_governing_gap() else 1)
    elif '--gaps' in sys.argv[1:]:
        sys.exit(gaps_cli([a for a in sys.argv[1:] if a not in ('--gaps', '--fix-fm')],
                          fix_fm='--fix-fm' in sys.argv[1:]))
    else:
        main()
