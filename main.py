#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

Writes the entry picture -- a tiny, earnest, flour-dusted kitchen robot
proudly hoisting a hilariously lopsided sourdough loaf overhead like a
trophy -- to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

The picture ships in this repository as artwork.jpg (1024x1024 JPEG,
under the 1 MiB gate cap; the gate accepts PNG or JPEG bytes at that
path). This program copies those exact bytes out, so every run is
byte-identical: no network, no randomness, no clock, stdlib only.
"""

import os
import sys

MAX_BYTES = 1_048_576  # 1 MiB gate cap


def find_artwork() -> str:
    """Locate artwork.jpg next to this file (the repository layout)."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "artwork.jpg"),
        os.path.join(os.getcwd(), "artwork.jpg"),
        "/bot/artwork.jpg",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("artwork.jpg not found beside main.py")


def main() -> int:
    with open(find_artwork(), "rb") as fh:
        data = fh.read()

    # Gate self-check: whole JPEG, within the size cap.
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise ValueError("artwork.jpg is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over 1 MiB")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print(f"wrote {out_path} 1024x1024 JPEG {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
