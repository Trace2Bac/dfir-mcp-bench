"""Write web/src/data/problems.json (problem ID -> name) from the matrix's problem lists.

    python3 runner/bench/problem_names.py <dfir-mcp-architecture-matrix-v2 path>

The site's PoC list shows each problem's name next to its ID. The names are kept in the
matrix (problems/_data/ch<N>/problems.csv, columns 문제ID and 문제), so this copies them
instead of keeping a hand-written list. Run it after the matrix renames or adds problems.
"""

import csv
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "web" / "src" / "data" / "problems.json"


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
    changed = sum(1 for k, v in names.items() if old.get(k) != v)
    gone = sorted(set(old) - set(names))
    print(
        f"{OUT.relative_to(OUT.parents[3])}: {len(names)} problems, {changed} new or renamed"
        + (f", removed {', '.join(gone)}" if gone else "")
    )


if __name__ == "__main__":
    main()
