"""Give each station a map position: data/coords.json. Usage: python scripts/geocode_stations.py CACHE_DIR [ny.csv]

This redoes every station and downloads 1 GB of street files. refresh_stations.py calls update() for the new addresses only.

Matches the street address against the Census Bureau's TIGER/Line address ranges (public domain), county by county.
A station is placed only when the house number falls inside a range of the same street, in the right ZIP code or close to
its city, and every match agrees on the spot. The point published in the state's own file or finder
fills the gaps (NY, GA, VA, NC, MA, WI, CT, NM).
Texas, Vermont and part of Georgia list no ZIP codes: data/zip_fill.json keeps the one the Census gives to that side of the block.
Anything doubtful stays off the map: the page lists it without a pin.
"""
import csv
import io
import json
import re
import struct
import sys
import urllib.request
import zipfile
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from places import km, load  # noqa: E402

ZIP_FILL = ROOT / "data" / "zip_fill.json"
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
TIGER = "https://www2.census.gov/geo/tiger/TIGER2025/ADDRFEAT/tl_2025_{}_addrfeat.zip"
COUNTIES = "https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt"
DIR = {"NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W", "NORTHEAST": "NE", "NORTHWEST": "NW", "SOUTHEAST": "SE", "SOUTHWEST": "SW", "NO": "N", "SO": "S"}
DIRS = {"N", "S", "E", "W", "NE", "NW", "SE", "SW"}
TYPE = dict(AVENUE="AVE", AV="AVE", STREET="ST", STR="ST", ROAD="RD", BOULEVARD="BLVD", BL="BLVD", BLV="BLVD", BLVE="BLVD", DRIVE="DR", LANE="LN", COURT="CT", PLACE="PL", PARKWAY="PKWY", PKY="PKWY", PKWAY="PKWY", HIGHWAY="HWY", HIWAY="HWY", TURNPIKE="TPKE",
            TPK="TPKE", TPKE="TPKE", CIRCLE="CIR", TERRACE="TER", TERR="TER", PLAZA="PLZ", EXPRESSWAY="EXPY", EXPWY="EXPY", FREEWAY="FWY", FRWY="FWY", TRAIL="TRL", TR="TRL", WY="WAY", SQUARE="SQ", LOOP="LOOP", ALLEY="ALY", CENTER="CTR", CROSSING="XING", ROUTE="RTE", RT="RTE",
            EXTENSION="EXT", CONCOURSE="CONC", PIKE="PIKE", PK="PIKE", BYPASS="BYP", COVE="CV", CAUSEWAY="CSWY", CRESCENT="CRES", HEIGHTS="HTS", BRIDGE="BRG")
TYPES = set(TYPE.values()) | {"WAY", "ROW", "PATH", "WALK", "RUN", "PASS"}
WORD = dict(SAINT="ST", MOUNT="MT", FORT="FT", FIRST="1ST", SECOND="2ND", THIRD="3RD", FOURTH="4TH", FIFTH="5TH", SIXTH="6TH", SEVENTH="7TH", EIGHTH="8TH", NINTH="9TH", TENTH="10TH", ELEVENTH="11TH", TWELFTH="12TH", MARTIN="MARTIN")
HOUSE = re.compile(r"^(?:(\d+)-)?(\d+)([A-Z])?$")


def house(s):
    """'37-12' -> ('37', 12): Queens numbers only compare inside the same block prefix."""
    m = HOUSE.match(s.strip().upper())
    return (m[1] or "", int(m[2])) if m else None


