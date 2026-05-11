import json

# Load cache to analyze which queries were made
data = json.load(open('data/processed/poi_cache.json', encoding='utf-8'))

# Display info for each cache entry
print('ANALYZED CACHE ENTRIES:')
print('=' * 80)

for i, (key, entries) in enumerate(data.items(), 1):
    print(f'{i}. Key (short): {key[:20]}...')
    print(f'   Total POIs: {len(entries)}')
    if entries:
        types = set([e.get("type") for e in entries[:10]])
        print(f'   Sample POI types: {types}')
        bbox_lats = [e['lat'] for e in entries]
        bbox_lons = [e['lon'] for e in entries]
        print(f'   Lat range: {min(bbox_lats):.2f} - {max(bbox_lats):.2f}')
        print(f'   Lon range: {min(bbox_lons):.2f} - {max(bbox_lons):.2f}')
    print()

print('=' * 80)
print('THONG KE:')
print(f'Tong cache entries: {len(data)}')
print(f'Tong POIs: {sum(len(v) for v in data.values())}')

# Try to determine the query parameters by analyzing coordinates
print('\n' + '=' * 80)
print('TIM HIEU CACHE KEY PATTERNS:')
print('=' * 80)

# Key function to generate cache like osm_data.py does
import hashlib
def make_key(bbox, poi_types, tags=None):
    payload = {
        'bbox': bbox,
        'poi_types': poi_types,
        'tags': tags or {}
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha1(raw.encode('utf-8')).hexdigest()

# Test common combinations
default_bbox = [11.9, 109.1, 12.3, 110.0]
test_combinations = [
    (['amenity', 'shop', 'office'], {}),
    (['amenity'], {}),
    (['shop'], {}),
    (['office'], {}),
    (['amenity', 'shop'], {}),
    (['shop', 'office'], {}),
]

print('\nCommon combinations being tested against cache:')
for poi_types, tags in test_combinations:
    key = make_key(default_bbox, poi_types, tags)
    if key in data:
        print(f'✓ {poi_types}: {key[:20]}... -> {len(data[key])} POIs')
    else:
        print(f'✗ {poi_types}: NOT in cache')
