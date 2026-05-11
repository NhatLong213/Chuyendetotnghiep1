"""
Data Processing Script
Extract, transform, and prepare data for analysis
"""

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    """Process and prepare data for analysis"""
    
    @staticmethod
    def load_poi_from_file(filepath):
        """Load POI data from JSON or CSV file"""
        try:
            if filepath.endswith('.json'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return pd.DataFrame(data)
            elif filepath.endswith('.csv'):
                return pd.read_csv(filepath)
        except Exception as e:
            logger.error(f"Error loading file: {str(e)}")
            return None
    
    @staticmethod
    def convert_to_geodataframe(df):
        """Convert DataFrame to GeoDataFrame with geometry"""
        if 'lat' not in df.columns or 'lon' not in df.columns:
            raise ValueError("DataFrame must contain 'lat' and 'lon' columns")
        
        geometry = [Point(xy) for xy in zip(df.lon, df.lat)]
        gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
        return gdf
    
    @staticmethod
    def filter_by_bbox(gdf, bbox):
        """Filter POIs by bounding box"""
        min_lat, min_lon, max_lat, max_lon = bbox
        return gdf[
            (gdf.geometry.y >= min_lat) & 
            (gdf.geometry.y <= max_lat) &
            (gdf.geometry.x >= min_lon) & 
            (gdf.geometry.x <= max_lon)
        ]
    
    @staticmethod
    def save_to_file(data, filepath, format='json'):
        """Save data to file"""
        try:
            if format == 'json':
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            elif format == 'csv':
                if isinstance(data, gpd.GeoDataFrame):
                    data.drop(columns=['geometry']).to_csv(filepath, index=False)
                else:
                    data.to_csv(filepath, index=False)
            
            logger.info(f"Data saved to: {filepath}")
        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")

if __name__ == '__main__':
    logger.info("Data processing module ready")
