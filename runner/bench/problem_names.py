"""Write web/src/data/problems.json (problem ID -> name) and web/src/data/matrix.json
(chapters, sections and subheadings, each with its problems in matrix order) from the
matrix's problem lists.

    python3 runner/bench/problem_names.py <dfir-mcp-architecture-matrix-v2 path>

The site's lists show each problem's name next to its ID, and the Problems page follows the
matrix's layout. Both are kept in the matrix (problems/_data/chapters.csv, cells.csv and
ch<N>/headings.csv, problems.csv), so this copies them instead of keeping a hand-written
list. Run it after the matrix renames, adds or moves problems.
"""

import csv
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "web" / "src" / "data" / "problems.json"
LAYOUT = OUT.with_name("matrix.json")


def read(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(path.open(encoding="utf-8")))


def layout(data: Path) -> list[dict]:
    """Chapters -> sections (cells) -> subheadings -> problem IDs, in matrix order."""
    heads: dict[str, list[dict]] = {}
    problems: dict[str, list[str]] = {}
    for f in sorted(data.glob("ch*/headings.csv")):
        for row in sorted(read(f), key=lambda r: int(r["순서"])):
            heads.setdefault(row["원고"], []).append({"id": row["소제목ID"], "name": row["소제목"]})
    for f in sorted(data.glob("ch*/problems.csv")):
        for row in read(f):
            problems.setdefault(row["소제목ID"], []).append(row["문제ID"])
    cells = read(data / "cells.csv")
    return [
        {
            "id": ch["장"],
            "name": ch["이름"],
            "cells": [
                {
                    "id": c["원고"],
                    "name": c["이름"],
                    "heads": [
                        {**h, "problems": problems[h["id"]]} for h in heads.get(c["원고"], []) if problems.get(h["id"])
                    ],
                }
                for c in cells
                if c["장"] == ch["장"]
            ],
        }
        for ch in read(data / "chapters.csv")
    ]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = Path(sys.argv[1]) / "problems" / "_data"
    files = sorted(data.glob("ch*/problems.csv"))
    if not files:
        sys.exit(f"no problems.csv under {data}/ch*/")
    names: dict[str, str] = {}
    for f in files:
        for row in csv.DictReader(f.open(encoding="utf-8")):
            names[row["문제ID"]] = row["문제"]
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    OUT.write_text(json.dumps(dict(sorted(names.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LAYOUT.write_text(json.dumps(layout(data), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    changed = sum(1 for k, v in names.items() if old.get(k) != v)
    gone = sorted(set(old) - set(names))
    print(
        f"{OUT.relative_to(OUT.parents[3])}: {len(names)} problems, {changed} new or renamed"
        + (f", removed {', '.join(gone)}" if gone else "")
    )


if __name__ == "__main__":
    main()
