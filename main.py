#!/usr/bin/env python3
"""1 Steaming Cat-Shaped Dent, a $899 Sofa Still in Plastic, and the
Goldfish Saw Everything.

The sofa arrived today. Half of it is still in its delivery plastic,
the price tag is torn off on the rug, and the one unwrapped cushion
holds a deep cat-shaped dent with steam still curling out of it,
ringed with orange fur. Beside it sits the orange cat, prim, paws
together, halo tilted, wearing the face of a creature that has never
touched furniture in its life. The goldfish in the bowl saw the whole
thing and cannot testify, which is exactly why the cat is smiling.

The picture ships beside this script as entry.png (1024x1024). Before
copying it to /output/entry.png the program verifies the asset
against the bounty gate -- PNG signature, chunk CRCs, IHDR exactly
1024x1024, closing IEND with no trailing bytes, 1 MiB cap -- then
writes the verified bytes unchanged and prints their sha256, so the
image the judge receives is byte-identical to the one inspected at
full size and at 128px thumbnail size. ENTRY_OUT redirects the output
path for a local test run. Standard library only.
"""

import hashlib
import os
import struct
import zlib
from pathlib import Path

TITLE = ("1 Steaming Cat-Shaped Dent, a $899 Sofa Still in Plastic, "
         "and the Goldfish Saw Everything")
SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_CAP = 1024 * 1024
WANTED = (1024, 1024)


def check_png(data):
    if not data.startswith(SIGNATURE):
        raise ValueError("not a PNG")
    if len(data) > SIZE_CAP:
        raise ValueError(f"entry is {len(data)} bytes, over the 1 MiB cap")
    offset = len(SIGNATURE)
    width = height = None
    seen_iend = False
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated chunk header")
        (length,) = struct.unpack(">I", data[offset:offset + 4])
        kind = data[offset + 4:offset + 8]
        end = offset + 8 + length
        if end + 4 > len(data):
            raise ValueError(f"truncated {kind!r} chunk")
        body = data[offset + 8:end]
        (crc,) = struct.unpack(">I", data[end:end + 4])
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ValueError(f"bad CRC in {kind!r} chunk")
        if kind == b"IHDR":
            width, height = struct.unpack(">II", body[:8])
        if kind == b"IEND":
            seen_iend = True
            if end + 4 != len(data):
                raise ValueError("trailing bytes after IEND")
        offset = end + 4
    if not seen_iend:
        raise ValueError("missing IEND")
    if (width, height) != WANTED:
        raise ValueError(f"entry is {width}x{height}, want 1024x1024")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    asset = here / "entry.png"
    if not asset.is_file():
        raise SystemExit(f"missing shipped asset: {asset}")
    data = asset.read_bytes()
    width, height = check_png(data)
    out = Path(os.environ.get("ENTRY_OUT", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out} {width}x{height} {len(data)} bytes sha256={digest}")


if __name__ == "__main__":
    main()
