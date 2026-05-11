"""
OpenStreetMap Data Service
Fetches POI (Points of Interest) data from OpenStreetMap
"""

import requests
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import logging
import json
import hashlib
import os
from pathlib import Path
import time  # Thêm import time để sử dụng time.sleep trong _request_with_retries

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OSMDataService:
    """Service to interact with OpenStreetMap API"""
    
    def __init__(self):
        self.overpass_url = "http://overpass-api.de/api/interpreter"
        # Nha Trang bounding box: [min_lat, min_lon, max_lat, max_lon]
        self.nha_trang_bbox = [11.9, 109.1, 12.3, 110.0]

        # Simple disk cache to stabilize POI fetch results
        root_dir = Path(__file__).resolve().parents[2]
        cache_dir = root_dir / 'data' / 'processed'
        cache_dir.mkdir(parents=True, exist_ok=True)
        self._cache_path = cache_dir / 'poi_cache.json'
        self._cache = self._load_cache()
    
    def _normalize_bbox(self, bbox):
        """Normalize bbox values to floats to avoid cache key mismatch
        between Python (110.0) and JavaScript (110)."""
        return [float(v) for v in bbox]

    def fetch_pois(self, bbox=None, poi_types=None, tags=None):
        """
        Fetch POI data using Overpass API
        
        Args:
            bbox: [min_lat, min_lon, max_lat, max_lon]
            poi_types: List of OSM tags (e.g., ['amenity', 'shop'])
            tags: Dict of specific tags to filter
        
        Returns:
            GeoDataFrame with POI data
        """
        if bbox is None:
            bbox = self.nha_trang_bbox
        bbox = self._normalize_bbox(bbox)

        if poi_types is None:
            poi_types = ['amenity', 'shop', 'office', 'tourism', 'leisure']
        else:
            poi_types = list(dict.fromkeys(poi_types))  # preserve order but remove duplicates

        # Normalize POI type order
        normalized_poi_types = sorted(poi_types)

        logger.info(f"Fetching POIs from bbox: {bbox} for poi_types={normalized_poi_types}")
        
        all_pois = []
        poi_counts_by_type = {}
        cache_changed = False
        
        for poi_type in normalized_poi_types:
            # Cache per individual poi_type to avoid data duplication
            per_type_key = self._make_cache_key(bbox, poi_type, tags)

            if per_type_key in self._cache:
                cached_pois = self._cache[per_type_key]
                all_pois.extend(cached_pois)
                poi_counts_by_type[poi_type] = len(cached_pois)
                logger.info(f"  Cache hit for '{poi_type}': {len(cached_pois)} POIs")
                continue

            try:
                # Build Overpass query
                query = self._build_overpass_query(bbox, poi_type, tags)
                response = self._request_with_retries(query)

                if response is not None and response.status_code == 200:
                    pois = self._parse_overpass_response(response.json())

                    # Deduplicate within this type
                    unique = {}
                    for p in pois:
                        uid = (p.get('id'), p.get('type'))
                        if uid not in unique:
                            unique[uid] = p
                    pois = list(unique.values())

                    # Filter to bbox
                    south, west, north, east = bbox
                    pois = [p for p in pois
                            if p.get('lat') is not None and p.get('lon') is not None
                            and south <= p['lat'] <= north and west <= p['lon'] <= east]

                    # Cache this single type
                    self._cache[per_type_key] = [
                        {
                            'id': p['id'],
                            'type': p['type'],
                            'lat': p['lat'],
                            'lon': p['lon'],
                            'tags': p.get('tags', {})
                        }
                        for p in pois
                    ]
                    cache_changed = True

                    all_pois.extend(pois)
                    poi_counts_by_type[poi_type] = len(pois)
                    logger.info(f"  Fetched {len(pois)} POIs of type '{poi_type}'")
                else:
                    poi_counts_by_type[poi_type] = 0
            except Exception as e:
                logger.error(f"Error fetching {poi_type}: {str(e)}")
                poi_counts_by_type[poi_type] = 0

        # Save cache once if any new data was fetched
        if cache_changed:
            self._save_cache()

        logger.info(f"  Total POIs: {len(all_pois)} (breakdown: {poi_counts_by_type})")

        # Deduplicate across types (in case a POI matches multiple types)
        unique_pois = {}
        for poi in all_pois:
            key = (poi.get('id'), poi.get('type'))
            if key not in unique_pois:
                unique_pois[key] = poi
        deduped = list(unique_pois.values())

        if len(deduped) != len(all_pois):
            logger.info(f"  After cross-type dedupe: {len(deduped)} POIs (removed {len(all_pois) - len(deduped)} duplicates)")
        
        successful_types = [pt for pt in poi_counts_by_type if poi_counts_by_type[pt] > 0]
        if set(successful_types) != set(normalized_poi_types):
            failed_types = set(normalized_poi_types) - set(successful_types)
            logger.warning(f"  ⚠ Failed to fetch: {failed_types}")

        # Convert to GeoDataFrame
        if deduped:
            gdf = gpd.GeoDataFrame(
                deduped,
                geometry=[Point(p['lon'], p['lat']) for p in deduped],
                crs='EPSG:4326'
            )
            return gdf
        else:
            return gpd.GeoDataFrame()

    def _make_cache_key(self, bbox, poi_type, tags):
        """Build a deterministic key for caching a single poi_type.
        
        Cache is now per individual poi_type (string) instead of per
        combo (list), so the same data is never stored under multiple keys.
        """
        normalized_tags = {}
        if tags:
            for k in sorted(tags.keys()):
                v = tags[k]
                if isinstance(v, list):
                    normalized_tags[k] = sorted(v)
                else:
                    normalized_tags[k] = v

        # Normalize bbox to floats for consistent hashing
        normalized_bbox = [float(v) for v in bbox]

        payload = {
            'bbox': normalized_bbox,
            'poi_type': poi_type,  # single type string, not a list
            'tags': normalized_tags
        }
        raw = json.dumps(payload, sort_keys=True)
        return hashlib.sha1(raw.encode('utf-8')).hexdigest()

    def _load_cache(self):
        """Load cache from disk."""
        try:
            if self._cache_path.exists():
                with open(self._cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load cache: {e}")
        return {}

    def _save_cache(self):
        """Save cache to disk."""
        try:
            with open(self._cache_path, 'w', encoding='utf-8') as f:
                json.dump(self._cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")

    def _load_geo_from_cache(self, cached):
        """Convert cached list of POI dicts back to GeoDataFrame."""
        if not cached:
            return gpd.GeoDataFrame()

        gdf = gpd.GeoDataFrame(
            cached,
            geometry=[Point(p['lon'], p['lat']) for p in cached],
            crs='EPSG:4326'
        )
        return gdf

    def _request_with_retries(self, query, retries=5, backoff=2.0):
        """Send Overpass request with retry/backoff to reduce flakiness.
        
        Overpass API can return 504 (gateway timeout) when overloaded.
        This uses exponential backoff: 1s, 2s, 4s, 8s, 16s
        """
        for attempt in range(1, retries + 1):
            try:
                response = requests.post(self.overpass_url, data=query, timeout=60)
                if response.status_code == 200:
                    logger.info(f"  ✓ Overpass request succeeded on attempt {attempt}")
                    return response
                elif response.status_code == 504:
                    logger.warning(f"  Overpass 504 (attempt {attempt}/{retries}) - server overloaded")
                elif response.status_code == 429:
                    logger.warning(f"  Overpass 429 (attempt {attempt}/{retries}) - rate limited")
                else:
                    logger.warning(f"  Overpass {response.status_code} (attempt {attempt}/{retries})")
            except Exception as e:
                logger.warning(f"  Overpass request failed (attempt {attempt}/{retries}): {e}")

            if attempt < retries:
                wait_time = backoff ** (attempt - 1)
                logger.info(f"  Waiting {wait_time}s before retry...")
                time.sleep(wait_time)

        logger.error(f"  ✗ Overpass requests failed after {retries} retries")
        return None
    
    def _build_overpass_query(self, bbox, poi_type, tags=None):
        """Build Overpass API query"""
        south, west, north, east = bbox[0], bbox[1], bbox[2], bbox[3]
        
        query_base = f"""
        [out:json];
        (
            node["{poi_type}"](bbox);
            way["{poi_type}"](bbox);
            relation["{poi_type}"](bbox);
        );
        out center geom;
        """
        
        # Replace bbox
        query = query_base.replace('bbox', f'{south},{west},{north},{east}')
        
        return query
    
    def _parse_overpass_response(self, data):
        """Parse Overpass API JSON response"""
        pois = []
        
        for element in data.get('elements', []):
            poi = {
                'id': element.get('id'),
                'type': element.get('type'),
                'lat': element.get('lat') or (element.get('center', {}).get('lat')),
                'lon': element.get('lon') or (element.get('center', {}).get('lon')),
                'tags': element.get('tags', {})
            }
            
            if poi['lat'] and poi['lon']:
                pois.append(poi)
        
        return pois
    
    def fetch_compete_stores(self, brand_names=None):
        """
        Fetch competitor store locations (TOPZONE competitors)
        
        Args:
            brand_names: List of competitor brand names
        
        Returns:
            GeoDataFrame with competitor locations
        """
        if brand_names is None:
            brand_names = ['Thegioididong', 'FPT Shop', 'Best Price', 'The Phone House']
        
        logger.info(f"Fetching competitor data for: {brand_names}")
        
        # This would require a specific query to find shops by name
        # For now, return empty - implementation depends on data availability
        return gpd.GeoDataFrame()
