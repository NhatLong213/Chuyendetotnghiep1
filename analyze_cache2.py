import json
import hashlib

# Load cache
data = json.load(open('data/processed/poi_cache.json', encoding='utf-8'))

# Function to make cache key
def make_key(bbox, poi_types, tags=None):
    payload = {
        'bbox': bbox,
        'poi_types': poi_types,
        'tags': tags or {}
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha1(raw.encode('utf-8')).hexdigest()

default_bbox = [11.9, 109.1, 12.3, 110.0]

# Test single poi_types
test_single = [
    ['amenity'],
    ['shop'],
    ['office'],
]

print('TEST 1: Single poi_types')
print('-' * 70)
for poi_types in test_single:
    key = make_key(default_bbox, poi_types, {})
    if key in data:
        print('FOUND:', poi_types, '->', len(data[key]), 'POIs - Key:', key[:16])
    else:
        print('NOT FOUND:', poi_types)

# Test combinations
print('\nTEST 2: Pair combinations')
print('-' * 70)
test_pairs = [
    ['amenity', 'shop'],
    ['amenity', 'office'],
    ['shop', 'office'],
]

for poi_types in test_pairs:
    key = make_key(default_bbox, poi_types, {})
    if key in data:
        print('FOUND:', poi_types, '->', len(data[key]), 'POIs')
    else:
        print('NOT FOUND:', poi_types)

# Test all three
print('\nTEST 3: All three')
print('-' * 70)
key = make_key(default_bbox, ['amenity', 'office', 'shop'], {})
if key in data:
    print('FOUND: [amenity, office, shop] ->', len(data[key]), 'POIs')
else:
    print('NOT FOUND: [amenity, office, shop]')

print('\nKEY INSIGHTS:')
print('-' * 70)
print('Entry with 770 POIs has mostly shop tags')
print('Entry with 42 POIs has mostly office tags')
print('Some entries have amenity tags')
print()
print('Possible explanation:')
print('1. Different poi_types parameters used in different API calls')
print('2. Different bbox ranges for different queries')
print('3. Accumulated cache from multiple test runs')
