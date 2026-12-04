#!/usr/bin/env python3
"""Visual-sample tooling for the 蓝调超现实 (blue surrealism) style skill.

Converts downloaded webp covers to jpg, builds numbered contact sheets,
and quantizes dominant colors / HSV statistics for each sample.

Blue-specific metrics on top of the generic ones:
  blue_share   — share of pixels whose hue sits in 185°–265° and s > 0.10
  cyan_share   — 170°–185° (blue hour haze / ice)
  dark_share   — v < 0.25 (deep field / night water)
  pale_share   — v > 0.80 and s < 0.20 (mist, snow, paper white)
  warmth       — mean hue distance from 210° (how far the frame drifts warm)
  contrast     — p95(v) − p5(v), the tonal range that makes the glow read

Usage: python3 scripts/analyze_covers.py
"""
import colorsys
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "references" / "sources" / "covers"
JPG = SRC / "jpg"
RESEARCH = ROOT / "references" / "research"
for _d in (JPG, RESEARCH):
    try:
        _d.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass  # directory already exists (some sandboxes reject exist_ok)

meta = {}
raw = RESEARCH / "00-search-raw.json"
if raw.exists():
    for item in json.loads(raw.read_text()):
        meta[f"{item['i']:02d}"] = item["title"]


def band(h_deg, lo, hi):
    return lo <= h_deg <= hi


files = sorted(SRC.glob("*.img"))
records = []
thumbs = []

for f in files:
    key = f.stem
    im = Image.open(f).convert("RGB")
    w, h = im.size
    jf = JPG / f"{key}.jpg"
    im.save(jf, quality=90)

    small = im.resize((80, 80))
    q = small.quantize(colors=6, method=Image.Quantize.MEDIANCUT).convert("RGB")
    palette = sorted(q.getcolors(80 * 80), reverse=True)
    colors = []
    for count, rgb in palette:
        hh, ss, vv = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
        colors.append({
            "hex": "#%02X%02X%02X" % rgb,
            "share": round(count / 6400, 3),
            "h": round(hh * 360),
            "s": round(ss, 2),
            "v": round(vv, 2),
        })

    px = list(small.getdata())
    hsv = [colorsys.rgb_to_hsv(*(c / 255 for c in p)) for p in px]
    n = len(hsv)
    hdeg = [hh * 360 for hh, _, _ in hsv]
    blue = sum(1 for hd, (_, s, _) in zip(hdeg, hsv) if band(hd, 185, 265) and s > 0.10)
    cyan = sum(1 for hd, (_, s, _) in zip(hdeg, hsv) if band(hd, 170, 185) and s > 0.10)
    dark = sum(1 for (_, _, v) in hsv if v < 0.25)
    pale = sum(1 for (_, s, v) in hsv if v > 0.80 and s < 0.20)
    vs = sorted(v for _, _, v in hsv)
    contrast = vs[int(n * 0.95)] - vs[int(n * 0.05)]
    warm = sum(
        abs(((hd - 210 + 180) % 360) - 180) for hd, (_, s, _) in zip(hdeg, hsv) if s > 0.15
    ) / max(1, sum(1 for (_, s, _) in hsv if s > 0.15))

    records.append({
        "id": key,
        "title": meta.get(key, ""),
        "size": [w, h],
        "ratio": round(w / h, 3),
        "blue_share": round(blue / n, 3),
        "cyan_share": round(cyan / n, 3),
        "dark_share": round(dark / n, 3),
        "pale_share": round(pale / n, 3),
        "mean_s": round(sum(s for _, s, _ in hsv) / n, 3),
        "mean_v": round(sum(v for _, _, v in hsv) / n, 3),
        "contrast": round(contrast, 3),
        "warmth": round(warm, 1),
        "colors": colors,
    })

    tw, th = 176, 235
    t = Image.new("RGB", (tw, th + 22), "#F2F2EE")
    crop = im.copy()
    crop.thumbnail((tw, th))
    t.paste(crop, ((tw - crop.width) // 2, (th - crop.height) // 2))
    ImageDraw.Draw(t).text((6, th + 4), f"{key}  {meta.get(key, '')[:16]}", fill="#222222")
    thumbs.append(t)

# two sheets of 25 (5×5) so each stays readable for the model
per_sheet = 25
cw, ch = 176, 257
cols = 5
for si in range(0, len(thumbs), per_sheet):
    chunk = thumbs[si:si + per_sheet]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), "#FFFFFF")
    for i, t in enumerate(chunk):
        sheet.paste(t, ((i % cols) * cw, (i // cols) * ch))
    sheet.save(SRC / f"contact-sheet-{si // per_sheet + 1}.jpg", quality=88)

out = RESEARCH / "01-color-stats.json"
out.write_text(json.dumps(records, ensure_ascii=False, indent=2))

print(f"samples: {len(records)}")
for r in records:
    top = " ".join(c["hex"] for c in r["colors"][:3])
    print(
        f"{r['id']} {r['ratio']:>5} blue={r['blue_share']:.2f} cyan={r['cyan_share']:.2f} "
        f"dark={r['dark_share']:.2f} pale={r['pale_share']:.2f} s={r['mean_s']:.2f} "
        f"v={r['mean_v']:.2f} ct={r['contrast']:.2f} warm={r['warmth']:.0f} {top} | {r['title'][:30]}"
    )
