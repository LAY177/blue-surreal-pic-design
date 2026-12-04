#!/usr/bin/env python3
"""Upscale a generated image to 4K without the usual "AI upscale" tells.

Three steps, in this order, because each one fixes a different artefact:
  1. Lanczos resize         — keeps edges clean but softens micro-contrast
  2. unsharp mask           — puts the micro-contrast back (radius ≈ long-edge/1600)
  3. matched fine grain     — hides the remaining resample smoothness

Pure resize produces the plastic, over-smooth look that makes upscaled images
obvious. Grain is not decoration here; it is the fix.
PIL-only (no numpy) so it runs anywhere the rest of the skill runs.

Usage:
  python3 scripts/upscale_4k.py in.jpg out.jpg --long-edge 3840
  python3 scripts/upscale_4k.py in.jpg out.jpg --grain 0        # no grain
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter


def add_grain(im: Image.Image, sigma: float) -> Image.Image:
    w, h = im.size
    noise = Image.effect_noise((w, h), sigma).convert("RGB")
    # (im + noise - 128) keeps the mean luminance unchanged
    return ImageChops.add(im, noise, scale=1.0, offset=-128)


def upscale(src: Path, dst: Path, long_edge: int, grain_sigma: float, sharpen: float):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    scale = long_edge / max(w, h)
    if scale <= 1.0:
        raise SystemExit(f"input already >= target ({w}x{h}); nothing to do")

    nw, nh = round(w * scale), round(h * scale)
    big = im.resize((nw, nh), Image.LANCZOS)

    if sharpen > 0:
        radius = max(0.8, long_edge / 1600)
        big = big.filter(ImageFilter.UnsharpMask(
            radius=radius, percent=int(60 * sharpen * 10), threshold=2))

    if grain_sigma > 0:
        # stronger on larger outputs: the resample smoothness scales with it
        big = add_grain(big, grain_sigma)

    ext = dst.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        big.save(dst, quality=95, subsampling=1, optimize=True)
    else:
        big.save(dst)
    return nw, nh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--long-edge", type=int, default=3840)
    ap.add_argument("--grain", type=float, default=6.0,
                    help="noise sigma, 4-9 is subtle; 0 disables")
    ap.add_argument("--sharpen", type=float, default=0.5)
    a = ap.parse_args()
    w, h = upscale(Path(a.src), Path(a.dst), a.long_edge, a.grain, a.sharpen)
    print(f"{a.dst}  {w}x{h}")


if __name__ == "__main__":
    main()
