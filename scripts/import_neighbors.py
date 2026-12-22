"""Write data/neighbors.json: the counties of the same state that touch each county with an emissions test.

Usage: python scripts/import_neighbors.py
Source: U.S. Census Bureau county adjacency file. Counties that only meet at a corner (no shared border) are left out.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from places import FULL_COUNTY  # noqa: E402
from states import BY  # noqa: E402

URL = "https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2025.txt"


def neighbors(text):
    out = {st: {c: [] for c in sorted(BY[st]["counties"])} for st in FULL_COUNTY}
    for line in text.splitlines()[1:]:
        here, _, there, _, length = line.split("|")
        a, _, st = here.rpartition(", ")
        b, _, other = there.rpartition(", ")
        a, b = a.removesuffix(" County"), b.removesuffix(" County")
        if st == other and a != b and int(length or 0) > 0 and a in out.get(st, {}):
            out[st][a].append(b)
    return {st: {c: sorted(v) for c, v in cs.items()} for st, cs in out.items()}


if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=60) as r:
        found = neighbors(r.read().decode("utf-8-sig"))
    assert all(v for cs in found.values() for v in cs.values())
    (ROOT / "data" / "neighbors.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print({st: len(cs) for st, cs in found.items()})
