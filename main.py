#!/usr/bin/env python3
"""The Plant Did It -- entry for "The Cat Clearly Did Not Knock Over That Mug".

The scene, in one square frame:

    A chubby orange tabby sits upright on a kitchen rug wearing the most
    convincing innocent face it owns: enormous round eyes aimed straight
    at the viewer, a tiny polite smile, ears up, tail curled neatly
    around its paws like a cat that has never caused a single problem
    in its entire life.

    One front paw, however, is busy. It points sideways, accusingly,
    at the potted houseplant standing next to the cat. The plant's
    broad green leaves are splashed and dripping with brown coffee.
    In the foreground a ceramic mug lies freshly knocked over on its
    side, its coffee puddled glossy across the wooden floorboards,
    the spill trailing suspiciously toward the plant pot.

    The cat is framing the plant. The plant, being a plant, cannot
    defend itself. That is the whole joke, and it lands at a glance:
    calm cat, tipped mug, spilled coffee, and a look that says the
    cat was never anywhere near any of it.

Why this angle: the field is crowded with halos, paw-print trails,
asleep-on-duty cats and generic "not me" faces. Blaming a specific,
silent, coffee-splashed bystander is a sharper story -- misdirection
instead of denial -- and the pointing paw gives the eye a clear path
from the innocent face, to the accused plant, down to the fallen mug.

How the entry is delivered:

    * artwork.png sits beside this file in the repository: a square
      1024x1024 PNG, palette-quantised so it stays well under the
      one-mebibyte gate while keeping the illustration's warm flat
      colours and clean edges intact.
    * This program reads that PNG from the repository folder (found
      via __file__, never from the network and never embedded as
      base64 text) and copies its bytes, unchanged, to entry.png in
      the output directory the grader provides through the
      MAKEFUN_OUTPUT_DIR environment variable.
    * Standard library only. No imports beyond os, sys and pathlib,
      so the program runs in the grader's clean sandbox exactly as
      it runs here.
    * The copy is verified by re-reading the written file and
      comparing its length with the source, and the PNG signature
      is checked before anything is written, so a truncated or
      wrong file fails loudly instead of silently.

Exit status is zero only when entry.png has been written in full.
"""

import os
import struct
import sys
from pathlib import Path

# The artwork that ships in this repository, beside main.py.
ARTWORK_NAME = "artwork.png"

# The file name the grader's gate and judge expect in the output dir.
ENTRY_NAME = "entry.png"

# First eight bytes of every PNG file, checked before copying.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The gate: at most one mebibyte, exactly 1024 by 1024 pixels.
MAX_ENTRY_BYTES = 1_048_576


def repository_dir() -> Path:
    """Folder holding this file, wherever the grader unpacked the repo."""
    return Path(__file__).resolve().parent


def load_artwork() -> bytes:
    """Read the shipped PNG and sanity-check it before delivery."""
    source = repository_dir() / ARTWORK_NAME
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{ARTWORK_NAME} is not a PNG file")
    if len(data) > MAX_ENTRY_BYTES:
        raise ValueError(
            f"{ARTWORK_NAME} is {len(data)} bytes, over the "
            f"{MAX_ENTRY_BYTES}-byte gate"
        )
    # The IHDR chunk follows the signature: length, type, then the
    # width and height as big-endian 32-bit integers at offset 16.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(
            f"{ARTWORK_NAME} is {width}x{height}, "
            "the gate wants exactly 1024x1024"
        )
    return data


def deliver(data: bytes) -> Path:
    """Write the artwork bytes to entry.png in the grader output dir."""
    os.makedirs(os.environ["MAKEFUN_OUTPUT_DIR"], exist_ok=True)
    with open(os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png"), "wb") as handle:
        handle.write(data)
    # Verify the write landed whole; a short write must not pass.
    with open(os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png"), "rb") as handle:
        written = handle.read()
    if written != data:
        raise IOError(
            f"entry.png verify failed: wrote {len(data)} bytes, "
            f"read back {len(written)}"
        )
    return Path(os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png"))


def main() -> int:
    """Copy the framed-plant artwork to the grader's entry.png."""
    try:
        artwork = load_artwork()
        destination = deliver(artwork)
    except (KeyError, OSError, ValueError) as error:
        print(f"the-plant-did-it: {error}", file=sys.stderr)
        return 1
    print(
        f"the-plant-did-it: wrote {destination} "
        f"({len(artwork)} bytes, cat innocent, plant framed)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
