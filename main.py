#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — entry generator.

Writes a single overhead photograph of a legendary one-egg breakfast to
/output/entry.png: a glossy sunny-side-up egg whose golden yolk rises like
the sun over thick sourdough toast, ringed by smashed avocado and sauteed
spinach hills, blistered cherry tomatoes, crispy shallots, chives and a
drizzle of chili oil, steam curling up beside a cup of black coffee.

The image is embedded as base64 in image_data.py, so this program needs
nothing beyond the Python standard library.
"""

import base64
import os
import struct
import sys

from image_data import IMAGE_B64

DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # 1 MiB gate limit
MAX_DIM = 1024


def png_dimensions(data):
    """Return (width, height) parsed from a PNG IHDR chunk."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    output = os.environ.get("OUTPUT_PATH", DEFAULT_OUTPUT)
    data = base64.b64decode(IMAGE_B64)

    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image is {width}x{height}, over the {MAX_DIM}px gate")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB gate")

    parent = os.path.dirname(os.path.abspath(output))
    try:
        os.makedirs(parent, exist_ok=True)
        with open(output, "wb") as fh:
            fh.write(data)
    except OSError:
        # Fallback for environments where /output is not writable.
        output = os.path.join(os.getcwd(), "output", "entry.png")
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "wb") as fh:
            fh.write(data)

    print(f"wrote {output}: {len(data)} bytes, {width}x{height} PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
