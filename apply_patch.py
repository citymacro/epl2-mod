#!/usr/bin/env python3
"""Reconstruct the E081 test image from an exact stock Olympus update file."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import tempfile
import zlib

STOCK = 'dec239b7b882ae77ecaf1efe71f67223aaf9bfeba45671bfa4ca5bae4bc25470'
BASE = '8b25c8e510e97d023d64cc1128d89d0febd1cd3a7256f61832a7f0aac87fa81c'
FINAL = '492f6a9dc32238fac17b98e75a4293e2bbf276f69393ed44426f90cea30671c2'
STAGES = (
    ('base.xor.z', '89eede121ca6c52e605fbc27cc0c01c5e2111300138a007e9bee62270d061961', BASE),
    ('menu.xor.z', 'b36d46459fb3f244b42925aa00518234de94a2a6c27270809f8aaf4e5bfe4c8d', FINAL),
)


def apply_stage(image, name, expected_patch, expected_image):
    compressed = (Path(__file__).resolve().parent / 'patches' / name).read_bytes()
    if sha256(compressed).hexdigest() != expected_patch:
        raise ValueError('Patch checksum mismatch for ' + name)
    records = zlib.decompress(compressed)
    cursor = 0
    previous_end = 0
    while cursor < len(records):
        offset, length = struct.unpack_from('>II', records, cursor)
        cursor += 8
        end = offset + length
        if not length or offset < previous_end or end > len(image) or cursor + length > len(records):
            raise ValueError('Invalid patch record')
        for index, value in enumerate(records[cursor:cursor + length], offset):
            image[index] ^= value
        cursor += length
        previous_end = end
    if sha256(image).hexdigest() != expected_image:
        raise ValueError('Output checksum mismatch after ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stock', type=Path)
    parser.add_argument('output', type=Path, help='New file on a local disk')
    parser.add_argument('--base-only', action='store_true', help='Produce the input for the source build')
    args = parser.parse_args()
    try:
        if args.stock.stat().st_size != 49610816:
            raise ValueError('Expected a 49,610,816-byte E-PL2 1.4 stock image')
        image = bytearray(args.stock.read_bytes())
        if sha256(image).hexdigest() != STOCK:
            raise ValueError('Stock image checksum mismatch')
        for stage in STAGES[:1] if args.base_only else STAGES:
            apply_stage(image, *stage)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as folder:
            staged = Path(folder) / 'verified-image'
            with staged.open('xb') as handle:
                handle.write(image)
                handle.flush()
                os.fsync(handle.fileno())
            os.link(staged, args.output)  # Atomic publish. An existing output is preserved.
    except (OSError, ValueError, struct.error, zlib.error) as exc:
        parser.exit(1, str(exc) + '\n')
    print(sha256(image).hexdigest(), args.output)


if __name__ == '__main__':
    main()
