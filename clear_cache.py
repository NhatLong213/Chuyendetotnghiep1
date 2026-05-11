#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Clear cache and provide URL
Run this first, then test fetch POI in browser
"""

import requests

API_BASE = 'http://localhost:5000/api'

print("\n" + "="*80)
print("CLEAR POI CACHE")
print("="*80)

try:
    resp = requests.post(f'{API_BASE}/cache/clear', timeout=10)
    result = resp.json()
    print(f"\nStatus: {resp.status_code}")
    print(f"Response: {result}")
    print("\n✓ Cache cleared!")
except Exception as e:
    print(f"\n✗ ERROR: {e}")

print("\n" + "="*80)
print("NEXT STEPS:")
print("="*80)
print("""
1. After running this script, backend cache is CLEARED

2. Go to browser and test:
   ✓ Check [amenity, shop] → Click "Fetch POI Data" → Note total POI
   ✓ Check [amenity, shop, office] → Click "Fetch POI Data" → Note total POI

3. Open browser Console (F12) and note down:
   - How many POIs for [amenity, shop]?
   - How many POIs for [amenity, shop, office]?

4. Look at backend terminal logs and give me:
   - Full logs for both requests (from "Fetching POIs" to final count)
   - Check if any exceptions or 504 errors
""")
print("="*80 + "\n")
