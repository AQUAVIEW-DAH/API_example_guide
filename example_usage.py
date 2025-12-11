#!/usr/bin/env python3
"""
Aquaview Data API - Example Usage Script

This script demonstrates how to:
1. Search for datasets
2. Get dataset details
3. List available file formats
4. Download data files

Example: Finding ocean glider data near Massachusetts Bay
"""

import requests
import json
from typing import Dict, List, Optional

BASE_URL = "https://service.aquaview.org"


def search_datasets(
    query: Optional[str] = None,
    location: Optional[str] = None,
    radius: Optional[str] = None,
    variables: Optional[str] = None,
    time_start: Optional[str] = None,
    time_end: Optional[str] = None,
    source: Optional[str] = None,
    size: int = 10
) -> Dict:
    """
    Search for datasets using various filters.
    
    Args:
        query: Text search query (e.g., "glider", "temperature")
        location: Center point as "lat,lon" (e.g., "40.7,-74.0")
        radius: Search radius with units (e.g., "50km", "100mi")
        variables: Comma-separated variable names (e.g., "temperature,salinity")
        time_start: Start time in ISO format (e.g., "2020-01-01T00:00:00Z")
        time_end: End time in ISO format (e.g., "2020-12-31T23:59:59Z")
        source: Comma-separated source IDs (e.g., "IOOS,WOD")
        size: Number of results (1-2500)
    
    Returns:
        Dictionary containing search results
    """
    url = f"{BASE_URL}/api/search"
    params = {"size": size}
    
    if query:
        params["q"] = query
    if location:
        params["location"] = location
    if radius:
        params["radius"] = radius
    if variables:
        params["variables"] = variables
    if time_start:
        params["t0"] = time_start
    if time_end:
        params["t1"] = time_end
    if source:
        params["source"] = source
    
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def get_dataset_details(source: str, dataset_id: str) -> Dict:
    """
    Get detailed information about a specific dataset.
    
    Args:
        source: Source identifier (e.g., "IOOS", "WOD")
        dataset_id: Dataset identifier
    
    Returns:
        Dictionary containing dataset details
    """
    url = f"{BASE_URL}/api/datasets/{source}/{dataset_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def get_dataset_files(source: str, dataset_id: str) -> List[Dict]:
    """
    Get list of available file formats and download URLs for a dataset.
    
    Args:
        source: Source identifier
        dataset_id: Dataset identifier
    
    Returns:
        List of file format dictionaries with download URLs
    """
    url = f"{BASE_URL}/api/datasets/{source}/{dataset_id}/files"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def get_sources() -> List[Dict]:
    """
    Get list of available data sources.
    
    Returns:
        List of source dictionaries
    """
    url = f"{BASE_URL}/api/sources"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def print_search_results(results: Dict):
    """Pretty print search results."""
    print(f"\n{'='*60}")
    print(f"Search Results: Found {results.get('total', 0)} datasets")
    print(f"{'='*60}\n")
    
    for i, dataset in enumerate(results.get('data', [])[:5], 1):
        print(f"{i}. {dataset.get('title', 'N/A')}")
        print(f"   Source: {dataset.get('source_adapter', 'N/A')}")
        print(f"   Summary: {dataset.get('summary', 'N/A')[:80]}...")
        if 'location' in dataset:
            loc = dataset['location']
            print(f"   Location: {loc.get('lat', 'N/A')}°N, {loc.get('lon', 'N/A')}°W")
        if 'time_coverage_start' in dataset:
            print(f"   Time: {dataset.get('time_coverage_start', 'N/A')} to {dataset.get('time_coverage_end', 'N/A')}")
        if 'variables' in dataset:
            vars_str = ', '.join(dataset['variables'][:5])
            if len(dataset['variables']) > 5:
                vars_str += f" ... (+{len(dataset['variables']) - 5} more)"
            print(f"   Variables: {vars_str}")
        print()