def street(s):
    """(front direction, core name, type, back direction). Numbered highways become 'HWY 35' whatever their prefix."""
    s = re.sub(r"['’]", "", s.upper()).replace(".", " ").replace("_", " # ")
    s = re.sub(r"\bEXPRESS WAY\b", "EXPWY", s)
    s = re.split(r"\s*(?:#|,|\bSTE\b|\bSUITE\b|\bUNIT\b|\bBLDG\b|\bBUILDING\b|\bSPACE\b|\bSPC\b|\bAPT\b|\bBAY\b|\bPO BOX\b|\bPOB\b|\bREAR\b|\bPMB\b|\(|&| AT )", s)[0]
    w = re.sub(r"[^A-Z0-9 ]", " ", s).split()
    j = " ".join(w)
    m = re.search(r"\b(?:HWY|HIGHWAY|FM|RM|RR|RTE|ROUTE|RT|SR|SH|IH|INTERSTATE|I|US|CR|CO RD|COUNTY RD|COUNTY ROAD|FARM TO MARKET|RANCH ROAD|LOOP|SPUR|RD|ROAD)\s*(?:RD |ROAD |HWY |RTE )?(\d+[A-Z]?)\b", j)
    if m and not re.search(r"\d(ST|ND|RD|TH)\b", m[0]):
        front = DIR.get(w[0], w[0])
        return (front if front in DIRS else "", "HWY " + m[1], "", "")
    w = [DIR.get(x, x) for x in w]
    if len(w) > 2 and re.fullmatch(r"\d+|[A-Z]\d*", w[-1]) and w[-1] not in DIRS and TYPE.get(w[-2], w[-2]) in TYPES:
        w = w[:-1]  # a unit number after the street type
    a = b = t = ""
    if len(w) > 1 and w[0] in DIRS and not (len(w) == 2 and TYPE.get(w[1], w[1]) in TYPES):
        a, w = w[0], w[1:]
    if len(w) > 1 and w[-1] in DIRS and not (len(w) == 2 and w[0] in ("AVENUE", "AVE")):
        b, w = w[-1], w[:-1]
    if len(w) > 1 and TYPE.get(w[-1], w[-1]) in TYPES:
        t, w = TYPE.get(w[-1], w[-1]), w[:-1]
    w = [WORD.get(x, TYPE.get(x, x) if x in ("AVENUE", "AV") else x) for x in w]
    w = [re.sub(r"^(\d+)$", lambda m: m[1] + ("TH" if m[1][-2:] in ("11", "12", "13") else {"1": "ST", "2": "ND", "3": "RD"}.get(m[1][-1], "TH")), x) if t else x for x in w]
    return a, "".join(w), t, b


def split(address):
    """(house numbers to try, rest of the address)."""
    s = re.sub(r"^\s*(\d+)(?=(?!(?:ST|ND|RD|TH)\b)[A-Z]{2})", r"\1 ", address, flags=re.I)
    m = re.match(r"\s*(\d+)(?:\s*[-/&]\s*(\d+))?(?:-?[A-Za-z]\b)?\.?\s+(?:1/2\s+)?(.+)", s)
    if not m:
        return [], ""
    rest = re.sub(r"^[A-D]\s+(?=\S+\s+\S+)", "", m[3])  # "128 A South Vinewood"
    return ([(m[1], int(m[2])), ("", int(m[1]))] if m[2] else [("", int(m[1]))]), rest


def fetch(url):
    f = CACHE / url.rsplit("/", 1)[1]
    if not f.exists():
        for go in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=90).read()
                break
            except OSError:
                if go == 3:
                    raise
        f.write_bytes(data)
    return f.read_bytes()


def ranges(fips, cores):
    """Address ranges of the county's streets whose core name is in `cores`: core -> [(street, side data, line)]."""
    z = zipfile.ZipFile(io.BytesIO(fetch(TIGER.format(fips))))
    base = f"tl_2025_{fips}_addrfeat"
    dbf, shp, shx = (z.read(f"{base}.{x}") for x in ("dbf", "shp", "shx"))
    count, head, size = struct.unpack("<IHH", dbf[4:12])
    cols, at = {}, 1
    for i in range(32, head - 1, 32):
        cols[dbf[i:i + 11].split(b"\0")[0].decode()] = (at, at + dbf[i + 16])
        at += dbf[i + 16]
    memo, out = {}, defaultdict(list)
    for i in range(count):
        p = head + i * size

        def val(c):
            a, b = cols[c]
            return dbf[p + a:p + b].decode("utf-8", "replace").strip()
        full = val("FULLNAME")
        if full not in memo:
            memo[full] = street(full)
        st = memo[full]
        if st[1] not in cores:
            continue
        o = struct.unpack(">I", shx[100 + i * 8:104 + i * 8])[0] * 2 + 8
        parts, pts = struct.unpack("<II", shp[o + 36:o + 44])
        xy = struct.unpack(f"<{pts * 2}d", shp[o + 44 + parts * 4:o + 44 + parts * 4 + pts * 16])
        line = list(zip(xy[1::2], xy[::2]))
        for side in "LR":
            lo, hi = house(val(side + "FROMHN")), house(val(side + "TOHN"))
            if lo and hi and lo[0] == hi[0]:
                out[st[1]].append((st, lo[0], lo[1], hi[1], val("ZIP" + side), val("PARITY" + side), line))
    return out


