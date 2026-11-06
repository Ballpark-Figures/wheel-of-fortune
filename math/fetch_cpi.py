"""Fetch the US Consumer Price Index from the Bureau of Labor Statistics' public API.

Series CUUR0000SA0: CPI-U (all urban consumers), all items, US city average, NOT
seasonally adjusted, 1982-84 = 100. Monthly, from FIRST_YEAR to the latest month
published. The API serves 10 years a request without a key.

Writes math/data/shared/cpi/CUUR0000SA0.csv (year, month, value), every month, sorted;
a month BLS never published (October 2025) has an empty value.
Run:  python3 math/fetch_cpi.py
"""
import csv
import datetime
import json
import pathlib
import urllib.request

SERIES = "CUUR0000SA0"
FIRST_YEAR = 1983           # Season 1 of the syndicated show starts in September 1983
URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
OUT = pathlib.Path(__file__).resolve().parent / "data" / "shared" / "cpi" / f"{SERIES}.csv"


def fetch(start, end):
    body = json.dumps({"seriesid": [SERIES], "startyear": str(start),
                       "endyear": str(end)}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Content-Type": "application/json"})
    reply = json.load(urllib.request.urlopen(req))
    if reply["status"] != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API: {reply['status']} {reply.get('message')}")
    return reply["Results"]["series"][0]["data"]


def main():
    rows = []
    this_year = datetime.date.today().year
    for start in range(FIRST_YEAR, this_year + 1, 10):
        for d in fetch(start, min(start + 9, this_year)):
            if d["period"].startswith("M") and d["period"] != "M13":     # M13: annual
                # a month BLS never published is "-" (October 2025: the federal
                # shutdown); kept, with no value
                v = "" if d["value"] == "-" else d["value"]
                rows.append((int(d["year"]), int(d["period"][1:]), v))
    rows.sort()
    expect = (rows[-1][0] - FIRST_YEAR) * 12 + rows[-1][1]
    if len(rows) != expect or rows[0][:2] != (FIRST_YEAR, 1):
        raise RuntimeError(f"{len(rows)} months fetched, expected {expect} from "
                           f"{FIRST_YEAR}-01: the series has a gap")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "value"])
        w.writerows(rows)
    print(f"{len(rows)} months, {rows[0][0]}-{rows[0][1]:02d} to "
          f"{rows[-1][0]}-{rows[-1][1]:02d} -> {OUT}")


if __name__ == "__main__":
    main()
