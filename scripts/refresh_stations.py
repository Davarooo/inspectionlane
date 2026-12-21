"""Re-read every official station list and keep the result only when it looks right.

Usage: python scripts/refresh_stations.py RAW_DIR CACHE_DIR [state ...] [--accept]

Each list is read on its own. When a source is down, or the new list differs too much from the last one, the last one stays
and so does its date. data/checked.json holds the date each list was last read; the pages show it.
--accept skips the comparison: use it for one state after looking at why its list changed.
Writes RAW_DIR/report.md. Exits with 1 when a list has gone too long without a good read.
"""
import csv
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
STATES = "ca ny nj md az tx ut ga va nv nc wi ct ma mo ri vt nm pa hi".split()
LATE = 40  # days: Texas and Pennsylvania refuse GitHub's machines and are read once a month from another one


def rows(st):
    f = DATA / "stations" / f"{st}.csv"
    return list(csv.DictReader(open(f, encoding="utf-8"))) if f.exists() else []


def key(r):
    return f"{r['address']}|{r['city']}|{r['zip']}"


def problem(old, new):
    """Why the new list can't be trusted, or an empty string. Lists normally change by a percent or two a month."""
    if not old:
        return ""
    if not new:
        return "the new list is empty"
    slack = max(2, len(old) * .08)
    if abs(len(new) - len(old)) > slack:
        return f"it went from {len(old):,} to {len(new):,} stations"
    kept = len({key(r) for r in old} & {key(r) for r in new}) / len({key(r) for r in old})
    if kept < .85 and len({key(r) for r in old} - {key(r) for r in new}) > 2:
        return f"only {kept:.0%} of the addresses are still there"
    a, b = Counter(r["county"] for r in old), Counter(r["county"] for r in new)
    lost = [c for c in a if a[c] >= 10 and b[c] < a[c] / 2]
    if lost:
        return "too few stations left in " + ", ".join(sorted(lost))
    for f in ("phone", "zip", "type", "hours"):
        x, y = (sum(bool(r[f]) for r in q) / len(q) for q in (old, new))
        if y < x - .15:
            return f"the {f} column is missing in many rows"
    return ""


def run(script, *args, limit):
    p = subprocess.run([sys.executable, str(HERE / script), *map(str, args)], capture_output=True, text=True, timeout=limit)
    if p.returncode:
        raise RuntimeError((p.stderr.strip() or "failed").splitlines()[-1][:300])


def refresh(st, raw, accept):
    """(what happened, addresses that are new)."""
    files = [DATA / "stations" / f"{st}.csv", DATA / "points" / f"{st}.json"]
    before = {f: f.read_bytes() for f in files if f.exists()}
    old = rows(st)
    try:
        run("fetch_finders.py", raw, st, limit=3000)
        run("import_stations.py", raw, st, limit=600)
        new = rows(st)
        why = "" if accept else problem(old, new)
        if why:
            raise RuntimeError(why)
    except Exception as x:
        for f in files:
            if f in before:
                f.write_bytes(before[f])
            else:
                f.unlink(missing_ok=True)
        return f"KEPT THE LAST LIST: {x}", set()
    a, b = {key(r) for r in old}, {key(r) for r in new}
    return f"{len(new):,} stations, {len(b - a)} addresses added, {len(a - b)} removed", b - a


def main():
    args = [a for a in sys.argv[1:] if a != "--accept"]
    raw, cache, only = Path(args[0]), Path(args[1]), args[2:] or STATES
    raw.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    checked = json.loads((DATA / "checked.json").read_text())
    today, report, added = date.today(), [], {}
    with ThreadPoolExecutor(5) as pool:  # different sites, one request at a time to each
        for st, (said, new) in zip(only, pool.map(lambda s: refresh(s, raw, "--accept" in sys.argv), only)):
            if not said.startswith("KEPT"):
                checked[st.upper()] = today.isoformat()
                added[st.upper()] = new
            report.append(f"- **{st.upper()}**: {said}")
            print(report[-1], flush=True)
    (DATA / "checked.json").write_text(json.dumps(checked, indent=0, sort_keys=True) + "\n")

    sys.argv = ["", str(cache)]
    import geocode_stations
    report.append("- " + geocode_stations.update(added, raw / "ny.csv"))
    late = [f"{s.upper()} ({checked[s.upper()]})" for s in STATES if (today - date.fromisoformat(checked[s.upper()])).days > LATE]
    if late:
        report.append(f"\n**Not read for more than {LATE} days: {', '.join(late)}. Look at the reason above and fix the source.**")
    (raw / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report[len(only):]))
    sys.exit(1 if late else 0)


if __name__ == "__main__":
    main()