def along(line, f):
    d = [km(a, b) for a, b in zip(line, line[1:])]
    left = sum(d) * f
    for (a, b), x in zip(zip(line, line[1:]), d):
        if left <= x and x:
            return a[0] + (b[0] - a[0]) * left / x, a[1] + (b[1] - a[1]) * left / x
        left -= x
    return line[-1]


def place(r, near, feats, town):
    """(position, ZIP code of the block) of one station, or None. `near` is the middle of its ZIP code or city; `town` maps a ZIP code to its place."""
    nums, rest = split(r["address"])
    a, core, t, b = street(rest)
    for num in nums:
        hits = []
        for (fa, _, ft, fb), pre, lo, hi, z, par, line in feats.get(core, ()):
            if pre != num[0] or par in ("O", "E") and num[1] % 2 != (par == "O"):
                continue
            gap = max(min(lo, hi) - num[1], num[1] - max(lo, hi), 0)
            same = bool(z) and z == r["zip"]
            if gap > (20 if same else 0) or (a and fa and a != fa) or (b and fb and b != fb):
                continue
            other = bool(t and ft and t != ft)
            if other and (not same or core[0].isdigit()):  # 5th St and 5th Ave are different streets
                continue
            pos = along(line, min(max((num[1] - lo) / (hi - lo), 0), 1) if hi != lo else .5)
            if r["zip"]:
                if not same and (not near or km(pos, near) > 8):
                    continue
                rank = not same
            else:  # Texas gives no ZIP code: first the same city, then anywhere in the county if only one spot fits
                if near and km(pos, near) > 40:
                    continue
                rank = town.get(z) != r["city"]
            hits.append(((gap > 0, other, rank, (a != fa) + (b != fb) + (t != ft)), pos, z))
        if hits:
            best = min(h[0] for h in hits)
            top = hits if best[2] and not r["zip"] else [h for h in hits if h[0] == best]
            if any(km(top[0][1], h[1]) > .4 for h in top[1:]):
                return None
            codes = {h[2] for h in top}
            return top[0][1], codes.pop() if len(codes) == 1 else ""
    return None


def county(job):
    fips, rows, town = job
    if fips.startswith("09"):  # Connecticut's files follow its new planning regions; its finder already gives every position
        return []
    try:
        feats = ranges(fips, {street(split(r["address"])[1])[1] for r, _ in rows})
    except (OSError, zipfile.BadZipFile) as x:
        print("no street file for", fips, x)
        return None
    return [(key(r), place(r, near, feats, town)) for r, near in rows]


def key(r):
    return f"{r['address']}|{r['city']}|{r['zip']}"


def ny_points(path):
    out = {}
    for x in csv.DictReader(open(path, encoding="utf-8")):
        m = re.match(r"POINT \((\S+) (\S+)\)", x.get("georeference") or "")
        if m:
            out[re.sub(r"\W", "", x["facility_street"]).lower(), x["facility_zip_code"][:5]] = (float(m[2]), float(m[1]))
    return out


