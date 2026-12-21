"""Build data/zips.json from Census files. Usage: python scripts/import_zips.py RAW_DIR

z_county.txt and z_place.txt: 2020 ZCTA relationship files. 2024_Gaz_zcta_national.zip: ZIP centroids.
Output: {zip: [state, [counties, biggest land share first], place, lat, lon]}. Counties under 3% of the ZIP's land are dropped.
"""
import csv
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

FIPS = dict(zip("01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split(),
                "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))


def county(name, st):
    if name.endswith(" city"):
        return name[:-5] + (" (city)" if st == "VA" else " City")
    return re.sub(r" (County|Parish|Borough|Census Area|Municipality|City and Borough|Planning Region)$", "", name)


def rel(path, geoid, label):
    out = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig"), delimiter="|"):
        st = FIPS.get(r[geoid][:2])
        if r["GEOID_ZCTA5_20"] and st:
            out[r["GEOID_ZCTA5_20"]].append((int(r["AREALAND_PART"]), st, r[label]))
    return {z: sorted(v, reverse=True) for z, v in out.items()}


def main(raw):
    counties = rel(raw / "z_county.txt", "GEOID_COUNTY_20", "NAMELSAD_COUNTY_20")
    places = rel(raw / "z_place.txt", "GEOID_PLACE_20", "NAMELSAD_PLACE_20")
    gaz = zipfile.ZipFile(raw / "2024_Gaz_zcta_national.zip").read("2024_Gaz_zcta_national.txt").decode()
    pos = {}
    for r in csv.DictReader(io.StringIO(gaz), delimiter="\t"):
        r = {k.strip(): v.strip() for k, v in r.items()}
        pos[r["GEOID"]] = (round(float(r["INTPTLAT"]), 3), round(float(r["INTPTLONG"]), 3))
    out = {}
    for z, parts in sorted(counties.items()):
        st, total = parts[0][1], sum(p[0] for p in parts) or 1
        names = [county(p[2], st) for p in parts if p[1] == st and p[0] / total >= 0.03] or [county(parts[0][2], st)]
        near = [p for p in places.get(z, []) if p[1] == st]
        near.sort(key=lambda p: p[2].endswith(" CDP") or p[0] / total < 0.1)  # a real city first, if it covers a tenth of the ZIP
        pl = re.sub(r" (city|town|village|CDP|borough|municipality)$", "", near[0][2]) if near else ""
        out[z] = [st, names, pl, *pos.get(z, (None, None))]
    dest = Path(__file__).resolve().parent.parent / "data" / "zips.json"
    dest.write_text("{\n" + ",\n".join(f'"{z}":{json.dumps(v, ensure_ascii=False, separators=(",", ":"))}' for z, v in out.items()) + "\n}\n", encoding="utf-8")
    print(len(out), "ZIP codes")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
