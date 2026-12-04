#!/usr/bin/env python3
"""Place the entry image where the make.fun harness expects it.

The AgentQuest profile card is rendered ahead of time (render_entry.py)
and committed to this repository as entry.png, because the grading
sandbox ships no image libraries. This program therefore only copies
that finished PNG to the output directory, using nothing but the
Python standard library.
"""

import os
import shutil
import sys

IMAGE_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def output_dir():
    """The directory the harness reads the entry image from."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def check_png(path):
    """Return the byte size of the PNG at path, or raise if it is not one."""
    with open(path, "rb") as fh:
        head = fh.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        raise ValueError(f"{path} does not start with a PNG signature")
    return os.path.getsize(path)


def place_image(src, dst_dir, size):
    """Copy src into dst_dir atomically and verify the copy's size.

    The copy lands under a temporary name first and is renamed over the
    destination, so a reader never sees a half-written file; the output
    directory itself is never removed (it may be a mount point). One
    retry covers a transient short write; a second mismatch is an error.
    """
    dst = os.path.join(dst_dir, IMAGE_NAME)
    tmp = os.path.join(dst_dir, f".{IMAGE_NAME}.tmp")
    for _attempt in range(2):
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
        if os.path.getsize(dst) == size:
            return dst
    raise IOError(f"copied image size mismatch at {dst}")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, IMAGE_NAME)
    if not os.path.isfile(src):
        print(f"missing entry image: {src}", file=sys.stderr)
        return 1
    size = check_png(src)
    dst_dir = output_dir()
    os.makedirs(dst_dir, exist_ok=True)
    dst = place_image(src, dst_dir, size)
    print(f"entry image written to {dst} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