def update(added, ny_file):
    """Place only the addresses in `added` ({state: keys}) and forget the ones that left the lists.

    Addresses whose street file didn't download wait in data/retry.json for the next run."""
    retry = ROOT / "data" / "retry.json"
    waiting = json.loads(retry.read_text(encoding="utf-8")) if retry.exists() else {}
    added = {st: set(added.get(st, ())) | set(waiting.get(st, ())) for st in {*added, *waiting}}
    old = json.loads((ROOT / "data" / "coords.json").read_text(encoding="utf-8"))
    missed = main(ny_file, lambda st, r: key(r) in added.get(st, ()), old)
    if missed:
        retry.write_text(json.dumps(missed, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    else:
        retry.unlink(missing_ok=True)
    new = json.loads((ROOT / "data" / "coords.json").read_text(encoding="utf-8"))
    total = sum(map(len, added.values()))
    return f"{total:,} new addresses, {sum(k in new.get(st, {}) for st, ks in added.items() for k in ks):,} of them placed on the map"


def main(ny_file=None, wanted=lambda st, r: True, old=None):
    zips, stations, cities, _ = load(fill=False)
    everything = {st: {key(r) for r in rows} for st, rows in stations.items()}
    stations = {st: [r for r in rows if wanted(st, r)] for st, rows in stations.items()}
    fips = {}
    for line in fetch(COUNTIES).decode("utf-8").splitlines()[1:]:
        st, a, b, _, name = line.split("|")[:5]
        fips[st, re.sub(r" (County|Parish)$", "", name).lower()] = a + b
    jobs = defaultdict(list)
    for st, rows in stations.items():
        for r in rows:
            z = zips.get(r["zip"])
            jobs[st, r["county"]].append((r, tuple(z[3:]) if z and z[3] is not None else cities[st, r["city"]]["pos"]))
    names = list(jobs)
    jobs_near = defaultdict(list)
    for (st, _), rows in jobs.items():
        jobs_near[st] += rows
    town = {z: v[2] for z, v in zips.items()}
    out, codes = {st: {} for st in stations}, {st: {} for st in stations}
    failed = defaultdict(list)
    with Pool(4) as pool:
        for (st, c), res in zip(names, pool.imap(county, [(fips[st, c.lower().replace(" (city)", " city")], jobs[st, c], town) for st, c in names])):
            if res is None:
                failed[st] += [key(r) for r, _ in jobs[st, c]]
                continue
            out[st].update({k: p[0] for k, p in res if p})
            codes[st].update({k: p[1] for k, p in res if p and p[1] in zips and k.endswith("|")})
    for f in (ROOT / "data" / "points").glob("*.json"):
        st, mine = f.stem.upper(), json.loads(f.read_text(encoding="utf-8"))
        gaps = sorted(km(out[st][k], p) for k, p in mine.items() if k in out[st])
        near = {key(r): p for r, p in jobs_near[st]}
        if gaps:
            print(st, "finder point vs ours, km: median", round(gaps[len(gaps) // 2], 3), "p90", round(gaps[len(gaps) * 9 // 10], 3), "of", len(gaps))
        for k, p in mine.items():  # their own point fills the gaps when it falls near the right town
            if k not in out[st] and near.get(k) and km(p, near[k]) < 25:
                out[st][k] = p
    if ny_file and Path(ny_file).exists():
        pts, gaps = ny_points(ny_file), []
        shared = defaultdict(set)
        for (s, _), p in pts.items():
            shared[p].add(s)
        for r in stations["NY"]:
            p = pts.get((re.sub(r"\W", "", r["address"]).lower(), r["zip"]))
            if p and out["NY"].get(key(r)):
                gaps.append(km(p, out["NY"][key(r)]))
            elif p and len(shared[p]) < 3:  # a point shared by several streets is the middle of a ZIP code
                out["NY"][key(r)] = p
        gaps.sort()
        if gaps:
            print("NY, state point vs ours, km: median", round(gaps[len(gaps) // 2], 3), "p90", round(gaps[len(gaps) * 9 // 10], 3), "p97", round(gaps[len(gaps) * 97 // 100], 3), "of", len(gaps))
    if old is not None:
        out = {st: {k: p for k, p in (old.get(st, {}) | out[st]).items() if k in everything[st]} for st in stations}
        was = json.loads(ZIP_FILL.read_text(encoding="utf-8"))
        codes = {st: {k: z for k, z in (was.get(st, {}) | codes[st]).items() if k in everything[st]} for st in stations}
    elif failed:
        sys.exit(f"Street files missing for {sorted(failed)}: nothing was written. Run it again.")
    for st, rows in stations.items():
        print(st, sum(key(r) in out[st] for r in rows), "of", len(rows))
    lines = [json.dumps(st) + ": {\n" + ",\n".join(f"{json.dumps(k)}: [{p[0]:.5f}, {p[1]:.5f}]" for k, p in sorted(d.items())) + "\n}" for st, d in sorted(out.items())]
    (ROOT / "data" / "coords.json").write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")
    ZIP_FILL.write_text(json.dumps({st: d for st, d in sorted(codes.items()) if d}, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    return failed


if __name__ == "__main__":
    main(sys.argv[2] if len(sys.argv) > 2 else None)
