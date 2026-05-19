#!/usr/bin/env python3
"""
AQUAVIEW STAC API — End-to-end example

Walks through a typical glider-data workflow:
    1. Discover which collections index glider data
    2. Search for Slocum glider deployments on the US East Coast in late 2024
    3. Pick one deployment and fetch its full STAC item
    4. List available download formats (assets)
    5. Download a CSV slice via ERDDAP server-side subsetting

Run:
    pip install -r requirements.txt
    python example_usage.py
"""

import json
import sys
from typing import Any, Iterator, Optional
from urllib.parse import parse_qs, urlparse

import requests

BASE = "https://aquaview-sfeos-1025757962819.us-east1.run.app"
TIMEOUT = 30


# ---------- thin wrappers around the STAC API ----------

def list_collections() -> list[dict]:
    r = requests.get(f"{BASE}/collections", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json().get("collections", [])


def search(**params: Any) -> dict:
    """Single page. Pass any STAC search param: q, bbox, datetime, collections, limit, token, sortby, filter, etc."""
    r = requests.get(f"{BASE}/search", params=params, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def search_all(**params: Any) -> Iterator[dict]:
    """Iterate through every matching item, following pagination."""
    params = dict(params)
    params.setdefault("limit", 100)
    while True:
        page = search(**params)
        for feat in page.get("features", []):
            yield feat
        nxt = next((l for l in page.get("links", []) if l.get("rel") == "next"), None)
        if not nxt:
            return
        token = parse_qs(urlparse(nxt["href"]).query).get("token", [None])[0]
        if not token:
            return
        params["token"] = token


def get_item(collection: str, item_id: str) -> dict:
    r = requests.get(f"{BASE}/collections/{collection}/items/{item_id}", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def aggregate(body: dict) -> dict:
    r = requests.post(f"{BASE}/aggregate", json=body, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


# ---------- presentation helpers ----------

def hr(label: str = "") -> None:
    bar = "=" * 70
    if label:
        print(f"\n{bar}\n  {label}\n{bar}")
    else:
        print(bar)


def short(s: Optional[str], n: int = 80) -> str:
    if not s:
        return ""
    s = str(s).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


# ---------- the walkthrough ----------

def step_1_glider_collections() -> list[str]:
    hr("Step 1 — Which collections index glider data?")
    # AQUAVIEW indexes glider data across several collections.
    # We list the ones most relevant to a UG2-style audience.
    glider_relevant = [
        ("IOOS", "IOOS Glider DAC"),
        ("IOOS_SENSORS", "IOOS Sensors"),
        ("WOD", "World Ocean Database (includes glider profiles)"),
        ("VOICE_OF_THE_OCEAN", "Voice of the Ocean (Baltic)"),
        ("SPRAY", "Spray Underwater Glider"),
        ("PacIOOS", "Pacific IOOS"),
        ("PMEL", "NOAA PMEL"),
    ]
    cols = {c["id"] for c in list_collections()}
    available = []
    for cid, label in glider_relevant:
        present = cid in cols
        marker = "✓" if present else "✗"
        print(f"  {marker}  {cid:24s}  {label}")
        if present:
            available.append(cid)
    return available


def step_2_search_east_coast(collections: list[str]) -> Optional[dict]:
    hr("Step 2 — Slocum glider deployments off the US East Coast, late 2024")
    page = search(
        q="glider",
        bbox="-82,25,-65,45",
        datetime="2024-08-01T00:00:00Z/2024-12-31T23:59:59Z",
        collections="IOOS",  # narrow to IOOS Glider DAC for a clean teaching example
        limit=10,
    )
    matched = page.get("numberMatched", 0)
    feats = page.get("features", [])
    print(f"  Matched: {matched}\n")
    for f in feats:
        p = f.get("properties", {})
        inst = p.get("aquaview:institution", "")
        start = (p.get("start_datetime") or "")[:10]
        end = (p.get("end_datetime") or "")[:10]
        print(f"  - {f['id']:42s}  {start} → {end}  {short(inst, 32)}")
    return feats[0] if feats else None


def step_3_inspect_item(feat: dict) -> dict:
    hr(f"Step 3 — Full STAC item: {feat['id']}")
    item = get_item(feat["collection"], feat["id"])
    p = item.get("properties", {})
    print(f"  Collection:  {item.get('collection')}")
    print(f"  Title:       {short(p.get('title'), 80)}")
    print(f"  Institution: {p.get('aquaview:institution', '')}")
    print(f"  Bbox:        {item.get('bbox')}")
    print(f"  Coverage:    {p.get('start_datetime', '')[:19]}  →  {p.get('end_datetime', '')[:19]}")
    print(f"  Description: {short(p.get('description'), 120)}")
    vars_ = p.get("aquaview:variables") or []
    names = [v.get("name") if isinstance(v, dict) else v for v in vars_]
    print(f"  Variables ({len(names)}): {', '.join(names[:8])}{'…' if len(names) > 8 else ''}")
    return item


def step_4_list_assets(item: dict) -> Optional[str]:
    hr("Step 4 — Available download formats")
    assets = item.get("assets", {})
    print(f"  {len(assets)} asset formats. Sample:\n")
    interesting = ["csv", "csvp", "nc", "ncCF", "json", "geoJson", "parquet", "kml", "mat"]
    for key in interesting:
        a = assets.get(key)
        if not a:
            continue
        href = a.get("href", "")
        print(f"    {key:10s}  {short(href, 80)}")
    return assets.get("csv", {}).get("href")


def step_5_download_csv(csv_href: str) -> None:
    hr("Step 5 — Download a slice via ERDDAP subsetting")
    # ERDDAP supports server-side subsetting by appending a query string to the asset URL.
    # We pull time, depth, temperature and cap to 500 rows so this stays a fast demo.
    subset_url = f'{csv_href}?time,depth,temperature&orderByLimit("500")'
    print(f"  GET {subset_url[:90]}…\n")
    resp = requests.get(subset_url, timeout=TIMEOUT)
    resp.raise_for_status()
    lines = resp.text.splitlines()
    print(f"  Got {len(lines)} lines. First 5:\n")
    for line in lines[:5]:
        print(f"    {line}")


# ---------- main ----------

def main() -> int:
    print(f"AQUAVIEW STAC API — example walkthrough\n  Base URL: {BASE}")
    try:
        step_1_glider_collections()
        first = step_2_search_east_coast(["IOOS"])
        if not first:
            print("\n  No deployments matched the example query. Try a wider bbox/datetime.")
            return 0
        item = step_3_inspect_item(first)
        csv_href = step_4_list_assets(item)
        if csv_href:
            step_5_download_csv(csv_href)
        hr("Done")
        return 0
    except requests.HTTPError as e:
        print(f"\n  HTTP error: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001 - example script
        print(f"\n  Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
