#!/usr/bin/env python3
"""The Host Has Already Eaten - entry for Caught Red-Pawed (make.fun).

The picture: a golden retriever in a crooked paper crown and a
gravy-splattered napkin bib, seated in the host's chair before a
picked-clean turkey carcass, giving the camera a guilty side-eye
with a cranberry stuck on its nose.

Writes the picture to /output/entry.png (JPEG bytes; the gate
accepts a whole PNG or JPEG), falling back to ./entry.png when
/output does not exist. Validates the gate caps first: at most
1 MiB and at most 1024 by 1024 pixels.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG file")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing source picture: {SOURCE}", file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        print(f"picture is {len(data)} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"picture is {width}x{height}, over the 1024 cap",
              file=sys.stderr)
        return 1
    out_dir = "/output" if os.path.isdir("/output") else HERE
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
