#!/usr/bin/env python3
"""Composition statistics for the 蓝调超现实 samples.

For each cover we compute, on a 90x160 normalized grid:
  row/col luminance profiles, thirds brightness share, centroid of the
  brightest 5% (the glow), centroid of the darkest 30% (the silhouette
  mass), and a silhouette-vs-glow vertical split. This turns "looks like
  the light comes from the lower left" into numbers.

Usage: python3 scripts/analyze_composition.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
JPG = ROOT / "references" / "sources" / "covers" / "jpg"
RESEARCH = ROOT / "references" / "research"

W, H = 90, 160
rows = []
for f in sorted(JPG.glob("*.jpg")):
    im = Image.open(f).convert("L").resize((W, H))
    px = list(im.getdata())
    lum = [[px[y * W + x] for x in range(W)] for y in range(H)]
    flat = sorted(px)

    def mean_band(y0, y1):
        vals = [lum[y][x] for y in range(y0, y1) for x in range(W)]
        return sum(vals) / len(vals) / 255

    third_top = mean_band(0, H // 3)
    third_mid = mean_band(H // 3, 2 * H // 3)
    third_bot = mean_band(2 * H // 3, H)

    hi_thr = flat[int(0.95 * len(flat))]
    lo_thr = flat[int(0.30 * len(flat))]
    hi_pts = [(x, y) for y in range(H) for x in range(W) if lum[y][x] >= hi_thr]
    lo_pts = [(x, y) for y in range(H) for x in range(W) if lum[y][x] <= lo_thr]

    def centroid(pts):
        if not pts:
            return [None, None]
        return [round(sum(p[0] for p in pts) / len(pts) / W, 2),
                round(sum(p[1] for p in pts) / len(pts) / H, 2)]

    hx, hy = centroid(hi_pts)
    lx, ly = centroid(lo_pts)

    # horizontal split: is the brightest half left or right?
    left = sum(lum[y][x] for y in range(H) for x in range(W // 2))
    right = sum(lum[y][x] for y in range(H) for x in range(W // 2, W))

    rows.append({
        "id": f.stem,
        "third_top": round(third_top, 3),
        "third_mid": round(third_mid, 3),
        "third_bot": round(third_bot, 3),
        "glow_x": hx, "glow_y": hy,
        "mass_x": lx, "mass_y": ly,
        "hi_share": round(len(hi_pts) / (W * H), 3),
        "left_bias": round(left / (left + right), 3),
        "brightest_third": (
            "top" if third_top >= max(third_mid, third_bot)
            else "mid" if third_mid >= third_bot else "bot"
        ),
    })

(RESEARCH / "02-composition-stats.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=2))

import statistics as st

n = len(rows)
print(f"samples: {n}")
for key in ("third_top", "third_mid", "third_bot"):
    print(f"{key:11} 均值 {st.mean(r[key] for r in rows):.3f}")
print("最亮三分之一分布:",
      {k: sum(1 for r in rows if r['brightest_third'] == k) for k in ('top', 'mid', 'bot')})
gy = [r["glow_y"] for r in rows if r["glow_y"] is not None]
print(f"亮点质心纵向 均值 {st.mean(gy):.2f}  中位 {st.median(gy):.2f}"
      f"  下半部占比 {sum(1 for y in gy if y > 0.5) / len(gy):.0%}")
gx = [r["glow_x"] for r in rows if r["glow_x"] is not None]
print(f"亮点质心横向 均值 {st.mean(gx):.2f}  居中带(0.35-0.65)占比 "
      f"{sum(1 for x in gx if 0.35 <= x <= 0.65) / len(gx):.0%}")
print(f"最亮 5% 面积占比 均值 {st.mean(r['hi_share'] for r in rows):.3f}")
print(f"左亮偏置 均值 {st.mean(r['left_bias'] for r in rows):.3f}")
