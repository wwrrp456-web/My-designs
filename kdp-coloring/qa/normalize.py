#!/usr/bin/env python3
"""Normalise a raw generator image into a KDP-ready coloring page.
Usage: python3 normalize.py in.(png|jpg|webp) out.png [--fill 0.88]
 - flatten alpha onto white, grayscale, auto-crop to the ink bounding box
 - scale (aspect preserved) to fit inside the safe box (page minus 0.6in) * fill
 - centre on a 2550x3300 white canvas, hard threshold at 128 (pure line art), 300 dpi tag
Never upscales a small source by more than 2.2x (reject instead: source too low-res).
"""
import sys
import numpy as np
from PIL import Image

W, H, SAFE = 2550, 3300, 180

def main(src, dst, fill=0.88):
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); im = bg
    g = im.convert("L")
    a = np.array(g)
    ink = a < 160
    ys, xs = np.where(ink)
    if len(xs) == 0: sys.exit("REJECT: empty image")
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    g = g.crop(box)
    bw, bh = g.size
    maxw, maxh = (W - 2 * SAFE) * fill, (H - 2 * SAFE) * fill
    s = min(maxw / bw, maxh / bh)
    if s > 2.2: sys.exit(f"REJECT: source too small ({bw}x{bh}px ink box needs x{s:.1f} upscale; limit 2.2)")
    g = g.resize((round(bw * s), round(bh * s)), Image.LANCZOS)
    canvas = Image.new("L", (W, H), 255)
    canvas.paste(g, ((W - g.width) // 2, (H - g.height) // 2))
    out = canvas.point(lambda p: 0 if p < 128 else 255).convert("L")
    out.save(dst, dpi=(300, 300))
    print(f"OK {dst} scale={s:.2f}")

if __name__ == "__main__":
    f = 0.88
    if "--fill" in sys.argv: f = float(sys.argv[sys.argv.index("--fill") + 1])
    main(sys.argv[1], sys.argv[2], f)
