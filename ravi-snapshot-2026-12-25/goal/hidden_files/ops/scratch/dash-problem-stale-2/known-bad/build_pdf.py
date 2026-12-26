#!/usr/bin/env python3
"""Dashboard PDFs (Hadi, Dec 23 22:14: "only showing the last 10 ... the PDF and the image is getting too long").

files/dashboard/all-dashboards.pdf  = the LAST 10 dashboards, newest first, page 1 marked LATEST.
                                      Phone width, JPEG pages. A tall old dashboard (before the one-screen
                                      redesign) shows only its top screen here: headline, debt, diagnosis.
files/dashboard/archive/dashboards-YYYY-MM-DD.pdf
                                    = every dashboard of that day that is NOT in the last 10, newest first,
                                      full content split into phone-screen pages. Rebuilt only when that
                                      day's set changes (manifest in pdf-cache/manifest.json) or the file
                                      is over the size cap. Capped at 10 MB (Hadi, Dec 23 22:14): page
                                      width/quality step down a ladder until the estimate fits, so a day
                                      with hundreds of tall dashboards still fits one small file; every
                                      page kept, same order, snapshots untouched at full resolution.
Snapshots and git history are never touched. Each page is encoded once into pdf-cache/ and reused.
Test/verification snapshots listed in test-snapshots.txt are excluded from both PDFs
(the files stay in snapshots/); only real runs count toward the last 10.
Usage: python3 build_pdf.py [--out-last PATH] [--archive-dir DIR]   (paths for testing)
"""
import re, sys, json, pathlib, subprocess, tempfile, os, shutil, io
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import snapnames   # J30: time order for old/new names; same-collect reruns

Image.MAX_IMAGE_PIXELS = None
GOAL = pathlib.Path.home() / "workspace/goals/section-zero-blender-film"
OPS = GOAL / "hidden_files/ops"
SNAP = OPS / "snapshots"
SNAP2 = OPS / "snapshots-v2"          # redrawn in the current style; used when present
CACHE = OPS / "pdf-cache"
KEEP = 10
W = 1080                              # last-10 page width (phone)
SCREEN = 2400                         # one phone screen of dashboard pixels (at 1080 wide)
BAR = 80
ARCHIVE_CAP = 10_000_000              # Hadi Dec 23 22:14: dashboard PDFs stay small, under 10 MB
ARCHIVE_TARGET = 9_200_000            # estimate must land here; verified actual must be <= cap
# (page width, JPEG quality) best first; a small day keeps 720/60, a huge day steps down
ARCHIVE_LADDER = [(720, 60), (540, 50), (432, 45), (360, 40), (320, 32),
                  (288, 32), (272, 30), (256, 30), (224, 28), (192, 25)]

