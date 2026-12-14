#!/usr/bin/env python3
"""KDP paperback builder: ONE interior PDF + ONE full-wrap cover PDF per book (two separate files).
Usage: python3 build_book.py book.json   ->  out/<slug>/<slug>_interior.pdf, <slug>_cover.pdf, <slug>_specs.json
All geometry follows KDP: trim 8.5x11in, bleed 0.125in (cover), spine = pages x 0.002252in (white paper),
spine text only if pages >= 80 with 0.0625in clearance each side, barcode 2.0x1.2in in the back-cover lower right.
"""
import json, sys, os, math
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage
import numpy as np

def ink_crop(path, pad=24):
    im = PILImage.open(path).convert('L'); a = np.array(im) < 128
    ys, xs = np.where(a)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), xs.max() + pad, ys.max() + pad))


IN = 72.0
HERE = os.path.dirname(os.path.abspath(__file__))
pdfmetrics.registerFont(TTFont("Head", f"{HERE}/fonts/Baloo2-ExtraBold.ttf"))
pdfmetrics.registerFont(TTFont("Body", f"{HERE}/fonts/Nunito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("BodyB", f"{HERE}/fonts/Nunito-Bold.ttf"))

TRIM_W, TRIM_H, BLEED = 8.5 * IN, 11 * IN, 0.125 * IN
PAPER_IN = 0.002252          # white paper, inches per page (KDP)
SPINE_MARGIN = 0.0625 * IN   # clearance each side of spine text
SPINE_TEXT_MIN_PAGES = 80    # KDP: >79 pages
BARCODE_W, BARCODE_H, BARCODE_INSET = 2.0 * IN, 1.2 * IN, 0.5 * IN
SAFE = 0.375 * IN            # cover text safety inside trim (>= KDP 0.25in)

def ink_extent(ttf_path, text):
    """(ymin, ymax) of the actual glyph outlines of `text`, in em units (descenders/ascenders included)."""
    from fontTools.ttLib import TTFont as FT
    f = FT(ttf_path); gs = f.getGlyphSet(); cmap = f.getBestCmap(); glyf = f["glyf"]; upem = f["head"].unitsPerEm
    lo, hi = 1e9, -1e9
    for ch in text:
        g = cmap.get(ord(ch))
        if not g or ch == " ": continue
        gl = glyf[g]
        if gl.numberOfContours == 0: continue
        lo, hi = min(lo, gl.yMin), max(hi, gl.yMax)
    return lo / upem, hi / upem

def wrap(text, font, size, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def fit_block(text, font, maxw, maxh, start, minsz=10, lead=1.0):
    """largest size (<= start) where wrapped block fits maxw x maxh; returns size, lines"""
    sz = start
    while sz >= minsz:
        ls = wrap(text, font, sz, maxw)
        if all(pdfmetrics.stringWidth(l, font, sz) <= maxw for l in ls) and len(ls) * sz * lead <= maxh:
            return sz, ls
        sz -= 1
    raise SystemExit(f"TEXT DOES NOT FIT: '{text}' in {maxw:.0f}x{maxh:.0f}pt at >= {minsz}pt")

def centered(c, lines, font, size, cx, ytop, lead=1.0, color=black):
    c.setFillColor(color); c.setFont(font, size); y = ytop - size * 0.8
    for l in lines:
        c.drawCentredString(cx, y, l); y -= size * lead
    return y + size * (lead - 0.8)

def interior(cfg, pages, out):
    c = canvas.Canvas(out, pagesize=(TRIM_W, TRIM_H), pageCompression=1, initialFontName="Body")
    c.setTitle(cfg["title"]); c.setAuthor(cfg["author"]); c.setSubject(cfg.get("subtitle", ""))
    cx = TRIM_W / 2
    # --- p1 title page (all inside 0.75in safe box)
    box = TRIM_W - 2 * 1.0 * IN
    sz, ls = fit_block(cfg["title"], "Head", box, 3.2 * IN, 64, 28, 0.95)
    y = centered(c, ls, "Head", sz, cx, TRIM_H - 2.2 * IN, 0.95, HexColor(cfg["colors"]["title"]))
    sz2, l2 = fit_block(cfg["subtitle"], "BodyB", box, 1.2 * IN, 24, 12, 1.25)
    centered(c, l2, "BodyB", sz2, cx, y - 0.3 * IN, 1.25, HexColor(cfg["colors"]["accent"]))
    ta = ink_crop(cfg.get("title_art") or pages[0]); y_sub = y - 0.3 * IN - len(l2) * sz2 * 1.25
    top_art, bot_art = y_sub - 0.35 * IN, 2.75 * IN
    ah_ = top_art - bot_art; aw_ = ah_ * ta.width / ta.height
    if aw_ > box: aw_ = box; ah_ = aw_ * ta.height / ta.width
    c.drawImage(ImageReader(ta), cx - aw_ / 2, bot_art + (top_art - bot_art - ah_) / 2, aw_, ah_)
    c.setFont("Body", 14); c.setFillColor(black)
    c.drawCentredString(cx, 2.3 * IN, "This book belongs to")
    c.setLineWidth(1.2); c.line(cx - 2.2 * IN, 1.95 * IN, cx + 2.2 * IN, 1.95 * IN)
    c.setFont("BodyB", 13); c.drawCentredString(cx, 1.15 * IN, cfg["author"])
    c.showPage()
    # --- p2 copyright
    c.setFont("Body", 11); c.setFillColor(black)
    paras = [f"Copyright © {cfg['year']} {cfg['author']}. All rights reserved.",
             "No part of this book may be reproduced, stored in a retrieval system, or transmitted in any form or by any means without the prior written permission of the publisher, except that the purchaser may color the pages for personal use.",
             cfg["ai_note"], f"{cfg['title']} — {cfg['subtitle']}", "First edition."]
    yy = TRIM_H - 1.5 * IN
    for para in paras:
        for s_ in wrap(para, "Body", 11, TRIM_W - 2 * 1.25 * IN):
            c.drawString(1.25 * IN, yy, s_); yy -= 16
        yy -= 10
    c.showPage()
    # --- coloring pages: art, then blank (prevents bleed-through)
    for p in pages:
        c.drawImage(p, 0, 0, TRIM_W, TRIM_H, preserveAspectRatio=False, mask=None); c.showPage()
        c.showPage()
    c.save()
    return 2 + 2 * len(pages)

def cover(cfg, pages_total, pages_art, out):
    spine = pages_total * PAPER_IN * IN
    W = BLEED + TRIM_W + spine + TRIM_W + BLEED
    H = BLEED + TRIM_H + BLEED
    C = {k: HexColor(v) for k, v in cfg["colors"].items()}
    c = canvas.Canvas(out, pagesize=(W, H), initialFontName="Body"); c.setTitle(cfg["title"] + " — cover"); c.setAuthor(cfg["author"])
    back_x0, back_x1 = BLEED, BLEED + TRIM_W
    sp_x0, sp_x1 = back_x1, back_x1 + spine
    fr_x0, fr_x1 = sp_x1, sp_x1 + TRIM_W
    # background full bleed
    c.setFillColor(C["bg"]); c.rect(0, 0, W, H, stroke=0, fill=1)
    # spine band
    c.setFillColor(C["spine"]); c.rect(sp_x0, 0, spine, H, stroke=0, fill=1)
    # ---------- FRONT
    fcx = (fr_x0 + fr_x1) / 2; fw = TRIM_W - 2 * SAFE - 0.25 * IN
    top = H - BLEED - SAFE
    sz, ls = fit_block(cfg["title"], "Head", fw, 2.9 * IN, 78, 34, 0.92)
    y = centered(c, ls, "Head", sz, fcx, top, 0.92, C["title"])
    if cfg.get("front_art"):
        # color illustration placed in the lower 62 % (supplied by illustrator, RGB, >=300ppi at this size)
        ah = 6.2 * IN; aw = TRIM_W - 2 * SAFE
        c.drawImage(cfg["front_art"], fcx - aw / 2, BLEED + SAFE + 0.55 * IN, aw, ah, preserveAspectRatio=True, anchor="c", mask="auto")
    else:  # placeholder: framed line-art page (TEST ONLY)
        ah = 5.6 * IN; aw = ah * 0.7727
        c.setFillColor(white); c.roundRect(fcx - aw / 2, BLEED + SAFE + 0.75 * IN, aw, ah, 14, stroke=0, fill=1)
        c.drawImage(pages_art[0], fcx - aw / 2, BLEED + SAFE + 0.75 * IN, aw, ah)
    ssz, sls = fit_block(cfg["subtitle"], "BodyB", fw, 0.7 * IN, 20, 12, 1.2)
    c.setFillColor(C["accent"]); c.roundRect(fcx - fw / 2, BLEED + SAFE, fw, 0.5 * IN, 12, stroke=0, fill=1)
    centered(c, sls, "BodyB", ssz, fcx, BLEED + SAFE + 0.5 * IN / 2 + ssz * 0.55, 1.2, white)
    # ---------- BACK
    bcx = (back_x0 + back_x1) / 2; bw = TRIM_W - 2 * SAFE
    by = H - BLEED - SAFE
    hs, hl = fit_block(cfg["back_headline"], "Head", bw, 1.4 * IN, 34, 20, 1.0)
    y = centered(c, hl, "Head", hs, bcx, by, 1.0, C["title"])
    ps, pl = fit_block(cfg["back_blurb"], "Body", bw, 2.0 * IN, 16, 11, 1.35)
    y = centered(c, pl, "Body", ps, bcx, y - 0.2 * IN, 1.35, black)
    # thumbnails row (3 real interior pages, framed)
    n = min(3, len(pages_art)); tw = 2.4 * IN; th = tw * 11 / 8.5; gap = 0.2 * IN
    row_w = n * tw + (n - 1) * gap; x = bcx - row_w / 2; zone_top = y - 0.1 * IN; zone_bot = BLEED + BARCODE_INSET + BARCODE_H + 0.1 * IN; ty = zone_bot + (zone_top - zone_bot - th) / 2
    for i in range(n):
        c.setFillColor(white); c.setStrokeColor(C["accent"]); c.setLineWidth(2)
        c.rect(x, ty, tw, th, stroke=1, fill=1); c.drawImage(pages_art[i * (len(pages_art) // n)], x, ty, tw, th)
        x += tw + gap
    # barcode area: pure white 2.0x1.2in, lower right of back cover
    bx1 = back_x1 - BARCODE_INSET; bx0 = bx1 - BARCODE_W; byb = BLEED + BARCODE_INSET
    c.setFillColor(white); c.rect(bx0, byb, BARCODE_W, BARCODE_H, stroke=0, fill=1)
    # benefit list, left of the barcode, same baseline block
    bl = cfg.get("back_bullets", []); lx = back_x0 + SAFE; ly = byb + BARCODE_H - 4
    for t in bl:
        c.setFillColor(C["accent"]); c.circle(lx + 6, ly - 5, 6, stroke=0, fill=1)
        c.setFillColor(black); c.setFont("BodyB", 14); c.drawString(lx + 20, ly - 10, t); ly -= 0.34 * IN
    # ---------- SPINE
    spine_info = {"text": False}
    if pages_total >= SPINE_TEXT_MIN_PAGES:
        avail_w = spine - 2 * SPINE_MARGIN               # usable thickness
        length = TRIM_H - 2 * 0.75 * IN                  # keep 0.75in from head/tail
        # cap-height of Baloo ~0.7 em -> font size so glyph box (ascender..descender ~ 1.0 em) <= usable
        txt = cfg["spine_text"]
        lo, hi = ink_extent(f"{HERE}/fonts/Baloo2-ExtraBold.ttf", txt)   # em units, real outlines
        fs = min(avail_w * 0.97 / (hi - lo), 22)                           # ink (incl. descenders) fits usable width
        while pdfmetrics.stringWidth(txt, "Head", fs) > length: fs -= 0.5
        c.saveState(); c.translate((sp_x0 + sp_x1) / 2, BLEED + TRIM_H / 2); c.rotate(-90)
        c.setFillColor(C["spine_text"]); c.setFont("Head", fs)
        c.drawCentredString(0, -(lo + hi) / 2 * fs, txt); c.restoreState()
        if fs < 8 and not cfg.get("allow_small_spine"):
            raise SystemExit(f"SPINE ILLEGIBLE: {pages_total} pages -> spine text {fs:.1f}pt (<8pt). Use >= 94 pages (e.g. 50 designs = 102) or set allow_small_spine.")
        spine_info = dict(text=True, font_pt=round(fs, 2), usable_in=round(avail_w / IN, 4))
    c.save()
    return dict(width_in=round(W / IN, 4), height_in=round(H / IN, 4), spine_in=round(spine / IN, 4),
                width_pt=round(W, 3), height_pt=round(H, 3), spine_pt=round(spine, 3),
                barcode_box_pt=[round(bx0, 2), round(byb, 2), round(bx1, 2), round(byb + BARCODE_H, 2)],
                spine_text=spine_info, pages=pages_total)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    slug = cfg["slug"]; od = f"{HERE}/out/{slug}"; os.makedirs(od, exist_ok=True)
    pages = sorted(os.path.join(cfg["pages_dir"], f) for f in os.listdir(cfg["pages_dir"]) if f.lower().endswith(".png"))
    if cfg.get("repeat_to"):   # TEST ONLY: cycle baseline art to reach N pages
        pages = [pages[i % len(pages)] for i in range(cfg["repeat_to"])]
    total = interior(cfg, pages, f"{od}/{slug}_interior.pdf")
    specs = cover(cfg, total, pages, f"{od}/{slug}_cover.pdf")
    specs.update(slug=slug, art_pages=len(pages), interior_pages=total)
    json.dump(specs, open(f"{od}/{slug}_specs.json", "w"), indent=1)
    print(json.dumps(specs, indent=1))
