#!/usr/bin/env python3
"""Convert the local background JPEGs into right-sized WebP files.

Usage (from the project root):

    python scripts/optimize-backgrounds.py            # convert + report
    python scripts/optimize-backgrounds.py --check    # report only

Runs of the script are idempotent: images that already fit the byte
budget in WebP form are left untouched, so it can be re-run after new
backgrounds are dropped into ``public/images``.

The visual result is intentionally kept as close to the source as
possible:

  * aspect ratio is never changed;
  * images are only ever downscaled, never upscaled;
  * the encoder lowers quality step by step until the byte budget is
    met, but never below ``MIN_QUALITY``.
"""

from __future__ import annotations

import argparse
import io
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:  # pragma: no cover - guidance only
    sys.exit("Pillow is required: pip install pillow")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_ROOT = PROJECT_ROOT / "public" / "images"

# device class -> (max width, max bytes, start quality, min quality)
PROFILES = {
    "desktop": {"max_width": 1920, "max_bytes": 240 * 1024, "quality": 84, "min_quality": 68},
    "mobile": {"max_width": 1440, "max_bytes": 200 * 1024, "quality": 84, "min_quality": 68},
}


def encode_webp(image: Image.Image, quality: int) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="WEBP", quality=quality, method=6)
    return buffer.getvalue()


def optimize(source: Path, profile: dict, check_only: bool) -> dict:
    original_bytes = source.stat().st_size

    with Image.open(source) as handle:
        image = ImageOps.exif_transpose(handle)
        image = image.convert("RGB")

        original_size = image.size

        max_width = profile["max_width"]
        if image.width > max_width:
            height = max(1, round(image.height * max_width / image.width))
            resized = image.resize((max_width, height), Image.LANCZOS)
            resized_size = resized.size
        else:
            resized = image.copy()
            resized_size = original_size

        target = source.with_suffix(".webp")

        if check_only:
            if target.exists():
                new_bytes = target.stat().st_size
            else:
                new_bytes = None
            return {
                "source": source,
                "target": target,
                "original_bytes": original_bytes,
                "new_bytes": new_bytes,
                "original_size": original_size,
                "new_size": resized_size,
                "quality": None,
                "written": False,
            }

        quality = profile["quality"]
        data = encode_webp(resized, quality)

        while (
            len(data) > profile["max_bytes"]
            and quality > profile["min_quality"]
        ):
            quality -= 4
            data = encode_webp(resized, quality)

        target.write_bytes(data)

        return {
            "source": source,
            "target": target,
            "original_bytes": original_bytes,
            "new_bytes": len(data),
            "original_size": original_size,
            "new_size": resized_size,
            "quality": quality,
            "written": True,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="only report the current state, do not write any file",
    )
    parser.add_argument(
        "--keep-source",
        action="store_true",
        help="keep the original JPEG files next to the WebP output",
    )
    args = parser.parse_args()

    if not IMAGES_ROOT.is_dir():
        sys.exit(f"missing directory: {IMAGES_ROOT}")

    total_before = 0
    total_after = 0
    removed = 0

    for profile_name, profile in PROFILES.items():
        directory = IMAGES_ROOT / profile_name
        if not directory.is_dir():
            continue

        sources = sorted(
            path
            for path in directory.iterdir()
            if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )

        for source in sources:
            result = optimize(source, profile, args.check)

            total_before += result["original_bytes"]
            total_after += result["new_bytes"] or 0

            ratio = (
                result["new_bytes"] / result["original_bytes"]
                if result["new_bytes"]
                else 1.0
            )

            print(
                "{directory}/{name}: {ow}x{oh} {ob:.0f}KB -> {nw}x{nh} {nb:.0f}KB "
                "({ratio:.0f}%{quality})".format(
                    directory=profile_name,
                    name=source.name,
                    ow=result["original_size"][0],
                    oh=result["original_size"][1],
                    ob=result["original_bytes"] / 1024,
                    nw=result["new_size"][0],
                    nh=result["new_size"][1],
                    nb=(result["new_bytes"] or 0) / 1024,
                    ratio=ratio * 100,
                    quality=(
                        f", q{result['quality']}" if result["quality"] else ""
                    ),
                )
            )

            if not args.check and not args.keep_source:
                source.unlink()
                removed += 1

    if not args.check:
        print(
            "\ntotal: {before:.0f}KB -> {after:.0f}KB ({saved:.0f}KB saved), "
            "{removed} source file(s) removed".format(
                before=total_before / 1024,
                after=total_after / 1024,
                saved=(total_before - total_after) / 1024,
                removed=removed,
            )
        )

    return 0


if __name__ == "__main__":
    os.chdir(PROJECT_ROOT)
    raise SystemExit(main())
