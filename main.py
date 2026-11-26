#!/usr/bin/env python3
"""Copy the pre-rendered front page to the output directory.

The entry image is drawn offline by compose.py and stored in this
repository as entry.png. This program only checks that file and hands
an unchanged copy to the grader. It needs nothing beyond the standard
library, so it runs in a bare Python 3.13 image.
"""
import hashlib
import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576


def fail(message):
    print("error:", message, file=sys.stderr)
    return 1


def main():
    try:
        with open(SOURCE, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail(f"cannot read entry.png: {exc}")

    if data[:8] != PNG_MAGIC:
        return fail("entry.png does not start with the PNG signature")
    if len(data) > MAX_BYTES:
        return fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        return fail(f"entry.png is {width}x{height}, expected 1024x1024")

    # The grader sets MAKEFUN_OUTPUT_DIR; without it, prefer a real
    # /output directory when one exists, and fall back to the cwd.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else os.getcwd()
    )
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)

    with open(target, "rb") as handle:
        copied = handle.read()
    if copied != data:
        return fail("copied file differs from entry.png")

    print(f"wrote {target}: {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
