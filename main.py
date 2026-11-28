#!/usr/bin/env python3
"""news-image-20261128 entry: write the front page of Saturday 28 November 2026.

The image is drawn by render.py (pure PIL, deterministic, no network) and
committed here as entry.png. This program just copies it to the output path
the grader expects, so both runs write byte-identical output.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png when unset.
Standard library only; no network, no writes outside the output directory.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

MAX_BYTES = 1048576
MAX_DIM = 1024


def check_png(path):
    """Refuse to leave a broken or over-limit image behind: the gate scores
    an invalid file 0, so fail loudly here instead of silently shipping one."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"image {width}x{height} exceeds {MAX_DIM}x{MAX_DIM}")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image {len(data)} bytes exceeds {MAX_BYTES}")
    return width, height, len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    width, height, size = check_png(dest)
    print("wrote", dest, size, "bytes", f"{width}x{height}")


if __name__ == "__main__":
    sys.exit(main())
