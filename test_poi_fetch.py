#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify POI fetch functionality
"""

import sys
import time
sys.path.insert(0, str(__file__.split('test_poi_fetch.py')[0] + 'backend'))

from services.osm_data import OSMDataService

print("=" * 80)
print("TEST POI FETCH FUNCTIONALITY")
print("=" * 80)

service = OSMDataService()
bbox = [11.9, 109.1, 12.3, 110.0]

# Test 1: Only Amenity
print("\n[TEST 1] Fetch POI with poi_types=['amenity']")
result1 = service.fetch_pois(bbox=bbox, poi_types=['amenity'], tags={})
print(f"Result type: {type(result1)}")
print(f"Total POIs: {len(result1)}")
if len(result1) > 0:
    print(f"Sample data:\n{result1.head(3).to_dict('records')}")

# Test 2: Only Shop
print("\n[TEST 2] Fetch POI with poi_types=['shop']")
result2 = service.fetch_pois(bbox=bbox, poi_types=['shop'], tags={})
print(f"Total POIs: {len(result2)}")
if len(result2) > 0:
    print(f"Sample data:\n{result2.head(3).to_dict('records')}")

# Test 3: Only Office
print("\n[TEST 3] Fetch POI with poi_types=['office']")
result3 = service.fetch_pois(bbox=bbox, poi_types=['office'], tags={})
print(f"Total POIs: {len(result3)}")
if len(result3) > 0:
    print(f"Sample data:\n{result3.head(3).to_dict('records')}")

# Test 4: All three types
print("\n[TEST 4] Fetch POI with poi_types=['amenity', 'shop', 'office']")
result4 = service.fetch_pois(bbox=bbox, poi_types=['amenity', 'shop', 'office'], tags={})
print(f"Total POIs: {len(result4)}")
if len(result4) > 0:
    print(f"Sample data:\n{result4.head(5).to_dict('records')}")

# Test 5: Verify bbox filtering
print("\n[TEST 5] Verify bbox filtering - check lat/lon bounds")
if len(result4) > 0:
    gdf = result4
    min_lat = gdf['lat'].min()
    max_lat = gdf['lat'].max()
    min_lon = gdf['lon'].min()
    max_lon = gdf['lon'].max()
    
    print(f"Latitude bounds: {min_lat:.4f} to {max_lat:.4f}")
    print(f"Longitude bounds: {min_lon:.4f} to {max_lon:.4f}")
    print(f"Expected bbox: {bbox}")
    
    in_bbox = (
        (min_lat >= bbox[0] - 0.01) and 
        (max_lat <= bbox[2] + 0.01) and 
        (min_lon >= bbox[1] - 0.01) and 
        (max_lon <= bbox[3] + 0.01)
    )
    print(f"POIs are within bbox: {in_bbox}")

print("\n" + "=" * 80)
print("TEST COMPLETED")
print("=" * 80)
