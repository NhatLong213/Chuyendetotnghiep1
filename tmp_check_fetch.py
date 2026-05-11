from backend.services.osm_data import OSMDataService

service = OSMDataService()
result = service.fetch_pois(bbox=[11.9, 109.1, 12.3, 110.0], poi_types=['amenity', 'shop', 'office'], tags={})
print(type(result))
print(len(result))
