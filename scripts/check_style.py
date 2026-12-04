#!/usr/bin/env python3
"""Objective style gate for a generated 蓝调超现实 image.

"Does it look right" is still the primary judge; this is the second opinion.
All thresholds are calibrated on the 50 collected samples (blue-dominant subset,
n=21), not invented:

  metric      p05    p25    med    p75    p95
  blue_share  0.549  0.581  0.742  0.881  0.953
  warm_share  0.000  0.000  0.002  0.009  0.108
  mean_v      0.276  0.384  0.558  0.661  0.795
  contrast    0.290  0.506  0.647  0.741  0.859

Three lessons from actually generating against this gate (kept here so nobody
has to relearn them):

1. `top1_bright` (mean luminance of the brightest 1%) matters more than global
   contrast. A frame can be 97% black and still read as flat if nothing inside
   it is genuinely bright. Reference sample 14 has mean_v 0.08 but the flower
   tips still hit near-white.
2. Global `contrast` is a soft signal, not a hard one: the 发光植物 and 巨大天体
   recipes live legitimately at 0.10–0.20.
3. `mean_v` must be judged per recipe. 02 孤独光源 lives at 0.40–0.60; 03 发光
   植物 at 0.06–0.25. Applying one range to both is how you end up "fixing" a
   good image into a bad one.

Usage:
  python3 scripts/check_style.py image.jpg [--recipe 03]
"""
import argparse
import colorsys
import sys
from pathlib import Path

from PIL import Image

# recipe id -> (mean_v low, mean_v high)
KEY_RANGE = {
    "01": (0.24, 0.82),
    "02": (0.24, 0.72),
    "03": (0.05, 0.36),
    "04": (0.24, 0.90),
    "05": (0.40, 0.92),
    "06": (0.05, 0.62),
    "07": (0.40, 0.92),
}


def measure(path: Path) -> dict:
    im = Image.open(path).convert("RGB")
    small = im.resize((90, 120), Image.LANCZOS)
    px = list(small.getdata())
    hsv = [colorsys.rgb_to_hsv(*(c / 255 for c in p)) for p in px]
    n = len(px)
    vs = sorted(v for h, s, v in hsv)

    # brightest 1% : the "bead" — must be genuinely bright, not just lighter
    k = max(1, int(n * 0.01))
    top1 = sum(vs[-k:]) / k

    blue = sum(1 for h, s, v in hsv if 195 <= h * 360 <= 240 and s > 0.10) / n
    warm = sum(1 for h, s, v in hsv
               if (h * 360 < 60 or h * 360 > 330) and s > 0.25 and v > 0.45) / n
    dark = sum(1 for h, s, v in hsv if v < 0.25) / n
    pale = sum(1 for h, s, v in hsv if v > 0.80 and s < 0.20) / n

    # hue of the shadow mass: is the darkness blue-black or muddy brown?
    dark_hue = [h * 360 for h, s, v in hsv if v < 0.30 and s > 0.15]
    shadow_hue = (sum(dark_hue) / len(dark_hue)) if dark_hue else None

    hi = vs[int(n * 0.95)]
    ys = [i // 90 for i, (h, s, v) in enumerate(hsv) if v >= hi]

    return {
        "blue_share": blue,
        "warm_share": warm,
        "top1_bright": top1,
        "contrast": hi - vs[int(n * 0.05)],
        "mean_v": sum(vs) / n,
        "mean_s": sum(s for h, s, v in hsv) / n,
        "dark_share": dark,
        "pale_share": pale,
        "shadow_hue": shadow_hue,
        "glow_y": (sum(ys) / len(ys) / 120) if ys else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--recipe", default="02", choices=list(KEY_RANGE))
    a = ap.parse_args()
    path = Path(a.image)
    m = measure(path)
    lo_v, hi_v = KEY_RANGE[a.recipe]

    checks = [
        ("blue_share",  m["blue_share"], 0.45, 1.00, False,
         "低于 0.45 = 可能不是单色蓝；近黑帧色相未定义，此项会失真，需人工确认"),
        ("warm_share",  m["warm_share"], 0.00, 0.12, True,
         "高于 0.12 = 暖色成片，退化成日落片"),
        ("top1_bright", m["top1_bright"], 0.55, 1.00, True,
         "最亮 1% 不够亮 = 没有'珠子'，整张塌成灰糊；加亮部，不要加饱和"),
        ("mean_v",      m["mean_v"], lo_v, hi_v, True,
         f"配方 {a.recipe} 的中间调应在 {lo_v}–{hi_v}"),
        ("contrast",    m["contrast"], 0.10, 1.00, False,
         "低于 0.29（样本 p05）时检查是否缺亮块"),
        ("mean_s",      m["mean_s"], 0.15, 0.95, False,
         "偏离区间 = 要么退成灰，要么艳成塑料"),
        ("dark_share",  m["dark_share"], 0.00, 0.92, False,
         "低于 0.10 时检查是否还有剪影层"),
    ]

    failed = []
    print(f"{path.name}  {Image.open(path).size[0]}x{Image.open(path).size[1]}  recipe {a.recipe}")
    print(f"{'metric':13}{'value':>8}   {'ok range':>13}")
    for name, v, lo, hi, hard, note in checks:
        ok = lo <= v <= hi
        if not ok and hard:
            failed.append((name, note))
        print(f"{name:13}{v:>8.3f}   {lo:>5.2f}-{hi:<6.2f} "
              f"{'PASS' if ok else ('FAIL' if hard else 'warn')}")
    if m["glow_y"] is not None:
        print(f"{'glow_y':13}{m['glow_y']:>8.2f}   (0=top,1=bottom; 样本中位 0.44)")
    if m["shadow_hue"] is not None:
        h = m["shadow_hue"]
        ok = 195 <= h <= 265
        print(f"{'shadow_hue':13}{h:>8.0f}°  (暗部色相；不在 195–265° 说明暗部发褐/发绿)")
        if not ok:
            print("              ⚠ 暗部偏暖，加 'the darkness holds a blue cast'")

    if failed:
        print("\nHARD FAIL:", ", ".join(k for k, _ in failed))
        for k, note in failed:
            print(f"  - {k}: {note}")
        print("按 prompt-compiler.md 第 6 节：只改一个变量重出一次。")
        sys.exit(1)
    print("\nPASS — 数值层面命中风格基准")


if __name__ == "__main__":
    main()