def arg(name, default):
    return pathlib.Path(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default

OUT = arg("--out-last", GOAL / "files/dashboard/all-dashboards.pdf")
ARCH = arg("--archive-dir", GOAL / "files/dashboard/archive")

def font(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()

def when(name):
    m = re.search(r"dash-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})", name)
    if not m:
        return name, "unknown"
    y, mo, d, hh, mm = m.groups()
    h = int(hh); ap = "AM" if h < 12 else "PM"; h12 = h % 12 or 12
    return f"{int(mo)}/{int(d)}  {h12}:{mm} {ap}", f"{y}-{mo}-{d}"

def page_pdf(img, label, width, quality, key):
    """One labelled page -> cached single-page PDF (JPEG inside). Encoded once per key."""
    CACHE.mkdir(parents=True, exist_ok=True)
    pf = CACHE / f"{key}.pdf"
    if pf.exists():
        return pf
    if img.width != width:
        img = img.resize((width, max(1, round(img.height * width / img.width))), Image.LANCZOS)
    bar = round(BAR * width / W)
    page = Image.new("RGB", (img.width, img.height + bar), (24, 24, 24))
    ImageDraw.Draw(page).text((round(26 * width / W), round(20 * width / W)), label,
                              fill=(255, 248, 225), font=font(round(30 * width / W)))
    page.paste(img, (0, bar))
    tmp = pf.with_suffix(".tmp.pdf")
    page.save(tmp, "PDF", resolution=110, quality=quality, optimize=True)
    tmp.replace(pf)
    page.close()
    return pf

def source(p):
    v2 = SNAP2 / p.name
    return v2 if v2.exists() else p

def chunks(h):
    """Split a tall image into near-equal parts no taller than one screen."""
    n = max(1, -(-h // SCREEN))
    step = -(-h // n)
    return [(i * step, min(h, (i + 1) * step)) for i in range(n)]

def unite(pages, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.pdf")
    if len(pages) == 1:
        shutil.copy(pages[0], tmp)
    else:
        subprocess.run(["pdfunite", *map(str, pages), str(tmp)], check=True)
    tmp.replace(out)

def archive_layout(ps):
    """[(path, src, [(y0, y1), ...]), ...] newest first, plus total source pixels.
    Page count/order match the old fixed-width archive exactly."""
    layout, total_px = [], 0
    for p in ps:
        src = source(p)
        with Image.open(src) as im:
            w, h = im.size
        layout.append((p, src, chunks(h)))
        total_px += w * h
    return layout, total_px

def sample_chunks(layout):
    """Up to 24 chunks spread evenly over the day, held at <=720 wide for estimates."""
    flat = [(src, a, b) for _, src, parts in layout for a, b in parts]
    step = max(1, len(flat) // 24)
    samples = []
    for src, a, b in flat[::step][:24]:
        with Image.open(src) as im:
            crop = im.convert("RGB").crop((0, a, im.width, b))
        if crop.width > 720:
            crop = crop.resize((720, max(1, round(crop.height * 720 / crop.width))), Image.LANCZOS)
        samples.append(crop)
    return samples, len(flat)

def estimate_archive(samples, nflat, total_px, width, quality):
    """Predicted archive bytes at (width, quality) from the sampled chunks.
    Validated Dec 24: predicted 66.1 MB vs actual 67.0 MB at w720 q60."""
    enc = px = 0
    for crop in samples:
        im = crop.resize((width, max(1, round(crop.height * width / crop.width))), Image.LANCZOS) \
            if crop.width != width else crop
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=quality, optimize=True)
        enc += len(buf.getvalue()); px += im.width * im.height
    scaled_px = total_px * (width / W) ** 2
    return enc / px * scaled_px + 1500 * nflat   # label bar + per-page PDF overhead

def archive_page(img, label, width, quality, key):
    """One archive page -> cached single-page PDF. Label bar stays legible at small widths."""
    CACHE.mkdir(parents=True, exist_ok=True)
    pf = CACHE / f"{key}.pdf"
    if pf.exists():
        return pf
    bar = max(40, round(BAR * width / W))
    page = Image.new("RGB", (width, img.height + bar), (24, 24, 24))
    ImageDraw.Draw(page).text((max(8, round(26 * width / W)), max(6, round(20 * width / W))),
                              label, fill=(255, 248, 225),
                              font=font(max(22, round(30 * width / W))))
    page.paste(img, (0, bar))
    tmp = pf.with_suffix(".tmp.pdf")
    page.save(tmp, "PDF", resolution=110, quality=quality, optimize=True)
    tmp.replace(pf)
    page.close()
    return pf

def build_archive(ps, files, out):
    """Build one day's archive under ARCHIVE_CAP; returns (width, quality, pages, size).
    Picks the best ladder rung whose estimate fits the target, encodes once (cached),
    and steps down only if the verified file is still over the cap."""
    layout, total_px = archive_layout(ps)
    samples, nflat = sample_chunks(layout)
    rung = len(ARCHIVE_LADDER) - 1
    for i, (width, quality) in enumerate(ARCHIVE_LADDER):
        est = estimate_archive(samples, nflat, total_px, width, quality)
        print(f"  {out.name}: w{width} q{quality} est {est / 1e6:.1f} MB")
        if est <= ARCHIVE_TARGET:
            rung = i
            break
    while True:
        width, quality = ARCHIVE_LADDER[rung]
        apages = []
        for p, src, parts in layout:
            stamp, _ = when(p.name)
            num = files.index(p) + 1
            with Image.open(src) as im:
                im = im.convert("RGB")
                if im.width != width:
                    im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)
                bounds = [(round(a * im.height / max(1, parts[-1][1])),
                           round(b * im.height / max(1, parts[-1][1]))) for a, b in parts]
                for k, (a, b) in enumerate(bounds, 1):
                    label = f"Dashboard #{num}  ·  {stamp}" + (f"  ·  part {k} of {len(parts)}" if len(parts) > 1 else "")
                    apages.append(archive_page(im.crop((0, a, width, max(a + 1, b))), label, width, quality,
                                               f"arch{width}q{quality}-{src.parent.name}-{p.stem}-{k}of{len(parts)}"))
        unite(apages, out)
        size = out.stat().st_size
        print(f"  {out.name}: built w{width} q{quality} pages={len(apages)} size={size / 1e6:.1f} MB")
        if size <= ARCHIVE_CAP or rung == len(ARCHIVE_LADDER) - 1:
            return width, quality, len(apages), size
        rung += 1
        print(f"  {out.name}: over {ARCHIVE_CAP / 1e6:.0f} MB cap, stepping down")

def test_stems():
    """Stems of test/verification snapshots (test-snapshots.txt): excluded, never deleted."""
    p = OPS / "test-snapshots.txt"
    if not p.exists():
        return set()
    return {ln.strip().removesuffix(".png") for ln in p.read_text().splitlines()
            if ln.strip() and not ln.strip().startswith("#")}

def main():
    skip = test_stems()
    all_files = sorted(SNAP.glob("dash-*.png"), key=snapnames.sort_key)
    files = [p for p in all_files if p.stem not in skip]
    skipped = [p.name for p in all_files if p.stem in skip]
    if skipped:
        print(f"skipping {len(skipped)} test snapshot(s): {', '.join(skipped)}")
    if not files:
        print("no snapshots"); return
    total = len(files)
    # one collect rendered twice = one dashboard: only its latest render enters the last 10
    dup = snapnames.same_collect_superseded(files, OPS / "runs")
    uniq = [p for p in files if p.stem not in dup]
    last = uniq[-KEEP:][::-1]                       # newest first
    older = [p for p in files if p not in last]     # archives keep every real snapshot
    if dup:
        print(f"last-10 skips {len(dup)} same-collect rerun(s): {', '.join(sorted(dup)[-5:])}")

    # ---- last 10
    pages = []
    for i, p in enumerate(last):
        stamp, _ = when(p.name)
        src = source(p)
        with Image.open(src) as im:
            im = im.convert("RGB")
            tall = im.height > SCREEN
            label = f"{'LATEST  ·  ' if i == 0 else ''}#{len(uniq) - i}  ·  {stamp}"
            if tall:
                im = im.crop((0, 0, im.width, SCREEN))
                label += "  ·  top only, full in archive"
            pages.append(page_pdf(im, label, W, 85, f"last3-{src.parent.name}-{p.stem}-{'top' if tall else 'full'}-{i == 0}"))
    unite(pages, OUT)

    # ---- per-day archives: everything not in the last 10, plus the full pages of tall ones that are
    days = {}
    for p in older + [p for p in last if Image.open(source(p)).height > SCREEN]:
        days.setdefault(when(p.name)[1], []).append(p)
    man_path = CACHE / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    built = []
    for day, ps in sorted(days.items()):
        ps = sorted(ps, key=snapnames.sort_key, reverse=True)
        names = [p.name for p in ps]
        out = ARCH / f"dashboards-{day}.pdf"
        entry = manifest.get(str(out))
        entry_names = entry.get("names") if isinstance(entry, dict) else entry
        if entry_names == names and out.exists() and out.stat().st_size <= ARCHIVE_CAP:
            continue
        width, quality, npages, size = build_archive(ps, files, out)
        manifest[str(out)] = {"names": names, "width": width, "quality": quality,
                              "pages": npages, "size": size, "cap": ARCHIVE_CAP}
        built.append(out.name)
    man_path.write_text(json.dumps(manifest, indent=1))

    mb = lambda f: f"{f.stat().st_size / 1e6:.1f} MB"
    print(f"{OUT} pages={len(pages)} dashboards={len(last)} size={mb(OUT)}")
    for i, p in enumerate(last, 1):
        print(f"  page {i}: {p.name}  ({when(p.name)[0]})")
    for f in sorted(ARCH.glob("dashboards-*.pdf"), reverse=True):
        over = "  OVER CAP" if f.stat().st_size > ARCHIVE_CAP else ""
        print(f"archive {f} size={mb(f)}" + ("  (rebuilt)" if f.name in built else "  (unchanged)") + over)

if __name__ == "__main__":
    main()