def print_dataset_details(details: Dict):
    """Pretty print dataset details."""
    print(f"\n{'='*60}")
    print(f"Dataset Details: {details.get('title', 'N/A')}")
    print(f"{'='*60}\n")
    
    print(f"Dataset ID: {details.get('dataset_id', 'N/A')}")
    print(f"Source: {details.get('source', 'N/A')}")
    print(f"Institution: {details.get('institution', 'N/A')}")
    print(f"Platform Type: {details.get('platform_type', 'N/A')}")
    print(f"\nSummary:")
    print(f"  {details.get('summary', 'N/A')}")
    
    if 'citation' in details:
        citation = details['citation']
        print(f"\nCitation:")
        print(f"  Creator: {citation.get('creator_name', 'N/A')}")
        print(f"  Institution: {citation.get('institution', 'N/A')}")
        print(f"  Publication Date: {citation.get('publication_date', 'N/A')}")
        print(f"  License: {citation.get('license', 'N/A')}")
    
    if 'time_coverage_start' in details:
        print(f"\nTime Coverage:")
        print(f"  Start: {details.get('time_coverage_start', 'N/A')}")
        print(f"  End: {details.get('time_coverage_end', 'N/A')}")
    
    if 'variables' in details:
        print(f"\nAvailable Variables ({len(details['variables'])}):")
        for var in details['variables'][:10]:
            print(f"  - {var}")
        if len(details['variables']) > 10:
            print(f"  ... and {len(details['variables']) - 10} more")
    
    if 'geojson_center' in details:
        center = details['geojson_center']
        coords = center.get('coordinates', [])
        if coords:
            print(f"\nGeographic Center:")
            print(f"  Longitude: {coords[0]}°")
            print(f"  Latitude: {coords[1]}°")


def print_file_formats(files: List[Dict]):
    """Pretty print available file formats."""
    print(f"\n{'='*60}")
    print(f"Available File Formats ({len(files)} formats)")
    print(f"{'='*60}\n")
    
    for i, file_info in enumerate(files, 1):
        path = file_info.get('path', 'N/A')
        url = file_info.get('download_url', 'N/A')
        title = file_info.get('title', 'N/A')
        
        # Extract file extension
        ext = path.split('.')[-1] if '.' in path else 'unknown'
        
        print(f"{i}. {ext.upper()} Format")
        print(f"   {title[:70]}...")
        print(f"   Download: {url}")
        print()


def main():
    """Main example workflow."""
    print("="*60)
    print("Aquaview Data API - Example Usage")
    print("="*60)
    
    # Example 1: List available sources
    print("\n[Step 1] Getting available data sources...")
    try:
        sources = get_sources()
        print(f"Found {len(sources)} data sources:")
        for source in sources[:5]:
            print(f"  - {source.get('source_id', 'N/A')}: {source.get('source_name', 'N/A')}")
        if len(sources) > 5:
            print(f"  ... and {len(sources) - 5} more")
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Example 2: Search for glider data near Massachusetts Bay
    print("\n[Step 2] Searching for glider data near Massachusetts Bay...")
    try:
        results = search_datasets(
            query="glider",
            location="42.3,-70.5",  # Massachusetts Bay area
            radius="100km",
            size=5
        )
        print_search_results(results)
        
        if not results.get('data'):
            print("No datasets found. Try different search parameters.")
            return
        
        # Pick the first dataset
        first_dataset = results['data'][0]
        source = first_dataset.get('source_adapter', '')
        dataset_id = first_dataset.get('dataset_id', '')
        
        if not source or not dataset_id:
            print("Could not extract source and dataset_id from results.")
            return
        
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Example 3: Get detailed information about the dataset
    print(f"\n[Step 3] Getting details for dataset: {dataset_id}")
    try:
        details = get_dataset_details(source, dataset_id)
        print_dataset_details(details)
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Example 4: Get available file formats
    print(f"\n[Step 4] Getting available file formats for: {dataset_id}")
    try:
        files = get_dataset_files(source, dataset_id)
        print_file_formats(files)
        
        # Show download example
        if files:
            csv_file = next((f for f in files if f.get('path', '').endswith('.csv')), None)
            if csv_file:
                print(f"\nTo download the CSV file, run:")
                print(f"  curl -O \"{csv_file.get('download_url', '')}\"")
                print(f"\nOr in Python:")
                print(f"  import requests")
                print(f"  response = requests.get('{csv_file.get('download_url', '')}')")
                print(f"  with open('data.csv', 'wb') as f:")
                print(f"      f.write(response.content)")
    
    except Exception as e:
        print(f"Error: {e}")
        return
    
    print("\n" + "="*60)
    print("Example completed successfully!")
    print("="*60)


if __name__ == "__main__":
    main()

