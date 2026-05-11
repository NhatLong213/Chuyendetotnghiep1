#!/usr/bin/env python3
"""
Sample Script 1: Basic POI Data Extraction
Extract and save POI data from OpenStreetMap
"""

import sys
sys.path.insert(0, '../backend')

from services.osm_data import OSMDataService
from data_processor import DataProcessor
import json

def main():
    print("=" * 60)
    print("TOPZONE POI Data Extraction Sample")
    print("=" * 60)
    
    # Initialize service
    osm_service = OSMDataService()
    
    # Define Nha Trang bounding box
    bbox = [11.9, 109.1, 12.3, 110.0]
    poi_types = ['amenity', 'shop', 'office', 'tourism', 'leisure']
    
    print(f"\n📍 Fetching POI data for Nha Trang...")
    print(f"   Bounding box: {bbox}")
    print(f"   POI types: {', '.join(poi_types)}")
    
    # Fetch POI data
    gdf = osm_service.fetch_pois(bbox, poi_types)
    
    if gdf.empty:
        print("\n❌ No POI data found")
        return
    
    print(f"\n✅ Fetched {len(gdf)} POIs")
    
    # Display sample data
    print("\n📊 Sample POI Data:")
    print("-" * 60)
    for i, row in gdf.head(5).iterrows():
        print(f"ID: {row['id']}")
        print(f"  Type: {row['type']}")
        print(f"  Location: ({row['lat']}, {row['lon']})")
        if row['tags']:
            for key, value in list(row['tags'].items())[:2]:
                print(f"  {key}: {value}")
        print()
    
    # Save to file
    output_file = '../data/processed/pois_nha_trang.json'
    pois_dict = []
    for _, row in gdf.iterrows():
        pois_dict.append({
            'id': row['id'],
            'type': row['type'],
            'lat': float(row['lat']),
            'lon': float(row['lon']),
            'tags': row['tags']
        })
    
    DataProcessor.save_to_file(pois_dict, output_file, format='json')
    print(f"\n💾 Data saved to: {output_file}")
    
    # Statistics
    print("\n📈 Statistics:")
    print(f"   Total POIs: {len(gdf)}")
    print(f"   Latitude range: {gdf['lat'].min():.4f} - {gdf['lat'].max():.4f}")
    print(f"   Longitude range: {gdf['lon'].min():.4f} - {gdf['lon'].max():.4f}")

if __name__ == '__main__':
    main()
