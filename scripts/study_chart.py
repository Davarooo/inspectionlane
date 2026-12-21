"""Draws data/study/chart.png (the study's share image) with Chrome: python scripts/study_chart.py /usr/bin/google-chrome"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import study  # noqa: E402

top = max(float(r["stations_per_10k_vehicles"]) for r in study.rows.values())
bars = "".join(f'<p><b>{r["state"]}{"*" if r["area"] != "Whole state" else ""}</b><i style="width:{float(r["stations_per_10k_vehicles"]) / top * 820:.0f}px"></i><span>{float(r["stations_per_10k_vehicles"]):.2f}</span></p>' for r in study.rows.values())
page = f"""<meta charset="utf-8"><style>@font-face{{font-family:S;src:url({(ROOT / 'static/fonts/schibsted-grotesk.woff2').as_uri()});font-weight:400 900}}
*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:#fff;color:#1C1B19;font:400 15px S;padding:0 44px;border-top:14px solid #FFD23F}}h1{{font-size:31px;letter-spacing:-.02em;margin-top:16px}}h2{{font-size:16px;font-weight:400;color:#5E5A52;margin:3px 0 9px}}
p{{display:flex;align-items:center;height:20.500px}}p b{{width:176px;text-align:right;padding-right:10px;font-weight:600}}i{{background:#1C1B19;height:13px;border-radius:0 4px 4px 0;min-width:2px}}span{{margin-left:8px}}
footer{{display:flex;justify-content:space-between;font-size:13px;color:#5E5A52;margin-top:9px}}</style>
<h1>Where inspection stations are easiest to find</h1><h2>Car inspection and emissions stations per 10,000 household vehicles</h2>{bars}
<footer><span style="margin:0">*Only the counties that test, or that have a list. Official station lists, {study.DATE:%b} {study.DATE.day}, {study.DATE.year}; Census ACS 2020-2024.</span><b>inspectionlane.com</b></footer>"""
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "chart.html"
    f.write_text(page, encoding="utf-8")
    subprocess.run([sys.argv[1], "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=1200,630", f"--screenshot={study.DATA / 'chart.png'}", f.as_uri()], check=True, capture_output=True)
