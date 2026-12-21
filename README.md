# inspectionlane.com

US guide to emissions tests and car inspections: rules by state, station lists, and a ZIP code checker. Static site, Python standard library only.

```
python src/build.py                              # writes dist/
python -m pytest -q                              # builds and checks everything
python -m http.server -d dist                    # preview
python scripts/import_stations.py RAW_DIR        # refresh data/stations from the official downloads
python scripts/fetch_finders.py RAW_DIR          # read the station finders and PDFs of 13 states (NC takes ~15 min)
python scripts/geocode_stations.py CACHE_DIR RAW_DIR/ny.csv   # refresh data/coords.json, after import_stations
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
| ga.json | https://cleanairforce.app station finder, by `fetch_finders.py` |
| va.json | https://testing.virginiavip.org station finder (its hours are the same default for every station, so they are left out) |
| nv.json | https://dmvapp.nv.gov emissions station finder |
| nc.json | https://apps.ncdot.gov/dmv/emissions/ inspection station finder, ZIP by ZIP |
| pa.json | https://docs.penndot.pa.gov/Public/DVSPubsForms/New%20Safety%20Station.pdf, updated daily. Safety stations: it doesn't say which ones test emissions |
| mo.json | https://apps.mshp.dps.mo.gov/HP81Web/stationLocations.jsp |
| ma.json | https://massdashboard.com/public/forms/locator.aspx, the locator behind mavehiclecheck.com. Only Class A (ordinary cars) |
| vt.json, vt_towns.txt | https://www.vt-avip.com station locator, and the Census list of towns (national_cousub2020.txt) for the county |
| ri.json | https://www.riinspection.org station directory |
| ct.json, wi.json | https://ctemissions.com and https://www.wisconsinvip2.org, same software as Virginia's |
| nm.json | The Google map embedded in https://cabq.gov/airquality/vehicle-emissions-testing |
| hi.json | https://hidot.hawaii.gov/highways/ PDF of August 2025 |
| data/hand | DE (four DMV locations), IL (13 Air Team stations, Illinois EPA release of March 2025), CO, IN, OR, OH, DC: links in `LISTS` in `src/places.py` |
| zips | Census 2020 ZCTA relationship files and 2024 ZCTA gazetteer |

North Carolina marks each station S, O or E without a legend. "Safety only" for S is our reading: S is 2,205 of the 2,759 stations outside the 19 emissions counties and only a few percent inside them.

No list for Louisiana (the only one is from 2017), Maine and West Virginia (their pages don't publish one).

## Map

`data/coords.json` holds one point per station address. `geocode_stations.py` matches the address to the street and house number range in Census TIGER/Line files, so no address is sent to a geocoding service. The station finders' own points (`data/points/`) and New York's file fill gaps and check the result: the median difference is under 100 m. An address without a sure match gets no pin and the page says how many are missing.

City pages load Leaflet (in `static/leaflet/`) and OpenStreetMap tiles only when the map scrolls into view. Pin numbers match the list. "Sort by distance from me" uses the location on the device only.

Only businesses are published. Never import personal licenses (inspectors, technicians).
