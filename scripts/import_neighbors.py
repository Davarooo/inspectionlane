"""Write data/neighbors.json: the counties of the same state that touch each county with an emissions test, and each county of New York.
Also write data/neighbors_more.json: the same for the short county pages of the other states.

Usage: python scripts/import_neighbors.py
Source: U.S. Census Bureau county adjacency file. Counties that only meet at a corner (no shared border) are left out.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from places import FULL_COUNTY, load  # noqa: E402
from states import BY  # noqa: E402

MORE = ("CA", "GA", "MA", "MO", "NC", "NJ", "NV", "PA", "RI", "UT", "VA", "VT")
URL = "https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2025.txt"
WATER = ({"Nassau", "Westchester"}, {"Nassau", "Bronx"}, {"Queens", "Richmond"})  # New York counties that only meet out on the water, with no bridge


def neighbors(text):
    out = {st: {c: [] for c in sorted(BY[st]["counties"])} for st in FULL_COUNTY}
    out["NY"] = {c: [] for st, c in sorted(load()[3]) if st == "NY"}
    for line in text.splitlines()[1:]:
        here, _, there, _, length = line.split("|")
        a, _, st = here.rpartition(", ")
        b, _, other = there.rpartition(", ")
        a, b = a.removesuffix(" County"), b.removesuffix(" County")
        if st == other and a != b and int(length or 0) > 0 and a in out.get(st, {}) and not (st == "NY" and {a, b} in WATER):
            out[st][a].append(b)
    return {st: {c: sorted(v) for c, v in cs.items()} for st, cs in out.items()}


def more(text):
    """Every county of the states that have short county pages, by the names places.load() uses."""
    known = load()[3]
    out = {}
    for line in text.splitlines()[1:]:
        here, _, there, _, length = line.split("|")
        a, _, st = here.rpartition(", ")
        b, _, other = there.rpartition(", ")
        if st != other or a == b or int(length or 0) <= 0 or st not in MORE:
            continue
        a, b = ((x.removesuffix(" County") if (st, x.removesuffix(" County")) in known else x.removesuffix(" city") + " (city)") for x in (a, b))
        if (st, a) in known and (st, b) in known:
            out.setdefault(st, {}).setdefault(a, []).append(b)
    return {st: {c: sorted(v) for c, v in sorted(cs.items())} for st, cs in sorted(out.items())}


if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=60) as r:
        text = r.read().decode("utf-8-sig")
    found, wide = neighbors(text), more(text)
    assert all(v for cs in found.values() for v in cs.values())
    (ROOT / "data" / "neighbors.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print({st: len(cs) for st, cs in found.items()})
    (ROOT / "data" / "neighbors_more.json").write_text(json.dumps(wide, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print({st: len(cs) for st, cs in wide.items()})
