#!/usr/bin/env python3
"""pin_pairs.py -- ONE shared embedded resolve-pin pair table (A-1269, n-3112).

REG14 root cause was two half-gates: clone_mint re-pinned only a *_sha whose
stem is itself a fill key (segments_sha, stem `segments`, fill key
`panel_list`, was never re-pinned on clone), and mint_critique C1e
value-checked only 64-hex pins (segments_sha is a 40-hex git oid on
PDF-SEG-DRAFT, so the stale U11 pin audited clean against a U13 panel_list).
Both consumers now read this table, so the pair list cannot drift between
minter and critic again:

  * clone_mint.repin_pins   -- re-hash every pair present in the fill
  * mint_critique C1e       -- value-check every pair against its file
  * mint_critique C54       -- pair wholeness/shape for the same pairs

PIN_PAIRS entries are (path_key, sha_key, form). form is "sha256" for pairs
that are 64-hex on every type, else "type": the form the type's own
deliverable checks compare (git hash-object 40-hex on e.g. PDF-SEG-DRAFT
panel_list/segments_sha, sha256 64-hex on PDF-FRESH-CHECK for the same
pair), resolved by pin_hash_form from the type file, never assumed.
"""
import glob, hashlib, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))           # .../polish/plans

PIN_PAIRS = (
    ("video_json", "video_json_sha", "type"),
    ("transcript", "transcript_sha", "type"),
    ("panel_list", "segments_sha", "type"),
    ("panel_map", "panel_map_sha", "type"),
    ("assemble_record", "assemble_record_sha", "type"),
    ("standards_file", "standards_sha", "type"),
    ("composition_ref", "composition_ref_sha", "type"),
    ("before_file", "before_sha", "type"),
    ("pdf", "sha", "sha256"),
    ("pdf_file", "pdf_sha256", "sha256"),
)

_PIN_FORM_CACHE = {}
def pin_hash_form(t, pk, sk):
    """GATE4-1415 (r-1908): which hash the type's deliverable checks compare for <pk>/<sk>.
    'git' when a check runs `git hash-object <pk>` against <sk> (40-hex blob id, SEG-DRAFT/SEG-IMAGE),
    else 'sha256' (64-hex). Read from the type file, never assumed."""
    key = (t, pk, sk)
    if key not in _PIN_FORM_CACHE:
        form = "sha256"
        for p in glob.glob(os.path.join(PLANS, "job_types", "*", str(t) + ".md")):
            if "/_later/" in p or "/_reviews/" in p:
                continue
            txt = open(p, encoding="utf-8").read()
            if re.search(r"git hash-object <%s>\)? *= *<%s>" % (re.escape(pk), re.escape(sk)), txt):
                form = "git"
            elif str(sk).endswith("_sha"):
                # ENGFIX2-1528 fix 6: same rule as jobs.py mint (jobs.s256_keys) -- a *_sha the type's
                # checks do not bind through a sha256 tool is a git blob id (40 hex), never sha256 by
                # default; before, C54 demanded 64-hex where mint refused it (SEG-CONTEXT
                # transcript_sha, PANEL-IMAGE standards_sha).
                try:
                    import jobs as _jobs
                    _tfm, _ = _jobs.read(p)
                    form = "sha256" if sk in _jobs.s256_keys(_tfm) else "git"
                except (Exception, SystemExit):
                    pass   # unreadable type file: keep the sha256 default (C54 fails closed on mismatch)
            break
        _PIN_FORM_CACHE[key] = form
    return _PIN_FORM_CACHE[key]

def pair_form(t, pk, sk, form):
    """Resolved hash form ('git'|'sha256') for one PIN_PAIRS entry on type t."""
    return pin_hash_form(t, pk, sk) if form == "type" else form

def hash_pin(path, form):
    """Hash of the file at `path` in `form`; '' when unreadable."""
    try:
        if form == "git":
            return subprocess.run(["git", "hash-object", path], capture_output=True,
                                  text=True, timeout=20).stdout.strip()
        return hashlib.sha256(open(path, "rb").read()).hexdigest()
    except Exception:
        return ""

def pin_hexlen(form):
    return 40 if form == "git" else 64
