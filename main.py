"""Publish the 27 November 2026 world-news broadsheet image.

This program takes the finished broadsheet picture that ships next to it
(``entry.png``) and places an exact copy at the location the harness expects.

What it guarantees:

* the picture really is a PNG, really is 1024 by 1024 pixels, and really is
  no bigger than one mebibyte -- anything else is rejected before a copy is
  attempted;
* the copy lands in the directory named by the ``MAKEFUN_OUTPUT_DIR``
  environment variable, falling back to ``/output`` when that variable is
  absent or empty, and the directory is created when it does not exist yet;
* the delivered file is byte-for-byte identical to the bundled picture and
  carries the usual readable-by-everyone permissions (0644).

The program never touches the network and never changes the picture. Run it
as many times as you like: every run produces the same file.

How the checks work, in plain terms: the first eight bytes are compared
against the PNG signature, then the IHDR chunk is unpacked to read the
declared width and height, and the total file size is measured against the
one-mebibyte ceiling. Only a picture that passes all three checks is copied.
After the copy, the delivered file is read back and compared with the
original byte for byte and byte count for byte count, so a truncated or
corrupted write can never pass silently.
"""

import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# The eight bytes every PNG file begins with.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error to stderr and stop with a non-zero exit code."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def picture_path():
    """Return the absolute path of the bundled picture next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def check_picture(path):
    """Read the picture and refuse to continue if it breaks any rule."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")

    if len(data) > MAX_BYTES:
        fail(
            f"{path} is {len(data)} bytes, which breaks the rule that the "
            f"entry image must stay within {MAX_BYTES} bytes"
        )

    if not data.startswith(PNG_MAGIC):
        fail(f"{path} does not start with the PNG signature bytes")

    if len(data) < 33:
        fail(f"{path} is too short to hold a PNG header chunk")

    chunk_length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or chunk_length != 13:
        fail(
            f"{path} is missing a well-formed IHDR chunk right after the "
            f"PNG signature, so its dimensions cannot be trusted"
        )

    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(
            f"{path} is {width} by {height} pixels, but the rules require "
            f"exactly {EXPECTED_WIDTH} by {EXPECTED_HEIGHT}"
        )

    return data


def output_directory():
    """Resolve where the copy should go, creating the directory if needed."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        os.makedirs(chosen, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {chosen}: {exc}")
    return chosen


def deliver(data, destination):
    """Write the bytes to the destination and confirm the copy is exact."""
    try:
        with open(destination, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail(f"cannot write {destination}: {exc}")

    try:
        os.chmod(destination, 0o644)
    except OSError as exc:
        fail(f"cannot set permissions on {destination}: {exc}")

    try:
        with open(destination, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail(f"cannot read back {destination} for verification: {exc}")

    if len(written) != len(data):
        fail(
            f"{destination} is {len(written)} bytes, but {SOURCE_NAME} is "
            f"{len(data)} bytes, so the copy is incomplete"
        )

    if written != data:
        fail(f"{destination} does not match {SOURCE_NAME} after copying")


def main():
    source = picture_path()
    data = check_picture(source)
    destination = os.path.join(output_directory(), DEST_NAME)
    deliver(data, destination)
    print(f"Wrote {destination} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
