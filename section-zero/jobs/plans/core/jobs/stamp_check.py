#!/usr/bin/env python3
"""stamp_check.py — deterministic proof commands for Hadi-gate job types (stamp 80 / final 100),
for both the PDF layer (STAMPS.md log) and the JSON layer (/unit/approval in the unit file).
Video-agnostic: no unit names, no paths baked in; every path and sha comes from the instance.

Formats this tool defines (the contract the four gate types write to):
  sha kinds   pdf  = full sha256 of the PDF bytes (64 lowercase hex)
              unit = full git commit sha of the live branch Hadi watched, taken BEFORE the stamp
                     commit (40 lowercase hex); the stamp commit itself changes the unit file, so
                     the stamped sha is always the pre-stamp live sha.
  hadi_ref    Hadi's message id exactly as the chat store shows it: 8-128 chars [A-Za-z0-9._:-],
              starting alphanumeric; placeholder words (invent, placeholder, tbd, todo, xxx, dummy,
              fake, example, lorem, sample) and whitespace are refused.
  STAMPS.md   append-only markdown table, one row per Hadi verdict:
              | sha256 | stage | score | verdict | hadi_ref | feedback | at |
              stage 80|100 (the gate asked), score int 0..100, verdict STAMP (stage 80, score>=80) |
              FINAL (stage 100, score 100) | REJECT (any honest score; Hadi may reject above the gate), feedback = the instance's
              HADI_FEEDBACK_<instance_id>.md beside STAMPS.md (named at mint, so commit_check sees it), at = YYYY-MM-DD HH:MM.
  /unit/approval  {stage, sha, score, hadi_ref, locked?, log: [ {sha, stage, score, verdict,
              hadi_ref, feedback, at} ... ]}; log is append-only; stage/sha/score/hadi_ref mirror
              the newest STAMP/FINAL entry; a REJECT entry leaves them unchanged. stage is an int,
              locked is the JSON boolean true (1, "true" refused).
  feedback    header lines `sha:`, `stage:`, `score:`, `verdict:`, `hadi_ref:`, `received_at:`,
              then a line `---`, then his exact words as `> ` quote lines (>= 20 non-space chars),
              then items `- [S:<standard id>|none] <his item>`; a REJECT needs >= 1 item.
  packet      header `sha:`, `last_seen_sha:` (same kind or `none`), `score:`, `voice_note:` (*.mp3
              that EXISTS, is non-empty and non-silent: ffmpeg volumedetect mean above -40 dBFS,
              path relative to cwd or the packet dir; Noema PDF-STAMP80 r2: a packet naming a
              nonexistent or silent mp3 satisfied every textual field), `link:` (existing local
              path, or http(s) URL with a real host — example.invalid refused), then change lines
              `- [S:<id>|none] ...` (>= 1) and
              question lines `Q: ...` (<= --max-questions).

Usage (exit 0 pass · 1 finding · 2 usage/unreadable):
  ready-pdf  --pdf P --sha S --stage 80|100 --stamps F --score-json J|- (--prev-stamps F | --first-unit)
             [--description F] [--verdict F]
             C479: when the unit has a HADI_DESCRIPTION.md (derived from
             --pdf/--stamps paths, or --description), ready-pdf requires a
             scorer verdict checking every element (description_check.py):
             --verdict, else fresh_check_<sha>.md beside the PDF/STAMPS;
             no verdict or incomplete checks refuse, FAIL/NOT SHOWN at
             raw >= 80 refuses.
  ready-unit --unit-file U --sha S --stage 80|100 --score-file F (--prev-unit-file P | --first-unit)
             [--live-ref R]
  pdf-row    --stamps F --sha S --stage 80|100 --base-rev REV --feedback F
  unit-approval --unit-file U --sha S --stage 80|100 --base-rev REV --feedback F [--live-ref R]
  feedback   --file F
  packet     --file F --kind pdf|unit --sha S --max-questions N [--stage 80|100 --score-file F]
             [--stamps F] [--description F]
             C479: a pdf packet for a unit with HADI_DESCRIPTION.md must
             carry `## HADI_DESCRIPTION checks` (one line per element);
             missing/incomplete checks, or FAIL/NOT SHOWN at packet
             score >= 80, refuse.
             with --stage/--score-file (UNIT-STAMP80/UNIT-FINAL100): packet score == the score
             file's `score:` and >= the stage floor (80 / 99); voice_note mp3 must exist non-empty
             with --stamps (PDF-STAMP80, kind pdf): last_seen_sha == the newest STAMPS row's
             sha before this sha+stage verdict row (`none` only when no such row exists);
             an invented last_seen_sha is refused (Noema PDF-STAMP80 r4/r5)
  unit-note  --file NOTE --instance ID --unit-file U --sha S --stage 80|100
             submit note verdict/sha/score (exactly one line each) == the newest /unit/approval/log
             entry for this sha+stage; a note announcing a stamp/lock that never happened is refused
  trailer    --base-rev REV --file F           every commit REV..HEAD touching F carries Hadi-Ref equal to
                                               the hadi_ref of the newest verdict F records
  shared-copy --src P --dest D --manifest M --changelog C --sha S --base-rev REV --stamps F
  lock-guard BEFORE AFTER [--allow POINTER ...]  refuse any change to a locked unit outside the allowed
                                               pointers (default /unit/approval/log, /unit/variants)
  variant-home --unit-file U                     /unit/variants is the only variant home (AB_MODEL F4,
                                               UNIT-FINAL100 v7): a variants/alts/forks key anywhere else,
                                               /unit/variants not a list of sets with set_id+spec_ref+hadi_ref,
                                               a fork-named sibling file (<stem>-v2/_alt/-fork/-B.json) or a
                                               second JSON file in the unit dir with the same unit.id: refused
  --selftest
"""
import sys, os, re, json, glob, hashlib, subprocess, argparse, tempfile, shutil, datetime, unicodedata
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import description_check  # C479 scorer-vs-Hadi's-description gate

SHA_RE = {"pdf": re.compile(r"^[0-9a-f]{64}$"), "unit": re.compile(r"^[0-9a-f]{40}$")}
REF_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
REF_DENY = ("invent", "placeholder", "tbd", "todo", "xxx", "dummy", "fake", "example", "lorem", "sample")
VERDICTS = {"STAMP", "FINAL", "REJECT"}
COLS = ["sha256", "stage", "score", "verdict", "hadi_ref", "feedback", "at"]
FB_NAME = re.compile(r"^HADI_FEEDBACK_([A-Za-z0-9._-]+)\.md$")
AT_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
# PDF-STAMP80 r7: tags [S:BANANA1]/[S:Z9] passed format-only; a tag is a
# real standards group id [TAVS]<number> (transcript/audio/visual/
# structure) or none.
ITEM_RE = re.compile(r"^- \[S:([TAVS]\d+|none)\] \S")
PLACEHOLDER = re.compile(r"\b(TODO|TBD|lorem|placeholder|XXX)\b|\.\.\.\s*$", re.I)


class Finding(Exception):
    pass


def strict_json(text, where):
    # UNIT-FINAL100 r5: duplicate stage/locked/score/verdict keys in
    # the unit file sealed last-wins. Strict everywhere here.
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out: raise Finding(f"{where}: duplicate JSON key {k!r}")
            out[k] = v
        return out
    def const(c): raise Finding(f"{where}: non-finite JSON constant {c}")
    try:
        return json.loads(text, object_pairs_hook=hook, parse_constant=const)
    except json.JSONDecodeError as e:
        raise Finding(f"{where}: not JSON: {e}")


def need(cond, msg):
    if not cond:
        raise Finding(msg)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_ref(r, where):
    need(isinstance(r, str) and REF_RE.match(r), f"{where}: hadi_ref {r!r} is not a message id (8-128 of [A-Za-z0-9._:-])")
    need(not any(w in r.lower() for w in REF_DENY), f"{where}: hadi_ref {r!r} is a placeholder")


def check_verdict(stage, score, verdict, where):
    need(stage in (80, 100), f"{where}: stage {stage!r} not 80|100")
    need(is_int(score) and 0 <= score <= 100, f"{where}: score {score!r} not an int 0..100")
    need(verdict in VERDICTS, f"{where}: verdict {verdict!r} not in {sorted(VERDICTS)}")
    if verdict == "STAMP":
        need(stage == 80 and score >= 80, f"{where}: STAMP needs stage 80 and score >= 80 (got {stage}/{score})")
    if verdict == "FINAL":
        need(stage == 100 and score == 100, f"{where}: FINAL needs stage 100 and score 100 (got {stage}/{score})")
    # UNIT-STAMP80 r5: REJECT seals at the honest score. Ready/packet require
    # >= gate, so score<stage made an 85 reject unsealable without falsifying.
    # Verdict is Hadi's call, separate from the machine score.
    # PDF-FINAL100 r7: stage-100 REJECT at score 100 passed, against the
    # type's own done-check (FINAL at 100, REJECT below 100). 100 is FINAL.
    if verdict == "REJECT":
        need(score < 100, f"{where}: REJECT at score 100 (100 is FINAL, REJECT is below 100)")


def check_at(v, where):
    # PDF-FINAL100 r7: at 2026-02-30 99:99 passed format-only. Real datetime.
    # r8: a 2999-01-01 row/received_at passed. A verdict cannot be received
    # in the future (1h clock skew; recorded local time is behind UTC here).
    need(isinstance(v, str) and AT_RE.match(v), f"{where}: at {v!r} not YYYY-MM-DD HH:MM")
    try:
        dt = datetime.datetime.strptime(v, "%Y-%m-%d %H:%M")
    except ValueError:
        raise Finding(f"{where}: at {v!r} is not a real date/time")
    need(dt <= datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
         + datetime.timedelta(hours=1),
         f"{where}: at {v!r} is in the future")


# ---------- git helpers ----------
def git(args, cwd):
    return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)


def repo_of(path):
    d = os.path.dirname(os.path.abspath(path)) or "."
    while not os.path.isdir(d):
        d = os.path.dirname(d)
    r = git(["rev-parse", "--show-toplevel"], d)
    if r.returncode:
        raise SystemExit(f"usage: {path} is not inside a git repository")
    return r.stdout.strip()


def git_show(rev, path):
    top = repo_of(path)
    rel = os.path.relpath(os.path.abspath(path), top)
    r = git(["show", f"{rev}:{rel}"], top)
    if r.returncode:
        if git(["cat-file", "-e", f"{rev}^{{commit}}"], top).returncode:
            raise SystemExit(f"usage: base rev {rev} is not a commit")
        return None
    return r.stdout


def seal_commit(rev, path):
    """'seal:<instance_id>' -> the newest commit touching path whose subject starts with '<instance_id> '."""
    iid = rev.split(":", 1)[1]
    top = repo_of(path)
    rel = os.path.relpath(os.path.abspath(path), top)
    r = git(["log", "--format=%H %s", "--", rel], top)
    for ln in r.stdout.splitlines():
        h, _, subj = ln.partition(" ")
        if subj.startswith(iid + " "):
            return h
    raise Finding(f"no seal commit for {iid} touching {rel}")


def before_after(rev, path):
    """(base text|None, current text|None). seal:<id> compares the seal commit with its parent, so the check
    proves what THIS instance's seal changed and stays re-runnable after later commits; a plain rev compares
    that rev with the working tree."""
    if rev.startswith("seal:"):
        h = seal_commit(rev, path)
        return git_show(h + "^", path), git_show(h, path)
    return git_show(rev, path), (open(path).read() if os.path.exists(path) else None)


# ---------- STAMPS.md ----------
def parse_rows(text):
    rows = []
    for ln in (text or "").splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells and (cells[0] == "sha256" or set("".join(cells)) <= set("-: ")):
            continue
        rows.append((s, cells))
    return rows


def row_dict(cells, where):
    need(len(cells) == len(COLS), f"{where}: row has {len(cells)} cells, want {len(COLS)} {COLS}")
    d = dict(zip(COLS, cells))
    for k in ("stage", "score"):
        need(re.fullmatch(r"\d{1,3}", d[k]), f"{where}: {k} {d[k]!r} not an integer")
        d[k] = int(d[k])
    return d


def verdict_rows(text, where):
    return [row_dict(c, where) for _, c in parse_rows(text)]


# ---------- feedback / packet ----------
# UNIT-FINAL100 r5: heading/table/checkbox/bold/equals/indented/
# capitalised duplicate keys sealed beside the canonical header.
# PDF-FINAL100 r9: zero-width/BOM/fullwidth-colon, heading, table,
# italic, link, flow-mapping and html score/verdict lines, extra
# questions in those forms and star/plus/numbered change lines all
# passed beside the honest header. Normalise (NFKC + zero-width/BOM
# strip) before matching, and see through every wrapper a reader
# sees: heading, quote, list/checkbox, flow {, table |, link [,
# html tags, bold/italic/code/quote wrappers, link/html closers.
_ZW = dict.fromkeys(map(ord, "\ufeff\u200b\u200c\u200d\u2060\u00ad"), None)
def _clean(s):
    return unicodedata.normalize("NFKC", s or "").translate({**_ZW, 0x2018: 96, 0x2019: 96, 0x201c: 34, 0x201d: 34})
_WRAP = r"(?:\*\*|__|~~|\*|_|\"|'|`)?"
_PREFIX = (r"^\s*(?:>\s*)*(?:#{1,6}\s+)?(?:\?\s+)?"
           r"(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\[[ xX]\]\s+)?\s*"
           r"(?:\{\s*|\|\s*|\[(?!S:)\s*|(?:<[^>]+>\s*)+)?")
KEY_LIKE = re.compile(_PREFIX + _WRAP + r"([A-Za-z_][\w-]*)"
                      r"(?:\]\([^)]*\)|</[^>]+>|\*\*|__|~~|\*|_|\"|'|`)*"
                      r"\s*[:=]\s*(.*?)\s*$")
KEY_TABLE = re.compile(r"^\s*(?:>\s*)*\|\s*(?:<[^>]+>\s*)*" + _WRAP +
                       r"([A-Za-z_][\w-]*)"
                       r"(?:\]\([^)]*\)|</[^>]+>|\*\*|__|~~|\*|_|\"|'|`)*"
                       r"\s*\|\s*(.*?)\s*\|?\s*$")
# Colon-less bound claims a reader still sees ("# Score 3",
# "Verdict REJECT"): only known bound words, so plain headings and
# prose stay free.
KEY_NOCOLON = re.compile(_PREFIX + _WRAP +
    r"(score|verdict|sha256|sha|stage|approved|hadi[-_]ref|received_at|"
    r"last_seen_sha|voice_note|link|live_ref|pack|result|instance|status|"
    r"lifecycle|question)"
    r"(?:\]\([^)]*\)|</[^>]+>|\*\*|__|~~|\*|_|\"|'|`)*"
    r"(?:\s+|\s*\|\s*|\s*\]\s*)(\S.*?)\s*$", re.I)
KEY_EXPLICIT = re.compile(r"^\s*\?\s*([A-Za-z_][\w-]*)()\s*$")
def _key_like(ln):
    # PDF-STAMP80 r9: explicit-YAML "? score" / "? score: 1" sealed.
    c = _clean(ln)
    return (KEY_LIKE.match(c) or KEY_TABLE.match(c)
            or KEY_NOCOLON.match(c) or KEY_EXPLICIT.match(c))
ITEM_LIKE = re.compile(r"^\s*(?:>\s*)*(?:#{1,6}\s+)?"
                       r"(?:[-*+]\s+|\d+[.)]\s+|\[[ xX]\]\s+)")
def _item_like(ln):
    c = _clean(ln)
    return bool(ITEM_LIKE.match(c) or re.search(r"\[S:[^\]]+\]", c))
def _question_like(ln):
    c = _clean(ln)
    if re.match(_PREFIX + _WRAP + r"[qQ]"
                r"(?:\]\([^)]*\)|</[^>]+>|\*\*|__|~~|\*|_|\"|'|`)*"
                r"(?:\s*[:=]|\s+\S)", c):
        return True
    return bool(re.match(r"^\s*\|\s*" + _WRAP + r"[qQ]" + _WRAP + r"\s*\|", c))
def _note_bad_lines(text, where):
    # r9: status:/lifecycle: FAILED beside an honest result passed.
    for ln in text.splitlines():
        m = _key_like(ln)
        if m and m.group(1).replace("-", "_").casefold() in ("status", "lifecycle"):
            need(not re.search(r"\b(failed|fail|failure|failing|error|blocked)\b",
                               m.group(2), re.I),
                 f"{where}: {m.group(1)} {m.group(2)!r} reports FAILED on a submit note")
def _result_bad(result, verdict):
    # r9: FINAL never/not published, rejected-and-withdrawn results
    # passed; only FAILED words were refused. A REJECT result may
    # honestly say rejected; a FINAL/STAMP result may not.
    pat = (r"\b(failed|fail|failure|failing|error|blocked)\b"
           r"|\b(not|never|no|nothing|non-?)\b[^.]{0,30}?\b(published|added|"
           r"sealed|recorded|done|complete|completed|locked|submitted|"
           r"approved|stamped)\b"
           r"|\bnothing\s+(added|published|sealed|recorded|done)\b")
    if verdict != "REJECT":
        pat += r"|\b(rejected|withdrawn|revoked|void|superseded)\b"
    return bool(re.search(pat, _clean(result), re.I))


