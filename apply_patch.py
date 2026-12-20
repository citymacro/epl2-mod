#!/usr/bin/env python3
"""Build one E-PL2 peaking image from the original Olympus 1.4 update."""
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
IBIS_OFF = '4c0a59eaae9dd6aac3bde267a8627d902d00ca82dd2fbe24a258710e83ef38fa'
A4 = '2c0484339c788e2d36f2582ca92be8fb237f10f1b66b3fe3a7291318fcbc9cad'
EDITION = None  # package_release.py pins each ZIP to A or B
HERE = Path(__file__).resolve().parent
LANES = (1, 3, 0, 2, 6, 4, 7, 5, 11, 10, 9, 8, 13, 14, 12, 15)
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


def disable_ibis(image):
    """Change the decoded E081 type byte and compensate the first OE checksum."""
    if sha256(image).hexdigest() != FINAL:
        raise ValueError('Expected the unmodified peaking build')
    position = 0x1c1b9e
    offset = 32 + (position & ~15) + LANES[position % 16]
    size, = struct.unpack_from('<I', image, 12)
    if size != 9568192 or image[offset] != 0xfe:
        raise ValueError('Unexpected E081 main block or stabilization type')
    image[offset] = 0xff  # stored inverted, decoded 01 -> 00
    checksum_at = 32 + size + 28
    checksum, = struct.unpack_from('<I', image, checksum_at)
    delta = 1 << (8 * (position % 4))
    struct.pack_into('<I', image, checksum_at, (checksum + delta) & 0xffffffff)
    if sha256(image).hexdigest() != IBIS_OFF:
        raise ValueError('IBIS-off image checksum mismatch')


def build_a4(image):
    """Keep Beta 3's IBIS change but restore the OEM notification timer."""
    disable_ibis(image)
    pos = 0x6ee78568 - 0x6ed81420
    old = bytes.fromhex('dcfa3d2200cbcbcbcb')
    stock = bytes.fromhex('2dfa00fcdc587de76e')
    delta = 0
    for i, (before, after) in enumerate(zip(old, stock)):
        k = pos + i
        offset = 32 + (k & ~15) + LANES[k % 16]
        if image[offset] != 255 - before:
            raise ValueError('Unexpected notification timer hook')
        image[offset] = 255 - after
        delta += (before - after) << (8 * (k % 4))
    checksum_at = 60 + struct.unpack_from('<I', image, 12)[0]
    checksum, = struct.unpack_from('<I', image, checksum_at)
    struct.pack_into('<I', image, checksum_at, (checksum + delta) & 0xffffffff)
    if sha256(image).hexdigest() != A4:
        raise ValueError('A4 image checksum mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stock', type=Path, nargs='?', default=HERE / 'OLY_E_081_1402_0000_0000.BIN')
    parser.add_argument('output', type=Path, nargs='?', help='New file on a local disk')
    parser.set_defaults(base_only=False, ibis_off=EDITION == 'A')
    if EDITION is None:
        choice = parser.add_mutually_exclusive_group()
        choice.add_argument('--base-only', action='store_true', help='Produce the input for the source build')
        choice.add_argument('--ibis-off', action='store_true', help='Offline research only. A4 has no hardware validation')
    elif EDITION not in ('A', 'B'):
        parser.error('Unknown edition')
    args = parser.parse_args()
    if args.base_only and not args.output:
        parser.error('Specify an explicit intermediate output with --base-only')
    if args.ibis_off:
        print('A4 | 峰值对焦 + 禁用机身防抖 | Peaking + IBIS disabled | OFFLINE ONLY / 仅限离线，未验证真机，请勿刷机')
        print('DO NOT FLASH. A4 has no hardware validation. No verified recovery.')
    elif not args.base_only:
        print('B | 峰值对焦 + 保留机身防抖 | Peaking + stock IBIS behavior')
    try:
        if args.stock.stat().st_size != 49610816:
            raise ValueError('Expected a 49,610,816-byte E-PL2 1.4 stock image')
        image = bytearray(args.stock.read_bytes())
        if sha256(image).hexdigest() != STOCK:
            raise ValueError('Stock image checksum mismatch')
        for stage in STAGES[:1] if args.base_only else STAGES:
            apply_stage(image, *stage)
        if args.ibis_off:
            build_a4(image)
        if args.output is None and args.ibis_off:
            args.output = HERE / 'EPL2-A4.sim-image'
        if args.output is None:
            folder = HERE / 'DCOLYMP'
            if folder.is_symlink():
                raise ValueError('Refusing to write through a DCOLYMP symlink')
            folder.mkdir(exist_ok=True)
            args.output = folder / 'E0819999.BIN'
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
