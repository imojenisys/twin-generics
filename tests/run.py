"""Run isolated compiler probes against the installed twinBASIC console template."""
import argparse
import os
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def run(ide, source, bits):
    template = ide / 'projects/_Standard EXE#(Console App)/projectName.twinproj'
    data = template.read_bytes()
    marker = b'Module MainModule'
    if data.count(marker) != 1:
        raise ValueError('Unknown project template')
    pos = data.index(marker)
    size, = struct.unpack_from('<I', data, pos - 4)
    if not data[pos:pos+size].endswith(b'End Module'):
        raise ValueError('Unexpected module length')
    code = source.read_bytes()
    project = data[:pos-4] + struct.pack('<I', len(code)) + code + data[pos+size:]
    hidden = subprocess.STARTUPINFO()
    hidden.dwFlags = subprocess.STARTF_USESHOWWINDOW
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder = Path(tmp)
        path = folder / 'Probe.twinproj'
        path.write_bytes(project)
        exe = folder / 'Build' / f'NewProject_win{bits}.exe'
        for cmd in ([ide / 'twinBASIC.exe', path, f'--buildAndExit{bits}'], [exe]):
            subprocess.run(cmd, cwd=folder, startupinfo=hidden, timeout=60, check=True)
        result = (folder / 'probe.txt').read_text().strip()
        if not result.startswith('PASS '):
            raise RuntimeError(f'{source.name} win{bits} failed: {result!r}')
        print(source.name, bits, result, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--ide', type=Path, default=os.getenv('TWINBASIC_HOME'))
    parser.add_argument('--bits', choices=['32', '64'], nargs='+', default=['32', '64'])
    args = parser.parse_args()
    if not args.ide:
        parser.error('Set TWINBASIC_HOME or pass --ide')
    for bits in args.bits:
        for source in sorted((HERE / 'probes').glob('*.twin')):
            run(args.ide.resolve(), source, bits)
