import requests
import time

print("\n" + "="*80)
print("CLEAR CACHE & TEST POI FETCH")
print("="*80)

# Clear cache
print("\n[1] CLEARING CACHE...")
try:
    resp = requests.post('http://localhost:5000/api/cache/clear', timeout=10)
    print(f"✓ Cache cleared: {resp.json()}")
except Exception as e:
    print(f"✗ Error: {e}")

time.sleep(1)

# Test individual types
print("\n[2] TESTING SINGLE POI TYPES")
print("-" * 80)

bbox = [11.9, 109.1, 12.3, 110.0]
solo_types = [['amenity'], ['shop'], ['office']]
results = {}

for poi_types in solo_types:
    print(f"\nFetch {poi_types}...")
    try:
        resp = requests.post(
            'http://localhost:5000/api/pois/fetch',
            json={'bbox': bbox, 'poi_types': poi_types},
            timeout=120
        )
        data = resp.json()
        total = data.get('total_pois', 0)
        results[str(poi_types)] = total
        print(f"✓ {poi_types}: {total} POIs")
    except Exception as e:
        print(f"✗ Error: {e}")
    time.sleep(2)

# Test combinations
print("\n[3] TESTING COMBINATION [amenity, shop, office]")
print("-" * 80)

print("\nFetch [amenity, shop, office]...")
try:
    resp = requests.post(
        'http://localhost:5000/api/pois/fetch',
        json={'bbox': bbox, 'poi_types': ['amenity', 'shop', 'office']},
        timeout=120
    )
    data = resp.json()
    total = data.get('total_pois', 0)
    results['[amenity, shop, office]'] = total
    print(f"✓ Total: {total} POIs")
except Exception as e:
    print(f"✗ Error: {e}")

# Summary
print("\n[4] SUMMARY")
print("="*80)
for key, value in results.items():
    print(f"{key}: {value}")

print("\n" + "="*80)
