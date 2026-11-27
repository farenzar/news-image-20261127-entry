#!/usr/bin/env python3
"""Ship the finished 27 November 2026 front page.

"One Day on Earth" is a 1024x1024 broadsheet that sums up Friday
27 November 2026 in one image: 36 dated stories, three hero stories,
a world map, and a date-check box. The picture was drawn once, ahead of
time, and committed to this repository as entry.png.

This program does the one remaining job: it copies entry.png, byte for
byte, into the output directory named by MAKEFUN_OUTPUT_DIR (or /output
when that variable is unset), and reports the path and size. It creates
the output directory if needed, never deletes anything, uses only the
Python standard library, and touches no network.
"""

import os
import shutil

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        raise SystemExit("entry.png not found in the repository: " + source)
    with open(source, "rb") as handle:
        magic = handle.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        raise SystemExit("entry.png is not a PNG file: " + source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    expected = os.path.getsize(source)
    shutil.copyfile(source, target)
    actual = os.path.getsize(target)
    if actual != expected:
        raise SystemExit("copy incomplete: %s is %d bytes, expected %d"
                         % (target, actual, expected))
    print("copied %s -> %s (%d bytes)" % (source, target, actual))


if __name__ == "__main__":
    main()
