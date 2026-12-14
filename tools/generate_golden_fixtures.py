"""Reproduce the xxdi 1.26.8 fixtures from the committed WoSdata CSV."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from math import fsum
from pathlib import Path
from statistics import variance

GOLDEN_DIR = Path(__file__).resolve().parents[1] / "tests" / "data" / "golden"
SOURCE_CSV = GOLDEN_DIR / "wosdata.csv"


def _index(scores: Iterable[int | float], kind: str) -> int:
    value = 0
    cumulative = 0.0
    for rank, score in enumerate(sorted(scores, reverse=True), start=1):
        cumulative += score
        if kind == "h" and score < rank:
            break
        if kind == "g" and cumulative < rank**2:
            break
        value = rank
    return value


def _core(
    scores: Mapping[str, int | float], kind: str, label_key: str
) -> dict[str, int | list[str]]:
    value = _index(scores.values(), kind)
    labels = sorted(scores, key=lambda label: (-scores[label], label))
    return {"value": value, label_key: labels[:value]}


def _fixtures(source: Path) -> dict[str, dict[str, int | list[str]]]:
    citations: list[int] = []
    keyword_totals: Counter[str] = Counter()
    category_citations: dict[str, list[int]] = defaultdict(list)
    paired_totals: Counter[str] = Counter()
    keywords_by_category: dict[str, Counter[str]] = defaultdict(Counter)

    with source.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if not row["UT.Unique.WOS.ID"] or not row["Times.Cited.WoS.Core"]:
                continue
            count = int(row["Times.Cited.WoS.Core"])
            citations.append(count)

            keywords = [
                part.strip(" \t\r\n")
                for part in row["Keywords.Plus"].split(";")
                if part
            ]
            category_cell = row["WoS.Categories"]
            categories = [part.strip(" \t\r\n") for part in category_cell.split(";")]
            for keyword in keywords:
                keyword_totals[keyword] += count
            for category in categories:
                if category:
                    category_citations[category].append(count)
                if category_cell:
                    for keyword in filter(None, keywords):
                        paired_totals[f"{keyword} ({category})"] += count
                        if category:
                            keywords_by_category[category][keyword] += count

    category_totals = {
        category: sum(counts) for category, counts in category_citations.items()
    }
    weighted_totals = {}
    for category, counts in category_citations.items():
        if len(counts) >= 2:
            scale = variance(counts) or 0.01
            weighted_totals[category] = fsum(count / scale for count in counts)

    fixtures = {}
    for kind in ("h", "g"):
        overall = {
            category: _index(totals.values(), kind)
            for category, totals in keywords_by_category.items()
        }
        fixtures[f"{kind}_index"] = {"value": _index(citations, kind)}
        fixtures[f"x_index_{kind}"] = _core(keyword_totals, kind, "keywords")
        fixtures[f"xc_index_{kind}"] = _core(paired_totals, kind, "keywords")
        fixtures[f"xd_index_{kind}"] = _core(category_totals, kind, "categories")
        fixtures[f"xo_index_{kind}"] = _core(overall, kind, "categories")
        fixtures[f"ivw_xd_index_{kind}"] = _core(weighted_totals, kind, "categories")
    return fixtures


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Write the CSV and regenerated JSON to an empty directory. "
        "The default checks the committed fixtures.",
    )
    args = parser.parse_args()
    fixtures = _fixtures(SOURCE_CSV)

    directory = args.output_dir
    if directory is None:
        mismatches = []
        for name, fixture in fixtures.items():
            path = GOLDEN_DIR / f"{name}.json"
            if (
                not path.is_file()
                or json.loads(path.read_text(encoding="utf-8")) != fixture
            ):
                mismatches.append(path.name)
        if mismatches:
            parser.exit(1, f"Fixture mismatches in {', '.join(mismatches)}.\n")
        print(f"All {len(fixtures)} fixtures match the committed R reference.")
        return
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        parser.error("--output-dir must be empty")
    for name, fixture in fixtures.items():
        with (directory / f"{name}.json").open("x", encoding="utf-8") as file:
            json.dump(fixture, file, ensure_ascii=False, indent=2)
            file.write("\n")
    with (directory / SOURCE_CSV.name).open("xb") as file:
        file.write(SOURCE_CSV.read_bytes())
    print(f"Wrote {len(fixtures)} fixtures and the source CSV to {directory}.")


if __name__ == "__main__":
    main()
