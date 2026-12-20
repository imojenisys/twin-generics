"""Pack, build and consume Generics without interacting with the IDE."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
parser = argparse.ArgumentParser()
parser.add_argument('--ide', type=Path, required=True, help='twinBASIC install directory')
parser.add_argument('--launcher', type=Path, default=OUT/'tblaunch46.exe')
args = parser.parse_args()
ide = args.ide.resolve()
launcher = args.launcher.resolve()
hidden = subprocess.STARTUPINFO()
hidden.dwFlags = subprocess.STARTF_USESHOWWINDOW


def run(*cmd):
    subprocess.run(cmd, cwd=work, check=True, startupinfo=hidden, timeout=60)


def build(project, bits):
    run(ide/'twinBASIC.exe', project, f'--buildAndExit{bits}')


OUT.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=OUT, ignore_cleanup_errors=True) as tmp:
    work = Path(tmp)
    project = work/'Generics.twinproj'
    run(launcher, 'pack', ROOT/'Generics', project)
    build(project, '64')
    pack = work/'Build/Generics_win64.twinpack'
    consumer = work/'Consumer'
    run(launcher, 'export', ide/'projects/_Standard EXE#(Console App)/projectName.twinproj', consumer)
    package = consumer/'Packages/Generics'
    run(launcher, 'export', pack, package)
    meta = json.loads((package/'Settings').read_text(encoding='utf-8-sig'))
    assert meta['project.id'] == '{1D8B86A6-14F3-4BC1-A333-511A46219D1F}'
    assert not any((package/'Packages').iterdir())
    assert not (package/'Sources/HelloWorldModule.twin').exists()
    settings = consumer/'Settings'
    config = json.loads(settings.read_text(encoding='utf-8-sig'))
    config['project.references'].append(dict(id=meta['project.id'], name='[IMPORTED] Generics',
        symbolId='Generics', path32='/Packages/Generics', path64='/Packages/Generics',
        versionMajor=meta['project.versionMajor'], versionMinor=meta['project.versionMinor'],
        versionBuild=0, versionRevision=0, licence='MIT'))
    settings.write_text(json.dumps(config, indent=2), encoding='utf-8')
    (consumer/'Sources/MainModule.twin').write_bytes((ROOT/'tests/consumer.twin').read_bytes())
    test = work/'Consumer.twinproj'
    run(launcher, 'pack', consumer, test)
    run(launcher, 'compile', test, '--arch', 'win32')
    for bits in ('32', '64'):
        build(test, bits)
        result = work/'probe.txt'
        result.unlink(missing_ok=True)
        run(work/f'Build/NewProject_win{bits}.exe')
        if result.read_text().strip() != 'PASS':
            raise RuntimeError(result.read_text())
        print(f'PASS imported package win{bits}', flush=True)
    for src, name in [(pack,'Generics.twinpack'), (project,'Generics.twinproj'), (test,'Consumer.twinproj')]:
        (OUT/name).write_bytes(src.read_bytes())
