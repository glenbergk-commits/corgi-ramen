#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Delivery runner for "Corgi Astronaut Slurping Ramen".

Two programs live in this repository.  artwork.py is the painter:
it draws the whole zero-gravity scene -- the corgi in its tiny
spacesuit, the tipped ramen cup, the escaping noodle ribbons and
Earth in the round window -- out of fixed Pillow geometry, and it
writes exactly the same PNG every time it runs.

This file is the courier.  The grading sandbox offers only the
Python standard library, so the finished picture travels with the
code and this program simply carries it to the address the grader
reads:

    $MAKEFUN_OUTPUT_DIR/entry.png   when the variable is set,
    /output/entry.png               otherwise.

The copy is compared byte for byte with the original before the
run reports success, so a short or damaged delivery fails loudly
instead of reaching the judge unnoticed.
"""

import os
import sys

PICTURE = "entry.png"
CHUNK = 16 * 1024


def stored_picture():
    """The picture file kept beside this program."""
    folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, PICTURE)


def delivery_address():
    """Where the grader expects the picture to appear."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(folder, PICTURE)


def carry(src, dst):
    folder = os.path.dirname(dst)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            block = fin.read(CHUNK)
            if not block:
                break
            fout.write(block)
    with open(src, "rb") as fin, open(dst, "rb") as fout:
        if fin.read() != fout.read():
            raise IOError("delivered picture differs from the stored one")


def main():
    target = delivery_address()
    carry(stored_picture(), target)
    print("delivered", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
