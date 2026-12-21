# inspectionlane.com

US guide to emissions tests and car inspections: rules by state, station lists, and a ZIP code checker. Static site, Python standard library only.

```
python src/build.py                              # writes dist/
python -m pytest -q                              # builds and checks everything
python -m http.server -d dist                    # preview
python scripts/import_stations.py RAW_DIR        # refresh data/stations from the official downloads
python scripts/import_zips.py RAW_DIR            # refresh data/zips.json from Census files
```

After building, commit `data/lastmod.json`: it holds the date of the last real change of each page for the sitemap.

## Where things are

- `src/states.py`: every rule, with its sources and the date checked. An empty field means the official page didn't say. Don't fill gaps from memory.
- `src/places.py`: the yes / part / no verdict for a state or county, station lists, cities, counties, metro areas.
- `src/guides.py`: national guides. `src/build.py`: page templates, search and ZIP data, sitemap.
- `data/stations/*.csv`: one list per state. `data/hand/*.csv`: short lists copied from an official page.
- `static/`: CSS, JS, font (Schibsted Grotesk, OFL), icons, share image.

## Station sources

| File | Source |
|---|---|
| ca.tsv | https://www.dca.ca.gov/consumers/public_info/index.html (AutomotiveRepair file) |
| ny.csv | https://data.ny.gov/resource/nhjr-rpi2.csv?$limit=100000 |
| nj.csv | https://data.nj.gov/resource/t6tk-mr48.csv?$limit=10000 |
| md.csv | https://opendata.maryland.gov/resource/7wvg-ezcw.csv |
| az.json | ADEQ station layer on services.arcgis.com, linked from https://azdeq.gov/node/231 |
| tx.json | https://www.dps.texas.gov/apps/rsd/vi/VIactiveStationLocator/default.aspx, read county by county |
| slc.txt | Salt Lake County Health station PDF, as text |
| data/hand | CO, IN, OR, OH, DC: links in `LISTS` in `src/places.py` |
| zips | Census 2020 ZCTA relationship files and 2024 ZCTA gazetteer |

Only businesses are published. Never import personal licenses (inspectors, technicians).
