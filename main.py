#!/usr/bin/env python3
"""Entry for make.fun bounty news-image-20261127.

Writes the image that sums up the world's news of Friday
27 November 2026 to /output/entry.png.

The image is a broadsheet drawn for this bounty: masthead with the
date, three lead stories (US tariff salvo splitting allies; Zelenskyy
warning Russia may hit the power grid again; the Thanksgiving storm
halting the Macy's parade), twelve pictured stories, a world map with
pins, thirty numbered briefs, a numbers strip and a timeline of the
day — 45 stories across 8 regions in all. It is stored in this
repository as entry.png (1024x1024, under 1 MiB).

Output contract: the program copies entry.png byte-for-byte to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (default ``/output/entry.png``),
sets mode 0644 on the copy, and verifies the copy matches the asset
in both size and content before reporting success.

Standard library only, no network, fully deterministic: every run
copies the same bytes to the same path.
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"

MAX_BYTES = 1_048_576  # 1 MiB, the bounty cap
EXPECTED_SIZE = (1024, 1024)


def validate_png(path: Path) -> None:
    """Check the bundled image meets the bounty limits, stdlib only.

    Verifies the PNG signature, the IHDR dimensions (1024x1024) and
    the 1 MiB size cap, so a bad asset fails loudly instead of
    submitting an invalid entry. Every failure names the offending
    file and the limit it broke, so the cause is obvious from the
    error alone.
    """
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(
            f"image asset too large: {path} is {len(data)} bytes, "
            f"over the {MAX_BYTES}-byte (1 MiB) cap"
        )
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(
            f"image asset is not a PNG file: {path} "
            "does not start with the PNG signature"
        )
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise SystemExit(
            f"image asset has no IHDR chunk: {path} is truncated or corrupt"
        )
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(
            f"image asset is {width}x{height}, want "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}: {path}"
        )


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"missing image asset: {SOURCE}")
    validate_png(SOURCE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(SOURCE, target)
    os.chmod(target, 0o644)
    # Verify the copy matches the asset exactly: same size and same
    # bytes. A truncated or altered copy must fail loudly, never
    # silently become the submitted entry.
    if target.stat().st_size != SOURCE.stat().st_size:
        raise SystemExit(
            f"copied image size does not match the asset: "
            f"{target} is {target.stat().st_size} bytes, "
            f"asset is {SOURCE.stat().st_size} bytes"
        )
    if target.read_bytes() != SOURCE.read_bytes():
        raise SystemExit(f"copied image content does not match the asset: {target}")
    print(f"wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
