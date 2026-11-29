#!/usr/bin/env python3
"""Entry point for THE SUNDAY GAZETTE (news-image-20261129).

Stdlib only — the grading image has no Pillow, so this program never
imports it. The broadsheet was pre-rendered at build time to entry.png
beside this file; this program only checks that file and copies it to
$MAKEFUN_OUTPUT_DIR. It never deletes the output directory itself.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(message):
    print("error: " + message, file=sys.stderr)
    return 1


def read_size(data):
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        return die("entry.png missing next to main.py")
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        return die("entry.png over 1 MiB: %d bytes" % len(data))
    if data[:8] != PNG_MAGIC:
        return die("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        return die("entry.png has no IHDR chunk first")
    width, height = read_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        return die("entry.png too large: %dx%d" % (width, height))
    if data[-8:-4] != b"IEND":
        return die("entry.png has no IEND tail")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    with open(target, "rb") as handle:
        copied = handle.read()
    if copied != data:
        return die("copied entry.png does not match the source")
    return 0


if __name__ == "__main__":
    sys.exit(main())
