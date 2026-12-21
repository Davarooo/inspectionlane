"""Numbers behind /inspection-station-study/. Writes data/study/states.csv and counties.csv.

Usage: python scripts/study.py CACHE_DIR      (downloads three Census files, about 35 MB, the first time)

The study is a snapshot: journalists quote it, so it does not move with the weekly refresh. Run this by hand to make a new
edition, then change DATE in src/study.py and read the page again: its sentences take their numbers from these files.
"""
import csv
import math
import re
import sys
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from places import load  # noqa: E402
from states import BY  # noqa: E402

CENSUS = "https://www2.census.gov/"
POP = "programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv"
CARS = "programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b25046.dat"
BLOCKS = "geo/docs/reference/cenpop2020/blkgrp/CenPop2020_Mean_BG.txt"

STATEWIDE = "VT PA NY NC MO RI CA MA NJ CT DE DC".split()  # every county counts
COUNTIES = {k: BY[k]["counties"] for k in "TX GA VA NV NM WI MD CO".split()} | {"UT": ["Salt Lake"], "IN": BY["IN"]["counties"], "AZ": ["Maricopa", "Pima", "Pinal"]}
# Not ranked: IL and OR (shops that test for the state aren't on the list), OH (list of 2023), HI (list of 2025 with rental and fleet shops), LA, ME, WV (no list).
AREA = {"UT": "Salt Lake County", "NM": "Bernalillo County (Albuquerque)", "AZ": "Phoenix and Tucson areas", "VA": "Northern Virginia, emissions only", "GA": "13 metro Atlanta counties", "MD": "13 counties and Baltimore City"}
BY_COUNTY = "PA NY NC NJ".split()  # statewide programs whose own list names the county. The others get theirs from the ZIP code, too rough to compare counties
MIN_CARS = 10_000  # smaller counties swing with one shop
MILES = "PA NY NC RI MA NJ CA VT MO CT TX GA VA NV NM UT WI MD IN DC".split()  # left out: DE, CO and AZ, where one unplaced station would change the answer


def get(cache, path):
    f = cache / path.rsplit("/", 1)[1]
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(CENSUS + path, timeout=300).read())
    return f


def plain(s):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())


def short(st, name):
    """Census county name -> the way data/stations writes it."""
    if name.endswith(" city") and st in ("VA", "MD", "MO"):
        return name[:-5] + (" (city)" if st == "VA" else " City")
    return re.sub(r" (County|Parish)$", "", name)


class Grid:
    """Nearest station, looking only at the cells around a point."""
    SIZE = .25

    def __init__(self, pts):
        self.cells = defaultdict(list)
        for p in pts:
            self.cells[int(p[0] // self.SIZE), int(p[1] // self.SIZE)].append(p)

    def miles(self, lat, lon):
        a, b = int(lat // self.SIZE), int(lon // self.SIZE)
        kx, best = 69.17 * math.cos(math.radians(lat)), math.inf
        cell = self.SIZE * min(kx, 69)
        for ring in range(40):
            if best <= (ring - 1) * cell:
                break
            for i in range(a - ring, a + ring + 1):
                for j in range(b - ring, b + ring + 1):
                    if max(abs(i - a), abs(j - b)) == ring:
                        for y, x in self.cells.get((i, j), ()):
                            best = min(best, math.hypot((y - lat) * 69, (x - lon) * kx))
        return best


def main():
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    code = {("District of Columbia" if k == "DC" else s["name"]): k for k, s in BY.items()}
    people, cars, name, fips = {}, {}, {}, {}
    for r in csv.DictReader(open(get(cache, POP), encoding="latin1")):
        f = r["STATE"] + r["COUNTY"]
        people[f] = int(r["POPESTIMATE2025"])
        if r["STNAME"] in code:
            st = code[r["STNAME"]]
            if r["COUNTY"] == "000":
                fips[st] = f
            else:
                name[f] = (st, r["CTYNAME"])
                fips[st, plain(short(st, r["CTYNAME"]))] = f
    for line in open(get(cache, CARS)):
        c = line.split("|")
        if c[0].startswith("0500000US"):
            cars[c[0][9:]] = int(c[1])
        elif c[0].startswith("0400000US"):
            cars[c[0][9:] + "000"] = int(c[1])
    blocks = defaultdict(list)
    for r in csv.DictReader(open(get(cache, BLOCKS), encoding="utf-8-sig")):
        blocks[r["STATEFP"] + r["COUNTYFP"]].append((int(r["POPULATION"]), float(r["LATITUDE"]), float(r["LONGITUDE"])))

    _, stations, _, _ = load()
    out, cout = [], []
    for st in STATEWIDE + list(COUNTIES):
        rows = stations[st]
        if st in COUNTIES:
            area = [fips[st, plain(c)] for c in COUNTIES[st]]
            inside = {plain(c) for c in COUNTIES[st]}
            here = [r for r in rows if plain(r["county"]) in inside]
        else:
            area, here = [fips[st]], rows
        v, p = sum(cars[f] for f in area), sum(people[f] for f in area)
        d = dict(code=st, state=BY[st]["name"], area="Whole state" if st in STATEWIDE else AREA.get(st, f"{len(area)} counties"), stations=len(here), household_vehicles=v, population_2025=p,
                 vehicles_per_station=round(v / len(here)), people_per_station=round(p / len(here)), stations_per_10k_vehicles=round(len(here) / v * 10_000, 2),
                 median_miles="", pct_over_5_miles="", pct_over_10_miles="", stations_on_map_pct=round(sum(bool(r["pos"]) for r in rows) / len(rows) * 100))
        if st in MILES:
            # Stations that aren't on the map are left out, so the real distances are the same or shorter.
            pts = Grid([r["pos"] for r in rows if r["pos"]])
            homes = [b for f, bs in blocks.items() if (f[:2] == fips[st][:2] if st in STATEWIDE else f in area) for b in bs]
            far = sorted((pts.miles(y, x), w) for w, y, x in homes)
            total, run = sum(w for _, w in far), 0
            for m, w in far:
                run += w
                if run >= total / 2:
                    d["median_miles"] = round(m, 1)
                    break
            for k in (5, 10):
                d[f"pct_over_{k}_miles"] = round(sum(w for m, w in far if m > k) / total * 100, 1)
        out.append(d)
        if st in BY_COUNTY:
            count = Counter(plain(r["county"]) for r in rows)
            mine = [(f, c) for f, (s, c) in name.items() if s == st]
            assert set(count) <= {plain(short(st, c)) for _, c in mine}, st
            for f, c in mine:
                k = count[plain(short(st, c))]
                cout.append(dict(code=st, county=c, stations=k, household_vehicles=cars[f], population_2025=people[f], vehicles_per_station=round(cars[f] / k) if k else ""))
    out.sort(key=lambda d: d["vehicles_per_station"])
    cout.sort(key=lambda d: (d["code"], -(d["vehicles_per_station"] or 1e9)))
    (ROOT / "data" / "study").mkdir(exist_ok=True)
    for f, rows in (("states", out), ("counties", cout)):
        with open(ROOT / "data" / "study" / f"{f}.csv", "w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
