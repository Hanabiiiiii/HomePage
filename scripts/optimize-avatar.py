#!/usr/bin/env python3
"""Turn the animated avatar GIF into a much smaller animated WebP.

The default mode is lossless, so every frame keeps exactly the same
pixels: only the container/compression changes. Frame durations and the
loop count are carried over as well.

Usage (from the project root):

    python scripts/optimize-avatar.py
    python scripts/optimize-avatar.py --source X.gif --target Y.webp

The script verifies the result before returning: dimension, frame
count, per-frame duration and (for lossless output) a pixel by pixel
comparison against the source frames.
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

try:
    from PIL import Image, ImageSequence
except ImportError:  # pragma: no cover - guidance only
    sys.exit("Pillow is required: pip install pillow")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = PROJECT_ROOT / "src" / "assets" / "icons" / "logo.gif"
DEFAULT_TARGET = PROJECT_ROOT / "public" / "icon" / "logo.webp"


def read_gif(path: Path):
    with Image.open(path) as handle:
        frames = []
        durations = []

        for frame in ImageSequence.Iterator(handle):
            frames.append(frame.convert("RGBA"))
            durations.append(frame.info.get("duration") or 0)

        return frames, durations, handle.info.get("loop", 0)


def build_webp(frames, durations, loop, lossless=True, quality=90) -> bytes:
    buffer = io.BytesIO()

    frames[0].save(
        buffer,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=loop,
        lossless=lossless,
        quality=quality,
        method=6,
    )

    return buffer.getvalue()


def verify(source_frames, source_durations, data: bytes, lossless: bool) -> dict:
    with Image.open(io.BytesIO(data)) as handle:
        produced = []
        produced_durations = []

        for frame in ImageSequence.Iterator(handle):
            produced.append(frame.convert("RGBA"))
            produced_durations.append(frame.info.get("duration") or 0)

        size = handle.size

    if len(produced) != len(source_frames):
        raise ValueError("frame count differs")

    if size != source_frames[0].size:
        raise ValueError("dimension differs")

    if produced_durations != source_durations:
        raise ValueError("frame durations differ")

    if lossless:
        for index, (before, after) in enumerate(zip(source_frames, produced)):
            if before.tobytes() != after.tobytes():
                raise ValueError(f"frame {index} is not pixel identical")

    return {
        "frames": len(produced),
        "size": size,
        "durations": produced_durations,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    parser.add_argument(
        "--lossy",
        action="store_true",
        help="use lossy compression instead of the (default) lossless mode",
    )
    parser.add_argument("--quality", type=int, default=90)
    args = parser.parse_args()

    if not args.source.is_file():
        sys.exit(f"missing source: {args.source}")

    frames, durations, loop = read_gif(args.source)
    lossless = not args.lossy

    data = build_webp(frames, durations, loop, lossless, args.quality)
    report = verify(frames, durations, data, lossless)

    args.target.parent.mkdir(parents=True, exist_ok=True)
    args.target.write_bytes(data)

    before = args.source.stat().st_size
    after = len(data)

    print(
        "{source}: {before:.0f}KB -> {after:.0f}KB ({ratio:.0f}%), "
        "{frames} frame(s), verified".format(
            source=args.source.name,
            before=before / 1024,
            after=after / 1024,
            ratio=after / before * 100,
            frames=report["frames"],
        )
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
