"""Build independent twinBASIC benchmark projects from a verified demo."""

import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from summarise import summarise

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "out"
TYPES = [
    ("Long", "42&"),
    ("Double", "42#"),
    ("String", '"42"'),
    ("Collection", "New Collection"),
]
# Match each distinct-type build with the same number of Long-only call sites.
SIZES = {"plain": [], "import": []}
for count in range(1, len(TYPES) + 1):
    SIZES[f"list{count}"] = TYPES[:count]
    if count > 1:
        SIZES[f"repeat{count}"] = TYPES[:1] * count


def size_source(types):
    lines = ["Module MainModule", "    Public Sub Main()", "        Dim total As Long"]
    for i, (kind, value) in enumerate(types):
        lines += [
            f"        Dim x{i} As New List(Of {kind})",
            f"        x{i}.Add {value}",
            f"        total += x{i}.Count",
        ]
    lines += [
        '        Open "check.txt" For Output As #1',
        "        Print #1, total",
        "        Close #1",
        "    End Sub",
        "End Module",
    ]
    return "\n".join(lines) + "\n"


def invoke(work, *cmd, timeout=120):
    r = subprocess.run(
        cmd,
        cwd=work,
        check=False,
        capture_output=True,
        timeout=timeout,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    log = (r.stdout + r.stderr).decode("utf8", errors="replace")
    with (work / "build.log").open("a", encoding="utf8") as f:
        f.write(log + "\n")
    if r.returncode:
        raise RuntimeError(f"{work}: {r.returncode} {log[:1000]}")


def setup(args, work):
    src = work / "template"
    invoke(work, args.launcher, "export", args.package / "ListDemo.twinproj", src)
    pkg = src / "Packages/Generics"
    for f in (ROOT / "Generics/Sources").glob("*.twin"):
        if (
            f.read_text(encoding="utf-8-sig").strip()
            != (pkg / "Sources" / f.name).read_text(encoding="utf-8-sig").strip()
        ):
            raise ValueError(f"Stale package: rebuild {f.name}")
    meta = json.loads((pkg / "Settings").read_text(encoding="utf-8-sig"))
    info = {
        "version": [meta["project.version" + k] for k in ("Major", "Minor")],
        "compiler": str(args.ide),
        "architecture": args.bits,
        "runtime_matrix": 2,
    }
    for path in [
        args.ide / "twinBASIC.exe",
        args.launcher,
        args.package / "Generics.twinpack",
        *[args.ide / f"bin/twinBASIC_win{b}.dll" for b in args.bits],
    ]:
        info[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (work / "environment.json").write_text(json.dumps(info, indent=2))
    return src


def build(args, template, label, code):
    work = template.parent / label
    src = work / "source"
    shutil.copytree(template, src)
    config = src / "Settings"
    meta = json.loads(config.read_text(encoding="utf-8-sig"))
    if label == "plain":
        meta["project.references"] = [
            r for r in meta["project.references"] if r["symbolId"] != "Generics"
        ]
        shutil.rmtree(src / "Packages/Generics")
    if label == "runtime":
        windows = Path(os.environ["SystemRoot"])
        meta["project.references"].append(
            {
                "id": "{420B2830-E718-11CF-893D-00A0C9054228}",
                "name": "Microsoft Scripting Runtime",
                "symbolId": "Scripting",
                "versionMajor": 1,
                "versionMinor": 0,
                "lcid": 0,
                "path32": str(windows / "SysWOW64/scrrun.dll"),
                "path64": str(windows / "System32/scrrun.dll"),
            }
        )
    config.write_text(json.dumps(meta, indent=2))
    (src / "Sources/MainModule.twin").write_text(code)
    project = work / "Bench.twinproj"
    invoke(work, args.launcher, "pack", src, project)
    if label == "runtime":
        invoke(
            work,
            args.launcher,
            "compile",
            src,
            "--arch",
            "win" + args.bits[0],
            "--ide",
            args.ide / "twinBASIC.exe",
        )
    rows = []
    for bits in args.bits:
        invoke(work, args.ide / "twinBASIC.exe", project, "--buildAndExit" + bits)
        exe = work / f"Build/NewProject_win{bits}.exe"
        print(label, bits, exe.stat().st_size, flush=True)
        if label != "runtime":
            check = work / "check.txt"
            check.unlink(missing_ok=True)
            invoke(work, exe)
            if int(check.read_text().strip()) != len(SIZES[label]):
                raise RuntimeError(f"Incorrect count from {exe}")
            rows.append((label, bits, exe.stat().st_size))
    return rows


def write_steps(work, architectures, rows):
    with (work / "size-steps.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["bits", "change", "bytes", "delta", "repeat_delta"])
        for bits in architectures:
            sizes = {k: size for k, b, size in rows if b == bits}
            writer.writerow(
                [bits, "import", sizes["import"], sizes["import"] - sizes["plain"], ""]
            )
            for i, (kind, _) in enumerate(TYPES, 1):
                size = sizes[f"list{i}"]
                prior = sizes[f"list{i - 1}"] if i > 1 else sizes["import"]
                repeat = (
                    sizes[f"repeat{i}"] - sizes["list1" if i == 2 else f"repeat{i - 1}"]
                    if i > 1
                    else ""
                )
                writer.writerow([bits, kind, size, size - prior, repeat])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ide", type=Path, required=True)
    parser.add_argument("--launcher", type=Path, default=OUT / "tblaunch46.exe")
    parser.add_argument("--package", type=Path, default=OUT)
    parser.add_argument("--bits", nargs="+", choices=["32", "64"], default=["32", "64"])
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--mode", choices=["size", "runtime", "both"], default="both")
    args = parser.parse_args()
    for k in ("ide", "launcher", "package"):
        setattr(args, k, getattr(args, k).resolve())
    OUT.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="bench-", dir=OUT))
    print(work, flush=True)
    template = setup(args, work)
    if args.mode != "runtime":
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            jobs = [
                pool.submit(build, args, template, k, size_source(v))
                for k, v in SIZES.items()
            ]
            rows = [row for job in jobs for row in job.result()]
        with (work / "sizes.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["case", "bits", "bytes"])
            writer.writerows(rows)
        write_steps(work, args.bits, rows)
    if args.mode != "size":
        build(args, template, "runtime", (HERE / "Runtime.twin").read_text())
        for bits in args.bits:
            directory = work / ("win" + bits)
            directory.mkdir()
            invoke(
                directory, work / f"runtime/Build/NewProject_win{bits}.exe", timeout=600
            )
            if not (directory / "done.txt").exists():
                raise RuntimeError(f"Incomplete results in {directory}")
        summarise(work, args.bits)


if __name__ == "__main__":
    main()
