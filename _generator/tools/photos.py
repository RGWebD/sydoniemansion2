#!/usr/bin/env python3
"""Photo pipeline (one pass, one look).
  fetch  urls.txt              -> raw/NN.ext (parallel, full size; give =s2000 Google URLs / fbcdn originals)
  sheet                        -> sheets/cands.jpg: numbered thumbs with size + sharpness; drops tiny, blurry, near-duplicate
  export picks.txt             -> img/<key>-800.webp, -1600.webp (+ -2400 for heroes) and img/dims.json
picks.txt lines:  key  raw/file.jpg  alt text   (e.g. 'p01 raw/07.jpg Crew edging a lawn in Satsuma')
  optional crop/edit tokens before the alt text: 4:3 (or ratio=4:3) focus=0.5,0.6 zoom=1.2 rot=-1.5 edit=auto|none bright=1.05 warm=5 sat=1.0 contrast=1.0
  crops                         -> sheets/crops.jpg: contact sheet of the final exported photos with sizes + ratios
"""
import sys, os, glob, json, concurrent.futures as cf, urllib.request
from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageStat
import imagehash
MIN_SIDE, SHARP_MIN = 900, 60.0
def sharp(im):  # variance of edges on a 1000px copy; low = blurry
    g = ImageOps.grayscale(im); g.thumbnail((1000, 1000)); return ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES)).var[0]
def fetch(listfile):
    os.makedirs("raw", exist_ok=True); urls = [u.strip() for u in open(listfile) if u.strip() and not u.startswith("#")]
    def get(a):
        i, u = a; p = f"raw/{i:02d}.jpg"
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}); open(p, "wb").write(urllib.request.urlopen(req, timeout=40).read()); return p
        except Exception as e: return f"FAIL {u[:80]} {e}"
    with cf.ThreadPoolExecutor(12) as ex:
        for r in ex.map(get, enumerate(urls, 1)): print(r)
