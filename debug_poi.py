#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Debug script để test POI fetch với logging chi tiết
Chạy với: python debug_poi.py
"""

import requests
import json

API_BASE = 'http://localhost:5000/api'
bbox = [11.9, 109.1, 12.3, 110.0]

print("\n" + "="*80)
print("POI FETCH DEBUG TEST")
print("="*80)

# Step 1: Clear cache
print("\n[STEP 1] CLEAR CACHE")
print("-" * 80)
try:
    resp = requests.post(f'{API_BASE}/cache/clear', timeout=10)
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.json()}")
except Exception as e:
    print(f"ERROR: {e}")

# Step 2: Test single types
print("\n[STEP 2] FETCH SINGLE POI TYPES (no cache interference)")
print("-" * 80)

test_cases = [
    ['amenity'],
    ['shop'],
    ['office']
]

solo_results = {}

for poi_types in test_cases:
    print(f"\nFetching {poi_types}...")
    try:
        resp = requests.post(
            f'{API_BASE}/pois/fetch',
            json={'bbox': bbox, 'poi_types': poi_types},
            timeout=60
        )
        data = resp.json()
        total = data.get('total_pois', 0)
        solo_results[tuple(poi_types)] = total
        print(f"  ✓ Total POIs: {total}")
    except Exception as e:
        print(f"  ✗ ERROR: {e}")

print(f"\nSolo Results: {solo_results}")

# Step 3: Test combinations
print("\n[STEP 3] FETCH COMBINATIONS (should dedupe if overlap)")
print("-" * 80)

combo_cases = [
    ['amenity', 'shop'],
    ['amenity', 'office'],
    ['shop', 'office'],
    ['amenity', 'shop', 'office']
]

combo_results = {}

for poi_types in combo_cases:
    print(f"\nFetching {poi_types}...")
    try:
        resp = requests.post(
            f'{API_BASE}/pois/fetch',
            json={'bbox': bbox, 'poi_types': poi_types},
            timeout=60
        )
        data = resp.json()
        total = data.get('total_pois', 0)
        combo_results[tuple(poi_types)] = total
        
        # Calculate expected (sum of solos - no overlap assumption)
        expected_max = sum(solo_results.get(tuple([t]), 0) for t in poi_types)
        print(f"  ✓ Total POIs: {total}")
        print(f"    Max possible (no overlap): {expected_max}")
        
        if total == expected_max:
            print(f"    ⚠ No dedupe detected! Might have no overlaps or dedupe not working")
        else:
            print(f"    ✓ Dedupe found {expected_max - total} overlapping POIs")
            
    except Exception as e:
        print(f"  ✗ ERROR: {e}")

print(f"\nCombo Results: {combo_results}")

# Step 4: Analysis
print("\n[STEP 4] ANALYSIS & SUMMARY")
print("-" * 80)

print(f"\nSolo POI counts:")
for poi_types, count in sorted(solo_results.items()):
    print(f"  {poi_types}: {count}")

print(f"\nCombo POI counts:")
for poi_types, count in sorted(combo_results.items()):
    total_types = len(poi_types)
    expected_max = sum(solo_results.get(tuple([t]), 0) for t in poi_types)
    overlap = expected_max - count
    
    print(f"  {poi_types}: {count}")
    print(f"    Expected max: {expected_max}")
    print(f"    Estimated overlap: {overlap}")

print("\n" + "="*80)
print("TEST COMPLETED")
print("Check backend logs for detailed info:")
print("  - Backend fetches per poi_type")
print("  - Dedupe counts")
print("  - BBox filtering")
print("="*80 + "\n")
