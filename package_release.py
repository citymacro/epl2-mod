#!/usr/bin/env python3
"""Build two standalone patch archives. No stock firmware or generated BIN is included."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from apply_patch import FINAL, A4, STAGES, STOCK

ROOT = Path(__file__).resolve().parent
RELEASE = 'v0.1.0-beta.3'
VARIANTS = {
    'A': ('ibis-off-OFFLINE-ONLY', A4, '禁用机身防抖 / IBIS disabled',
          '仅限离线研究，请勿刷机。A4 在五档间隔的十组模拟中均保存两张。未在真机验证。\n'
          'OFFLINE RESEARCH ONLY. DO NOT FLASH. A4 saved two shots in all ten modeled trials. Untested on hardware.'),
    'B': ('stock-ibis', FINAL, '保留机身防抖 / Stock IBIS behavior',
          '常规峰值版，沿用机身原有防抖设置。输出与 Beta 2 相同，已装 Beta 2 无需重刷。\n'
          'Standard peaking build. Identical to Beta 2. No need to reflash an existing Beta 2 installation.'),
}


def package(out, edition):
    suffix, digest, label, warning = VARIANTS[edition]
    label_id = 'A4' if edition == 'A' else 'B'
    name = f'epl2-mod-{label_id}-peaking-{suffix}'
    ref = 'main' if edition == 'A' else RELEASE
    source = (ROOT / 'apply_patch.py').read_text(encoding='utf-8')
    if source.count('EDITION = None') != 1:
        raise ValueError('Edition marker missing or ambiguous')
    source = source.replace('EDITION = None', f'EDITION = {edition!r}')
    filename = "EPL2-A4.sim-image" if edition == "A" else "DCOLYMP/E0819999.BIN"
    instructions = f"""Olympus PEN E-PL2 1.4 | {label_id}
峰值对焦 / Focus peaking + {label}

{warning}

非官方补丁。首次安装仍会尝试写入防抖副控，失败可能无法开机。没有经验证的故障恢复流程。
Unofficial patch. The stock updater may write the IBIS controller. Failure can leave the camera
unable to boot. No verified recovery method is available.

1. 解压到电脑，单独使用此文件夹。把自备的原厂 1.4 文件 OLY_E_081_1402_0000_0000.BIN 放在 apply_patch.py 旁。
2. 在这个目录运行 python3 apply_patch.py（Windows 可用 py -3 apply_patch.py）。
3. 核对生成的 {filename} 与下方 SHA-256。只使用一个版本，切勿合并两个文件夹。
4. A 版仅在电脑上研究，禁止上卡。B 版上卡前请阅读下方安装说明。

1. Extract this ZIP into its own folder on your computer. Place your original
   OLY_E_081_1402_0000_0000.BIN beside apply_patch.py.
2. Run python3 apply_patch.py or py -3 apply_patch.py on Windows.
3. Check {filename} against the output hash below. Never mix folders from A and B.
4. Keep A on your computer. For B, read the full notes before copying to a card.

https://github.com/citymacro/epl2-mod/blob/{ref}/README.md
Input SHA-256   {STOCK}
Output SHA-256  {digest}
"""
    files = {'README.txt': instructions.encode(), 'apply_patch.py': source.encode()}
    for patch, checksum, _ in STAGES:
        path = 'patches/' + patch
        files[path] = (ROOT / path).read_bytes()
        if sha256(files[path]).hexdigest() != checksum:
            raise ValueError('Unexpected patch data for ' + path)
    for path in [ROOT / 'LICENSE', ROOT / 'decode-state-log.py', *sorted((ROOT / 'notices').glob('*.txt'))]:
        files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    target = out / (name + '.zip')
    with ZipFile(target, 'x', compression=ZIP_STORED) as archive:
        for path, content in files.items():
            info = ZipInfo(name + '/' + path)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    print(sha256(target.read_bytes()).hexdigest(), target.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_directory', type=Path)
    args = parser.parse_args()
    args.output_directory.mkdir(exist_ok=True, parents=True)
    for key in VARIANTS:
        package(args.output_directory, key)
