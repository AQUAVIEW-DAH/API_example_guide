# AQUAVIEW Data API — User Guide

A practical guide to discovering and downloading oceanographic, satellite, model, and in-situ datasets through the AQUAVIEW catalog.

The AQUAVIEW catalog is exposed as a **STAC API** (SpatioTemporal Asset Catalog) — an open standard for geospatial data discovery. One API, one schema, one search across every collection AQUAVIEW indexes.

**Base URL:** `https://aquaview-sfeos-1025757962819.us-east1.run.app`

**No authentication required** for read access. You can start exploring immediately.

---

## Table of contents

1. [What's in the catalog](#whats-in-the-catalog)
2. [Endpoints at a glance](#endpoints-at-a-glance)
3. [Quick start](#quick-start)
4. [Listing collections](#listing-collections)
5. [Searching for datasets](#searching-for-datasets)
6. [Fetching a single item](#fetching-a-single-item)
7. [Downloading data](#downloading-data)
8. [Aggregations](#aggregations)
9. [CQL2 filtering](#cql2-filtering)
10. [Pagination](#pagination)
11. [Full glider workflow](#full-glider-workflow)
12. [Python SDK](#python-sdk)
13. [MCP server (for AI agents)](#mcp-server-for-ai-agents)
14. [Support and links](#support-and-links)

---

## What's in the catalog

The AQUAVIEW catalog federates **79 collections** spanning:

- **ERDDAP networks** — IOOS Glider DAC, IOOS Sensors, regional IOOS partners (MARACOOS, NERACOOS, SECOORA, GCOOS, GLOS, CENCOOS, NANOOS, AOOS, PacIOOS, CalOOS, CARICOOS), NOAA Fisheries Science Centers (NEFSC, NWFSC, SEFSC, PIFSC, AFSC), NOAA CoastWatch and PolarWatch, OOI, PMEL, GLERL, UAF, and international networks (EMODnet Physics, CORIOLIS, IFREMER, Marine Institute Ireland, Voice of the Ocean, Salish Sea).
- **Profile and drifter sources** — World Ocean Database (WOD), Global Argo (GADR), Roemmich-Gilson Argo Climatology, EN4, NOAA Global Drifter Program.
- **In-situ context** — NDBC buoys, NOS CO-OPS tides and currents, bathymetry surveys, IOOS HF Radar.
- **Weather, water, and satellite models** — HRRR, GFS, NWM, MRMS, NEXRAD L2/L3, GOES-R, Copernicus DEM.
- **Satellite STAC catalogs** — Sentinel-1 GRD, Sentinel-2 L1C/L2A, Landsat Collection 2 (L1, L2, L2-SR, L2-ST), NAIP, plus a Microsoft Planetary Computer passthrough.
- **Other** — NOAA Incident News, Marine Cadastre AIS, Digital Coast, SeaTube, Spray Underwater Glider, Hyperion.

Call `GET /collections` for the live, authoritative list.

---

## Endpoints at a glance

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/collections` | List every collection in the catalog |
| `GET` | `/collections/{id}` | Detail for one collection |
| `GET` | `/search` | Search items by keyword / bbox / time / collection / filter |
| `POST` | `/search` | Same as GET, with a JSON body (recommended for complex filters) |
| `POST` | `/aggregate` | Counts, frequency, spatial grid distributions |
| `GET` | `/collections/{id}/items/{itemId}` | Fetch a single STAC item with full metadata and download links |

All responses are JSON. The base URL is constant; nothing else requires auth.

---

## Quick start

```bash
BASE="https://aquaview-sfeos-1025757962819.us-east1.run.app"

# 1. What collections are available?
curl "$BASE/collections" | jq '.collections[] | .id'

# 2. Find recent IOOS glider deployments
curl -G "$BASE/search" \
  --data-urlencode "q=glider" \
  --data-urlencode "collections=IOOS" \
  --data-urlencode "datetime=2024-01-01T00:00:00Z/2024-12-31T23:59:59Z" \
  --data "limit=5" | jq '.features[] | .id'

# 3. Fetch one
curl "$BASE/collections/IOOS/items/unit_1190-20241218T1433-delayed" | jq '.assets | keys'
```

---

## Listing collections

```bash
GET /collections
```

Returns a `collections` array. Each entry has an `id`, `title`, `description`, spatial and temporal extent, and keywords.

```python
import requests
BASE = "https://aquaview-sfeos-1025757962819.us-east1.run.app"
cols = requests.get(f"{BASE}/collections").json()["collections"]
for c in cols:
    print(c["id"], "—", c["title"])
```

Use the collection `id` as the value of the `collections` parameter on `/search`, or as the `{id}` segment when fetching an item.

---

## Searching for datasets

```bash
GET  /search?<params>
POST /search           # body is JSON, same keys
```

### Parameters

| Name | Type | Description |
|---|---|---|
| `q` | string | Free-text search across `title`, `description`, and `aquaview:keywords`. Case-insensitive, OR across terms. |
| `bbox` | string | `west,south,east,north` in decimal degrees. Example: `-98,24,-80,31` (Gulf of Mexico). |
| `datetime` | string | **Full RFC 3339 timestamps required** — bare dates like `2024-01-01` are rejected. Use an instant (`2024-06-15T00:00:00Z`), closed range (`2024-01-01T00:00:00Z/2024-12-31T23:59:59Z`), or open-ended (`../2024-12-31T23:59:59Z`, `2024-01-01T00:00:00Z/..`). |
| `collections` | string | Comma-separated collection IDs. Example: `IOOS,WOD,NDBC`. |
| `filter` | string or JSON | CQL2 expression. See [CQL2 filtering](#cql2-filtering). |
| `filter-lang` | string | `cql2-text` (default) or `cql2-json`. Required when passing a JSON filter through `GET`. |
| `limit` | int | Page size, 1–100. Default 10. |
| `token` | string | Pagination token from a previous response's `next` link. |
| `sortby` | string | `+field` (ascending) or `-field` (descending). |
| `fields` | string | Comma-separated field selectors to trim response payload. |

### Response shape

```json
{
  "type": "FeatureCollection",
  "numberMatched": 4500,
  "numberReturned": 5,
  "features": [
    {
      "type": "Feature",
      "id": "unit_1190-20241218T1433-delayed",
      "collection": "IOOS",
      "geometry": { "type": "Polygon", "coordinates": [...] },
      "bbox": [-71.40, 40.91, -70.69, 41.33],
      "properties": {
        "title": "unit_1190-20241218T1433-delayed",
        "description": "JASCO OceanObserver hydrophone attached to a glider…",
        "start_datetime": "2024-12-18T14:35:47Z",
        "end_datetime": "2025-01-06T15:49:31Z",
        "aquaview:institution": "Rutgers University",
        "aquaview:variables": [{"name": "temperature", ...}, ...],
        "aquaview:keywords": ["glider", "salinity", "oxygen", ...]
      },
      "assets": {
        "csv":  { "href": "https://gliders.ioos.us/erddap/...csv",  "type": "text/csv" },
        "nc":   { "href": "https://gliders.ioos.us/erddap/...nc",   "type": "application/x-netcdf" },
        "json": { "href": "https://gliders.ioos.us/erddap/...json", "type": "application/json" }
      },
      "links": [...]
    }
  ],
  "links": [
    { "rel": "next", "href": "https://.../search?...&token=...", "method": "GET" }
  ]
}
```

Key fields:
- `id` + `collection` — the pair you use to fetch full details.
- `bbox` — the spatial footprint of the item. Pass it to subsequent `/search` calls to find co-located data from other collections.
- `properties.start_datetime` / `end_datetime` — temporal coverage of the *observations* (not the catalog record).
- `properties.aquaview:*` — AQUAVIEW-extension metadata: institution, variables, keywords, etc.
- `assets` — direct download URLs in every format the source provides. See [Downloading data](#downloading-data).

---

## Fetching a single item

```bash
GET /collections/{collection}/items/{itemId}
```

Returns the full STAC Feature with complete `properties` and `assets`. Use this when you've identified an item via `/search` and want everything about it.

```python
item = requests.get(
    f"{BASE}/collections/IOOS/items/unit_1190-20241218T1433-delayed"
).json()

print(item["properties"]["aquaview:institution"])  # Rutgers University
print(list(item["assets"].keys()))                 # ['csv', 'nc', 'json', ...]
```

---

## Downloading data

Every item ships with an `assets` dictionary. Pick the format you want and hit its `href`:

```python
csv_url = item["assets"]["csv"]["href"]
csv_text = requests.get(csv_url).text
```

Asset URLs point directly at the source server (e.g., `gliders.ioos.us/erddap/...`, `ncei.noaa.gov/...`, Planetary Computer), so you can stream, subset, or pipe them into existing tools.

### Typical asset keys

| Key(s) | Format |
|---|---|
| `csv`, `csvp`, `csv0` | CSV (raw / with units row / no header) |
| `tsv`, `tsvp`, `tsv0` | Tab-separated variants |
| `nc`, `ncCF`, `ncCFMA` | NetCDF (flat, CF, multidimensional) |
| `parquet`, `parquetWMeta` | Parquet (with optional metadata columns) |
| `json`, `geoJson`, `jsonlCSV`, `jsonlKVP` | JSON variants |
| `kml` | Google Earth / GIS |
| `mat` | MATLAB |
| `png`, `smallPng`, `largePng`, `pdf` | Quick visualizations |
| `iso19115`, `fgdc` | Metadata-only documents |
| `dods`, `das`, `dds` | OPeNDAP endpoints (where supported) |

Not every collection ships every format. Inspect the `assets` keys on each item.

### ERDDAP subsetting

For ERDDAP-backed items (IOOS DAC, IOOS Sensors, regional networks, etc.), you can append ERDDAP query syntax to the asset URL to subset server-side:

```python
url = item["assets"]["csv"]["href"]
# Pull only time, depth, temperature, limit 500 rows
df = pd.read_csv(url + "?time,depth,temperature&orderByLimit(\"500\")", skiprows=[1])
```

---

## Aggregations

Profile the catalog before downloading. Useful for "how many items match my filter?", "how are they distributed across collections?", etc.

```bash
POST /aggregate
```

Body:
```json
{
  "collections": ["WOD"],
  "aggregations": ["total_count", "collection_frequency"]
}
```

Available aggregation types:

| Type | What you get |
|---|---|
| `total_count` | Total matching items |
| `collection_frequency` | Buckets by collection |
| `datetime_min` / `datetime_max` | Earliest / latest datetime |
| `geometry_geohash_grid_frequency` | Spatial distribution at geohash precision |
| `geometry_geotile_grid_frequency` | Spatial distribution at map tile precision |

### Known limitations

A few aggregation behaviors are still being hardened. As of this writing:
- `q` (free text) is **not honored** by `/aggregate` — filter via `collections` or a CQL2 `filter` instead.
- `datetime_frequency` is **not yet populated** reliably.

For these cases, paginate `/search` and aggregate client-side.

---

## CQL2 filtering

CQL2 lets you filter on specific properties beyond keyword / bbox / time. AQUAVIEW supports both CQL2-text (URL-friendly, simple) and CQL2-JSON (more expressive, recommended for `AND`/`OR` chains).

### CQL2-text (default)

```bash
curl -G "$BASE/search" \
  --data-urlencode "filter=collection = 'NDBC'" \
  --data "limit=5"
```

### CQL2-JSON via POST

```bash
curl "$BASE/search" -X POST -H "Content-Type: application/json" -d '{
  "filter-lang": "cql2-json",
  "filter": {
    "op": "and",
    "args": [
      {"op": "like", "args": [{"property": "aquaview:institution"}, "%WHOI%"]},
      {"op": "like", "args": [{"property": "aquaview:keywords"},   "%glider%"]}
    ]
  },
  "limit": 5
}'
```

### CQL2-JSON via GET

Pass `filter-lang=cql2-json` explicitly, or the API will try to parse the JSON as CQL2-text:

```bash
curl -G "$BASE/search" \
  --data-urlencode 'filter={"op":"=","args":[{"property":"collection"},"NDBC"]}' \
  --data 'filter-lang=cql2-json' \
  --data 'limit=1'
```

### Operators

| Operator | Meaning |
|---|---|
| `=`, `<>` | Equal, not equal |
| `<`, `>`, `<=`, `>=` | Numeric / temporal comparison |
| `like` | Pattern match (`%` wildcard) |
| `between` | Range check |
| `in` | Set membership |
| `and`, `or`, `not` | Boolean composition |

### Common property paths

- `collection` — the collection ID
- `properties.start_datetime` / `properties.end_datetime`
- `properties.aquaview:institution`
- `properties.aquaview:keywords` (array of strings; use `like` with `%term%`)
- `properties.title`, `properties.description`

---

## Pagination

When more items exist than your `limit`, the response includes a `next` link in the top-level `links` array:

```json
{
  "links": [
    {
      "rel": "next",
      "method": "GET",
      "href": "https://.../search?q=glider&limit=10&token=WzE3MTA0NjA4MDAwMDAsIjEwNzU2I..."
    }
  ]
}
```

Either follow the link directly, or pull the `token` query parameter and pass it back:

```python
def all_pages(params):
    while True:
        r = requests.get(f"{BASE}/search", params=params).json()
        yield from r["features"]
        nxt = next((l for l in r.get("links", []) if l["rel"] == "next"), None)
        if not nxt:
            return
        # Extract token from next href
        from urllib.parse import urlparse, parse_qs
        params["token"] = parse_qs(urlparse(nxt["href"]).query)["token"][0]
```

---

## Full glider workflow

A complete worked example lives in [`example_usage.py`](./example_usage.py). It walks through:

1. List the collections that index glider data.
2. Find Slocum glider deployments on the US East Coast, late 2024.
3. Pick a deployment, fetch its full metadata.
4. List available download formats.
5. Pull a CSV slice (time, depth, temperature) via ERDDAP subsetting.

Run it:
```bash
pip install -r requirements.txt
python example_usage.py
```

---

## Python SDK

Prefer typed bindings over raw HTTP? `pip install aquaview` provides a thin client around the STAC API:

```python
from aquaview import Client

client = Client()  # defaults to the production base URL
hits = client.search(
    q="glider",
    collections=["IOOS"],
    datetime=("2024-08-01", "2024-11-30"),
    limit=5,
)
for item in hits:
    print(item.id, item.assets["csv"].href)
```

Source: <https://github.com/AQUAVIEW-DAH/aquaview-py>

---

## MCP server (for AI agents)

AQUAVIEW also exposes a [Model Context Protocol](https://modelcontextprotocol.io) server so AI agents (Claude, Cursor, your own) can call the catalog directly in natural language.

Remote endpoints:
- `https://mcp.aquaview.org/mcp` — streamable HTTP (recommended)
- `https://mcp.aquaview.org/sse` — legacy SSE

Four tools: `search_datasets`, `get_item`, `list_collections`, `aggregate` — each maps to its REST counterpart. Source: <https://github.com/AQUAVIEW-DAH/aquaview-mcp>

---

## Support and links

- **Platform:** <https://aquaview.org>
- **Blog and updates:** <https://aquaview.org/blog>
- **WOD Chat (natural-language WOD interface):** <https://aquaview.org/chat>
- **All AQUAVIEW repos:** <https://github.com/AQUAVIEW-DAH>
- **Issues with this guide:** file in this repo

Last updated: May 2026 (STAC API).
