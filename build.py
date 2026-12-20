"""Pack, build and consume Generics without interacting with the IDE."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from sync_keys import check_keys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
parser = argparse.ArgumentParser()
parser.add_argument('--ide', type=Path, required=True, help='twinBASIC install directory')
parser.add_argument('--launcher', type=Path, default=OUT/'tblaunch46.exe')
parser.add_argument('--output', type=Path, default=OUT, help='destination for verified builds')
args = parser.parse_args()
ide = args.ide.resolve()
launcher = args.launcher.resolve()
hidden = subprocess.STARTUPINFO()
hidden.dwFlags = subprocess.STARTF_USESHOWWINDOW


def run(*cmd):
    subprocess.run(cmd, cwd=work, check=True, startupinfo=hidden, timeout=60)


def build(project, bits):
    run(ide/'twinBASIC.exe', project, f'--buildAndExit{bits}')


check_keys()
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
    assert (meta['project.versionMajor'], meta['project.versionMinor']) == (1, 7)
    for source in (ROOT/'Generics/Sources').glob('*.twin'):
        exported = (package/'Sources'/source.name).read_text(encoding='utf-8-sig')
        for line in source.read_text(encoding='utf-8-sig').splitlines():
            if '[Description(' in line and line.strip() not in exported:
                raise RuntimeError(f'Missing IntelliSense text in {source.name}: {line}')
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
    (consumer/'Sources/ListTests.twin').write_bytes((ROOT/'tests/list.twin').read_bytes())
    (consumer/'Sources/DictionaryTests.twin').write_bytes((ROOT/'tests/dictionary.twin').read_bytes())
    (consumer/'Sources/OrderTests.twin').write_bytes((ROOT/'tests/order.twin').read_bytes())
    (consumer/'Sources/SetTests.twin').write_bytes((ROOT/'tests/set.twin').read_bytes())
    (consumer/'Sources/SortedTests.twin').write_bytes((ROOT/'tests/sorted.twin').read_bytes())
    (consumer/'Sources/MapTests.twin').write_bytes((ROOT/'tests/map.twin').read_bytes())
    (consumer/'Sources/TypedTests.twin').write_bytes((ROOT/'tests/typed.twin').read_bytes())
    (consumer/'Sources/HardeningTests.twin').write_bytes((ROOT/'tests/hardening.twin').read_bytes())
    (consumer/'Sources/TextTests.twin').write_bytes((ROOT/'tests/text.twin').read_bytes())
    test = work/'Consumer.twinproj'
    run(launcher, 'pack', consumer, test)
    run(launcher, 'compile', test, '--arch', 'win32', '--ide', ide/'twinBASIC.exe')
    for bits in ('32', '64'):
        build(test, bits)
        result = work/'probe.txt'
        result.unlink(missing_ok=True)
        run(work/f'Build/NewProject_win{bits}.exe')
        if result.read_text().strip() != 'PASS':
            raise RuntimeError(result.read_text())
        print(f'PASS imported package win{bits}', flush=True)
    # Each demo compiles alone so unrelated declarations cannot mask inference bugs.
    (consumer/'Sources/ListTests.twin').unlink()
    (consumer/'Sources/DictionaryTests.twin').unlink()
    (consumer/'Sources/OrderTests.twin').unlink()
    (consumer/'Sources/SetTests.twin').unlink()
    (consumer/'Sources/SortedTests.twin').unlink()
    (consumer/'Sources/MapTests.twin').unlink()
    (consumer/'Sources/TypedTests.twin').unlink()
    (consumer/'Sources/HardeningTests.twin').unlink()
    (consumer/'Sources/TextTests.twin').unlink()
    demos = []
    for name, expected in [('ObjectDemo', 'Ada | kept Ada | cleared | Ada | offline'),
                           ('TypedCollectionDemo', 'Jo Ada Sam | Ada Jo | Jo'),
                           ('SortedDictionaryDemo', 'Ada=30 Jo=10 Sam=20'),
                           ('ListDemo', 'Ada,Alice,fig,pear,plum'),
                           ('DictionaryDemo', 'Alice=10 Bob=20'),
                           ('HashDemo', 'PASS padded keys and collisions'),
                           ('OrderDemo', 'second first'),
                           ('SetDemo', 'Ada Jo Sam'),
                           ('SortedSetDemo', '17 63 42 | 17 63 | 17 42 63')]:
        (consumer/'Sources/MainModule.twin').write_bytes((ROOT/f'tests/{name}.twin').read_bytes())
        demo = work/f'{name}.twinproj'
        run(launcher, 'pack', consumer, demo)
        for bits in ('32', '64'):
            exe = work/f'Build/NewProject_win{bits}.exe'
            exe.unlink(missing_ok=True)
            build(demo, bits)
            result = work/'demo.txt'
            result.unlink(missing_ok=True)
            run(exe)
            if result.read_text().strip() != expected:
                raise RuntimeError(result.read_text())
            print(f'PASS standalone {name} win{bits}', flush=True)
        demos.append((demo, demo.name))
    args.output.mkdir(parents=True, exist_ok=True)
    for src, name in [(pack,'Generics.twinpack'), (project,'Generics.twinproj'),
                      (test,'Consumer.twinproj'), *demos]:
        (args.output/name).write_bytes(src.read_bytes())
