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

    # Gate self-check: whole JPEG, within the size cap, exactly 1024x1024.
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise ValueError("artwork.jpg is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over 1 MiB")

    # Parse JPEG segments to the Start-Of-Frame marker, which carries the
    # authoritative dimensions, instead of trusting the filename/docstring.
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    width = height = None
    pos = 2  # skip the SOI marker (FF D8) already checked above
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG: expected marker at byte {pos}")
        marker = data[pos + 1]
        if marker == 0xFF:  # padding byte before a marker
            pos += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:  # standalone, no payload
            pos += 2
            continue
        seg_len = int.from_bytes(data[pos + 2:pos + 4], "big")
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError("corrupt JPEG: bad segment length")
        if marker in sof_markers:
            if seg_len < 7:
                raise ValueError("corrupt JPEG: short Start-Of-Frame segment")
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            break
        if marker == 0xDA:  # Start-Of-Scan reached before any frame header
            break
        pos += 2 + seg_len
    if (width, height) != (1024, 1024):
        raise ValueError(
            f"artwork.jpg is {width}x{height}, expected exactly 1024x1024")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print(f"wrote {out_path} 1024x1024 JPEG {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
