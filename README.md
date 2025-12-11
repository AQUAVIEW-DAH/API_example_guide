# Aquaview Data API - User Guide

A practical guide to accessing oceanographic and environmental datasets through the Aquaview API.

**Base URL:** `https://service.aquaview.org`

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Discovering Data Sources](#discovering-data-sources)
3. [Searching for Datasets](#searching-for-datasets)
4. [Getting Dataset Details](#getting-dataset-details)
5. [Downloading Dataset Files](#downloading-dataset-files)
6. [Complete Example: Finding Ocean Glider Data](#complete-example-finding-ocean-glider-data)

---

## Getting Started

The Aquaview Data API provides access to oceanographic datasets from multiple sources including:
- **IOOS** - Integrated Ocean Observing System (gliders, buoys, sensors)
- **WOD** - World Ocean Database
- **BCODM** - Biological and Chemical Oceanography Data Management Office
- **GLOS** - Great Lakes Observing System
- **NEXRAD** - Weather radar data
- And more...

**No authentication required** for basic data access! You can start exploring datasets immediately.

---

## Discovering Data Sources

Before searching, you might want to see what data sources are available.

### Example: List All Available Sources

```bash
curl "https://service.aquaview.org/api/sources"
```

**Response:**
```json
[
  {
    "source_id": "BCODM",
    "source_name": "Biological and Chemical Oceanography Data Management Office (BCO-DMO) ERDDAP"
  },
  {
    "source_id": "GLOS",
    "source_name": "Great Lakes Observing System ERDDAP"
  },
  {
    "source_id": "WOD",
    "source_name": "World Ocean Database"
  },
  {
    "source_id": "IOOS",
    "source_name": "IOOS Glider DAC ERDDAP"
  }
]
```

---

## Searching for Datasets

The search endpoint is your primary tool for finding datasets. You can search by:
- **Text keywords** (e.g., "temperature", "glider", "buoy")
- **Geographic location** (bounding box or radius from a point)
- **Time range** (start and end dates)
- **Variables** (e.g., "temperature", "salinity")
- **Data source** (e.g., "IOOS", "WOD")
- **Platform type** (e.g., "moored_buoy", "glider")
- **Institution**

### Example 1: Simple Text Search

Find datasets related to ocean gliders:

```bash
curl "https://service.aquaview.org/api/search?q=glider&size=5"
```

**Key Parameters:**
- `q` - Text search query
- `size` - Number of results (1-2500, default: 75)

**Response snippet:**
```json
{
  "total": 1234,
  "data": [
    {
      "dataset_id": "whoi_406-20160902T1700",
      "source_adapter": "IOOS",
      "title": "whoi_406-20160902T1700",
      "summary": "Slocum glider dataset gathered as part of the TEMPESTS experiment",
      "location": {
        "lat": 40.6889,
        "lon": -71.1126
      },
      "time_coverage_start": "2016-09-02T17:05:38Z",
      "time_coverage_end": "2016-09-20T13:32:33Z",
      "variables": ["trajectory", "wmo_id", "profile_id", "time", "latitude", "longitude", "depth", "conductivity", "temperature", "salinity_qc"],
      "platform_type": "Slocum Glider",
      "institution": "Woods Hole Oceanographic Institution"
    }
  ],
  "next_cursor": "eyJ..."
}
```

### Example 2: Search by Geographic Location

Find datasets near Cape Cod, Massachusetts (latitude 41.7, longitude -70.2):

```bash
curl "https://service.aquaview.org/api/search?location=41.7,-70.2&radius=50km&size=10"
```

**Key Parameters:**
- `location` - Center point as `lat,lon`
- `radius` - Search radius with units (`50km`, `31mi`, `5000m`, etc.)

**Supported radius units:** `km`, `mi`, `m`, `yd`, `ft`, `in`, `cm`, `mm`, `nmi`

### Example 3: Search by Bounding Box

Find datasets in a rectangular region (New York Harbor area):

```bash
curl "https://service.aquaview.org/api/search?bbox=-74.1,40.5,-73.9,40.7&size=10"
```

**Bounding Box Format:** `lon_min,lat_min,lon_max,lat_max`

### Example 4: Search by Time Range

Find datasets from a specific time period:

```bash
curl "https://service.aquaview.org/api/search?t0=2020-01-01T00:00:00Z&t1=2020-12-31T23:59:59Z&size=10"
```

**Time Format:** ISO 8601 format (e.g., `2020-01-01T00:00:00Z`)

### Example 5: Search by Variables

Find datasets that contain temperature and salinity measurements:

```bash
curl "https://service.aquaview.org/api/search?variables=temperature,salinity&size=10"
```

### Example 6: Combined Search

Combine multiple filters to find exactly what you need:

```bash
curl "https://service.aquaview.org/api/search?q=glider&location=40.7,-71.1&radius=100km&variables=temperature,salinity&t0=2016-01-01T00:00:00Z&t1=2017-12-31T23:59:59Z&size=5"
```

This searches for:
- Glider datasets
- Within 100km of coordinates 40.7°N, 71.1°W
- Containing temperature and salinity variables
- From 2016-2017

### Pagination

For large result sets, use cursor-based pagination:

```bash
# First page
curl "https://service.aquaview.org/api/search?q=temperature&size=10"

# Next page (use cursor from previous response)
curl "https://service.aquaview.org/api/search?q=temperature&size=10&cursor=eyJ..."
```

**Pagination Parameters:**
- `cursor` - Pagination token from previous response (`next_cursor` field)
- `pit` - Point-in-time ID for consistent pagination (use same `pit` for all pages)

---

## Getting Dataset Details

Once you've found a dataset, get detailed information including citation, variables, and provenance.

### Example: Get Dataset Details

```bash
curl "https://service.aquaview.org/api/datasets/IOOS/whoi_406-20160902T1700"
```

**URL Format:** `/api/datasets/{source}/{dataset_id}`

**Response:**
```json
{
  "dataset_id": "whoi_406-20160902T1700",
  "source": "IOOS",
  "source_adapter": "IOOS",
  "title": "whoi_406-20160902T1700",
  "summary": "Slocum glider dataset gathered as part of the TEMPESTS experiment",
  "institution": "Woods Hole Oceanographic Institution",
  "cdm_data_type": "TrajectoryProfile",
  "platform_type": "Slocum Glider",
  "citation": {
    "title": "whoi_406-20160902T1700",
    "creator_name": "Robert Todd",
    "author": "Robert Todd",
    "publisher": "John Kerfoot",
    "institution": "Woods Hole Oceanographic Institution",
    "publication_date": "2016-09-09T22:06:05Z",
    "date_created": "2016-09-09T22:06:05Z",
    "access_date": "2025-10-10",
    "license": "Public Domain - U.S. Government Work",
    "contributors": ["Robert Todd", "Larry George", "Patrick Deane"],
    "funding_sources": ["IOOS", "NOAA", "U.S. Department of Commerce"],
    "source_url": "https://gliders.ioos.us/erddap",
    "dataset_url": "https://gliders.ioos.us/erddap/info/whoi_406-20160902T1700/index.html"
  },
  "data_source": {
    "api_endpoint": "https://gliders.ioos.us/erddap/info/whoi_406-20160902T1700/index.json",
    "source_name": "IOOS Glider DAC ERDDAP",
    "source_id": "IOOS"
  },
  "geojson_center": {
    "type": "Point",
    "coordinates": [-71.1126, 40.6889]
  },
  "geojson_polygon": [
    [-71.5498, 40.2578],
    [-70.6754, 40.2578],
    [-70.6754, 41.1200],
    [-71.5498, 41.1200],
    [-71.5498, 40.2578]
  ],
  "time_coverage_start": "2016-09-02T17:05:38Z",
  "time_coverage_end": "2016-09-20T13:32:33Z",
  "variables": [
    "trajectory",
    "wmo_id",
    "profile_id",
    "time",
    "latitude",
    "longitude",
    "depth",
    "conductivity",
    "temperature",
    "salinity_qc"
  ],
  "keywords": [
    "glider",
    "slocum",
    "ocean temperature",
    "salinity",
    "density",
    "underwater glider"
  ]
}
```

**Key Information in Response:**
- **Citation** - Proper attribution information
- **Variables** - Available data variables
- **Time Coverage** - Start and end times
- **Geographic Coverage** - Center point and bounding polygon
- **Data Source** - Original source and API endpoint

---

## Downloading Dataset Files

Once you have a dataset ID, get a list of available file formats and download URLs.

### Example: Get Available Files

```bash
curl "https://service.aquaview.org/api/datasets/IOOS/whoi_406-20160902T1700/files"
```

**Response:**
```json
[
  {
    "path": "tabledap/whoi_406-20160902T1700.nc",
    "download_url": "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.nc",
    "title": "Download a flat, table-like, NetCDF-3 binary file with COARDS/CF/ACDD metadata. (Tabledap)"
  },
  {
    "path": "tabledap/whoi_406-20160902T1700.csv",
    "download_url": "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.csv",
    "title": "Download a ISO-8859-1 comma-separated text table (line 1: names; line 2: units; ISO 8601 times). (Tabledap)"
  },
  {
    "path": "tabledap/whoi_406-20160902T1700.json",
    "download_url": "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.json",
    "title": "View a table-like UTF-8 JSON file (missing value = 'null'; times are ISO 8601 strings). (Tabledap)"
  },
  {
    "path": "tabledap/whoi_406-20160902T1700.mat",
    "download_url": "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.mat",
    "title": "Download a MATLAB binary file. (Tabledap)"
  },
  {
    "path": "tabledap/whoi_406-20160902T1700.parquet",
    "download_url": "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.parquet",
    "title": "Download as a parquet file. Metadata contains column names and units. (Tabledap)"
  }
]
```

### Available File Formats

- **NetCDF (.nc)** - Standard oceanographic data format (recommended for scientific analysis)
- **CSV (.csv)** - Comma-separated values (easy to import into Excel, Python pandas, R)
- **JSON (.json)** - JSON format (good for web applications)
- **MATLAB (.mat)** - MATLAB binary format
- **Parquet (.parquet)** - Columnar storage format (efficient for large datasets)

### Downloading Files

Use the `download_url` from the response:

```bash
# Download as CSV
curl -O "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.csv"

# Download as NetCDF
curl -O "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.nc"
```

---

## Complete Example: Finding Ocean Glider Data

Let's walk through a complete workflow to find and download ocean glider data from the Massachusetts Bay area.

### Step 1: Search for Glider Data Near Massachusetts Bay

```bash
curl "https://service.aquaview.org/api/search?q=glider&location=42.3,-70.5&radius=100km&size=5"
```

This searches for glider datasets within 100km of Massachusetts Bay (approximately 42.3°N, 70.5°W).

**Expected Result:** You'll get a list of glider datasets with their basic information.

### Step 2: Choose a Dataset and Get Details

From the search results, pick a dataset. Let's use `whoi_406-20160902T1700` from the IOOS source:

```bash
curl "https://service.aquaview.org/api/datasets/IOOS/whoi_406-20160902T1700"
```

**What You'll Learn:**
- Full citation information for your research
- Available variables (temperature, salinity, depth, etc.)
- Time coverage (when the data was collected)
- Geographic coverage (where the glider traveled)
- Institution and contributors

### Step 3: Get Available File Formats

```bash
curl "https://service.aquaview.org/api/datasets/IOOS/whoi_406-20160902T1700/files"
```

**What You'll Get:**
- List of all available file formats
- Direct download URLs for each format

### Step 4: Download the Data

Choose your preferred format. For Python analysis, CSV is convenient:

```bash
curl -O "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.csv"
```

Or for scientific analysis, use NetCDF:

```bash
curl -O "https://gliders.ioos.us/erddap/tabledap/whoi_406-20160902T1700.nc"
```

### Step 5: Analyze the Data (Python Example)

Once downloaded, you can analyze the data:

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load CSV data
df = pd.read_csv('whoi_406-20160902T1700.csv', skiprows=[1])

# Convert time to datetime
df['time'] = pd.to_datetime(df['time'])

# Plot temperature vs depth
plt.figure(figsize=(10, 6))
plt.scatter(df['temperature'], df['depth'], c=df['time'], cmap='viridis')
plt.colorbar(label='Time')
plt.xlabel('Temperature (°C)')
plt.ylabel('Depth (m)')
plt.title('Glider Temperature Profile')
plt.gca().invert_yaxis()  # Depth increases downward
plt.show()
```

---

## Tips & Best Practices

### 1. Start Broad, Then Narrow Down
Begin with a simple text search, then add geographic and temporal filters to refine results.

### 2. Use Appropriate Search Radius
- **Local studies:** 10-50 km
- **Regional studies:** 50-200 km
- **Large-scale studies:** 200+ km or use bounding box

### 3. Check Time Coverage
Always verify the time coverage matches your research needs. Some datasets span years, others just days.

### 4. Review Variables
Make sure the dataset contains the variables you need before downloading large files.

### 5. Cite Properly
Use the citation information from the dataset details for proper attribution in your research.

### 6. File Format Selection
- **CSV** - Quick analysis, small datasets, Excel compatibility
- **NetCDF** - Scientific analysis, preserves metadata, standard oceanographic format
- **Parquet** - Large datasets, efficient storage
- **JSON** - Web applications, API integration

### 7. Handle Pagination
For large searches, use `cursor` and `pit` parameters to paginate through results consistently.

---

## Common Use Cases

### Finding Buoy Data
```bash
curl "https://service.aquaview.org/api/search?platform_type=moored_buoy&location=40.7,-74.0&radius=50km"
```

### Finding Temperature Data in a Time Range
```bash
curl "https://service.aquaview.org/api/search?variables=temperature&t0=2020-01-01T00:00:00Z&t1=2020-12-31T23:59:59Z"
```

### Finding Data from a Specific Source
```bash
curl "https://service.aquaview.org/api/search?source=WOD&size=20"
```

### Finding Data in a Specific Region (Bounding Box)
```bash
curl "https://service.aquaview.org/api/search?bbox=-75,40,-70,45&size=20"
```

---

## Error Handling

### Dataset Not Found (404)
```json
{
  "status_code": 404,
  "detail": "Dataset not found: invalid_dataset_id"
}
```
**Solution:** Verify the `source` and `dataset_id` are correct.

### Bad Request (400)
```json
{
  "status_code": 400,
  "detail": "Bad Request",
  "extra": {}
}
```
**Solution:** Check your query parameters (e.g., date format, bounding box format).

### Unknown Source (404)
```json
{
  "status_code": 404,
  "detail": "Unknown source: INVALID_SOURCE"
}
```
**Solution:** Use `/api/sources` to get valid source IDs.

---

## Python Example Script

A complete Python example script (`example_usage.py`) is included in this guide. It demonstrates the full workflow:

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the example:**
   ```bash
   python3 example_usage.py
   ```

The script will:
- List available data sources
- Search for glider data near Massachusetts Bay
- Get detailed information about a dataset
- List available file formats and download URLs

You can modify the script to search for different types of data or use it as a starting point for your own projects.

---

## Next Steps

- Explore the interactive Swagger documentation: https://service.aquaview.org/schema/swagger#/API
- Check out the full API reference: See `API_GUIDE.md`
- Run the Python example script: `python3 example_usage.py`
- For programmatic access, consider creating an API key (requires account)

---

## Additional Resources

- **API Status:** `GET /status` - Check API health and available adapters
- **API Root:** `GET /` - Welcome endpoint with documentation links

Happy data exploring! 🌊

