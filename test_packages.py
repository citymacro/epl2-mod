"""Verify both patch ZIPs in clean directories using a private stock input."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from apply_patch import STOCK, BASE
from package_release import ROOT, VARIANTS, package


def check(condition, message):
    if not condition:
        raise ValueError(message)


def run(script, *args, fail=False):
    result = subprocess.run([sys.executable, '-B', script, *args], cwd=script.parent,
                            capture_output=True, text=True)
    check((result.returncode != 0) == fail, result.stderr or result.stdout)


def verify(stock, work):
    check(sha256(stock.read_bytes()).hexdigest() == STOCK, 'unexpected stock file')
    for edition, (_, expected, _, _) in VARIANTS.items():
        package(work, edition)
        archive, = work.glob(f'*-{edition}*-peaking-*.zip')
        with ZipFile(archive) as z:
            check(z.testzip() is None, 'archive CRC mismatch')
            check(not any(p.lower().endswith('.bin') for p in z.namelist()), 'BIN in release')
            z.extractall(work)
        folder = archive.with_suffix('')
        script = folder / 'apply_patch.py'
        original = folder / 'OLY_E_081_1402_0000_0000.BIN'
        dest = folder / 'DCOLYMP' / 'E0819999.BIN'
        if edition == 'A':
            dest = folder / 'EPL2-A4.sim-image'
        original.write_bytes(b'bad firmware')
        run(script, fail=True)
        shutil.copyfile(stock, original)
        with original.open('r+b') as f:
            modified = f.read(1)[0] ^ 1
            f.seek(0)
            f.write(bytes([modified]))
        run(script, fail=True)
        shutil.copyfile(stock, original)
        run(script, '--ibis-off', fail=True)
        run(script, '--base-only', fail=True)
        patch = folder / 'patches/menu.xor.z'
        data = patch.read_bytes()
        patch.write_bytes(data[:-1])
        run(script, fail=True)
        patch.write_bytes(data)
        check(not dest.exists(), 'invalid input produced a BIN')
        run(script)
        check(sha256(dest.read_bytes()).hexdigest() == expected, 'wrong edition')
        if edition == 'A':
            check(not (folder / 'DCOLYMP').exists(), 'offline build made an SD folder')
        dest.write_bytes(b'preserve existing file')
        run(script, fail=True)
        check(dest.read_bytes() == b'preserve existing file', 'existing file changed')
        check(sha256(original.read_bytes()).hexdigest() == STOCK, 'input changed')
        output = work / edition
        run(ROOT / 'apply_patch.py', stock, output, *(['--ibis-off'] if edition == 'A' else []))
        check(sha256(output.read_bytes()).hexdigest() == expected, 'source and ZIP differ')
        print(edition, 'OK')
    run(ROOT / 'apply_patch.py', '--base-only', stock, work / 'base')
    check(sha256((work / 'base').read_bytes()).hexdigest() == BASE, 'source build input changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stock', type=Path)
    with tempfile.TemporaryDirectory() as temp:
        verify(parser.parse_args().stock.resolve(), Path(temp))