def strict_keys(lines, allowed, where, allow_prose=False):
    """PDF-FINAL100 r8: capitalised 'Score: 3' / 'Verdict: REJECT', indented
    score/verdict and unknown approved/verdict keys beside the honest header
    all passed, because parsers saw only lowercase column-0 keys. Every
    key-like line must be exactly '<allowed_key>: <value>' at column 0;
    duplicates in any case/indent/markdown form and unknown keys refuse."""
    h = {}
    for ln in lines:
        if not ln.strip():
            continue
        if _clean(ln).lstrip().startswith("#") and not _key_like(ln):
            continue  # a plain heading, not a heading-form key line
        m = _key_like(ln)
        if not m:
            need(allow_prose, f"{where}: non-key line in bound header: {ln.strip()[:60]!r}")
            continue
        key, val = m.group(1), m.group(2)
        need(key in allowed,
             f"{where}: unknown or non-canonical key {key!r} beside the bound header "
             f"(allowed {sorted(allowed)}; capitalised/indented/unknown keys refuse)")
        need(re.match(rf"^{key}: \S.*$", ln),
             f"{where}: key {key!r} not in canonical '{key}: <value>' column-0 form: {ln.strip()[:60]!r}")
        need(key not in h, f"{where}: duplicate header key {key!r} (last-wins hides the first)")
        h[key] = val
    return h


def bound_key_scan(text, bound, where):
    """Submit notes: a capitalised/indented duplicate of a bound key refuses
    (PDF-FINAL100 r8); other note keys stay free."""
    for ln in text.splitlines():
        m = _key_like(ln)
        if m and m.group(1).replace('-', '_').casefold() in bound:
            need(m.group(1) in bound and re.match(rf"^{m.group(1)}: \S.*$", ln),
                 f"{where}: bound key {m.group(1)!r} in non-canonical form "
                 f"(capitalised/indented duplicate hides beside the honest line): {ln.strip()[:60]!r}")


def parse_header(text, where):
    need("\n---\n" in text, f"{where}: no '---' line between header and his words")
    head, body = text.split("\n---\n", 1)
    h = strict_keys(head.splitlines(),
                    {"sha", "stage", "score", "verdict", "hadi_ref", "received_at"}, where)
    return h, body


def cmd_feedback(path, expect=None, kind=None, sha=None, stage_want=None, standards_ids=None):
    where = f"feedback {os.path.basename(path)}"
    need(os.path.isfile(path), f"{where}: missing")
    m = FB_NAME.match(os.path.basename(path))
    need(m, f"{where}: name is not HADI_FEEDBACK_<instance_id>.md")
    h, body = parse_header(open(path).read(), where)
    for k in ("sha", "stage", "score", "verdict", "hadi_ref", "received_at"):
        need(h.get(k), f"{where}: header {k}: missing")
    need(re.fullmatch(r"\d{1,3}", h["stage"]) and re.fullmatch(r"\d{1,3}", h["score"]), f"{where}: stage/score not integers")
    stage, score = int(h["stage"]), int(h["score"])
    check_verdict(stage, score, h["verdict"], where)
    check_ref(h["hadi_ref"], where)
    if kind:
        need(SHA_RE[kind].match(h["sha"]), f"{where}: sha {h['sha']!r} is not a full {kind} sha")
    # r5: standalone feedback accepted sha banana; the deliverable now
    # runs it bound to the sha and stage it records.
    if sha is not None:
        need(h["sha"] == sha, f"{where}: sha {h['sha']!r} != bound sha {sha!r}")
    if stage_want is not None:
        need(stage == stage_want, f"{where}: stage {stage} != bound stage {stage_want}")
    check_at(h["received_at"], f"{where} received_at")
    quote = "".join(ln[2:] for ln in body.splitlines() if ln.startswith("> "))
    need(len(re.sub(r"\s", "", quote)) >= 20, f"{where}: his exact words (> lines) shorter than 20 characters")
    need(not PLACEHOLDER.search(quote), f"{where}: his words contain a placeholder")
    # PDF-STAMP80 r7: an untagged indented item beside a tagged one passed
    # (only column-0 "- " lines counted), and a capitalised/indented
    # Score:/banana: line in the body sat beside the bound header.
    for ln in body.splitlines():
        if ln.startswith("> ") or not ln.strip():
            continue  # his exact words may quote a key; not a header line
        m = _key_like(ln)
        need(not m, f"{where}: key-like line in feedback body beside the bound "
                    f"header: {ln.strip()[:60]!r}")
        # PDF-STAMP80 r9: body prose "this FAILED completely and was
        # rejected" and prose item lines sealed; the body is quote
        # lines plus tagged items only.
        need(_item_like(ln), f"{where}: prose line in feedback body "
                             f"(quote/item lines only): {ln.strip()[:60]!r}")
    items = [ln.strip() for ln in body.splitlines() if _item_like(ln)]
    for ln in body.splitlines():
        if _item_like(ln):
            need(re.match(r"^- \[S:([TAVS]\d+|none)\] \S", ln),
                 f"{where}: item not in canonical '- [S:<id>|none] ...' form: {ln.strip()[:60]!r}")
    for it in items:
        need(ITEM_RE.match(it), f"{where}: item without [S:<id>|none] tag: {it[:60]!r}")
        tag = ITEM_RE.match(it).group(1)
        if standards_ids is not None and tag != "none":
            need(tag in standards_ids,
                 f"{where}: standard tag [S:{tag}] not in the injected standards groups {sorted(standards_ids)}")
    if h["verdict"] == "REJECT":
        need(items, f"{where}: REJECT with no feedback items for the apply jobs")
    if expect:
        for k, v in expect.items():
            need(str(h.get(k)) == str(v), f"{where}: header {k} {h.get(k)!r} != recorded {v!r}")
    return 0


def cmd_packet(path, kind, sha, maxq, stage=None, score_file=None, stamps=None, last_seen_sha=None, expect_change_lines=None, live_url=None, standards_ids=None, description=None):
    where = f"packet {os.path.basename(path)}"
    need(os.path.isfile(path), f"{where}: missing")
    text = open(path).read()
    # r8: change/question lines are not header keys; every other key-like
    # line must be a canonical allowed header key (Score/Verdict/Sha,
    # indented and unknown approved/verdict keys refuse).
    # PDF-STAMP80 r9: live_ref on a pdf packet and blockquote/prose
    # untagged change lines sealed. live_ref is a unit-packet key;
    # every packet line is a header key, a tagged change, a Q line,
    # blank, or a plain heading.
    for ln in text.splitlines():
        if description_check.CHECK.match(ln):
            continue  # C479 per-element check line, validated below
        if not ln.strip() or _item_like(ln) or _question_like(ln) or _key_like(ln):
            continue
        need(_clean(ln).lstrip().startswith("#"),
             f"{where}: prose line in packet (header/change/Q lines only): "
             f"{ln.strip()[:60]!r}")
    h = strict_keys([ln for ln in text.splitlines()
                     if not _item_like(ln) and not _question_like(ln)
                     and not description_check.CHECK.match(ln)],
                    {"sha", "last_seen_sha", "score", "voice_note", "link"}
                    | ({"live_ref"} if kind == "unit" else set()),
                    where, allow_prose=True)
    need(SHA_RE[kind].match(sha), f"{where}: --sha {sha!r} not a full {kind} sha")
    need(h.get("sha") == sha, f"{where}: sha {h.get('sha')!r} != {sha}")
    ls = h.get("last_seen_sha", "")
    need(ls == "none" or SHA_RE[kind].match(ls), f"{where}: last_seen_sha {ls!r} not a full {kind} sha or 'none'")
    need(ls != sha, f"{where}: last_seen_sha equals sha (nothing changed)")
    if stage == 100:
        need(ls != "none", f"{where}: last_seen_sha none at stage 100 (Hadi saw the stamp-80 sha)")
    if last_seen_sha is not None:
        need(ls == last_seen_sha, f"{where}: last_seen_sha {ls!r} != pinned stamp-80 sha {last_seen_sha!r}")
    if stamps is not None:
        # PDF-STAMP80 r4/r5: invented last_seen_sha c*64 passed exit 0; it was
        # format-only. Bind it to the record: the newest STAMPS row before
        # this instance's own verdict row (sha+stage, appended at seal, so
        # the honest packet still passes the done-check after sealing).
        need(kind == "pdf", f"{where}: --stamps only binds kind pdf packets")
        need(os.path.isfile(stamps), f"{where}: STAMPS file {stamps!r} missing (last_seen_sha unbound)")
        rows = verdict_rows(open(stamps).read(), f"{where} STAMPS")
        # PDF-STAMP80 r6: excluding every same-sha+stage row hid a prior
        # REJECT on this sha behind last_seen_sha none, and a later verdict
        # row broke honest re-runs. Bind to this instance's own row: prior
        # = rows before the first sha+stage row (all rows before sealing).
        # Own row is named by the packet's instance (feedback file), so a
        # prior same-sha REJECT by another instance stays in prior and
        # last_seen_sha none cannot hide it.
        im = re.match(r"HADI_PACKET_(.+)\.md$", os.path.basename(path))
        own = next((i for i, r in enumerate(rows)
                    if im and r["feedback"] == f"HADI_FEEDBACK_{im.group(1)}.md"), None)
        if own is None and not im:
            own = next((i for i, r in enumerate(rows)
                        if r["sha256"] == sha and (stage is None or r["stage"] == stage)), None)
        prior = rows[:own] if own is not None else rows
        want = prior[-1]["sha256"] if prior else "none"
        need(ls == want, f"{where}: last_seen_sha {ls!r} != newest prior STAMPS row {want!r}")
    need(re.fullmatch(r"\d{1,3}", h.get("score", "")) and int(h["score"]) <= 100, f"{where}: score not an int 0..100")
    # UNIT-STAMP80/FINAL100 r3 d1: packet score 3 sealed exit 0; the packet was
    # never tied to the score file or the stage floor. Pin both when named.
    need((stage is None) == (score_file is None), f"{where}: --stage and --score-file must be given together")
    if stage is not None:
        need(stage in (80, 100), f"{where}: stage {stage!r} not 80|100")
        need(os.path.isfile(score_file), f"{where}: score file {score_file!r} missing")
        if kind == "unit":
            need(os.path.basename(score_file) == f"json_score_{sha}.md",
                 f"{where}: score file is not json_score_{sha}.md")
        if kind == "pdf":
            # PDF-FINAL100 r7: an invented pdf_score file carrying only
            # `score: 100` passed; no producer or pin bound it to this sha.
            # The minted file is pdf_score_<sha>.md with exactly one
            # `sha: <sha>` line (written at mint from pdfscore raw).
            need(os.path.basename(score_file) == f"pdf_score_{sha}.md",
                 f"{where}: score file is not pdf_score_{sha}.md")
        # r8: capitalised Score/Sha beside the honest pin passed. The score
        # file carries only canonical sha:/score: keys, nothing else key-like.
        sf = strict_keys(open(score_file).read().splitlines(), {"sha", "score"},
                         f"{where} score file")
        if kind == "pdf":
            need(sf.get("sha") == sha,
                 f"{where}: score file sha pin {sf.get('sha')!r} != {sha} (unbound score file)")
        scores = [sf["score"]] if re.fullmatch(r"\d{1,3}", sf.get("score", "")) else []
        need(len(scores) == 1, f"{where}: score file has {len(scores)} score: lines, want exactly 1")
        m = re.match(r"(\d{1,3})", scores[0])
        floor = 80 if stage == 80 else 99
        need(int(m.group(1)) >= floor, f"{where}: score file score {m.group(1)} < stage-{stage} floor {floor}")
        need(int(h["score"]) == int(m.group(1)),
             f"{where}: packet score {h['score']} != score file score {m.group(1)}")
    if kind == "pdf":
        # C479: packet score may not ride over Hadi's description. Unit
        # derived from packet/score/stamps paths; --description overrides.
        desc_path = description_check.find_description(
            [path, score_file, stamps], explicit=description)
        need(not description or desc_path,
             f"{where}: --description {description!r} unreadable/missing")
        if desc_path or "HADI_DESCRIPTION checks" in text:
            need(desc_path, f"{where}: HADI_DESCRIPTION checks present but no "
                            f"description found for this unit (pass --description)")
            findings = description_check.check(
                open(desc_path).read(), text, score=int(h["score"]))
            need(not findings, f"{where}: HADI_DESCRIPTION: {'; '.join(findings)}")
    need(h.get("voice_note", "").endswith(".mp3"), f"{where}: voice_note is not an .mp3 path")
    # PDF-FINAL100 r3 d1: /nonexistent/nope.mp3 + example.invalid link passed.
    base = os.path.dirname(os.path.abspath(path))
    def exists(p):
        return any(os.path.isfile(c) and os.path.getsize(c) > 0
                   for c in (p, os.path.join(base, p)))
    need(exists(h["voice_note"]), f"{where}: voice_note {h['voice_note']!r} does not exist (or is empty)")
    vn = next(c for c in (h["voice_note"], os.path.join(base, h["voice_note"]))
              if os.path.isfile(c) and os.path.getsize(c) > 0)
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", vn, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    need(m is not None, f"{where}: voice_note {h['voice_note']!r} is not readable audio")
    mean_db = float("-inf") if m.group(1) == "-inf" else float(m.group(1))
    need(mean_db > -40, f"{where}: voice_note mean {mean_db} dBFS <= -40 (silent or near-silent: Hadi heard nothing)")
    need(h.get("link"), f"{where}: link missing")
    link = h["link"]
    # UNIT-STAMP80 r5: an unrelated real-host link passed. The link must name
    # this sha (full or 12-hex prefix) or the packet's live_ref.
    lr = h.get("live_ref", "")
    if live_url is not None:
        need(link == live_url, f"{where}: link {link!r} != minted live_url {live_url!r}")
        need(not lr or lr == live_url, f"{where}: live_ref header {lr!r} != minted live_url {live_url!r}")
    elif kind == "pdf":
        # PDF-FINAL100 r7: https://evil.com/<sha12> passed; a 12-hex prefix
        # on any host proved nothing. PDF link = local file hashing to the
        # full sha, or a URL carrying the full sha (host truth stays
        # reviewer/Hadi-only, stated in the type).
        if re.match(r"https?://", link):
            need(sha in link, f"{where}: link {link!r} does not carry the full sha (12-hex prefix on any host proves nothing)")
        else:
            cand = [c for c in (link, os.path.join(base, link)) if os.path.isfile(c)]
            need(cand and sha256(cand[0]) == sha,
                 f"{where}: link {link!r} is not a local file hashing to {sha}")
    else:
        # r5: evil.example.com/<sha12> and evil/banana with a
        # self-asserted live_ref header sealed. With --live-url the
        # link equals the minted live URL exactly; the header alone
        # proves nothing.
        need(sha in link or (lr and lr in link),
             f"{where}: link {link!r} names neither full sha nor live_ref {lr!r} (12-hex prefix proves nothing)")
    if re.match(r"https?://", link):
        host = re.match(r"https?://([^/:?#]+)", link).group(1)
        need(re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+", host)
             and not host.endswith((".invalid", ".example", ".test", ".localhost"))
             and not host.startswith("example."),
             f"{where}: link host {host!r} is not a real host")
    else:
        need(exists(link), f"{where}: link {link!r} is not an existing file")
    # r8: indented extra change lines and q:/indented Q:/Q:no-space extra
    # questions passed the exact counts. Count every form.
    ch = [ln.strip() for ln in text.splitlines()
          if _item_like(ln) and not description_check.CHECK.match(ln)]
    for ln in text.splitlines():
        if _item_like(ln) and not description_check.CHECK.match(ln):
            need(re.match(r"^- \[S:([TAVS]\d+|none)\] \S", ln),
                 f"{where}: change line not in canonical '- [S:<id>|none] ...' form: {ln.strip()[:60]!r}")
    need(ch, f"{where}: no change lines")
    if expect_change_lines is not None:
        if expect_change_lines == 0:
            # r5: zero applied notes was impossible both ways. The
            # explicit no-notes line is the zero shape.
            need(len(ch) == 1 and re.match(r"^- \[S:none\] no applied notes\b", ch[0]),
                 f"{where}: applied-note count 0 needs exactly one '- [S:none] no applied notes ...' line, got {ch}")
        else:
            need(len(ch) == expect_change_lines,
                 f"{where}: {len(ch)} change lines != applied-note count {expect_change_lines}")
    for c in ch:
        need(ITEM_RE.match(c), f"{where}: change line without [S:<id>|none] tag: {c[:60]!r}")
        tag = ITEM_RE.match(c).group(1)
        if standards_ids is not None and tag != "none":
            need(tag in standards_ids,
                 f"{where}: standard tag [S:{tag}] not in the injected standards groups {sorted(standards_ids)}")
    q = [ln for ln in text.splitlines() if _question_like(ln)]
    need(len(q) <= maxq, f"{where}: {len(q)} questions > {maxq} (any q/Q form counts)")
    for ln in q:
        need(re.match(r"^Q: \S", ln),
             f"{where}: question not in canonical 'Q: ...' form: {ln.strip()[:60]!r}")
    return 0


