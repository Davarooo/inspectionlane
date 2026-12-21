"""Build data/towns.json, the official spelling of every town and place, from Census files. Usage: python scripts/import_towns.py RAW_DIR

RAW_DIR holds national_place2020.txt and national_cousub2020.txt (https://www2.census.gov/geo/docs/reference/codes2020/).
Output: {state: {name: [counties]}}, for the states with a station list. import_stations.py corrects abbreviated names with it.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from import_zips import county

DATA = Path(__file__).resolve().parent.parent / "data"
KIND = re.compile(r" (city|town|village|CDP|borough|municipality|township|comunidad|city and borough|corporation|gore|grant)( \(.*\))?$")


def main(raw):
    states = {f.stem.upper() for f in (DATA / "stations").glob("*.csv")}
    out = {s: defaultdict(set) for s in sorted(states)}
    for file, name, where in (("national_place2020.txt", 4, 8), ("national_cousub2020.txt", 6, 3)):
        for line in open(raw / file, encoding="utf-8"):
            f = line.rstrip("\n").split("|")
            if f[0] in out and KIND.search(f[name]):
                for c in re.split(r"~~~|, ", f[where]):
                    out[f[0]][KIND.sub("", f[name])].add(county(c, f[0]))
    lines = [json.dumps(s) + ": {\n" + ",\n".join(f"{json.dumps(k, ensure_ascii=False)}:{json.dumps(sorted(v), separators=(',', ':'))}" for k, v in sorted(d.items())) + "\n}" for s, d in out.items()]
    (DATA / "towns.json").write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")
    print({s: len(d) for s, d in out.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