def sheet():
    os.makedirs("sheets", exist_ok=True); keep, hashes, log = [], [], []
    for f in sorted(glob.glob("raw/*")):
        try: im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        except Exception: log.append(f"{f} unreadable"); continue
        w, h = im.size; s = sharp(im); hs = imagehash.phash(im)
        if max(w, h) < MIN_SIDE: log.append(f"{f} DROP tiny {w}x{h}"); continue
        if s < SHARP_MIN: log.append(f"{f} DROP blurry sharp={s:.0f}"); continue
        if any(hs - x < 7 for x in hashes): log.append(f"{f} DROP near-duplicate"); continue
        hashes.append(hs); keep.append((f, im, w, h, s))
    T, cols = 300, 6; rows = (len(keep) + cols - 1) // cols
    sh = Image.new("RGB", (cols * T, max(1, rows) * (T + 34)), "white"); d = ImageDraw.Draw(sh)
    for i, (f, im, w, h, s) in enumerate(keep):
        t = ImageOps.fit(im, (T - 6, T - 6)); x, y = (i % cols) * T, (i // cols) * (T + 34); sh.paste(t, (x + 3, y + 3))
        d.text((x + 6, y + T + 4), f"{os.path.basename(f)} {w}x{h} s{s:.0f}{' HERO-OK' if w >= 1600 and w > h else ''}", fill="black")
    sh.save("sheets/cands.jpg", quality=82); print("\n".join(log)); print(f"kept {len(keep)} -> sheets/cands.jpg (look once, then write picks.txt)")

# ---- uniform crops + light editing (added 2026-12-15) ----
# picks.txt line:  key file [R:C | ratio=R:C | orig] [focus=X,Y] [zoom=N] [rot=DEG] [edit=auto|none] [bright=1.0] [warm=0] alt text
#   focus=X,Y  point (0..1 of width/height) the crop is centred on: aim it at the subject
#   zoom=N     tighter crop (1 = largest crop that fits the ratio, 1.3 = 30% tighter)
#   rot=DEG    straighten (positive = clockwise); edges are cropped away, never black corners
#   edit       auto = gray-world white balance (mild) + auto levels (mild) + gentle sharpen
#   plain lines (key file alt text) behave exactly as before.
import math, re as _re
OPT = _re.compile(r"^(ratio=|focus=|zoom=|rot=|edit=|bright=|warm=|sat=|contrast=)")
RATIO = _re.compile(r"^(\d+(?:\.\d+)?)[:/](\d+(?:\.\d+)?)$")
def parse_pick(line):
    key, f, *rest = line.split(None, 2); o = dict(ratio=None, focus=(.5, .5), zoom=1.0, rot=0.0, edit=None, bright=1.0, warm=0.0, sat=1.0, contrast=1.0)
    toks = rest[0].split() if rest else []; alt = []
    for i, t in enumerate(toks):
        m = RATIO.match(t[6:] if t.startswith("ratio=") else t)
        if m and not alt: o["ratio"] = float(m.group(1)) / float(m.group(2)); continue
        if t == "orig" and not alt: continue
        if OPT.match(t) and not alt:
            k, v = t.split("=", 1)
            if k == "focus": o["focus"] = tuple(float(x) for x in v.split(","))
            elif k == "edit": o["edit"] = v
            else: o[k] = float(v)
            continue
        alt = toks[i:]; break
    if o["ratio"] and o["edit"] is None: o["edit"] = "auto"
    return key, f, o, " ".join(alt)

def straighten(im, deg):
    """Rotate by deg degrees (positive = clockwise) and crop to the largest rectangle with no empty corners."""
    if not deg: return im
    W, H = im.size; a = math.radians(abs(deg)); s, c = math.sin(a), math.cos(a)
    r = im.rotate(-deg, resample=Image.BICUBIC, expand=False)
    long_side, short_side = max(W, H), min(W, H)
    if short_side <= 2 * s * c * long_side or abs(c * c - s * s) < 1e-9:
        x = 0.5 * short_side; wr, hr = x / s, x / c
    else:
        cos2 = c * c - s * s; wr = (long_side * c - short_side * s) / cos2; hr = (short_side * c - long_side * s) / cos2
    nw, nh = (wr, hr) if W >= H else (hr, wr)
    nw, nh = nw * .99, nh * .99
    return r.crop((round(W / 2 - nw / 2), round(H / 2 - nh / 2), round(W / 2 + nw / 2), round(H / 2 + nh / 2)))

def crop_ratio(im, ratio, focus, zoom):
    W, H = im.size
    if W / H > ratio: ch = H; cw = H * ratio
    else: cw = W; ch = W / ratio
    cw, ch = cw / max(zoom, 1.0), ch / max(zoom, 1.0)
    cx, cy = focus[0] * W, focus[1] * H
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))

def _pct(hist, p):
    tot = sum(hist); acc = 0
    for i, v in enumerate(hist):
        acc += v
        if acc >= tot * p: return i
    return 255
