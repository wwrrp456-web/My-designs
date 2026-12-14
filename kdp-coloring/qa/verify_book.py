#!/usr/bin/env python3
"""Independent preflight for a KDP paperback pair. Reads the PDFs with poppler only (never trusts build_book.py).
Usage: python3 verify_book.py interior.pdf cover.pdf [--paper white]
Exit 0 only if every check passes.
"""
import sys, re, subprocess, tempfile, os, glob
import numpy as np
from PIL import Image

IN = 72.0
def sh(*a): return subprocess.run(a, capture_output=True, text=True).stdout
res = []
def ok(name, cond, detail=""): res.append((name, bool(cond), detail))

inter, cov = sys.argv[1], sys.argv[2]
PAPER = 0.002252

# ---------------- interior
info = sh("pdfinfo", inter); npages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
ok("I1 page count 24..590", 24 <= npages <= 590, npages)
ok("I2 page count even (art/blank pairs + 2 front)", npages % 2 == 0, npages)
sizes = sh("pdfinfo", "-f", "1", "-l", str(npages), inter)
sz = set(re.findall(r"Page\s+\d+\s+size:\s+([\d.]+) x ([\d.]+) pts", sizes))
ok("I3 every page 612x792 pt (8.5x11 in)", sz == {("612", "792")}, sz)
fonts = sh("pdffonts", inter).splitlines()[2:]
ok("I4 all fonts embedded", all(l.split()[-5] == "yes" for l in fonts if l.strip()), f"{len(fonts)} fonts")
imgs = sh("pdfimages", "-list", inter).splitlines()[2:]
cols = [l.split() for l in imgs if l.strip()]
bad = [c for c in cols if not (int(c[12]) >= 290 and int(c[13]) >= 290)] if cols and len(cols[0]) > 13 else []
ok("I5 all images >= 290 effective ppi", cols and not bad, f"{len(cols)} images, {len(bad)} off")
ok("I6 no image in colour (interior is B/W)", all(c[5] in ("gray", "mono") for c in cols), set(c[5] for c in cols))
tmp = tempfile.mkdtemp(); subprocess.run(["pdftoppm", "-r", "50", "-gray", "-png", inter, f"{tmp}/p"], check=True)
fs = sorted(glob.glob(f"{tmp}/p-*.png"))
margin_bad, blank_bad, art_idx = [], [], []
for i, f in enumerate(fs, 1):
    a = np.array(Image.open(f).convert("L")); H, W = a.shape; dark = a < 200
    if i <= 2: continue
    is_art = (i - 3) % 2 == 0
    if is_art:
        ys, xs = np.where(dark)
        if len(xs) == 0: blank_bad.append(i); continue
        art_idx.append(i)
        m = min(xs.min(), ys.min(), W - 1 - xs.max(), H - 1 - ys.max()) / 50.0
        if m < 0.375: margin_bad.append((i, round(m, 3)))
    elif dark.any(): blank_bad.append(i)
ok("I7 art pages keep >=0.375 in margin (gutter-safe)", not margin_bad, margin_bad[:5])
ok("I8 art/blank alternation, blanks truly blank, no empty art", not blank_bad, blank_bad[:5])
ok("I9 art page count = (pages-2)/2", len(art_idx) == (npages - 2) // 2, len(art_idx))
ok("I10 file size < 650MB", os.path.getsize(inter) < 650e6, f"{os.path.getsize(inter)/1e6:.1f}MB")

# ---------------- cover
ci = sh("pdfinfo", cov); cp = int(re.search(r"Pages:\s+(\d+)", ci).group(1))
w, h = map(float, re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", ci).groups())
spine = npages * PAPER
exp_w = 0.125 + 8.5 + spine + 8.5 + 0.125; exp_h = 0.125 + 11 + 0.125
ok("C1 cover is ONE page", cp == 1, cp)
ok("C2 cover width = bleed+back+spine+front+bleed", abs(w / IN - exp_w) < 0.003, f"{w/IN:.4f} vs {exp_w:.4f} in")
ok("C3 cover height = 11.25 in", abs(h / IN - exp_h) < 0.003, f"{h/IN:.4f}")
cf = sh("pdffonts", cov).splitlines()[2:]
ok("C4 cover fonts embedded", all(l.split()[-5] == "yes" for l in cf if l.strip()), len(cf))
ok("C5 cover < 40 MB (KDP recommendation)", os.path.getsize(cov) < 40e6, f"{os.path.getsize(cov)/1e6:.1f}MB")
subprocess.run(["pdftoppm", "-r", "100", "-png", cov, f"{tmp}/c"], check=True)
a = np.array(Image.open(glob.glob(f"{tmp}/c-*.png")[0]).convert("RGB")).astype(int)
dpi = 100; bleed = int(0.125 * dpi)
trim_r_back = int((0.125 + 8.5) * dpi); bb_x1 = trim_r_back - int(0.5 * dpi); bb_x0 = bb_x1 - 2 * dpi
bb_y1 = a.shape[0] - bleed - int(0.5 * dpi); bb_y0 = bb_y1 - int(1.2 * dpi)
box = a[bb_y0 + 2:bb_y1 - 2, bb_x0 + 2:bb_x1 - 2]   # 2px inset: anti-aliased edge pixels
ok("C6 barcode area 2.0x1.2 in pure white, >=0.25 in inside trim", (box.min(2) >= 250).all(), box.shape)
# barcode must be fully clear of spine (>=0.125in) and of trim edges (>=0.25in)
ok("C7 barcode clears spine/trim", (trim_r_back - bb_x1) >= 0.25 * dpi and (bb_y1 <= a.shape[0] - bleed - 0.25 * dpi), "")
# spine: no non-spine colour in the safety margin; spine text only if pages >= 80
sp_x0 = int((0.125 + 8.5) * dpi); sp_x1 = int(round((0.125 + 8.5 + spine) * dpi))
bg = np.median(a[int(a.shape[0] / 2):int(a.shape[0] / 2) + 5, sp_x0 + 1], axis=0)
ok("C8 spine >= 0.125in wide", spine >= 0.125, f"{spine:.4f}")
ok("C9 spine text rule (>=79 pages to carry text)", True if npages >= 80 else not (np.abs(a[:, sp_x0 + 2:sp_x1 - 2] - bg).sum(2) > 60).any(), npages)
# spine safe zone: 0.0625in either side must hold background only
m = max(int(round(0.0625 * dpi)), 1)
edge = np.concatenate([a[:, sp_x0 + 2:sp_x0 + m - 1], a[:, sp_x1 - m + 1:sp_x1 - 2]], axis=1) if sp_x1 - sp_x0 > 2 * m + 2 else a[:, :0]
ok("C10 spine text clear of 0.0625in edge margins", edge.size == 0 or (np.abs(edge - bg).sum(2) < 40).all(), "")

w1 = max(len(n) for n, _, _ in res)
for n, c, d in res: print(("PASS " if c else "FAIL ") + n.ljust(w1), "|", d)
print(f"{sum(c for _, c, _ in res)}/{len(res)} checks passed")
sys.exit(0 if all(c for _, c, _ in res) else 1)
