"""RP10 post-hoc diagnostic. Compare answers literally without executing any generated code."""
import argparse
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

TEMPLATE = "tablice-3-drugi"
SORT = "    Array.Sort(distinctValues);\n"
ARMS = ("U0", "U1")


def main(root):
    decisions = {}
    tasks = set()
    with (root / "werdykty.csv").open(newline="", encoding="utf-8") as data:
        for record in csv.DictReader(data):
            if record["szablon"] != TEMPLATE or record["wariant"] not in ARMS:
                continue
            assert record["czesc"] == "nowe" and record["zaliczone"] in ("0", "1")
            tasks.add(record["id"])
            key = int(record["linia"]), int(record["powtorzenie"]), record["id"], record["wariant"]
            assert key not in decisions
            decisions[key] = int(record["zaliczone"])
    assert len(tasks) == 20 and len(decisions) == 1200
    answers = {}
    for line in range(11, 21):
        models = json.loads((root / f"L{line}-training.json").read_bytes())["models"]
        for rep in range(1, 4):
            for arm in ARMS:
                assert models[f"{arm}r{rep}-z{line}"]["seed"] == 100 * line + rep
        with gzip.open(root / f"L{line}-exam.json.gz", "rt", encoding="utf-8") as stream:
            data = json.load(stream)
        assert data["line"] == line
        for row in data["answers"]:
            if row["arm"] not in ARMS or row["id"] not in tasks:
                continue
            key = line, row["rep"], row["id"], row["arm"]
            assert key not in answers and row["part"] == "test"
            answers[key] = row["tekst"].replace("\r\n", "\n")
    assert answers.keys() == decisions.keys()
    pairs = Counter()
    matches = Counter()
    by_line = Counter()
    for line in range(11, 21):
        for rep in range(1, 4):
            for task in sorted(tasks):
                keys = [(line, rep, task, arm) for arm in ARMS]
                outcome = tuple(decisions[key] for key in keys)
                pairs[outcome] += 1
                for index, key in enumerate(keys):
                    text = answers[key]
                    lines = text.splitlines(keepends=True)
                    if lines.count(SORT) != 1:
                        continue
                    lines.remove(SORT)
                    if "".join(lines) == answers[keys[1-index]]:
                        matches[ARMS[index], outcome] += 1
                        by_line[line, ARMS[index], outcome] += 1
    assert sum(pairs.values()) == 600
    print("Pairs by verdict (U0, U1)", sorted(pairs.items()))
    print("Pairs differing only by the sort line (arm with sort, verdict)", sorted(matches.items()))
    print("Line / U0 with sort wins / U1 with sort wins")
    for line in range(11, 21):
        print(line, by_line[line, "U0", (1, 0)], by_line[line, "U1", (0, 1)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
