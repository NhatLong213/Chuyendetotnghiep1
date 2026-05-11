#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test POI fetch API endpoints
"""

import requests
import json

print("=" * 80)
print("TEST POI FETCH API")
print("=" * 80)

API_BASE = 'http://localhost:5000/api'
bbox = [11.9, 109.1, 12.3, 110.0]

# Test 1: Health check
print("\n[TEST 1] Health Check")
try:
    resp = requests.get(f'{API_BASE}/health', timeout=10)
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.json()}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 2: Fetch amenity only
print("\n[TEST 2] Fetch POI with poi_types=['amenity']")
try:
    resp = requests.post(
        f'{API_BASE}/pois/fetch',
        json={'bbox': bbox, 'poi_types': ['amenity']},
        timeout=60
    )
    data = resp.json()
    print(f"Status: {resp.status_code}")
    print(f"Success: {data.get('success')}")
    print(f"Total POIs: {data.get('total_pois', 0)}")
    if data.get('data') and len(data['data']) > 0:
        print(f"Sample: {data['data'][0]}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 3: Fetch shop only
print("\n[TEST 3] Fetch POI with poi_types=['shop']")
try:
    resp = requests.post(
        f'{API_BASE}/pois/fetch',
        json={'bbox': bbox, 'poi_types': ['shop']},
        timeout=60
    )
    data = resp.json()
    print(f"Status: {resp.status_code}")
    print(f"Success: {data.get('success')}")
    print(f"Total POIs: {data.get('total_pois', 0)}")
    if data.get('data') and len(data['data']) > 0:
        print(f"Sample: {data['data'][0]}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 4: Fetch office only
print("\n[TEST 4] Fetch POI with poi_types=['office']")
try:
    resp = requests.post(
        f'{API_BASE}/pois/fetch',
        json={'bbox': bbox, 'poi_types': ['office']},
        timeout=60
    )
    data = resp.json()
    print(f"Status: {resp.status_code}")
    print(f"Success: {data.get('success')}")
    print(f"Total POIs: {data.get('total_pois', 0)}")
    if data.get('data') and len(data['data']) > 0:
        print(f"Sample: {data['data'][0]}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 5: Fetch all three types
print("\n[TEST 5] Fetch POI with poi_types=['amenity', 'shop', 'office']")
try:
    resp = requests.post(
        f'{API_BASE}/pois/fetch',
        json={'bbox': bbox, 'poi_types': ['amenity', 'shop', 'office']},
        timeout=60
    )
    data = resp.json()
    print(f"Status: {resp.status_code}")
    print(f"Success: {data.get('success')}")
    total = data.get('total_pois', 0)
    print(f"Total POIs: {total}")
    
    if data.get('data') and len(data['data']) > 0:
        print(f"First 3 samples:")
        for i, poi in enumerate(data['data'][:3]):
            print(f"  {i+1}: {poi}")
    
    if total > 0:
        print(f"POI bounding box verification:")
        for poi in data['data']:
            lat = poi.get('lat')
            lon = poi.get('lon')
            if lat and lon:
                in_bbox = (bbox[0] <= lat <= bbox[2]) and (bbox[1] <= lon <= bbox[3])
                if not in_bbox:
                    print(f"  WARNING: POI at ({lat}, {lon}) is OUTSIDE bbox {bbox}")
                    break
        else:
            print(f"  ✓ All POIs are within bbox")
            
except Exception as e:
    print(f"ERROR: {e}")

print("\n" + "=" * 80)
print("TEST COMPLETED")
print("=" * 80)
