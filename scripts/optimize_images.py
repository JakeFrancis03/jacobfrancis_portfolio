"""Resize and compress images for the web.

Usage:
    python scripts/optimize_images.py SOURCE [SOURCE ...] [--out assets/img] [--max 1800]

Each SOURCE can be an image file or a folder of images. Output files are
saved as high-quality JPEGs (or PNGs when the image has transparency) with
the longest side capped at --max pixels. Existing outputs are overwritten.
"""
import argparse
from pathlib import Path

from PIL import Image

EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}


def optimize(src: Path, out_dir: Path, max_side: int) -> Path:
    im = Image.open(src)
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    has_alpha = im.mode in ("RGBA", "LA") and im.getextrema()[-1][0] < 255
    out_dir.mkdir(parents=True, exist_ok=True)
    if has_alpha:
        dest = out_dir / (src.stem + ".png")
        im.save(dest, optimize=True)
    else:
        dest = out_dir / (src.stem + ".jpg")
        im.convert("RGB").save(dest, quality=84, optimize=True, progressive=True)
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out", default="assets/img")
    ap.add_argument("--max", type=int, default=1800)
    args = ap.parse_args()
    out_dir = Path(args.out)
    for s in args.sources:
        p = Path(s)
        files = sorted(f for f in p.iterdir() if f.suffix.lower() in EXTS) if p.is_dir() else [p]
        for f in files:
            dest = optimize(f, out_dir, args.max)
            print(f"{f.name} -> {dest} ({dest.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