# ---------- readiness ----------
def cmd_ready_pdf(a):
    need(SHA_RE["pdf"].match(a.sha), f"ready-pdf: sha {a.sha!r} not a full sha256")
    need(os.path.isfile(a.pdf) and sha256(a.pdf) == a.sha, f"ready-pdf: {a.pdf} does not hash to {a.sha}")
    # PDF-STAMP80 r7: duplicate fresh/raw keys (fail-then-pass last-wins)
    # and raw Infinity on stdin exited 0. Strict JSON: duplicate keys at
    # any level and non-finite constants refuse; raw must be finite.
    def _strict(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise Finding(f"ready-pdf: duplicate JSON key {k!r} in pdfscore output")
            out[k] = v
        return out
    def _const(c):
        raise Finding(f"ready-pdf: non-finite constant {c} in pdfscore output")
    raw_text = sys.stdin.read() if a.score_json == "-" else open(a.score_json).read()
    try:
        sj = json.loads(raw_text, object_pairs_hook=_strict, parse_constant=_const)
    except json.JSONDecodeError as e:
        raise Finding(f"ready-pdf: pdfscore output is not JSON: {e}")
    need(isinstance(sj, dict), "ready-pdf: pdfscore output is not a JSON object")
    # Direct line (2026-12-19): the score JSON must be bound to THIS sha.
    # pdfscore always emits pdf_sha256; without the binding, a fresh PASS on
    # the newest PDF (or the old storyboard) could ready a different sha.
    need(sj.get("pdf_sha256") == a.sha,
         f"ready-pdf: pdfscore pdf_sha256 {sj.get('pdf_sha256')!r} != {a.sha} (score for another PDF)")
    need(sj.get("fresh") == "PASS" and sj.get("fresh_same_pdf") is True,
         f"ready-pdf: no fresh PASS on the newest PDF (fresh={sj.get('fresh')!r}, same_pdf={sj.get('fresh_same_pdf')!r})")
    floor = 80 if a.stage == 80 else 99
    need(isinstance(sj.get("raw"), (int, float)) and not isinstance(sj.get("raw"), bool)
         and sj["raw"] == sj["raw"] and abs(sj["raw"]) != float("inf")
         and sj["raw"] >= floor, f"ready-pdf: raw score {sj.get('raw')!r} < {floor}")
    # C479: no stamp-ready score without a verdict that checked every
    # element of Hadi's description for this unit.
    desc_path = description_check.find_description(
        [a.pdf, a.stamps], explicit=getattr(a, "description", None))
    need(not getattr(a, "description", None) or desc_path,
         f"ready-pdf: --description {getattr(a, 'description', None)!r} unreadable/missing")
    verdict = getattr(a, "verdict", None)
    if desc_path or verdict:
        need(desc_path, "ready-pdf: --verdict given but no HADI_DESCRIPTION "
                        "found for this unit (pass --description)")
        if not verdict:
            for d in {os.path.dirname(os.path.abspath(a.pdf)),
                      os.path.dirname(os.path.abspath(a.stamps))}:
                cand = os.path.join(d, f"fresh_check_{a.sha}.md")
                if os.path.isfile(cand):
                    verdict = cand; break
                for cand in sorted(glob.glob(os.path.join(d, "fresh_check_*.md"))):
                    try:
                        if open(cand).readline().strip() == f"sha256: {a.sha}":
                            verdict = cand; break
                    except OSError:
                        pass
                if verdict: break
        need(verdict and os.path.isfile(verdict),
             f"ready-pdf: unit has HADI_DESCRIPTION ({desc_path}) but no scorer "
             f"verdict with per-element checks found; pass --verdict <fresh_check report>")
        findings = description_check.check(
            open(desc_path).read(), open(verdict).read(), score=int(sj["raw"]))
        need(not findings, f"ready-pdf: HADI_DESCRIPTION: {'; '.join(findings)}")
    rows = verdict_rows(open(a.stamps).read() if os.path.exists(a.stamps) else "", "ready-pdf STAMPS")
    need(not any(r["sha256"] == a.sha and r["stage"] == a.stage for r in rows), f"ready-pdf: sha already judged at stage {a.stage}")
    need(not any(r["verdict"] == "FINAL" for r in rows), "ready-pdf: unit already FINAL 100")
    if a.stage == 80:
        need(not any(r["verdict"] == "STAMP" for r in rows), "ready-pdf: unit already stamped 80; next is the final-100 gate")
    else:
        need(any(r["verdict"] == "STAMP" for r in rows), "ready-pdf: no stamp-80 row for this unit")
    # PDF-FINAL100 r3 step1: story order binds at BOTH stages — stage 100
    # previously ignored prev-stamps entirely (planted: prev never stamped
    # exit 0, no flag at all exit 0).
    if not a.first_unit:
        need(a.prev_stamps, "ready-pdf: --prev-stamps or --first-unit required (both stages)")
        prev = verdict_rows(open(a.prev_stamps).read() if os.path.exists(a.prev_stamps) else "", "prev STAMPS")
        need(any(r["verdict"] in ("STAMP", "FINAL") for r in prev), "ready-pdf: previous unit in story order is not stamped")
    return 0


def approval_of(path):
    d = strict_json(open(path).read(), path)
    return ((d.get("unit") or {}).get("approval")) or {}


def check_approval_record(ap, where, stage_want=None):
    # UNIT-FINAL100 r5: extra approval/log keys, mirror score 100.0,
    # prev locked false with empty log and own empty log sealed.
    need(isinstance(ap, dict) and ap, f"{where}: /unit/approval missing")
    need(set(ap) <= {"stage", "sha", "score", "hadi_ref", "locked", "log"},
         f"{where}: approval keys {sorted(ap)} outside the exact record")
    log = ap.get("log")
    need(isinstance(log, list) and log, f"{where}: approval log missing/empty")
    for e in log:
        need(isinstance(e, dict) and set(e) == {"sha", "stage", "score", "verdict", "hadi_ref", "feedback", "at"},
             f"{where}: log entry {e!r} is not exactly sha/stage/score/verdict/hadi_ref/feedback/at")
        need(is_int(e.get("stage")) and is_int(e.get("score")),
             f"{where}: log entry stage/score not ints: {e!r}")
        check_verdict(e["stage"], e["score"], e.get("verdict"), where)
        check_ref(e.get("hadi_ref"), where)
    if stage_want == 100:
        need(set(ap) == {"stage", "sha", "score", "hadi_ref", "locked", "log"},
             f"{where}: stage-100 approval keys {sorted(ap)} != exact record")
        need(is_int(ap.get("stage")) and ap["stage"] == 100, f"{where}: stage {ap.get('stage')!r} is not int 100")
        need(is_int(ap.get("score")) and ap["score"] == 100, f"{where}: mirror score {ap.get('score')!r} is not int 100")
        need(ap.get("locked") is True, f"{where}: locked {ap.get('locked')!r} is not true")
        need(isinstance(ap.get("sha"), str) and SHA_RE["unit"].match(ap["sha"]),
             f"{where}: approval sha {ap.get('sha')!r} is not a full 40-hex sha")
        check_ref(ap.get("hadi_ref"), where)
        need(any(e["verdict"] == "FINAL" and e["sha"] == ap["sha"] and e["stage"] == 100
                 and e["score"] == 100 and e["hadi_ref"] == ap["hadi_ref"] for e in log),
             f"{where}: no FINAL log entry mirroring the stage-100 approval")
    if stage_want == 80:
        need(is_int(ap.get("stage")) and ap["stage"] == 80, f"{where}: stage {ap.get('stage')!r} is not int 80")
        need(any(e["verdict"] == "STAMP" and e["stage"] == 80 for e in log),
             f"{where}: no STAMP log entry for the stage-80 approval")
    return ap


def cmd_ready_unit(a):
    need(SHA_RE["unit"].match(a.sha), f"ready-unit: sha {a.sha!r} not a full 40-hex git sha")
    need(os.path.basename(a.score_file) == f"json_score_{a.sha}.md", f"ready-unit: score file is not json_score_{a.sha}.md")
    need(os.path.isfile(a.score_file), "ready-unit: score file missing")
    sf = strict_keys(open(a.score_file).read().splitlines(), {"sha", "score"}, "ready-unit score file")
    scores = [sf["score"]] if re.fullmatch(r"\d{1,3}", sf.get("score", "")) else []
    need(len(scores) == 1, f"ready-unit: score file has {len(scores)} score: lines, want exactly 1")
    floor = 80 if a.stage == 80 else 99
    need(int(scores[0]) >= floor, f"ready-unit: score {scores[0]!r} < {floor}")
    ap = approval_of(a.unit_file)
    if a.stage == 100:
        check_approval_record(ap, "ready-unit own approval", 80)
    need(ap.get("stage") != 100, "ready-unit: unit already at stage 100")
    need(not any(e.get("sha") == a.sha and e.get("stage") == a.stage for e in ap.get("log", [])), f"ready-unit: sha already judged at stage {a.stage}")
    if a.stage == 80:
        need(ap.get("stage") != 80, "ready-unit: unit already stamped 80; next is the final-100 gate")
    else:
        need(is_int(ap.get("stage")) and ap.get("stage") == 80, f"ready-unit: approval stage {ap.get('stage')!r} is not int 80")
    # UNIT-FINAL100 r3 d2: stage 100 accepted --prev-unit-file but never read
    # it, so story order rested only on the earlier stamp. Read it at both
    # stages (mirrors ready-pdf).
    if not a.first_unit:
        need(a.prev_unit_file, "ready-unit: --prev-unit-file or --first-unit required (both stages)")
        pap = approval_of(a.prev_unit_file)
        ps = pap.get("stage")
        if a.stage == 100:
            check_approval_record(pap, "ready-unit prev approval", 100)
        else:
            need(is_int(ps) and ps >= 80, f"ready-unit: previous unit approval stage {ps!r} < 80")
    if a.live_ref:
        top = repo_of(a.unit_file)
        need(git(["merge-base", "--is-ancestor", a.sha, a.live_ref], top).returncode == 0, f"ready-unit: {a.sha} is not on {a.live_ref}")
    return 0


# ---------- recorded verdicts ----------
def cmd_pdf_row(a):
    need(SHA_RE["pdf"].match(a.sha), f"pdf-row: sha {a.sha!r} not a full sha256")
    base, cur = before_after(a.base_rev, a.stamps)
    base, cur = base or "", cur or ""
    # r8: rewritten non-row STAMPS prose (added FINAL banana line) and a
    # deleted table header passed; only table rows were compared. The whole
    # file is append-only: current must start with the exact base bytes
    # (a missing final newline in base may gain one before the new row),
    # and a newly created file must carry the exact table header.
    need(cur.startswith(base) or cur.startswith(base.rstrip("\n") + "\n"),
         "pdf-row: STAMPS file is not append-only (earlier prose/header/rows rewritten or deleted)")
    need("| sha256 | stage | score | verdict | hadi_ref | feedback | at |" in cur.splitlines()
         and "|---|---|---|---|---|---|---|" in cur.splitlines(),
         "pdf-row: STAMPS table header missing or altered")
    br = [s for s, _ in parse_rows(base)]
    cr = parse_rows(cur)
    need([s for s, _ in cr[:len(br)]] == br, "pdf-row: earlier STAMPS rows changed or removed (log is append-only)")
    new = cr[len(br):]
    need(len(new) == 1, f"pdf-row: {len(new)} new rows since {a.base_rev}, want exactly 1")
    d = row_dict(new[0][1], "pdf-row")
    need(d["sha256"] == a.sha, f"pdf-row: row sha {d['sha256']!r} != {a.sha}")
    need(d["stage"] == a.stage, f"pdf-row: row stage {d['stage']} != {a.stage}")
    check_verdict(d["stage"], d["score"], d["verdict"], "pdf-row")
    check_ref(d["hadi_ref"], "pdf-row")
    check_at(d["at"], "pdf-row")
    # r9: contradictory verdict/score prose appended after the honest
    # row, and a FINAL row backdated before the stamp-80 row, passed.
    # The seal appends exactly the one row (plus the table header when
    # it creates the file); the row is never earlier than a prior row.
    prefix = base if cur.startswith(base) else base.rstrip("\n") + "\n"
    appended = [ln.strip() for ln in cur[len(prefix):].splitlines() if ln.strip()]
    allowed = {new[0][0]}
    if not base.strip():
        allowed |= {"# STAMPS",
                    "| sha256 | stage | score | verdict | hadi_ref | feedback | at |",
                    "|---|---|---|---|---|---|---|"}
    need(appended.count(new[0][0]) == 1 and all(x in allowed for x in appended),
         f"pdf-row: appended non-row prose beside the seal row: "
         f"{[x for x in appended if x not in allowed][:3]}")
    prior_ats = [o["at"] for o in (row_dict(c, "pdf-row base")
                                   for _, c in parse_rows(base))
                 if AT_RE.match(o.get("at", ""))]
    need(not prior_ats or d["at"] >= max(prior_ats),
         f"pdf-row: row at {d['at']} is earlier than the prior STAMPS row "
         f"{max(prior_ats) if prior_ats else ''} (backdated verdict refused)")
    old = [row_dict(c, "pdf-row base") for _, c in parse_rows(base)]
    need(not any(o["hadi_ref"] == d["hadi_ref"] for o in old), "pdf-row: hadi_ref reused from an earlier row")
    # PDF-STAMP80 r6: pdf-row never re-proved ready state; a second STAMP
    # and a same-sha re-judge sealed exit 0. Re-prove at seal.
    need(not any(o["sha256"] == a.sha and o["stage"] == a.stage for o in old),
         f"pdf-row: sha already judged at stage {a.stage} in base (re-judge refused)")
    if a.stage == 80:
        need(not any(o["verdict"] in ("STAMP", "FINAL") for o in old),
             "pdf-row: unit already stamped in base (second stamp refused)")
    if a.stage == 100:
        need(any(o["verdict"] == "STAMP" for o in old), "pdf-row: no earlier stamp-80 row for this unit")
        need(not any(o["verdict"] == "FINAL" for o in old), "pdf-row: unit already FINAL")
    fb = os.path.join(os.path.dirname(os.path.abspath(a.stamps)), d["feedback"])
    need(d["feedback"] == os.path.basename(a.feedback), f"pdf-row: row feedback {d['feedback']!r} is not this instance's {os.path.basename(a.feedback)!r}")
    # PDF-STAMP80 r7: feedback received_at 2020-01-01 against a
    # 2026-12-15 row exited 0; received_at must equal the row at.
    return cmd_feedback(fb, {"sha": d["sha256"], "stage": d["stage"], "score": d["score"],
                             "verdict": d["verdict"], "hadi_ref": d["hadi_ref"],
                             "received_at": d["at"]}, "pdf")


def _diff_paths(a, b, path=""):
    if type(a) is not type(b):
        # r5: flag 1->true and count 100->100.0 outside approval
        # sealed as equal. A type change is a change.
        return [path or "/"]
    if isinstance(a, dict):
        out = []
        for k in set(a) | set(b):
            p = f"{path}/{k}"
            if k not in a or k not in b:
                out.append(p)
            else:
                out += _diff_paths(a[k], b[k], p)
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [path or "/"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff_paths(x, y, f"{path}/{i}")
        return out
    return [] if a == b else [path or "/"]


def under(p, ptrs):
    return any(p == q or p.startswith(q.rstrip("/") + "/") for q in ptrs)


def cmd_unit_approval(a):
    need(SHA_RE["unit"].match(a.sha), f"unit-approval: sha {a.sha!r} not a full 40-hex git sha")
    btxt, ctxt = before_after(a.base_rev, a.unit_file)
    need(ctxt is not None, "unit-approval: unit file missing")
    cur = strict_json(ctxt, a.unit_file)
    need(btxt is not None, f"unit-approval: unit file absent at {a.base_rev}")
    base = strict_json(btxt, f"{a.unit_file}@{a.base_rev}")
    out = [p for p in _diff_paths(base, cur) if not under(p, ["/unit/approval"])]
    need(not out, f"unit-approval: changes outside /unit/approval: {out[:5]}")
    bap = (base.get("unit") or {}).get("approval") or {}
    ap = (cur.get("unit") or {}).get("approval")
    need(isinstance(ap, dict), "unit-approval: /unit/approval missing")
    blog, log = bap.get("log", []), ap.get("log")
    need(set(ap) <= {"stage", "sha", "score", "hadi_ref", "locked", "log"},
         f"unit-approval: approval keys {sorted(ap)} outside the exact record")
    need(isinstance(log, list) and not _diff_paths(blog, log[:len(blog)]),
         "unit-approval: earlier log entries changed or removed (append-only, type-sensitive)")
    need(len(log) == len(blog) + 1, f"unit-approval: {len(log) - len(blog)} new log entries, want exactly 1")
    e = log[-1]
    need(isinstance(e, dict) and set(e) == {"sha", "stage", "score", "verdict", "hadi_ref", "feedback", "at"},
         f"unit-approval: log entry {e!r} is not exactly sha/stage/score/verdict/hadi_ref/feedback/at")
    need(e.get("sha") == a.sha, f"unit-approval: entry sha {e.get('sha')!r} != {a.sha}")
    need(is_int(e.get("stage")) and e["stage"] == a.stage, f"unit-approval: entry stage {e.get('stage')!r} is not int {a.stage}")
    check_verdict(e["stage"], e.get("score"), e.get("verdict"), "unit-approval")
    if getattr(a, "score_file", None):
        # UNIT-STAMP80 r5: entry score 100 vs score-file 80 passed; pin it.
        need(os.path.basename(a.score_file) == f"json_score_{a.sha}.md",
             "unit-approval: score file is not json_score_<sha>.md")
        sf = strict_keys(open(a.score_file).read().splitlines(), {"sha", "score"},
                         "unit-approval score file")
        need(re.fullmatch(r"\d{1,3}", sf.get("score", "")),
             "unit-approval: score file has no canonical `score: N` line")
        need(e.get("score") == int(sf["score"]),
             f"unit-approval: entry score {e.get('score')!r} != score file score {sf['score']}")
    check_ref(e.get("hadi_ref"), "unit-approval")
    need(not any(b.get("hadi_ref") == e["hadi_ref"] for b in blog), "unit-approval: hadi_ref reused from an earlier entry")
    check_at(str(e.get("at", "")), "unit-approval")
    need(bap.get("stage") != 100, "unit-approval: unit was already at stage 100 (no downgrade, no re-stamp)")
    if a.stage == 100:
        need(is_int(bap.get("stage")) and bap["stage"] == 80, f"unit-approval: base stage {bap.get('stage')!r} is not int 80")
    if e["verdict"] == "REJECT":
        for k in ("stage", "sha", "score", "hadi_ref", "locked"):
            need(type(ap.get(k)) is type(bap.get(k)) and ap.get(k) == bap.get(k),
                 f"unit-approval: REJECT changed /unit/approval/{k}")
    else:
        need(is_int(ap.get("stage")) and ap["stage"] == a.stage, f"unit-approval: stage {ap.get('stage')!r} is not int {a.stage}")
        need(is_int(ap.get("score")), f"unit-approval: mirror score {ap.get('score')!r} is not an int")
        for k in ("sha", "score", "hadi_ref"):
            need(type(ap.get(k)) is type(e.get(k)) and ap.get(k) == e.get(k),
                 f"unit-approval: /unit/approval/{k} {ap.get(k)!r} != log entry {e.get(k)!r}")
        if a.stage == 100:
            need(ap.get("locked") is True, f"unit-approval: locked {ap.get('locked')!r} is not JSON true")
        else:
            need("locked" not in ap or ap["locked"] is False, "unit-approval: a stamp-80 must not lock the unit")
    if a.live_ref:
        top = repo_of(a.unit_file)
        need(git(["merge-base", "--is-ancestor", a.sha, a.live_ref], top).returncode == 0, f"unit-approval: {a.sha} is not on {a.live_ref}")
    fb = os.path.join(os.path.dirname(os.path.abspath(a.unit_file)), str(e.get("feedback", "")))
    need(e.get("feedback") == os.path.basename(a.feedback), f"unit-approval: entry feedback {e.get('feedback')!r} is not this instance's {os.path.basename(a.feedback)!r}")
    return cmd_feedback(fb, {"sha": e["sha"], "stage": e["stage"], "score": e["score"], "verdict": e["verdict"], "hadi_ref": e["hadi_ref"]}, "unit")


def cmd_unit_note(path, instance, unit_file, sha, stage, strict_note=False):
    # UNIT-STAMP80/FINAL100 r3 d5: submit note verdict STAMP, sha deadbeef,
    # score 999 passed exit 0; note values were never compared with the
    # approval entry they announce. Pin verdict/sha/score to that entry.
    where = f"unit-note {os.path.basename(path)}"
    need(os.path.isfile(path) and os.path.getsize(path) > 0, f"{where}: missing or empty")
    need(SHA_RE["unit"].match(sha), f"{where}: sha {sha!r} not a full 40-hex git sha")
    text = open(path).read()
    bound_key_scan(text, {"instance", "verdict", "sha", "score", "result", "pack",
                          "status", "lifecycle"}, where)
    _note_bad_lines(text, where)
    vals = {}
    for k in ("instance", "verdict", "sha", "score"):
        hits = re.findall(rf"^{k}:[ \t]*(\S.*?)\s*$", text, re.M)
        need(len(hits) == 1, f"{where}: `{k}:` present {len(hits)} times, want exactly 1")
        vals[k] = hits[0]
    need(vals["instance"] == instance, f"{where}: instance {vals['instance']!r} != {instance!r}")
    log = approval_of(unit_file).get("log") or []
    entries = [e for e in log if isinstance(e, dict) and e.get("sha") == sha and e.get("stage") == stage]
    need(entries, f"{where}: no /unit/approval/log entry for sha {sha} stage {stage} (note announces a verdict that never happened)")
    e = entries[-1]
    need(vals["sha"] == e.get("sha"), f"{where}: note sha {vals['sha']!r} != log entry sha {e.get('sha')!r}")
    need(vals["verdict"] == e.get("verdict"), f"{where}: note verdict {vals['verdict']!r} != log entry verdict {e.get('verdict')!r}")
    need(re.fullmatch(r"\d{1,3}", vals["score"]) and int(vals["score"]) == e.get("score"),
         f"{where}: note score {vals['score']!r} != log entry score {e.get('score')!r}")
    rhits = re.findall(r"^result:[ \t]*(\S.*?)\s*$", text, re.M)
    if strict_note:
        # r5: result FAILED / REJECTED-not-locked / banana beside
        # verdict FINAL sealed; heading/table/checkbox duplicates,
        # extra banana and status FAILED sealed. Exact known keys,
        # result bound to the recorded verdict (as pdf-note does).
        allowed = {"instance", "verdict", "sha", "score", "result"}
        seen = {}
        for ln in text.splitlines():
            if not ln.strip(): continue
            m = _key_like(ln)
            need(m, f"{where}: non-key line {ln.strip()[:60]!r} (strict known-key format)")
            folded = m.group(1).replace('-', '_').casefold()
            need(folded in allowed, f"{where}: extra key {m.group(1)!r} outside exact key set")
            need(folded not in seen, f"{where}: duplicate key {m.group(1)!r} in any form")
            seen[folded] = m.group(2)
            need(re.match(rf"^{folded}: \S", ln),
                 f"{where}: key {m.group(1)!r} not in canonical column-0 form: {ln.strip()[:60]!r}")
        need(len(rhits) == 1, f"{where}: `result:` present {len(rhits)} times, want exactly 1")
        need(rhits[0].split()[0] == e.get("verdict") and len(rhits[0].split()) >= 3,
             f"{where}: result {rhits[0]!r} does not start with recorded verdict {e.get('verdict')!r} (3+ words)")
        need(not re.search(r"\b(failed|fail|failure|failing|error|blocked)\b", rhits[0], re.I)
             and not re.search(r"\b(not|never|no)\s+(\w+\s+){0,2}?(done|complete|completed|locked|submitted|sealed|recorded)\b", rhits[0], re.I),
             f"{where}: result {rhits[0]!r} reports FAILED/negation on a submit note")
    elif rhits:
        need(len(rhits) == 1 and not re.search(r"\b(failed|fail|failure|failing)\b", rhits[0], re.I),
             f"{where}: result {rhits} reports FAILED or is duplicated on a submit note")
    return 0


def cmd_pdf_note(path, instance, stamps, sha, stage, pack_file_name=None):
    # Noema PDF-STAMP80 r4 d5: note duplicate score -5/999 + rejected result
    # passed; pdf side had no unit-note equivalent. Bind to the STAMPS row.
    where = f"pdf-note {os.path.basename(path)}"
    need(os.path.isfile(path) and os.path.getsize(path) > 0, f"{where}: missing or empty")
    need(SHA_RE["pdf"].match(sha), f"{where}: sha {sha!r} not a full sha256")
    text = open(path).read()
    bound_key_scan(text, {"instance", "verdict", "sha", "score", "result", "pack",
                          "status", "lifecycle"}, where)
    _note_bad_lines(text, where)
    # PDF-STAMP80 r9: extra winner:/approved: keys sealed beside the
    # bound note. Exact key set (pack only when the type mints one).
    allowed = {"instance", "verdict", "sha", "score", "result"} | \
        ({"pack"} if pack_file_name is not None else set())
    seen = set()
    for ln in text.splitlines():
        if not ln.strip(): continue
        m = _key_like(ln)
        need(m, f"{where}: non-key line {ln.strip()[:60]!r} (exact key set)")
        folded = m.group(1).replace('-', '_').casefold()
        need(folded in allowed,
             f"{where}: extra key {m.group(1)!r} outside exact key set {sorted(allowed)}")
        need(folded not in seen, f"{where}: duplicate key {m.group(1)!r} in any form")
        seen.add(folded)
        need(re.match(rf"^{folded}: \S", ln),
             f"{where}: key {m.group(1)!r} not in canonical column-0 form: {ln.strip()[:60]!r}")
    vals = {}
    for k in ("instance", "verdict", "sha", "score"):
        hits = re.findall(rf"^{k}:[ \t]*(\S.*?)\s*$", text, re.M)
        need(len(hits) == 1, f"{where}: `{k}:` present {len(hits)} times, want exactly 1")
        vals[k] = hits[0]
    need(vals["instance"] == instance, f"{where}: instance {vals['instance']!r} != {instance!r}")
    rows = [r for r in verdict_rows(open(stamps).read(), where)
            if r.get("sha256") == sha and r.get("stage") == stage]
    need(rows, f"{where}: no STAMPS row for sha stage {stage} (note announces a verdict that never happened)")
    e = rows[-1]
    need(vals["sha"] == sha, f"{where}: note sha != {sha}")
    need(vals["verdict"] == e.get("verdict"), f"{where}: note verdict {vals['verdict']!r} != STAMPS verdict {e.get('verdict')!r}")
    # PDF-STAMP80 r6: result "REJECTED by Hadi completely" beside verdict
    # STAMP passed; result words were counted, never bound.
    rhits = re.findall(r"^result:[ \t]*(\S.*?)\s*$", text, re.M)
    need(len(rhits) == 1, f"{where}: `result:` present {len(rhits)} times, want exactly 1")
    need(rhits[0].split()[0] == e.get("verdict") and len(rhits[0].split()) >= 3,
         f"{where}: result {rhits[0]!r} does not start with recorded verdict {e.get('verdict')!r} (3+ words)")
    # r8: result 'FINAL but FAILED nothing was published' passed; only the
    # first result word was bound. FAILED anywhere in result refuses.
    need(not _result_bad(rhits[0], e.get("verdict")),
         f"{where}: result {rhits[0]!r} reports FAILED/negated/withdrawn "
         f"on a submit note")
    need(re.fullmatch(r"\d{1,3}", vals["score"]) and int(vals["score"]) == e.get("score"),
         f"{where}: note score {vals['score']!r} != STAMPS score {e.get('score')!r}")
    if pack_file_name is not None:
        hits = re.findall(r"^pack:[ \t]*(\S.*?)\s*$", text, re.M)
        need(len(hits) == 1, f"{where}: `pack:` present {len(hits)} times, want exactly 1")
        want = pack_file_name if e.get("verdict") in ("FINAL", "STAMP") else "none"
        need(hits[0] == want, f"{where}: note pack {hits[0]!r} != {want!r} for verdict {e.get('verdict')!r}")
    return 0


def newest_ref(path):
    if path.endswith(".json"):
        log = approval_of(path).get("log") or []
        return log[-1].get("hadi_ref") if log else None
    rows = verdict_rows(open(path).read(), "trailer")
    return rows[-1]["hadi_ref"] if rows else None


def cmd_trailer(a):
    ref = None
    if a.base_rev.startswith("seal:"):
        # PDF-STAMP80 r6: comparing to the newest row broke honest re-runs
        # after a later verdict row. Bind to the row this seal appended.
        btxt, ctxt = before_after(a.base_rev, a.file)
        if a.file.endswith(".json"):
            blog = (strict_json(btxt, a.file).get("unit") or {}).get("approval", {}).get("log", []) if btxt else []
            log = (strict_json(ctxt, a.file).get("unit") or {}).get("approval", {}).get("log", []) if ctxt else []
            new = log[len(blog):]
            ref = new[-1].get("hadi_ref") if new else None
        else:
            brows = verdict_rows(btxt or "", "trailer base")
            rows = verdict_rows(ctxt or "", "trailer")
            new = rows[len(brows):]
            ref = new[-1]["hadi_ref"] if new else None
    if not ref:
        ref = newest_ref(a.file)
    need(ref, f"trailer: {a.file} records no verdict")
    top = repo_of(a.file)
    rel = os.path.relpath(os.path.abspath(a.file), top)
    rng = ["-1", seal_commit(a.base_rev, a.file)] if a.base_rev.startswith("seal:") else [f"{a.base_rev}..HEAD"]
    r = git(["log", "--format=%H%x00%B%x01"] + rng + ["--", rel], top)
    need(r.returncode == 0, f"trailer: git log failed: {r.stderr.strip()}")
    commits = [c for c in r.stdout.split("\x01") if c.strip()]
    need(commits, f"trailer: no commit touched {rel} since {a.base_rev}")
    for c in commits:
        h, _, body = c.strip().partition("\x00")
        # r8: lowercase 'hadi-ref:' and indented '  Hadi-Ref:' extra lines
        # passed beside the honest trailer. Match any case, any indent.
        refs = []
        for ln in body.splitlines():
            m = _key_like(ln)
            if m and m.group(1).replace('-', '_').casefold() == "hadi_ref":
                refs.append(m.group(2).strip().strip('*_`|>}').strip())
            elif re.search(r"hadi[-_ ]ref", _clean(ln), re.I):
                refs.append(ln.strip())  # any other hadi-ref mention is a second ref a reader sees
        need(refs == [ref], f"trailer: commit {h[:10]} Hadi-Ref {refs} != recorded {ref!r}")
    return 0


NEG_RE = re.compile(r"\b(failed|fail|failure|not|no|never|unapproved|non-?approved|"
                    r"rejected|invalid|withdrawn|removed|revoked|revoke|void|"
                    r"superseded|annulled|rescinded|retracted|do\s+not|don't)\b", re.I)


def cmd_shared_copy(a):
    need(SHA_RE["pdf"].match(a.sha), f"shared-copy: sha {a.sha!r} not a full sha256")
    # r8: dest unit-99.pdf for this unit passed; the minted pack_file_name
    # was never passed to the checker. Bind the dest basename to it.
    if getattr(a, "pack_file_name", None):
        need(os.path.basename(a.dest) == a.pack_file_name,
             f"shared-copy: pack dest {os.path.basename(a.dest)!r} != minted pack_file_name "
             f"{a.pack_file_name!r}")
    if a.base_rev.startswith("seal:"):
        a.base_rev = seal_commit(a.base_rev, a.stamps) + "^"
    rows = verdict_rows(open(a.stamps).read(), "shared-copy STAMPS")
    last = [r for r in rows if r["sha256"] == a.sha and r["stage"] == 100]
    need(last, f"shared-copy: no stage-100 verdict for {a.sha} in STAMPS")
    if last[-1]["verdict"] == "REJECT":   # Hadi below 100: the pack must stay untouched
        for f in (a.dest, a.manifest, a.changelog):
            now = open(f).read() if os.path.exists(f) and not f.endswith(".pdf") else (sha256(f) if os.path.exists(f) else None)
            was = git_show(a.base_rev, f)
            if f.endswith(".pdf"):
                # PDF-FINAL100 r7: a pre-existing pack dest tampered to
                # different bytes on REJECT passed; only newly-added was
                # refused. Compare bytes with base, not mere existence.
                top = repo_of(f); rel = os.path.relpath(os.path.abspath(f), top)
                r2 = subprocess.run(["git", "cat-file", "-p", f"{a.base_rev}:{rel}"], cwd=top, capture_output=True)
                was_sha = hashlib.sha256(r2.stdout).hexdigest() if r2.returncode == 0 else None
                need(now == was_sha, f"shared-copy: REJECT but {os.path.basename(f)} bytes differ from base (added or tampered)")
            else:
                need(now == was, f"shared-copy: REJECT but {os.path.basename(f)} changed")
        return 0
    need(os.path.isfile(a.src) and sha256(a.src) == a.sha, f"shared-copy: source {a.src} no longer hashes to {a.sha}")
    need(os.path.isfile(a.dest) and sha256(a.dest) == a.sha, f"shared-copy: pack file {a.dest} is not byte-identical to {a.sha}")
    need(git_show(a.base_rev, a.dest) is None, f"shared-copy: {os.path.basename(a.dest)} already in the pack at {a.base_rev} (overwrite refused)")
    fin = [r for r in rows if r["verdict"] == "FINAL" and r["sha256"] == a.sha]
    need(fin, f"shared-copy: no FINAL row for {a.sha} in STAMPS")
    ref, name = fin[-1]["hadi_ref"], os.path.basename(a.dest)

    def added(path):
        # r9: set-based diff hid a duplicated old MANIFEST/changelog
        # line beside the honest new one. Multiset diff: every base
        # line must survive at least its base count, and a duplicate
        # of an old line counts as an added line.
        b = (git_show(a.base_rev, path) or "").splitlines()
        c = open(path).read().splitlines()
        need(not (Counter(b) - Counter(c)),
             f"shared-copy: {os.path.basename(path)} lost earlier lines")
        rest = Counter(b); out = []
        for x in c:
            if rest[x] > 0:
                rest[x] -= 1
            else:
                out.append(x)
        return out
    # r8: a MANIFEST description 'FAILED banana not approved' and a
    # changelog 'NOT published, do not use' line carrying the tokens both
    # passed substring checks. Exact affirmative shapes only, one added
    # line each, no negation/failure text anywhere in the added line.
    man_added = [x for x in added(a.manifest) if x.strip()]
    need(len(man_added) == 1,
         f"shared-copy: MANIFEST needs exactly one new line (got {man_added})")
    man = man_added
    mm = re.fullmatch(rf"{a.sha}  {re.escape(name)}  (\d+)(?:\s+(\S.*?))?", man[0])
    need(mm, f"shared-copy: MANIFEST line is not exact '<sha>  {name}  <bytes>[  <desc>]': {man[0][:100]!r}")
    # PDF-FINAL100 r7: MANIFEST byte count 999999999 passed unchecked.
    need(int(mm.group(1)) == os.path.getsize(a.dest),
         f"shared-copy: MANIFEST bytes field {mm.group(1)!r} != pack file size {os.path.getsize(a.dest)}")
    need(not NEG_RE.search(mm.group(2) or ""),
         f"shared-copy: MANIFEST description {mm.group(2)!r} carries FAILED/negation text")
    # r9: descriptions carrying a second verdict/score/pack/sha
    # ("REJECT score 3", "verdict FINAL pack unit-99.pdf sha ...")
    # passed; the description is one affirmative line, never a
    # second record.
    need(not re.search(r"\b(reject|rejected|score|verdict|sha|pack)\b"
                       r"|unit-\d+\.pdf|\b[0-9a-f]{12,}\b",
                       mm.group(2) or "", re.I),
         f"shared-copy: MANIFEST description {mm.group(2)!r} carries a "
         f"contradictory verdict/score/pack/sha")
    allm = [x for x in open(a.manifest).read().splitlines() if re.search(rf"\s{re.escape(name)}\s", x + " ")]
    need(len(allm) == 1, f"shared-copy: MANIFEST lists {name} {len(allm)} times")
    cl_added = [x for x in added(a.changelog) if x.strip()]
    want_cl = f"- {name} added, sha {a.sha[:12]}, Hadi {ref}"
    need(cl_added == [want_cl] or cl_added == [want_cl + "."],
         f"shared-copy: changelog needs exactly one new affirmative line {want_cl!r} "
         f"(got {cl_added}; NOT-published/negated token lines refuse)")
    return 0


VARIANT_KEYS = {"variants", "variant", "alts", "alternates", "alternatives", "forks", "fork"}
FORK_NAME = re.compile(r"^(?P<stem>.+?)(?:[-_.](?:v\d+[a-z]?|alt\w*|fork\w*|variant\w*|[A-Z]))\.json$")


def cmd_variant_home(unit_file):
    """AB_MODEL F4: one variant home per unit, /unit/variants; never a fork file."""
    u = strict_json(open(unit_file).read(), unit_file)
    unit = u.get("unit") if isinstance(u, dict) else None
    need(isinstance(unit, dict), f"variant-home: {unit_file} has no /unit object")
    uid = unit.get("id")
    need(isinstance(uid, str) and uid.strip(), f"variant-home: {unit_file} has no /unit/id")
    bad = []
    def walk(v, path):
        if isinstance(v, dict):
            for k, x in v.items():
                p = f"{path}/{k}"
                if k.lower() in VARIANT_KEYS and p != "/unit/variants":
                    bad.append(p)
                walk(x, p)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}/{i}")
    walk(u, "")
    need(not bad, f"variant-home: variant data outside /unit/variants (the only home): {bad[:5]}")
    if "variants" in unit:
        sets = unit["variants"]
        need(isinstance(sets, list), "variant-home: /unit/variants must be a list of variant sets")
        for i, vs in enumerate(sets):
            need(isinstance(vs, dict) and all(isinstance(vs.get(k), str) and vs[k].strip()
                                              for k in ("set_id", "spec_ref", "hadi_ref")),
                 f"variant-home: /unit/variants/{i} lacks set_id/spec_ref/hadi_ref (a set opens only from a DONE AB-SPEC)")
    d = os.path.dirname(os.path.abspath(unit_file)); me = os.path.basename(unit_file)
    stem = os.path.splitext(me)[0]
    for f in sorted(os.listdir(d)):
        if f == me or not f.endswith(".json"):
            continue
        m = FORK_NAME.match(f)
        need(not (m and m.group("stem") == stem),
             f"variant-home: fork-named file {f} beside {me}; variants live only in /unit/variants")
        try:
            o = json.loads(open(os.path.join(d, f)).read())
        except Exception:
            continue
        oid = (o.get("unit") or {}).get("id") if isinstance(o, dict) and isinstance(o.get("unit"), dict) else None
        need(oid != uid, f"variant-home: {f} carries the same unit.id {uid!r} as {me}; "
                         "a second unit file is refused, never read as A/B")
    print(f"variant-home OK {me} unit {uid}: one file, variants only at /unit/variants")
    return 0


def cmd_lock_guard(before, after, allow):
    b = strict_json(open(before).read(), before); c = strict_json(open(after).read(), after)
    if ((b.get("unit") or {}).get("approval") or {}).get("locked") is not True:
        return 0
    bad = [p for p in _diff_paths(b, c) if not under(p, allow)]
    need(not bad, f"lock-guard: locked unit changed outside {allow}: {bad[:5]}")
    return 0


# ---------- selftest ----------
def selftest():
    T = tempfile.mkdtemp()
    ok = [0]
    G = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    env = dict(os.environ, **G)

    def sh(*args):
        r = subprocess.run(["git"] + list(args), cwd=T, capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr
        return r.stdout.strip()

    def W(p, s):
        p = os.path.join(T, p); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(s if isinstance(s, str) else json.dumps(s, indent=1)); return p

    def run(argv, want, stdin=None):
        old = sys.stdin
        if stdin is not None:
            import io; sys.stdin = io.StringIO(stdin)
        try:
            code = main(argv)
        finally:
            sys.stdin = old
        assert code == want, f"{argv} -> {code}, want {want}"
        ok[0] += 1

    def commit(msg):
        sh("add", "-A"); sh("commit", "-q", "-m", msg); return sh("rev-parse", "HEAD")

    try:
        sh("init", "-q")
        pdf = W("u/unit.pdf", "pdfbytes"); S = sha256(pdf)
        ref = "msg-20261215-0912-abcd"
        hdr = "# STAMPS\n\n| sha256 | stage | score | verdict | hadi_ref | feedback | at |\n|---|---|---|---|---|---|---|\n"
        W("u/STAMPS.md", hdr); W("p/STAMPS.md", hdr + f"| {'b'*64} | 80 | 85 | STAMP | msg-prev-unit-0001 | HADI_FEEDBACK_20261214-1000_msg-prev-unit-0001.md | 2026-12-14 10:00 |\n")
        base = commit("base")

        def fbtext(sha, stage, score, verdict, r, items=("- [S:V2] make the arrows real 3D",), quote="> the colours feel weird but the motion is right"):
            return (f"sha: {sha}\nstage: {stage}\nscore: {score}\nverdict: {verdict}\nhadi_ref: {r}\nreceived_at: 2026-12-15 09:12\n---\n"
                    + quote + "\n" + "\n".join(items) + "\n")
        fbn = "HADI_FEEDBACK_PDF-STAMP80-u-001.md"
        row = f"| {S} | 80 | 82 | STAMP | {ref} | {fbn} | 2026-12-15 09:12 |\n"
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        W("u/STAMPS.md", hdr + row)
        st = os.path.join(T, "u/STAMPS.md")
        run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 0)       # good
        # planted (Noema PDF-STAMP80 d1): invented row, no score/verdict/ref
        W("u/STAMPS.md", hdr + f"| {S} Hadi-Ref invented |\n"); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        # planted: sha only a substring of a longer token
        W("u/STAMPS.md", hdr + row.replace(S, S + "ff", 1)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        # planted (PDF-FINAL100 d1): score 1000, FINAL without an earlier STAMP
        W("u/STAMPS.md", hdr + row.replace("| 80 | 82 | STAMP", "| 100 | 1000 | FINAL")); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "100", "--base-rev", base, "--feedback", fbn], 1)
        W("u/STAMPS.md", hdr + row.replace("| 80 | 82 | STAMP", "| 100 | 100 | FINAL")); W("u/" + fbn, fbtext(S, 100, 100, "FINAL", ref))
        run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "100", "--base-rev", base, "--feedback", fbn], 1)        # no earlier stamp row
        # planted: STAMP with score 79; invented ref; empty feedback
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        W("u/STAMPS.md", hdr + row.replace("| 82 |", "| 79 |")); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        bad = "invented-ref-x"; W("u/STAMPS.md", hdr + row.replace(ref, bad)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        W("u/STAMPS.md", hdr + row); W("u/" + fbn, ""); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref, quote="> ok")); run(["feedback", "--file", os.path.join(T, "u/" + fbn)], 1)   # one-word quote
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref, items=("- arrows untagged",))); run(["feedback", "--file", os.path.join(T, "u/" + fbn)], 1)
        W("u/" + fbn, fbtext(S, 80, 81, "STAMP", ref)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)  # header score != row
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 0)
        # REJECT below 80 is a sealed outcome; needs items
        rj = row.replace("| 82 | STAMP", "| 70 | REJECT"); W("u/STAMPS.md", hdr + rj)
        W("u/" + fbn, fbtext(S, 80, 70, "REJECT", ref)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 0)
        W("u/" + fbn, fbtext(S, 80, 70, "REJECT", ref, items=())); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)
        # UNIT-STAMP80 r5: honest REJECT above the gate (85) seals
        rj85 = row.replace("| 82 | STAMP", "| 85 | REJECT"); W("u/STAMPS.md", hdr + rj85)
        W("u/" + fbn, fbtext(S, 80, 85, "REJECT", ref)); run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 0)
        # PDF-FINAL100 r7: stage-100 REJECT at score 100 and invalid dates refuse
        W("u/STAMPS.md", hdr + row + row.replace("| 80 | 82 | STAMP", "| 100 | 100 | REJECT").replace(ref, "msg-reject100-0006").replace(fbn, "HADI_FEEDBACK_PDF-FINAL100-u-001.md"))
        W("u/HADI_FEEDBACK_PDF-FINAL100-u-001.md", fbtext(S, 100, 100, "REJECT", "msg-reject100-0006"))
        run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "100", "--base-rev", base, "--feedback", "HADI_FEEDBACK_PDF-FINAL100-u-001.md"], 1)
        W("u/STAMPS.md", hdr + row.replace("2026-12-15 09:12", "2026-02-30 99:99"))
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", base, "--feedback", fbn], 1)  # not a real date
        # duplicate header key refuses (score 3 then 85 last-wins)
        W("u/" + fbn, fbtext(S, 80, 85, "REJECT", ref).replace("score: 85", "score: 3\nscore: 85"))
        run(["feedback", "--file", os.path.join(T, "u/" + fbn)], 1)
        # Noema PDF-STAMP80 r4: pdf-note binds score/verdict, duplicates refuse
        W("u/STAMPS.md", hdr + rj85)
        pn = W("u/pdf-note.md", f"instance: J-1\nverdict: REJECT\nsha: {S}\nscore: 85\nresult: REJECT rejected badly\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80"], 0)
        W("u/pdf-note.md", f"instance: J-1\nverdict: REJECT\nsha: {S}\nscore: -5\nscore: 999\nresult: REJECT rejected badly\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80"], 1)
        W("u/pdf-note.md", f"instance: J-1\nverdict: STAMP\nsha: {S}\nscore: 85\nresult: STAMP stamped ok now\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80"], 1)
        # PDF-FINAL100 r6: verdict/pack bound to STAMPS outcome, banana refuses
        W("u/pdf-note.md", f"instance: J-1\nverdict: banana\nsha: {S}\nscore: 85\npack: banana\nresult: x y z\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80",
             "--pack-file-name", "unit-07.pdf"], 1)
        W("u/pdf-note.md", f"instance: J-1\nverdict: REJECT\nsha: {S}\nscore: 85\npack: unit-07.pdf\nresult: x y z\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80",
             "--pack-file-name", "unit-07.pdf"], 1)  # REJECT pack must be none
        W("u/pdf-note.md", f"instance: J-1\nverdict: REJECT\nsha: {S}\nscore: 85\npack: none\nresult: REJECT x y\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80",
             "--pack-file-name", "unit-07.pdf"], 0)
        W("u/pdf-note.md", f"instance: J-1\nverdict: REJECT\nsha: {S}\nscore: 85\npack: none\nresult: STAMP approved by Hadi completely\n")
        run(["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S, "--stage", "80",
             "--pack-file-name", "unit-07.pdf"], 1)  # r6: result contradicts verdict
        # trailer
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref)); W("u/STAMPS.md", hdr + row)
        sh("add", "-A"); sh("commit", "-q", "-m", "stamp\n\nJob-Type: PDF-STAMP80@v3\nHadi-Ref: wrong-ref-000001"); run(["trailer", "--base-rev", base, "--file", st], 1)
        sh("commit", "-q", "--amend", "-m", f"stamp\n\nJob-Type: PDF-STAMP80@v3\nHadi-Ref: {ref}"); run(["trailer", "--base-rev", base, "--file", st], 0)
        sh("commit", "-q", "--amend", "-m", "stamp\n\nJob-Type: PDF-STAMP80@v3"); run(["trailer", "--base-rev", base, "--file", st], 1)
        sh("commit", "-q", "--amend", "-m", f"stamp\n\nHadi-Ref: {ref}"); stamped = sh("rev-parse", "HEAD")
        # ready-pdf
        good_score = json.dumps({"raw": 81.4, "fresh": "PASS", "fresh_same_pdf": True, "pdf_sha256": S})
        W("u/STAMPS.md", hdr)
        pv = os.path.join(T, "p/STAMPS.md")
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st, "--score-json", "-", "--prev-stamps", pv], 0, good_score)
        # C479 planted: description unit, verdict without per-element
        # checks refused; no verdict refused; compliant verdict passes.
        desc99 = W("u/desc99.md", "# U\n- [D99-01] alpha thing\n- [D99-02] beta thing\n")
        vbad = W("u/verdict99.md", "score: 91\nstructure coherent, looks great\n")
        rp = ["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st,
              "--score-json", "-", "--prev-stamps", pv, "--description", desc99]
        run(rp + ["--verdict", vbad], 1, good_score)
        run(rp, 1, good_score)  # no verdict discoverable
        vgood = W("u/verdict99.md", "## HADI_DESCRIPTION checks\n"
                  "- D99-01: PASS — alpha seen clearly here\n"
                  "- D99-02: PASS — beta seen clearly here\n")
        run(rp + ["--verdict", vgood], 0, good_score)
        vfail = W("u/verdict99.md", open(vgood).read().replace("D99-02: PASS", "D99-02: FAIL"))
        run(rp + ["--verdict", vfail], 1, good_score)  # FAIL at raw 81 refused
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st, "--score-json", "-", "--prev-stamps", pv], 1,
            json.dumps({"raw": 81.4, "fresh": "stale (other PDF)", "fresh_same_pdf": False, "pdf_sha256": S}))
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st, "--score-json", "-", "--prev-stamps", st], 1, good_score)  # prev unstamped
        run(["ready-pdf", "--pdf", pdf, "--sha", "a" * 40, "--stage", "80", "--stamps", st, "--score-json", "-", "--first-unit"], 1, good_score)  # git-style sha
        W("u/STAMPS.md", hdr + row)
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st, "--score-json", "-", "--first-unit"], 1, good_score)  # already stamped
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st, "--score-json", "-", "--first-unit"], 1, good_score)  # raw < 99
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st, "--score-json", "-", "--first-unit"], 0,
            json.dumps({"raw": 99.0, "fresh": "PASS", "fresh_same_pdf": True, "pdf_sha256": S}))
        good99 = json.dumps({"raw": 99.0, "fresh": "PASS", "fresh_same_pdf": True, "pdf_sha256": S})
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st, "--score-json", "-"], 1, good99)  # r3: no prev flag at 100
        empty_prev = W("q/STAMPS.md", hdr)
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st, "--score-json", "-", "--prev-stamps", empty_prev], 1, good99)  # prev never stamped
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st, "--score-json", "-", "--prev-stamps", pv], 0, good99)  # prev stamped
        # Direct-line plants (2026-12-19): score JSON for another sha refuses;
        # stamped direct sha at stage 80 refuses as already judged (fresh/raw
        # pass first, v31 shape); cleanup raw 82 at stage 100 refuses (v36
        # shape); direct raw 99 fresh PASS at stage 100 passes.
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", empty_prev,
             "--score-json", "-", "--prev-stamps", pv], 1,
            json.dumps({"raw": 82.5, "fresh": "PASS", "fresh_same_pdf": True,
                        "pdf_sha256": "c" * 64, "source": "storyboard"}))
        W("u/STAMPS.md", hdr + row)  # row = this sha, stage 80, STAMP
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80", "--stamps", st,
             "--score-json", "-", "--prev-stamps", pv], 1,
            json.dumps({"raw": 80.0, "fresh": "PASS", "fresh_same_pdf": True,
                        "pdf_sha256": S, "source": "direct"}))  # already judged at 80
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st,
             "--score-json", "-", "--prev-stamps", pv], 1,
            json.dumps({"raw": 82.0, "fresh": "PASS", "fresh_same_pdf": True,
                        "pdf_sha256": S, "source": "direct"}))  # v36: raw < 99
        run(["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "100", "--stamps", st,
             "--score-json", "-", "--prev-stamps", pv], 0,
            json.dumps({"raw": 99.0, "fresh": "PASS", "fresh_same_pdf": True,
                        "pdf_sha256": S, "source": "direct"}))
        # packet
        os.makedirs(os.path.join(T, "u/voice"), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                        os.path.join(T, "u/voice/x.mp3")], check=True)
        W(f"u/packet-{S[:12]}.pdf", "%PDF-fake")
        pk = W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\nQ: colours ok?\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 0)
        # C479 planted: packet without HADI_DESCRIPTION checks refused for
        # a description unit; compliant packet passes; FAIL at 81 refused.
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1",
             "--description", desc99], 1)
        pkd = W("u/HADI_PACKET-desc.md", open(pk).read() +
                "## HADI_DESCRIPTION checks\n"
                "- D99-01: PASS — alpha seen clearly here\n"
                "- D99-02: PASS — beta seen clearly here\n")
        run(["packet", "--file", pkd, "--kind", "pdf", "--sha", S, "--max-questions", "1",
             "--description", desc99], 0)
        W("u/HADI_PACKET-desc.md", open(pkd).read().replace("D99-02: PASS", "D99-02: FAIL"))
        run(["packet", "--file", pkd, "--kind", "pdf", "--sha", S, "--max-questions", "1",
             "--description", desc99], 1)
        # PDF-STAMP80 r4/r5 planted: invented last_seen_sha c*64 passed exit 0
        # (format-only, packet took no STAMPS argument). Bind to newest prior row.
        sc81 = W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        pst = W("u/STAMPS-packet.md", hdr + f"| {'b'*64} | 80 | 70 | REJECT | msg-prev-00000001 | HADI_FEEDBACK_x.md | 2026-12-15 10:00 |\n")
        pargs = ["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1",
                 "--stage", "80", "--score-file", sc81, "--stamps", pst]
        for ls, want in (("c" * 64, 1), ("none", 1), ("b" * 64, 0)):
            W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: {ls}\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
            run(pargs, want)
        W("u/STAMPS-packet.md", hdr + f"| {'b'*64} | 80 | 70 | REJECT | msg-prev-00000001 | HADI_FEEDBACK_x.md | 2026-12-15 10:00 |\n" + row)
        run(pargs, 0)  # post-seal: own sha+stage row appended, ls still prior row
        W("u/STAMPS-packet.md", hdr)
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
        run(pargs, 0)  # no prior row: none is honest
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: {'b'*64}\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
        run(pargs, 1)  # no prior row: a named sha is invented
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: /nonexistent/nope.mp3\nlink: https://example.invalid/x\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 1)  # r3 d1 planted
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", "1", os.path.join(T, "u/voice/silent.mp3")], check=True)
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/silent.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 1)  # STAMP80 r2: silent mp3 refused
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: https://example.invalid/x\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 1)  # invented link host
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: missing.pdf\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 1)  # link file missing
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nlink: u/unit.pdf\n- [S:V7] grid fixed\nQ: a?\nQ: b?\n")
        run(["packet", "--file", pk, "--kind", "pdf", "--sha", S, "--max-questions", "1"], 1)
        # UNIT-STAMP80/FINAL100 r3 d1 planted: score-3 packet + score file 84
        GU = "f" * 40; sc84 = W(f"u/json_score_{GU}.md", "score: 84\n")
        W("u/HADI_PACKET.md", f"sha: {GU}\nlast_seen_sha: none\nscore: 3\nvoice_note: voice/x.mp3\nlive_ref: muse/section-zero-polish\nlink: https://github.com/x/y/blob/muse/section-zero-polish/player\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "80", "--score-file", sc84], 1)
        W("u/HADI_PACKET.md", f"sha: {GU}\nlast_seen_sha: none\nscore: 84\nvoice_note: voice/x.mp3\nlive_ref: muse/section-zero-polish\nlink: https://github.com/x/y/blob/muse/section-zero-polish/player\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "80", "--score-file", sc84], 0)
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "100", "--score-file", sc84], 1)  # 84 < 99 floor
        # UNIT-FINAL100 r4: last_seen none / unbound, change-line count, dup score file
        sc99 = W(f"u/json_score_{GU}.md", "score: 99\n")
        W("u/HADI_PACKET.md", f"sha: {GU}\nlast_seen_sha: none\nscore: 99\nvoice_note: voice/x.mp3\nlive_ref: muse/section-zero-polish\nlink: https://github.com/x/y/blob/muse/section-zero-polish/player\n- [S:none] x\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "100",
             "--score-file", sc99, "--last-seen-sha", "e"*40, "--expect-change-lines", "3"], 1)
        W("u/HADI_PACKET.md", f"sha: {GU}\nlast_seen_sha: {'e'*40}\nscore: 99\nvoice_note: voice/x.mp3\nlive_ref: muse/section-zero-polish\nlink: https://github.com/x/y/blob/muse/section-zero-polish/player\n- [S:V7] a fixed\n- [S:V8] b fixed\n- [S:none] c noted\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "100",
             "--score-file", sc99, "--last-seen-sha", "e"*40, "--expect-change-lines", "3"], 0)
        W(f"u/json_score_{GU}.md", "score: 99\nscore: 3\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "100",
             "--score-file", sc99, "--last-seen-sha", "e"*40, "--expect-change-lines", "3"], 1)  # dup score lines
        W(f"u/json_score_{GU}.md", "score: 84\n")
        W("u/HADI_PACKET.md", f"sha: {GU}\nlast_seen_sha: none\nscore: 84\nvoice_note: voice/missing.mp3\nlive_ref: muse/section-zero-polish\nlink: https://github.com/x/y/blob/muse/section-zero-polish/player\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk, "--kind", "unit", "--sha", GU, "--max-questions", "2", "--stage", "80", "--score-file", sc84], 1)  # mp3 must exist
        # PDF-FINAL100 r7 packet plants: evil host + sha12, unpinned score file
        W("u/STAMPS-packet.md", hdr)
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: https://evil.com/{S[:12]}\n- [S:none] banana potato fixed\n")
        run(pargs, 1)  # sha12 prefix on any host proves nothing
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: https://evil.com/{S}\n- [S:none] banana potato fixed\n")
        run(pargs + ["--expect-change-lines", "3"], 1)  # one generic line != applied count
        W(f"u/pdf_score_{S}.md", "score: 81\n")
        W("u/HADI_PACKET.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
        run(pargs, 1)  # invented score file, no sha pin
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n"); run(pargs, 0)
        # PDF-STAMP80 r6 plants: second stamp, same-sha re-judge, hidden prior REJECT
        row2 = row.replace(S, "d"*64).replace(ref, "msg-second-stamp-07").replace(fbn, "HADI_FEEDBACK_J-2.md")
        W("u/HADI_FEEDBACK_J-2.md", fbtext("d"*64, 80, 82, "STAMP", "msg-second-stamp-07"))
        W("u/STAMPS.md", hdr + row + row2)
        run(["pdf-row", "--stamps", st, "--sha", "d"*64, "--stage", "80", "--base-rev", stamped, "--feedback", "HADI_FEEDBACK_J-2.md"], 1)
        W("u/STAMPS.md", hdr + row + row.replace(ref, "msg-rejudge-000008").replace(fbn, "HADI_FEEDBACK_J-2.md"))
        W("u/HADI_FEEDBACK_J-2.md", fbtext(S, 80, 82, "STAMP", "msg-rejudge-000008"))
        run(["pdf-row", "--stamps", st, "--sha", S, "--stage", "80", "--base-rev", stamped, "--feedback", "HADI_FEEDBACK_J-2.md"], 1)
        W("u/STAMPS-packet.md", hdr + f"| {S} | 80 | 70 | REJECT | msg-prior-reject-9 | HADI_FEEDBACK_J-1.md | 2026-12-15 10:00 |\n")
        pk9 = W("u/HADI_PACKET_J-9.md", f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\n")
        run(["packet", "--file", pk9, "--kind", "pdf", "--sha", S, "--max-questions", "1",
             "--stage", "80", "--score-file", sc81, "--stamps", pst], 1)  # prior same-sha REJECT hidden
        # shared-copy
        W("shared/approved/MANIFEST.md", "# MANIFEST\n"); W("shared/CHANGELOG.md", "# log\n")
        W("u/STAMPS.md", hdr + row + row.replace("| 80 | 82 | STAMP", "| 100 | 100 | FINAL").replace(ref, "msg-final-00000002").replace(fbn, "HADI_FEEDBACK_PDF-FINAL100-u-001.md"))
        b2 = commit("pre-final")
        dest = os.path.join(T, "shared/approved/unit-x.pdf"); shutil.copy(pdf, dest)
        W("shared/approved/MANIFEST.md", f"# MANIFEST\n{S}  unit-x.pdf  8 bytes\n")
        W("shared/CHANGELOG.md", f"# log\n- unit-x.pdf added, sha {S[:12]}, Hadi msg-final-00000002\n")
        sc = ["shared-copy", "--src", pdf, "--dest", dest, "--manifest", os.path.join(T, "shared/approved/MANIFEST.md"),
              "--changelog", os.path.join(T, "shared/CHANGELOG.md"), "--sha", S, "--base-rev", b2, "--stamps", st]
        run(sc, 0)
        W("shared/approved/MANIFEST.md", f"# MANIFEST\n{S}  unit-x.pdf  999999999 bytes\n"); run(sc, 1)  # r7: MANIFEST bytes unchecked
        W("shared/approved/MANIFEST.md", f"# MANIFEST\n{S}  unit-x.pdf  8 bytes\n")
        W("shared/CHANGELOG.md", "# log\n- unit-x.pdf added\n"); run(sc, 1)           # planted: old/undistinguished changelog line
        W("shared/CHANGELOG.md", f"# log\n- unit-x.pdf added, sha {S[:12]}, Hadi msg-final-00000002\n")
        open(dest, "a").write("x"); run(sc, 1); shutil.copy(pdf, dest)                 # not byte-identical
        commit("final"); b3 = sh("rev-parse", "HEAD"); run(sc[:-4] + ["--base-rev", b3, "--stamps", st], 1)  # overwrite refused
        # unit approval
        G1 = "c" * 40
        uf = W("j/unit.json", {"unit": {"id": "u", "scenes": []}}); ub = commit("unit base")
        ufn = "HADI_FEEDBACK_UNIT-STAMP80-u-001.md"
        W("j/" + ufn, fbtext(G1, 80, 84, "STAMP", ref))
        ent = {"sha": G1, "stage": 80, "score": 84, "verdict": "STAMP", "hadi_ref": ref, "feedback": ufn, "at": "2026-12-15 09:30"}
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        ua = ["unit-approval", "--unit-file", uf, "--sha", G1, "--stage", "80", "--base-rev", ub, "--feedback", ufn]
        run(ua, 0)
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 80, "sha": "abc123", "score": 12, "hadi_ref": "x", "log": [dict(ent, sha="abc123", score=12, hadi_ref="x")]}}})
        run(ua[:4] + ["abc123"] + ua[5:], 1)                                             # planted UNIT-STAMP80 d1-d3
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 80, "sha": G1, "hadi_ref": ref, "log": [dict(ent)]}}})
        run(ua, 1)                                                                       # no score field
        W("j/unit.json", {"unit": {"id": "u", "scenes": [1], "approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        run(ua, 1)                                                                       # change outside /unit/approval
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 100.0, "sha": G1, "score": 100, "hadi_ref": ref, "locked": 1,
                          "log": [dict(ent, stage=100, score=100, verdict="FINAL")]}}})
        run(ua[:6] + ["100"] + ua[7:], 1)                                                # planted UNIT-FINAL100 d1/d3: 100.0, locked 1, no base 80
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        W("j/" + ufn, fbtext(G1, 80, 84, "STAMP", ref)); ub2 = commit("stamped 80")
        ref2 = "msg-final-unit-0003"; ufn2 = "HADI_FEEDBACK_UNIT-FINAL100-u-001.md"; G2 = "d" * 40
        W("j/" + ufn2, fbtext(G2, 100, 100, "FINAL", ref2))
        e2 = {"sha": G2, "stage": 100, "score": 100, "verdict": "FINAL", "hadi_ref": ref2, "feedback": ufn2, "at": "2026-12-15 10:30"}
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 100, "sha": G2, "score": 100, "hadi_ref": ref2, "locked": True, "log": [ent, e2]}}})
        uf100 = ["unit-approval", "--unit-file", uf, "--sha", G2, "--stage", "100", "--base-rev", ub2, "--feedback", ufn2]
        run(uf100, 0)
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 100, "sha": G2, "score": 100, "hadi_ref": ref2, "locked": 1, "log": [ent, e2]}}})
        run(uf100, 1)                                                                    # locked 1
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 100, "sha": G2, "score": 100, "locked": True, "log": [ent, dict(e2, hadi_ref=" ")]}}})
        run(uf100, 1)                                                                    # no hadi_ref
        # ready-unit
        scf = W(f"j/json_score_{G1}.md", "score: 84\n")
        W("j/prev.json", {"unit": {"approval": {"stage": 80}}}); W("j/unit.json", {"unit": {"id": "u", "scenes": []}})
        ru = ["ready-unit", "--unit-file", uf, "--sha", G1, "--stage", "80", "--score-file", scf, "--prev-unit-file", os.path.join(T, "j/prev.json")]
        run(ru, 0)
        W(f"j/json_score_{G1}.md", "score: 72\n"); run(ru, 1)                            # below 80
        W(f"j/json_score_{G1}.md", "score: 84\n"); W("j/prev.json", {"unit": {"approval": {"stage": "80"}}}); run(ru, 1)  # prev unstamped/string
        W("j/prev.json", {"unit": {"approval": {"stage": 80}}})
        W("j/unit.json", {"unit": {"approval": {"stage": 100}}}); run(ru, 1)             # already 100
        # UNIT-FINAL100 r3 d2 planted: stage 100 must read prev-unit-file
        W(f"j/json_score_{G1}.md", "score: 99\n"); W("j/unit.json", {"unit": {"approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        ru100 = ["ready-unit", "--unit-file", uf, "--sha", G1, "--stage", "100", "--score-file", scf]
        run(ru100, 1)                                                                     # no prev flag at 100
        W("j/prev.json", {"unit": {"approval": {"stage": 0}}})
        run(ru100 + ["--prev-unit-file", os.path.join(T, "j/prev.json")], 1)              # prev unstamped
        W("j/prev.json", {"unit": {"approval": {"stage": 80}}})
        run(ru100 + ["--prev-unit-file", os.path.join(T, "j/prev.json")], 1)              # prev only 80 at lock gate (r4)
        W("j/prev.json", {"unit": {"approval": {"stage": 100, "locked": False, "score": 3, "hadi_ref": "banana", "sha": G1, "log": []}}})
        run(ru100 + ["--prev-unit-file", os.path.join(T, "j/prev.json")], 1)              # r5 prev locked false/empty log
        _pe = {"sha": G1, "stage": 100, "score": 100, "verdict": "FINAL", "hadi_ref": ref2,
               "feedback": ufn2, "at": "2026-12-15 10:30"}
        W("j/prev.json", {"unit": {"approval": {"stage": 100, "locked": True, "score": 100,
            "hadi_ref": ref2, "sha": G1, "log": [_pe]}}})
        run(ru100 + ["--prev-unit-file", os.path.join(T, "j/prev.json")], 0)
        W("j/unit.json", {"unit": {"approval": {"stage": 80, "log": []}}})
        run(ru100 + ["--prev-unit-file", os.path.join(T, "j/prev.json")], 1)              # r5 own empty log
        W("j/unit.json", {"unit": {"approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        # UNIT-STAMP80/FINAL100 r3 d5 planted: note deadbeef/999 vs log entry
        W("j/unit.json", {"unit": {"approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        note = W("j/submit.md", f"instance: I-1\nverdict: STAMP\nsha: deadbeef\nscore: 999\nresult: unit stamped and sealed ok\n")
        run(["unit-note", "--file", note, "--instance", "I-1", "--unit-file", uf, "--sha", G1, "--stage", "80"], 1)
        W("j/submit.md", f"instance: I-1\nverdict: STAMP\nsha: {G1}\nscore: 84\nresult: unit stamped and sealed ok\n")
        run(["unit-note", "--file", note, "--instance", "I-1", "--unit-file", uf, "--sha", G1, "--stage", "80"], 0)
        run(["unit-note", "--file", note, "--instance", "I-1", "--unit-file", uf, "--sha", G1, "--stage", "100"], 1)  # no stage-100 entry
        # lock guard
        lb = W("j/lb.json", {"unit": {"approval": {"locked": True, "log": []}, "scenes": [1]}})
        la = W("j/la.json", {"unit": {"approval": {"locked": True, "log": []}, "scenes": [2]}})
        run(["lock-guard", lb, la], 1)
        W("j/la.json", {"unit": {"approval": {"locked": True, "log": [1]}, "scenes": [1], "variants": {"a": 1}}}); run(["lock-guard", lb, la], 0)
        # variant-home (UNIT-FINAL100 v7, AB_MODEL F4)
        os.makedirs(os.path.join(T, "vh"), exist_ok=True)
        vu = W("vh/unit-06.json", {"unit": {"id": "unit-06", "beats": [{"id": "B1"}]}})
        run(["variant-home", "--unit-file", vu], 0)
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "beats": [{"id": "B1"}], "variants": [
            {"set_id": "AB-SPEC-1", "spec_ref": "spec.json@abc", "hadi_ref": "msg-12345678"}]}})
        run(["variant-home", "--unit-file", vu], 0)
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "beats": [{"id": "B1", "variants": [1]}]}})
        run(["variant-home", "--unit-file", vu], 1)  # beat-level variants: second home
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "alts": {"B": 1}}})
        run(["variant-home", "--unit-file", vu], 1)  # alts key: second home
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "variants": {"B": 1}}})
        run(["variant-home", "--unit-file", vu], 1)  # not a list of sets
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "variants": [{"set_id": "s"}]}})
        run(["variant-home", "--unit-file", vu], 1)  # set with no spec_ref/hadi_ref
        W("vh/unit-06.json", {"unit": {"beats": []}})
        run(["variant-home", "--unit-file", vu], 1)  # no unit.id
        W("vh/unit-06.json", {"unit": {"id": "unit-06", "beats": []}})
        for fork in ("unit-06-v2.json", "unit-06_alt.json", "unit-06-fork.json", "unit-06-B.json"):
            fp = W("vh/" + fork, {"x": 1}); run(["variant-home", "--unit-file", vu], 1); os.remove(fp)
        fp = W("vh/copy-of-six.json", {"unit": {"id": "unit-06"}})
        run(["variant-home", "--unit-file", vu], 1); os.remove(fp)  # same unit.id, other name
        W("vh/unit-07.json", {"unit": {"id": "unit-07"}})
        run(["variant-home", "--unit-file", vu], 0)  # neighbour unit is not a fork
        # seal:<instance_id> form: proves what the seal changed, survives later commits by other jobs
        W("j/unit.json", {"unit": {"id": "u", "scenes": [], "approval": {"stage": 80, "sha": G1, "score": 84, "hadi_ref": ref, "log": [ent]}}})
        sb = commit("pre-seal")
        ref3 = "msg-stamp-unit-0004"; ufn3 = "HADI_FEEDBACK_UNIT-STAMP80-v-002.md"; G3 = "e" * 40
        W("j/v.json", {"unit": {"id": "v", "scenes": []}}); vb = commit("v base")
        W("j/" + ufn3, fbtext(G3, 80, 88, "STAMP", ref3))
        e3 = {"sha": G3, "stage": 80, "score": 88, "verdict": "STAMP", "hadi_ref": ref3, "feedback": ufn3, "at": "2026-12-15 11:00"}
        W("j/v.json", {"unit": {"id": "v", "scenes": [], "approval": {"stage": 80, "sha": G3, "score": 88, "hadi_ref": ref3, "log": [e3]}}})
        sh("add", "-A"); sh("commit", "-q", "-m", f"J-V-1 Hadi stamp unit JSON\n\nHadi-Ref: {ref3}")
        vf = os.path.join(T, "j/v.json")
        W("j/v.json", {"unit": {"id": "v", "scenes": [9], "approval": {"stage": 80, "sha": G3, "score": 88, "hadi_ref": ref3, "log": [e3]}}})
        commit("J-OTHER-2 later scene edit")
        sv = ["unit-approval", "--unit-file", vf, "--sha", G3, "--stage", "80", "--base-rev", "seal:J-V-1", "--feedback", ufn3]
        run(sv, 0); run(["trailer", "--base-rev", "seal:J-V-1", "--file", vf], 0)
        # PDF-STAMP80 r6: trailer re-run after a later verdict row still binds own row
        e4 = dict(e3, sha="a"*40, score=90, hadi_ref="msg-later-row-0010", feedback="HADI_FEEDBACK_J-4.md")
        W("j/v.json", {"unit": {"id": "v", "scenes": [9], "approval": {"stage": 80, "sha": "a"*40, "score": 90, "hadi_ref": "msg-later-row-0010", "log": [e3, e4]}}})
        commit("J-OTHER-3 later verdict row")
        run(["trailer", "--base-rev", "seal:J-V-1", "--file", vf], 0)
        run(sv[:-1] + ["HADI_FEEDBACK_someone-else.md"], 1)                              # row names another instance's feedback
        run(["unit-approval", "--unit-file", vf, "--sha", G3, "--stage", "80", "--base-rev", "seal:J-NOPE-9", "--feedback", ufn3], 1)
        # shared-copy REJECT branch: below 100 leaves the pack untouched
        rq = "msg-final-reject-05"; W("u/STAMPS.md", open(st).read() + f"| {S} | 100 | 96 | REJECT | {rq} | {fbn} | 2026-12-15 12:00 |\n")
        b4 = commit("reject row")
        W("j/x", "x"); scr = ["shared-copy", "--src", pdf, "--dest", os.path.join(T, "shared/approved/unit-y.pdf"), "--manifest", os.path.join(T, "shared/approved/MANIFEST.md"),
               "--changelog", os.path.join(T, "shared/CHANGELOG.md"), "--sha", S, "--base-rev", b4, "--stamps", st]
        run(scr, 0)
        # r7: pre-existing pack dest tampered on REJECT refuses (bytes vs base)
        scr2 = ["shared-copy", "--src", pdf, "--dest", dest, "--manifest", os.path.join(T, "shared/approved/MANIFEST.md"),
                "--changelog", os.path.join(T, "shared/CHANGELOG.md"), "--sha", S, "--base-rev", b4, "--stamps", st]
        open(dest, "a").write("tamper"); run(scr2, 1); shutil.copy(pdf, dest); run(scr2, 0)
        W("shared/CHANGELOG.md", open(os.path.join(T, "shared/CHANGELOG.md")).read() + "- added anyway\n"); run(scr, 1)
        # PDF-FINAL100 r8 plants: strict keys, future dates, append-only
        # STAMPS, minted pack name + exact affirmative lines, note/trailer.
        fb8 = os.path.join(T, "u/" + fbn)
        for extra in ("Score: 3\nVerdict: REJECT\n", "  score: 3\n", "approved: false\n"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace("---\n", extra + "---\n"))
            run(["feedback", "--file", fb8], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace("2026-12-15 09:12", "2999-01-01 00:00"))
        run(["feedback", "--file", fb8], 1)  # future received_at
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref)); run(["feedback", "--file", fb8], 0)
        W("u/STAMPS-packet.md", hdr); W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        pkbase = f"sha: {S}\nlast_seen_sha: none\nscore: 81\nvoice_note: voice/x.mp3\nlink: unit.pdf\n- [S:V7] grid fixed\nQ: colours ok?\n"
        W("u/HADI_PACKET.md", pkbase); run(pargs, 0)
        for extra in ("Score: 3\nVerdict: REJECT\nSha: banana\n", "  score: 3\n",
                      "verdict: REJECT\n", "approved: false\n",
                      "q: extra?\n", " Q: extra?\n", "Q:extra?\n"):
            W("u/HADI_PACKET.md", pkbase + extra); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase + "  - [S:none] indented extra\n")
        run(pargs + ["--expect-change-lines", "1"], 1)  # indented change counts
        W("u/HADI_PACKET.md", pkbase)
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\nScore: 3\nSha: banana\n")
        run(pargs, 1)  # capitalised score-file keys
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n"); run(pargs, 0)
        finrow = row.replace("| 80 | 82 | STAMP", "| 100 | 100 | FINAL").replace(ref, "msg-final-00000002").replace(fbn, "HADI_FEEDBACK_PDF-FINAL100-u-001.md")
        W("v/STAMPS.md", hdr + row); W("v/HADI_FEEDBACK_PDF-FINAL100-u-001.md", fbtext(S, 100, 100, "FINAL", "msg-final-00000002"))
        W("v/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        vb = commit("v base"); vst = os.path.join(T, "v/STAMPS.md")
        vrow = ["pdf-row", "--stamps", vst, "--sha", S, "--stage", "100", "--base-rev", vb,
                "--feedback", "HADI_FEEDBACK_PDF-FINAL100-u-001.md"]
        W("v/STAMPS.md", hdr + row + finrow); run(vrow, 0)
        W("v/STAMPS.md", hdr + row + finrow.replace("2026-12-15 09:12", "2999-01-01 00:00")); run(vrow, 1)
        W("v/STAMPS.md", hdr.replace("# STAMPS\n", "# STAMPS\nFINAL approved banana\n") + row + finrow); run(vrow, 1)
        W("v/STAMPS.md", "# STAMPS\n\n" + row + finrow); run(vrow, 1)  # header deleted
        W("v/STAMPS.md", hdr + row + finrow)
        W("shared2/MANIFEST.md", "# MANIFEST\n"); W("shared2/CHANGELOG.md", "# log\n")
        sb2 = commit("pre shared2")
        dest7 = os.path.join(T, "shared2/unit-07.pdf"); shutil.copy(pdf, dest7)
        man7 = f"# MANIFEST\n{S}  unit-07.pdf  8  final approved\n"
        cl7 = f"# log\n- unit-07.pdf added, sha {S[:12]}, Hadi msg-final-00000002\n"
        W("shared2/MANIFEST.md", man7); W("shared2/CHANGELOG.md", cl7)
        sc7 = ["shared-copy", "--src", pdf, "--dest", dest7, "--manifest", os.path.join(T, "shared2/MANIFEST.md"),
               "--changelog", os.path.join(T, "shared2/CHANGELOG.md"), "--sha", S, "--base-rev", sb2,
               "--stamps", vst, "--pack-file-name", "unit-07.pdf"]
        run(sc7, 0)
        dest99 = os.path.join(T, "shared2/unit-99.pdf"); shutil.copy(pdf, dest99)
        W("shared2/MANIFEST.md", man7.replace("unit-07", "unit-99"))
        W("shared2/CHANGELOG.md", cl7.replace("unit-07", "unit-99"))
        run(sc7[:4] + [dest99] + sc7[5:], 1)  # wrong-unit pack name
        W("shared2/MANIFEST.md", man7.replace("final approved", "FAILED banana not approved"))
        W("shared2/CHANGELOG.md", cl7); run(sc7, 1)
        W("shared2/MANIFEST.md", man7)
        W("shared2/CHANGELOG.md", f"# log\n- unit-07.pdf NOT published, do not use, sha {S[:12]}, Hadi msg-final-00000002\n")
        run(sc7, 1)
        W("shared2/CHANGELOG.md", cl7); run(sc7, 0)
        # note: FAILED result + capitalised/indented bound keys (st = u STAMPS,
        # stage-80 STAMP 82 row for S)
        note8 = f"instance: J-1\nverdict: STAMP\nsha: {S}\nscore: 82\npack: unit-07.pdf\nresult: STAMP stamped ok now\n"
        pn8 = ["pdf-note", "--file", pn, "--instance", "J-1", "--stamps", st, "--sha", S,
               "--stage", "80", "--pack-file-name", "unit-07.pdf"]
        W("u/pdf-note.md", note8); run(pn8, 0)
        for extra in ("Verdict: REJECT\n", "  verdict: REJECT\n", "Score: 3\n",
                      "Pack: banana\n", "Result: FAILED nothing published\n"):
            W("u/pdf-note.md", note8 + extra); run(pn8, 1)
        W("u/pdf-note.md", note8.replace("result: STAMP stamped ok now",
                                        "result: STAMP but FAILED nothing was published"))
        run(pn8, 1)
        # trailer: lowercase + indented extra Hadi-Ref lines
        W("w/STAMPS.md", hdr + row); wb = sh("rev-parse", "HEAD")
        sh("add", "-A"); sh("commit", "-q", "-m",
           f"w stamp\n\nHadi-Ref: {ref}\nhadi-ref: banana123456\n  Hadi-Ref: potato123456")
        run(["trailer", "--base-rev", wb, "--file", os.path.join(T, "w/STAMPS.md")], 1)
        # PDF-STAMP80 r7 plants: real standard tags only, indented
        # untagged feedback item, body bound-key line, received_at bound
        # to row at, future row, ready-pdf strict JSON.
        for bad_item in ("- [S:BANANA1] x", "- [S:Z9] x", "  - untagged item"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref,
                                 items=("- [S:V2] tagged", bad_item)))
            run(["feedback", "--file", fb8], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref) + "Score: 1\nbanana: split\n")
        run(["feedback", "--file", fb8], 1)  # body bound/unknown keys
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref)); run(["feedback", "--file", fb8], 0)
        W("u/HADI_PACKET.md", pkbase.replace("[S:V7]", "[S:BANANA1]")); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase.replace("[S:V7]", "[S:Z9]")); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase + "  - untagged change\n"); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase + "- Q: extra?\n"); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase); run(pargs, 0)
        W("w/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        wrow = ["pdf-row", "--stamps", os.path.join(T, "w/STAMPS.md"), "--sha", S,
                "--stage", "80", "--base-rev", wb, "--feedback", fbn]
        W("w/STAMPS.md", hdr + row); run(wrow, 0)
        W("w/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace(
            "2026-12-15 09:12", "2020-01-01 00:00"))
        run(wrow, 1)  # received_at != row at
        W("w/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        W("w/STAMPS.md", hdr + row.replace("2026-12-15 09:12", "2099-01-01 00:00"))
        run(wrow, 1)  # future row date
        W("w/STAMPS.md", hdr + row); run(wrow, 0)
        rp7 = ["ready-pdf", "--pdf", pdf, "--sha", S, "--stage", "80",
               "--stamps", empty_prev, "--score-json", "-", "--prev-stamps", pv]
        run(rp7, 0, good_score)
        for bad_json in ('{"fresh": "FAIL", "fresh": "PASS", "fresh_same_pdf": true, "raw": 81.4}',
                         '{"fresh": "PASS", "fresh_same_pdf": true, "raw": 3, "raw": 81.4}',
                         '{"fresh": "PASS", "fresh_same_pdf": true, "raw": Infinity}',
                         '{"fresh": "PASS", "fresh_same_pdf": true, "raw": NaN}',
                         '{"fresh": "PASS", "fresh_same_pdf": true, "raw": 1e999}',
                         '{"fresh": "PASS", "fresh_same_pdf": true, "raw": true}'):
            run(rp7, 1, bad_json)
        # UNIT-FINAL100 r5 plants: variant duplicates, evil link, invented
        # tags, zero notes, bound feedback/note, duplicate JSON, type diff
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        for extra in ("## sha: banana\n", "**score:** 3\n", "| score | 3 |\n",
                      "- [ ] score: 3\n", "score=3\n", "banana: x\n",
                      "## Q: extra?\n", "| Q | extra? |\n", "- [ ] Q: extra?\n"):
            W("u/HADI_PACKET.md", pkbase + extra); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase.replace("- [S:V7] grid fixed", "- [S:BANANA999] grid fixed"))
        run(pargs + ["--standards-ids", "V7,V2"], 1)  # invented standard tag
        W("u/HADI_PACKET.md", pkbase.replace("- [S:V7] grid fixed", "- [S:none] no applied notes this round"))
        run(pargs + ["--expect-change-lines", "0"], 0)  # zero-notes shape
        W("u/HADI_PACKET.md", pkbase)
        run(pargs + ["--expect-change-lines", "0"], 1)  # change line at expect 0
        _lu = "https://github.com/x/y/blob/live/player"
        W("u/HADI_PACKET.md", pkbase.replace("link: unit.pdf", f"link: {_lu}"))
        run(pargs + ["--live-url", _lu], 0)
        W("u/HADI_PACKET.md", pkbase.replace("link: unit.pdf", f"link: https://evil.example.com/{S[:12]}"))
        run(pargs + ["--live-url", _lu], 1)  # evil host sha12
        W("u/HADI_PACKET.md", pkbase.replace("link: unit.pdf", "live_ref: banana\nlink: https://evil.example.com/banana"))
        run(pargs + ["--live-url", _lu], 1)  # self-asserted live_ref
        W("u/HADI_PACKET.md", pkbase); run(pargs, 0)
        for extra in ("## sha: banana\n", "**verdict:** REJECT\n", "Verdict: REJECT\n",
                      "verdict=REJECT\n", "banana: x\n"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace("---\n", extra + "---\n"))
            run(["feedback", "--file", fb8], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref) + "  untagged item here\n- [ ] checkbox item\n")
        run(["feedback", "--file", fb8], 1)  # indented/checkbox items
        W("u/" + fbn, fbtext("banana", 100, 100, "FINAL", ref))
        run(["feedback", "--file", fb8, "--kind", "unit", "--sha", G1, "--stage", "100"], 1)  # sha banana bound
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref)); run(["feedback", "--file", fb8], 0)
        # unit-note strict bound result
        W("j/unit.json", {"unit": {"approval": {"stage": 100, "sha": G2, "score": 100, "hadi_ref": ref2,
            "locked": True, "log": [ent, e2]}}})
        _note = f"instance: I-1\nverdict: FINAL\nsha: {G2}\nscore: 100\nresult: FINAL unit locked and sealed\n"
        W("j/submit.md", _note)
        _un = ["unit-note", "--file", note, "--instance", "I-1", "--unit-file", uf,
               "--sha", G2, "--stage", "100", "--strict-note"]
        run(_un, 0)
        for _bad in (_note.replace("result: FINAL unit locked and sealed", "result: FAILED lock never happened"),
                     _note.replace("result: FINAL unit locked and sealed", "result: REJECTED not locked not done"),
                     _note.replace("result: FINAL unit locked and sealed", "result: banana orange grape"),
                     _note + "## verdict: REJECT\n", _note + "| score | 3 |\n",
                     _note + "- [ ] verdict: REJECT\n", _note + "banana: x\n", _note + "status: FAILED\n"):
            W("j/submit.md", _bad); run(_un, 1)
        # duplicate JSON + type-sensitive diff outside approval
        W("j/unit.json", '{"unit":{"flag":1,"approval":{"stage":80,"stage":100}}}')
        run(["unit-approval", "--unit-file", uf, "--sha", G2, "--stage", "100",
             "--base-rev", ub2, "--feedback", ufn2], 1)
        assert _diff_paths({"flag": 1}, {"flag": True}) and _diff_paths({"n": 100}, {"n": 100.0}); ok[0] += 1

        # PDF-FINAL100 r9 plants: unicode/markdown variant keys,
        # questions and change lines, invented standard tags,
        # appended STAMPS prose, backdated row, contradictory
        # MANIFEST descriptions, duplicated old lines, variant
        # trailer/note lines, negated results. Honest forms pass.
        W("u/HADI_PACKET.md", pkbase); W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        run(pargs, 0)
        for extra in ("\u200bScore: 3\n", "\ufeffVerdict: REJECT\n",
                      "Score\uff1a 3\n", "# Score 3\n", "| score: 3 |\n",
                      "*Score: 3*\n", "[Score: 3](https://x.example)\n",
                      "[Score](https://x.example): 3\n",
                      "{score: 3, verdict: REJECT}\n", "{approved: true}\n",
                      "<b>Score:</b> 3\n", "<span>verdict: REJECT</span>\n",
                      "# Q extra?\n", "*Q: extra?*\n", "Q\uff1aextra?\n",
                      "\u200bQ: extra?\n", "| Q | extra? |\n",
                      "{q: extra?}\n", "[Q: extra?](https://x.example)\n"):
            W("u/HADI_PACKET.md", pkbase + extra); run(pargs, 1)
        for extra in ("* [S:V7] extra\n", "+ [S:none] extra\n",
                      "1. [S:V7] extra\n"):
            W("u/HADI_PACKET.md", pkbase + extra)
            run(pargs + ["--expect-change-lines", "1"], 1)
        for tag in ("V99", "T0"):
            W("u/HADI_PACKET.md", pkbase.replace("[S:V7]", f"[S:{tag}]"))
            run(pargs + ["--standards-ids", "V7,V2"], 1)  # invented tag, bound ids
        W("u/HADI_PACKET.md", pkbase); run(pargs + ["--standards-ids", "V7,V2"], 0)
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n# Score 3\n")
        run(pargs, 1)  # heading score line in the pinned score file
        W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n"); run(pargs, 0)
        for extra in ("\u200bVerdict: REJECT\n", "Verdict\uff1a REJECT\n",
                      "# Verdict REJECT\n", "| verdict: REJECT |\n",
                      "*Verdict: REJECT*\n", "{verdict: REJECT}\n",
                      "[Verdict: REJECT](https://x.example)\n"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace("---\n", extra + "---\n"))
            run(["feedback", "--file", fb8], 1)
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref) + extra)
            run(["feedback", "--file", fb8], 1)  # same forms in the body
        for bad_item in ("* untagged extra", "+ [S:V99] invented tag",
                         "1. [S:V2] numbered extra"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref,
                                 items=("- [S:V2] tagged", bad_item)))
            run(["feedback", "--file", fb8], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref, items=("- [S:V99] invented",)))
        run(["feedback", "--file", fb8, "--standards-ids", "V2,V7"], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        run(["feedback", "--file", fb8, "--standards-ids", "V2,V7"], 0)
        W("v/STAMPS.md", hdr + row + finrow); run(vrow, 0)
        for prose in ("verdict: REJECT\nscore: 3\n", "# Verdict REJECT\n"):
            W("v/STAMPS.md", hdr + row + finrow + prose); run(vrow, 1)
        W("v/HADI_FEEDBACK_PDF-FINAL100-u-001.md",
          fbtext(S, 100, 100, "FINAL", "msg-final-00000002").replace(
              "2026-12-15 09:12", "2020-01-01 00:00"))
        W("v/STAMPS.md", hdr + row + finrow.replace("2026-12-15 09:12", "2020-01-01 00:00"))
        run(vrow, 1)  # FINAL row backdated before the stamp-80 row
        W("v/HADI_FEEDBACK_PDF-FINAL100-u-001.md",
          fbtext(S, 100, 100, "FINAL", "msg-final-00000002"))
        W("v/STAMPS.md", hdr + row + finrow); run(vrow, 0)
        for desc in ("REJECT score 3", "approval revoked void", "non-approved",
                     "superseded", "verdict FINAL pack unit-99.pdf sha abcdef012345"):
            W("shared2/MANIFEST.md", man7.replace("final approved", desc))
            W("shared2/CHANGELOG.md", cl7); run(sc7, 1)
        W("shared2/MANIFEST.md", man7 + "# MANIFEST\n"); run(sc7, 1)  # dup old line
        W("shared2/MANIFEST.md", man7); W("shared2/CHANGELOG.md", cl7 + "# log\n")
        run(sc7, 1)  # duplicated old changelog line
        W("shared2/CHANGELOG.md", cl7); run(sc7, 0)
        W("u/pdf-note.md", note8); run(pn8, 0)
        for extra in ("\u200bverdict: REJECT\n", "\ufeffverdict: REJECT\n",
                      "[verdict: REJECT](https://x.example)\n",
                      "status: FAILED\n", "lifecycle: FAILED\n"):
            W("u/pdf-note.md", note8 + extra); run(pn8, 1)
        for res in ("STAMP never published pack withdrawn",
                    "STAMP not published nothing added",
                    "STAMP rejected and withdrawn completely"):
            W("u/pdf-note.md", note8.replace("result: STAMP stamped ok now",
                                             f"result: {res}"))
            run(pn8, 1)
        W("u/pdf-note.md", note8); run(pn8, 0)
        for variant in ("\u200bHadi-Ref: banana123456", "\ufeffHadi-Ref: banana123456",
                        "Hadi-Ref\uff1a banana123456", "## Hadi-Ref: banana123456",
                        "**Hadi-Ref:** banana123456", "| Hadi-Ref | banana123456 |",
                        "- [ ] Hadi-Ref: banana123456", "{hadi_ref: banana123456}",
                        "[Hadi-Ref: banana123456](https://x.example)",
                        "*Hadi-Ref: banana123456*", "`Hadi-Ref: banana123456`"):
            sh("commit", "-q", "--amend", "--cleanup=verbatim", "-m",
               f"w stamp\n\nHadi-Ref: {ref}\n{variant}")
            run(["trailer", "--base-rev", wb, "--file",
                 os.path.join(T, "w/STAMPS.md")], 1)
        sh("commit", "-q", "--amend", "--cleanup=verbatim", "-m",
           f"w stamp\n\nHadi-Ref: {ref}")
        run(["trailer", "--base-rev", wb, "--file",
             os.path.join(T, "w/STAMPS.md")], 0)
        # PDF-STAMP80 r9 plants (prior r8 lines 1-3): link/html/
        # zero-width/fullwidth/explicit-YAML/prose keys, ordered/
        # blockquote/prose change+item lines, pdf live_ref, extra
        # note keys, appended STAMPS content, zero-width trailer.
        W("u/HADI_PACKET.md", pkbase); W(f"u/pdf_score_{S}.md", f"sha: {S}\nscore: 81\n")
        run(pargs, 0)
        for extra in ("[score](url): 1\n", "<b>score</b>: 1\n",
                      "sco\u200bre: 1\n", "score\uff1a 1\n",
                      "? score: 1\n", "? score\n: 1\n",
                      "live_ref: banana\n", "verdict REJECT score 1\n",
                      "[Q](url): extra?\n", "<b>Q</b>: extra?\n",
                      "Q\uff1a extra?\n", "q\u200b: extra?\n",
                      "1. untagged change\n", "> untagged change\n",
                      "untagged change in prose\n",
                      "-[S:BANANA1] change\n"):
            W("u/HADI_PACKET.md", pkbase + extra); run(pargs, 1)
        W("u/HADI_PACKET.md", pkbase); run(pargs, 0)
        for extra in ("[verdict](url): REJECT\n", "<b>verdict</b>: REJECT\n",
                      "ver\u200bdict: REJECT\n", "verdict\uff1a REJECT\n",
                      "? verdict: REJECT\n"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref).replace("---\n", extra + "---\n"))
            run(["feedback", "--file", fb8], 1)
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref) + extra)
            run(["feedback", "--file", fb8], 1)
        for extra in ("1. untagged item\n", "> - untagged item\n",
                      "untagged item in prose\n",
                      "this FAILED completely and was rejected\n"):
            W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref) + extra)
            run(["feedback", "--file", fb8], 1)
        W("u/" + fbn, fbtext(S, 80, 82, "STAMP", ref))
        run(["feedback", "--file", fb8], 0)
        W("u/pdf-note.md", note8); run(pn8, 0)
        for extra in ("[verdict](url): REJECT\n", "<b>verdict</b>: REJECT\n",
                      "ver\u200bdict: REJECT\n", "winner: banana\n",
                      "approved: maker\n"):
            W("u/pdf-note.md", note8 + extra); run(pn8, 1)
        W("u/pdf-note.md", note8); run(pn8, 0)
        for extra in (f"> | {'c'*64} | 80 | 1 | REJECT | msg-wrong-9999 | HADI_FEEDBACK_x.md | 2026-12-15 10:00 |\n",
                      "FINAL verdict banana score 1 rejected\n",
                      "**" + row.strip() + "**\n"):
            W("w/STAMPS.md", hdr + row + extra); run(wrow, 1)
        W("w/STAMPS.md", hdr + row); run(wrow, 0)
        sh("commit", "-q", "--amend", "--cleanup=verbatim", "-m",
           f"w stamp\n\nHadi-Ref: {ref}\nHadi\u200b-Ref: msg-wrong-9999")
        run(["trailer", "--base-rev", wb, "--file",
             os.path.join(T, "w/STAMPS.md")], 1)
        sh("commit", "-q", "--amend", "--cleanup=verbatim", "-m",
           f"w stamp\n\nHadi-Ref: {ref}")
        run(["trailer", "--base-rev", wb, "--file",
             os.path.join(T, "w/STAMPS.md")], 0)
        print(f"stamp_check selftest PASS ({ok[0]} cases: planted bad refused, good passed)")
        return 0
    finally:
        shutil.rmtree(T, ignore_errors=True)


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(prog="stamp_check.py")
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("ready-pdf"); x.add_argument("--pdf", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True); x.add_argument("--stamps", required=True)
    x.add_argument("--score-json", required=True); x.add_argument("--prev-stamps"); x.add_argument("--first-unit", action="store_true")
    x.add_argument("--description"); x.add_argument("--verdict")
    x = s.add_parser("ready-unit"); x.add_argument("--unit-file", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True); x.add_argument("--score-file", required=True)
    x.add_argument("--prev-unit-file"); x.add_argument("--first-unit", action="store_true"); x.add_argument("--live-ref")
    x = s.add_parser("pdf-row"); x.add_argument("--stamps", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True); x.add_argument("--base-rev", required=True)
    x.add_argument("--feedback", required=True)
    x = s.add_parser("unit-approval"); x.add_argument("--unit-file", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True); x.add_argument("--base-rev", required=True); x.add_argument("--live-ref")
    x.add_argument("--feedback", required=True); x.add_argument("--score-file")
    x = s.add_parser("feedback"); x.add_argument("--file", required=True); x.add_argument("--sha")
    x.add_argument("--stage", type=int, choices=[80, 100]); x.add_argument("--kind", choices=["pdf", "unit"])
    x.add_argument("--standards-ids")
    x = s.add_parser("packet"); x.add_argument("--file", required=True); x.add_argument("--kind", choices=["pdf", "unit"], required=True)
    x.add_argument("--sha", required=True); x.add_argument("--max-questions", type=int, required=True)
    x.add_argument("--stage", type=int, choices=[80, 100]); x.add_argument("--score-file")
    x.add_argument("--stamps"); x.add_argument("--last-seen-sha")
    x.add_argument("--expect-change-lines", type=int); x.add_argument("--live-url"); x.add_argument("--standards-ids")
    x.add_argument("--description")
    x = s.add_parser("unit-note"); x.add_argument("--file", required=True); x.add_argument("--instance", required=True)
    x.add_argument("--unit-file", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True); x.add_argument("--strict-note", action="store_true")
    x = s.add_parser("pdf-note"); x.add_argument("--file", required=True); x.add_argument("--instance", required=True)
    x.add_argument("--stamps", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--stage", type=int, choices=[80, 100], required=True)
    x.add_argument("--pack-file-name")
    x = s.add_parser("trailer"); x.add_argument("--base-rev", required=True); x.add_argument("--file", required=True)
    x = s.add_parser("shared-copy")
    for k in ("--src", "--dest", "--manifest", "--changelog", "--sha", "--base-rev", "--stamps"):
        x.add_argument(k, required=True)
    x.add_argument("--pack-file-name")
    x = s.add_parser("variant-home"); x.add_argument("--unit-file", required=True)
    x = s.add_parser("lock-guard"); x.add_argument("before"); x.add_argument("after")
    x.add_argument("--allow", nargs="*", default=["/unit/approval/log", "/unit/variants"])
    try:
        a = p.parse_args(argv)
    except SystemExit:
        return 2
    try:
        if a.cmd == "ready-pdf": return cmd_ready_pdf(a)
        if a.cmd == "ready-unit": return cmd_ready_unit(a)
        if a.cmd == "pdf-row": return cmd_pdf_row(a)
        if a.cmd == "unit-approval": return cmd_unit_approval(a)
        if a.cmd == "feedback": return cmd_feedback(a.file, None, a.kind, a.sha, a.stage, set(a.standards_ids.split(",")) if a.standards_ids else None)
        if a.cmd == "packet": return cmd_packet(a.file, a.kind, a.sha, a.max_questions, a.stage, a.score_file, a.stamps, a.last_seen_sha, a.expect_change_lines, a.live_url, set(a.standards_ids.split(",")) if a.standards_ids else None, a.description)
        if a.cmd == "unit-note": return cmd_unit_note(a.file, a.instance, a.unit_file, a.sha, a.stage, a.strict_note)
        if a.cmd == "pdf-note": return cmd_pdf_note(a.file, a.instance, a.stamps, a.sha, a.stage, a.pack_file_name)
        if a.cmd == "trailer": return cmd_trailer(a)
        if a.cmd == "shared-copy": return cmd_shared_copy(a)
        if a.cmd == "lock-guard": return cmd_lock_guard(a.before, a.after, a.allow)
        if a.cmd == "variant-home": return cmd_variant_home(a.unit_file)
    except Finding as e:
        print(f"FINDING {e}")
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"UNREADABLE {e}")
        return 2
    except SystemExit as e:
        print(str(e))
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
