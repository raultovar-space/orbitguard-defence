"""Refresh source/galileo-status.json from the European GNSS Service Centre (GSC).

    python3 source/update_galileo.py && python3 source/build.py

The GSC page can't be read from a browser on another site, so the status is saved here and embedded at build time.
"""
import datetime, html, json, os, re, urllib.request
URL = "https://www.gsc-europa.eu/system-service-status/constellation-information"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "galileo-status.json")

req = urllib.request.Request(URL, headers={"User-Agent": "galileo-status-updater/1.0"})
page = urllib.request.urlopen(req, timeout=40).read().decode("utf-8")
text = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
sats = {}
for tr in re.findall(r"<tr.*?</tr>", page, re.S):
    c = [text(x) for x in re.findall(r"<td.*?</td>", tr, re.S)]
    if len(c) >= 4 and re.fullmatch(r"GSAT0\d{3}", c[0]) and c[3]:
        sats[c[0]] = c[3].upper()
if len(sats) < 20 or not any(s == "USABLE" for s in sats.values()):
    raise SystemExit(f"Unexpected page layout: found {len(sats)} satellites. Kept the old file.")
down = sorted(k for k, s in sats.items() if s != "USABLE")
json.dump({"date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"), "listed": len(sats), "down": down},
          open(OUT, "w"), indent=1)
print(f"{len(sats)} satellites listed, {len(down)} not usable: {', '.join(down)}")
