"""Check the workload matrix before computing medians in microseconds."""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import median


def workloads():
    for n in (4096, 16384):
        for tasks, kinds in [
            (
                ("fill", "scan"),
                ("array", "growing-array", "collection", "typed", "list"),
            ),
            (
                ("binary-add", "binary-read"),
                ("collection", "typed", "dictionary", "scripting", "late"),
            ),
            (("membership", "unique"), ("set", "scripting")),
            (("map-fill", "report", "end-to-end"), ("sort", "tree")),
        ]:
            for task in tasks:
                for kind in kinds:
                    yield task, kind, n
    for n in (256, 1024, 4096):
        for task in ("text-add", "text-read"):
            for kind in (
                "collection",
                "typed",
                "dictionary",
                "scripting",
                "late",
                "text-tree",
            ):
                yield task, kind, n


def summarise(work: Path, bits):
    output = []
    for arch in bits:
        directory = work / ("win" + arch)
        samples = defaultdict(dict)
        if (directory / "done.txt").read_text().strip() != "OK":
            raise ValueError(f"Incomplete run in {directory}")
        with (directory / "raw.csv").open(newline="") as f:
            for row in csv.DictReader(f):
                task, kind = row["task"], row["kind"]
                n, trial, us = (int(row[k]) for k in ("n", "trial", "us"))
                expected = n * (n - 1) // 2
                if task in ("unique", "membership"):
                    expected = n // 2
                elif task in ("map-fill", "report", "end-to-end"):
                    expected += n
                case = (task, kind, n)
                if int(row["check"]) != expected or us <= 0 or trial in samples[case]:
                    raise ValueError(f"Bad sample for {arch}: {row}")
                samples[case][trial] = us
        if set(samples) != set(workloads()):
            raise ValueError(f"Unexpected workload matrix for {arch}")
        for case, trials in sorted(samples.items()):
            if set(trials) != set(range(1, 8)):
                raise ValueError(f"Missing trials: {arch} {case}")
            times = sorted(trials.values())
            output.append((arch, *case, median(times), min(times), max(times)))
    with (work / "summary.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["bits", "task", "kind", "n", "median_us", "min_us", "max_us"])
        writer.writerows(output)


if __name__ == "__main__":
    import json
    import sys

    folder = Path(sys.argv[1])
    summarise(
        folder, json.loads((folder / "environment.json").read_text())["architecture"]
    )