def auto_edit(im, o):
    if o["edit"] != "auto" and o["bright"] == 1 and o["warm"] == 0 and o["sat"] == 1 and o["contrast"] == 1: return im
    from PIL import ImageEnhance
    if o["edit"] == "auto":
        st = [sum(i * v for i, v in enumerate(ch.histogram())) / max(1, sum(ch.histogram())) for ch in im.split()]
        g = sum(st) / 3
        im = Image.merge("RGB", [ch.point(lambda v, k=min(1.12, max(.88, 1 + (g / max(m, 1) - 1) * .6)): int(v * k)) for ch, m in zip(im.split(), st)])
        lum = im.convert("L").histogram(); lo, hi = _pct(lum, .005), _pct(lum, .995)
        lo, hi = min(lo, 28), max(hi, 228)          # only stretch when the photo is clearly flat
        if hi > lo and (lo > 0 or hi < 255):
            im = im.point([min(255, max(0, round((v - lo) * 255 / (hi - lo)))) for v in range(256)] * 3)
        mean = sum(i * v for i, v in enumerate(im.convert("L").histogram())) / max(1, im.size[0] * im.size[1])
        if mean < 95: im = ImageEnhance.Brightness(im).enhance(min(1.25, (105 / max(mean, 1)) ** .5))
    if o["bright"] != 1: im = ImageEnhance.Brightness(im).enhance(o["bright"])
    if o["contrast"] != 1: im = ImageEnhance.Contrast(im).enhance(o["contrast"])
    if o["sat"] != 1: im = ImageEnhance.Color(im).enhance(o["sat"])
    if o["warm"]:
        rr, gg, bb = im.split(); k = o["warm"] / 100
        im = Image.merge("RGB", [rr.point(lambda v: min(255, int(v * (1 + k)))), gg, bb.point(lambda v: int(v * (1 - k)))])
    if o["edit"] == "auto": im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=3))
    return im

def crop_sheet():
    import json as _j
    dims = _j.load(open("img/dims.json")); keys = list(dims)
    T, cols = 320, 5; rows = (len(keys) + cols - 1) // cols
    sh = Image.new("RGB", (cols * T, rows * (int(T * .78) + 30)), "white"); d = ImageDraw.Draw(sh)
    for i, k in enumerate(keys):
        dd = dims[k]; big = dd["widths"][-1]; im = Image.open(f"img/{k}-{big}.webp").convert("RGB")
        t = im.copy(); t.thumbnail((T - 8, int(T * .78) - 8))
        x, y = (i % cols) * T, (i // cols) * (int(T * .78) + 30); sh.paste(t, (x + 4, y + 4))
        r = dd["w"] / max(dd["h"], 1)
        d.text((x + 6, y + int(T * .78) + 4), f"{k} {dd['w']}x{dd['h']} {r:.2f}{' crop' if dd.get('crop') else ''}", fill="black")
    os.makedirs("sheets", exist_ok=True); sh.save("sheets/crops.jpg", quality=85)
    ratios = sorted({round(dims[k]["w"] / dims[k]["h"], 2) for k in keys})
    print(f"{len(keys)} photos -> sheets/crops.jpg; aspect ratios present: {ratios}")

def export(picks):
    os.makedirs("img", exist_ok=True); dims = {}
    for line in open(picks):
        if not line.strip() or line.startswith("#"): continue
        key, f, o, alt = parse_pick(line)
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        if o["rot"]: im = straighten(im, o["rot"])
        if o["ratio"]: im = crop_ratio(im, o["ratio"], o["focus"], o["zoom"])
        im = auto_edit(im, o)
        W, H = im.size; widths = []
        for w in (800, 1600, 2400):
            if w > W and widths:
                if W - widths[-1] > 200: w = W   # keep full native resolution (never serve a soft 800px copy of a 1536px photo)
                else: break
            c = im.copy(); c.thumbnail((w, w * 4), Image.LANCZOS); c.save(f"img/{key}-{w}.webp", quality=82, method=5); widths.append(w)
            if w == W: break
        dims[key] = dict(w=min(W, widths[-1]), h=round(H * min(W, widths[-1]) / W), widths=widths, alt=alt, src=f)
        if o["ratio"]: dims[key]["crop"] = [round(o["ratio"], 3), list(o["focus"])]
        if W < 1600: print(f"note: {key} is {W}px wide: use in cards/frames, never full-bleed")
    json.dump(dims, open("img/dims.json", "w"), indent=1); print(f"exported {len(dims)} photos")
if __name__ == "__main__":
    cmd = sys.argv[1]; {"fetch": lambda: fetch(sys.argv[2]), "sheet": sheet, "export": lambda: export(sys.argv[2]), "crops": crop_sheet}[cmd]()
