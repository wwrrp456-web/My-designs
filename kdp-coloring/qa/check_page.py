#!/usr/bin/env python3
"""KDP coloring-page gatekeeper.
Usage: python3 check_page.py [--json] [--profile easy|detailed] img1.png img2.png ...
Exit code 0 only if EVERY page passes every hard rule.
Hard rules are numbered R1..R10 and mirror RULES.md section 4.
"""
import sys, json, argparse
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

W, H, DPI = 2550, 3300, 300          # 8.5x11 in @300 ppi, no bleed
SAFE = 180                           # 0.6 in: > KDP 0.375 in gutter / 0.25 in outer minimum

PROFILES = {
    # min stroke px (median), max stroke px (thickest blob), ink coverage %, smallest colorable region px^2
    # calibrated on the published baseline book (stroke 16-20px, ink 5-9%, 10-37% tiny regions)
    "easy":     dict(stroke_med=(12, 22), blob_max=90, ink=(3.5, 11.0), min_region=1500, tiny_frac=0.20, spread=1.9),
    "detailed": dict(stroke_med=(7, 14),  blob_max=70, ink=(6.0, 18.0), min_region=700,  tiny_frac=0.25, spread=2.2),
}

def check(path, prof):
    P = PROFILES[prof]
    r, fails, info = {}, [], {}
    im = Image.open(path)
    # R1 exact size
    if im.size != (W, H): fails.append(f"R1 size {im.size} != {(W,H)}")
    # R2 mode: grayscale/1-bit, no alpha, no colour
    if im.mode not in ("L", "1"): fails.append(f"R2 mode {im.mode} (need L or 1)")
    dpi = im.info.get("dpi")
    info["dpi"] = dpi
    a = np.array(im.convert("L"))
    if a.shape != (H, W): return dict(file=path, ok=False, fails=fails, info=info)
    dark = a < 128
    # R3 pure line art: nearly no mid-grey
    mid = float(((a >= 40) & (a <= 215)).mean() * 100); info["mid_grey_pct"] = round(mid, 3)
    if mid > 1.0: fails.append(f"R3 mid-grey {mid:.2f}% > 1% (no shading/gradients)")
    # R4 ink coverage window
    ink = float(dark.mean() * 100); info["ink_pct"] = round(ink, 2)
    if not (P["ink"][0] <= ink <= P["ink"][1]): fails.append(f"R4 ink {ink:.2f}% outside {P['ink']}")
    # R5 safe margins (ignore specks: need >=6 dark px in a row/col line to count)
    rows = np.where(dark.sum(1) >= 6)[0]; cols = np.where(dark.sum(0) >= 6)[0]
    if len(rows) == 0: return dict(file=path, ok=False, fails=fails + ["R5 empty page"], info=info)
    m = dict(top=int(rows[0]), bottom=int(H - 1 - rows[-1]), left=int(cols[0]), right=int(W - 1 - cols[-1]))
    info["margins_px"] = m
    for k, v in m.items():
        if v < SAFE: fails.append(f"R5 margin {k}={v}px < {SAFE}px (0.6in) -> art crosses safe zone")
    # R6 stroke width via distance transform on the ink skeleton-ish
    dt = ndi.distance_transform_edt(dark)
    # local maxima ridge approximates half stroke width
    ridge = (dt == ndi.maximum_filter(dt, size=5)) & dark & (dt >= 1)
    widths = dt[ridge] * 2
    med = float(np.median(widths)); mx = float(dt.max() * 2)
    info["stroke_median_px"] = round(med, 1); info["thickest_blob_px"] = round(mx, 1)
    p10, p90 = np.percentile(widths, [10, 90]); info["stroke_p10_p90"] = [round(float(p10), 1), round(float(p90), 1)]
    if p90 / max(p10, 1) > P["spread"]: fails.append(f"R6b line-weight spread p90/p10={p90/max(p10,1):.2f} > {P['spread']} (one consistent line weight)")
    if not (P["stroke_med"][0] <= med <= P["stroke_med"][1]):
        fails.append(f"R6 median stroke {med:.1f}px outside {P['stroke_med']}")
    # R7 no big solid black fills (thickest blob)
    if mx > P["blob_max"]: fails.append(f"R7 solid-black blob {mx:.0f}px > {P['blob_max']}px (no filled areas)")
    # R8 stray specks (isolated ink components < 40 px area) must be ~0
    lab, n = ndi.label(dark, structure=np.ones((3, 3)))
    sizes = ndi.sum(dark, lab, range(1, n + 1))
    specks = int((sizes < 40).sum()); info["specks"] = specks
    if specks > 6: fails.append(f"R8 {specks} stray specks (<40px) > 6")
    # R9 colorability: white regions inside the art area must be big enough
    white = ~dark
    wl, wn = ndi.label(white)
    ws = ndi.sum(white, wl, range(1, wn + 1))
    # drop the outer background (region touching border)
    border = set(np.unique(np.concatenate([wl[0], wl[-1], wl[:, 0], wl[:, -1]]))) - {0}
    inner = np.array([s for i, s in enumerate(ws, 1) if i not in border])
    if len(inner):
        tiny = float((inner < P["min_region"]).sum() / len(inner))
        info["regions"] = int(len(inner)); info["tiny_region_frac"] = round(tiny, 3)
        if tiny > P["tiny_frac"]:
            fails.append(f"R9 {tiny*100:.1f}% of regions < {P['min_region']}px^2 (too fiddly to colour), limit {P['tiny_frac']*100:.0f}%")
    else:
        fails.append("R9 no enclosed colourable regions")
    # R10 lines closed: outer background must be one connected region (no leaks into subject is not testable
    # here; instead ensure the page is not a full-bleed texture): ink must not touch image border
    if dark[0].any() or dark[-1].any() or dark[:, 0].any() or dark[:, -1].any():
        fails.append("R10 ink touches page edge (no frames/bleed fills)")
    return dict(file=path, ok=not fails, fails=fails, info=info)

def ahash(path):
    g = Image.open(path).convert("L").resize((16, 16), Image.BILINEAR)
    v = np.array(g, dtype=float); return (v < v.mean()).flatten()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("files", nargs="+")
    ap.add_argument("--profile", default="easy", choices=PROFILES); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = [check(f, a.profile) for f in a.files]
    # R11 uniqueness: no two pages near-identical
    hs = [ahash(f) for f in a.files]
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if (hs[i] != hs[j]).sum() <= 12:
                res[j]["fails"].append(f"R11 near-duplicate of {a.files[i]}"); res[j]["ok"] = False
    if a.json: print(json.dumps(res, indent=1, default=str))
    else:
        for r in res:
            print(("PASS " if r["ok"] else "FAIL ") + r["file"].split("/")[-1], r["info"].get("ink_pct"), r["info"].get("stroke_median_px"),
                  "" if r["ok"] else "| " + " ; ".join(r["fails"]))
        print(f"{sum(r['ok'] for r in res)}/{len(res)} pages passed")
    sys.exit(0 if all(r["ok"] for r in res) else 1)
