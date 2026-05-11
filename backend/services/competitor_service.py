"""
Competitor Store Management Service
Fetches, caches and manages competitor retail store locations from OpenStreetMap.
Supports brand-level filtering and integrates with the demand analysis pipeline.
"""

import requests
import json
import hashlib
import logging
import time
import os
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompetitorService:
    """Service to discover and manage competitor store locations via OSM."""

    # Nha Trang default bounding box
    NHA_TRANG_BBOX = [11.9, 109.1, 12.3, 110.0]

    # Default competitor brands relevant to TOPZONE (Apple retail)
    DEFAULT_BRANDS = [
        {
            'id': 'fpt_shop',
            'name': 'FPT Shop',
            'keywords': ['FPT Shop', 'FPT'],
            'color': '#FF6600',       # Orange
            'icon': 'shopping-cart'
        },
        {
            'id': 'cellphones',
            'name': 'CellphoneS',
            'keywords': ['CellphoneS', 'Cellphone S', 'CPS'],
            'color': '#E21C1C',       # Red
            'icon': 'phone'
        },
        {
            'id': 'tgdd',
            'name': 'Thế Giới Di Động',
            'keywords': ['Thế Giới Di Động', 'The Gioi Di Dong', 'thegioididong', 'TGDD'],
            'color': '#FFD600',       # Yellow
            'icon': 'mobile'
        },
        {
            'id': 'viettel_store',
            'name': 'Viettel Store',
            'keywords': ['Viettel Store', 'Viettel'],
            'color': '#E50019',       # Viettel red
            'icon': 'signal'
        },
        {
            'id': 'samsung_store',
            'name': 'Samsung Store',
            'keywords': ['Samsung'],
            'color': '#1428A0',       # Samsung blue
            'icon': 'tablet'
        },
        {
            'id': 'xiaomi_store',
            'name': 'Xiaomi Store',
            'keywords': ['Xiaomi', 'Mi Store'],
            'color': '#FF6900',       # Xiaomi orange
            'icon': 'star'
        },
        {
            'id': 'oppo_store',
            'name': 'OPPO Store',
            'keywords': ['OPPO'],
            'color': '#1A8A37',       # OPPO green
            'icon': 'leaf'
        },
        {
            'id': 'di_dong_viet',
            'name': 'Di Động Việt',
            'keywords': ['Di Động Việt', 'Di Dong Viet', 'didongviet'],
            'color': '#0066CC',       # Blue
            'icon': 'shopping-bag'
        }
    ]

    OVERPASS_URL = "http://overpass-api.de/api/interpreter"

    def __init__(self):
        root_dir = Path(__file__).resolve().parents[2]
        cache_dir = root_dir / 'data' / 'processed'
        cache_dir.mkdir(parents=True, exist_ok=True)
        self._cache_path = cache_dir / 'competitor_cache.json'
        self._cache = self._load_cache()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_brand_list(self):
        """Return the list of known competitor brands with metadata."""
        return [
            {
                'id': b['id'],
                'name': b['name'],
                'color': b['color'],
                'icon': b['icon']
            }
            for b in self.DEFAULT_BRANDS
        ]

    def fetch_competitors(self, brand_ids=None, bbox=None):
        """
        Fetch competitor store locations from OpenStreetMap.

        Args:
            brand_ids: List of brand id strings to fetch (None = all).
            bbox: [south, west, north, east] bounding box.

        Returns:
            dict with 'stores' list and 'summary' statistics.
        """
        if bbox is None:
            bbox = self.NHA_TRANG_BBOX
        bbox = [float(v) for v in bbox]

        # Resolve which brands to search
        if brand_ids is None:
            brands = self.DEFAULT_BRANDS
        else:
            brands = [b for b in self.DEFAULT_BRANDS if b['id'] in brand_ids]

        all_stores = []
        summary = {}

        for brand in brands:
            cache_key = self._make_cache_key(brand['id'], bbox)

            if cache_key in self._cache:
                stores = self._cache[cache_key]
                logger.info(f"  Cache hit for '{brand['name']}': {len(stores)} stores")
            else:
                stores = self._query_brand(brand, bbox)
                self._cache[cache_key] = stores
                self._save_cache()
                logger.info(f"  Fetched '{brand['name']}': {len(stores)} stores from OSM")

            # Attach brand metadata to each store
            for s in stores:
                s['brand_id'] = brand['id']
                s['brand_name'] = brand['name']
                s['brand_color'] = brand['color']
                s['brand_icon'] = brand['icon']

            all_stores.extend(stores)
            summary[brand['name']] = len(stores)

        logger.info(f"Total competitor stores: {len(all_stores)}")

        return {
            'stores': all_stores,
            'summary': summary,
            'total': len(all_stores),
            'fetched_at': datetime.now().isoformat()
        }

    def clear_cache(self):
        """Clear the competitor cache."""
        self._cache.clear()
        self._save_cache()
        logger.info("Competitor cache cleared")

    # ------------------------------------------------------------------
    # Overpass querying
    # ------------------------------------------------------------------

    def _query_brand(self, brand, bbox):
        """Query OSM Overpass for stores matching a brand's keywords."""
        south, west, north, east = bbox
        stores = []

        for keyword in brand['keywords']:
            # Build a focused query: search shop types + name/brand match
            query = f"""
            [out:json][timeout:30];
            (
                node["shop"~"electronics|mobile_phone|computer"]["name"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
                way["shop"~"electronics|mobile_phone|computer"]["name"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
                node["shop"~"electronics|mobile_phone|computer"]["brand"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
                way["shop"~"electronics|mobile_phone|computer"]["brand"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
                node["shop"]["name"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
                way["shop"]["name"~"{keyword}",i](
                    {south},{west},{north},{east}
                );
            );
            out center;
            """

            try:
                resp = self._request_with_retries(query)
                if resp is None or resp.status_code != 200:
                    continue

                elements = resp.json().get('elements', [])
                for el in elements:
                    name = el.get('tags', {}).get('name', '')
                    brand_tag = el.get('tags', {}).get('brand', '')
                    operator_tag = el.get('tags', {}).get('operator', '')

                    # Check if any tag matches the keyword (case-insensitive)
                    combined = f"{name} {brand_tag} {operator_tag}".lower()
                    if keyword.lower() in combined:
                        lat = el.get('lat') or el.get('center', {}).get('lat')
                        lon = el.get('lon') or el.get('center', {}).get('lon')

                        if lat and lon:
                            store = {
                                'id': el.get('id'),
                                'name': name or brand['name'],
                                'lat': float(lat),
                                'lon': float(lon),
                                'address': el.get('tags', {}).get('addr:street', ''),
                                'phone': el.get('tags', {}).get('phone', ''),
                                'website': el.get('tags', {}).get('website', ''),
                                'osm_tags': {
                                    k: v for k, v in el.get('tags', {}).items()
                                    if k in ('name', 'brand', 'operator', 'shop',
                                             'opening_hours', 'addr:street',
                                             'addr:housenumber', 'addr:city')
                                }
                            }
                            stores.append(store)

                # Longer pause between keyword queries to avoid 429
                time.sleep(3)

            except Exception as e:
                logger.error(f"Error querying brand '{brand['name']}' "
                             f"keyword '{keyword}': {e}")

        # Deduplicate by OSM id
        unique = {}
        for s in stores:
            if s['id'] not in unique:
                unique[s['id']] = s
        return list(unique.values())

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------

    def _request_with_retries(self, query, retries=3, backoff=2.0):
        """Send Overpass request with retry/backoff."""
        for attempt in range(1, retries + 1):
            try:
                resp = requests.post(
                    self.OVERPASS_URL,
                    data={'data': query},
                    timeout=60
                )
                if resp.status_code == 200:
                    return resp
                logger.warning(f"  Overpass {resp.status_code} "
                               f"(attempt {attempt}/{retries})")
            except Exception as e:
                logger.warning(f"  Request failed (attempt {attempt}/"
                               f"{retries}): {e}")

            if attempt < retries:
                wait = backoff ** (attempt - 1)
                time.sleep(wait)

        return None

    # ------------------------------------------------------------------
    # Cache helpers
    # ------------------------------------------------------------------

    def _make_cache_key(self, brand_id, bbox):
        payload = json.dumps({'brand_id': brand_id,
                              'bbox': [float(v) for v in bbox]},
                             sort_keys=True)
        return hashlib.sha1(payload.encode('utf-8')).hexdigest()

    def _load_cache(self):
        try:
            if self._cache_path.exists():
                with open(self._cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load competitor cache: {e}")
        return {}

    def _save_cache(self):
        try:
            with open(self._cache_path, 'w', encoding='utf-8') as f:
                json.dump(self._cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.warning(f"Failed to save competitor cache: {e}")
