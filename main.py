#!/usr/bin/env python3
"""Robot Bake Bread — entry program (1024x1024 PNG, under 1 MiB).

Copies the bundled 1024x1024 PNG verbatim to the output directory:
no re-encode, so the flour-dusted robot and its lopsided loaf stay
exactly as drawn, inside the 1 MiB gate.

Copies the generated picture shipped in this repo (robot.png: a tiny,
earnest, flour-dusted kitchen robot in a slipping chef hat, proudly
hoisting a hilariously lopsided sourdough loaf almost as big as itself,
one flour handprint on its chest and flour footprints behind it) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), then
validates it against the gate: a whole PNG, at most 1 MiB
(1,048,576 bytes) and exactly 1024x1024 pixels.

Pure standard library; no network, no dependencies.
"""

import os
import shutil
import struct
import zlib

MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robot.png")


def png_dimensions(path):
    """Return (width, height) for a PNG file, or None if it is not one."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if header[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", header[16:24])


def validate(path):
    """Check the written entry against the gate; raise SystemExit on failure."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"FAIL: {path} is {size} bytes, over 1 MiB ({MAX_BYTES})")
    dims = png_dimensions(path)
    if dims is None:
        raise SystemExit(f"FAIL: {path} is not a whole PNG file")
    if dims != EXPECTED:
        raise SystemExit(f"FAIL: {path} is {dims[0]}x{dims[1]}, need 1024x1024")
    with open(path, "rb") as handle:
        data = handle.read()
    pos, idat, seen_iend = 8, b"", False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            raise SystemExit(f"FAIL: {path} is truncated (chunk overruns file)")
        if chunk_type == b"IDAT":
            idat += data[pos + 8:pos + 8 + length]
        elif chunk_type == b"IEND":
            seen_iend = True
            break
        pos += 12 + length
    if not seen_iend:
        raise SystemExit(f"FAIL: {path} has no IEND chunk")
    try:
        zlib.decompress(idat)
    except zlib.error:
        raise SystemExit(f"FAIL: {path} has corrupt PNG image data")
    return size, dims


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    size, dims = validate(dest)
    print(f"OK: wrote {dest} ({dims[0]}x{dims[1]} PNG, {size} bytes)")


if __name__ == "__main__":
    main()
