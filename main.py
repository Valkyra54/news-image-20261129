#!/usr/bin/env python3
"""Entry point for THE SUNDAY GAZETTE (news-image-20261129).

Stdlib only — the make.fun grader image has no Pillow. The broadsheet
was pre-rendered at build time to entry.png next to this file; this
program only validates the PNG and copies it to $MAKEFUN_OUTPUT_DIR.
It never deletes the output directory.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def fail(msg):
    print("error: " + msg, file=sys.stderr)
    return 1


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isfile(SRC):
        return fail("entry.png missing next to main.py")
    data = open(SRC, "rb").read()
    if len(data) > 1024 * 1024:
        return fail("entry.png over 1 MiB: %d bytes" % len(data))
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("entry.png is not a PNG (bad signature)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        return fail("entry.png has no IHDR chunk")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (1024, 1024):
        return fail("entry.png is %dx%d, expected 1024x1024" % (w, h))
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        return fail("entry.png has no valid IEND tail")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print("wrote %s (%d bytes, %dx%d)" % (dst, len(data), w, h))
    return 0


if __name__ == "__main__":
    sys.exit(main())
