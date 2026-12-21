"""List the outside links that no longer work. Usage: python scripts/check_links.py   (after src/build.py)

Only a clear answer counts as broken: 404, 410 or a name that doesn't exist. Many state sites refuse automatic visits
(403, timeouts); those are listed apart, to open by hand.
"""
import html
import re
import socket
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
OWN = re.compile(r"https://(inspectionlane\.com|www\.google\.com/maps/)")


def check(url):
    try:
        urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; link-check/1.0)"}), timeout=40).close()
        return "ok"
    except urllib.error.HTTPError as x:
        return "broken" if x.code in (404, 410) else str(x.code)
    except OSError as x:
        return "broken" if isinstance(getattr(x, "reason", None), socket.gaierror) else type(getattr(x, "reason", x)).__name__


def main():
    found = defaultdict(set)
    for f in DIST.rglob("*.html"):
        for u in re.findall(r'href="(https?://[^"]+)"', f.read_text(encoding="utf-8")):
            u = html.unescape(u)
            if not OWN.match(u):
                found[u].add("/" + str(f.parent.relative_to(DIST)) + "/")
    with ThreadPoolExecutor(8) as pool:
        said = dict(zip(found, pool.map(check, found)))
    broken = [u for u in found if said[u] == "broken"]
    unsure = [f"{u} ({said[u]})" for u in found if said[u] not in ("ok", "broken")]
    print(f"\n{len(found)} outside links: {len(broken)} broken, {len(unsure)} could not be checked")
    for u in broken:
        print(f"- **broken** {u} on {', '.join(sorted(found[u])[:3])}")
    for u in unsure:
        print("- not checked", u)


if __name__ == "__main__":
    main()
