"""
Main Flask Application for Customer Demand Density Analysis
- TOPZONE Retail Chain Analysis
- Based on OpenStreetMap POI Data
- Focus Area: Nha Trang, Vietnam
"""

from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS
from flask_restful import Api, Resource
import os
from pathlib import Path
from dotenv import load_dotenv

# Import custom modules
from services.osm_data import OSMDataService
from services.analysis import DemandAnalysisService
from services.visualization import VisualizationService
from services.competitor_service import CompetitorService

load_dotenv()

# Paths
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / 'frontend'

# Initialize Flask app
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path='')
CORS(app)
api = Api(app)

# Initialize services
osm_service = OSMDataService()
analysis_service = DemandAnalysisService()
viz_service = VisualizationService()
competitor_service = CompetitorService()

# ============== API Endpoints ==============

class HealthCheck(Resource):
    def get(self):
        return {'status': 'healthy', 'message': 'System is running'}, 200

class ClearCache(Resource):
    """Endpoint to clear POI cache for debugging"""
    def post(self):
        try:
            osm_service._cache.clear()
            osm_service._save_cache()
            return {'success': True, 'message': 'Cache cleared'}, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class GetPOIData(Resource):
    def post(self):
        """
        Fetch POI data from OpenStreetMap
        Request body: {
            "bbox": [south, west, north, east],
            "poi_types": ["amenity", "shop", ...],
            "tags": {"amenity": ["supermarket", "restaurant"]}
        }
        """
        try:
            data = request.get_json()
            bbox = data.get('bbox', [11.9, 109.1, 12.3, 110.0])  # Default: Nha Trang
            poi_types = data.get('poi_types', ['amenity', 'shop', 'office', 'tourism', 'leisure'])
            tags = data.get('tags', {})
            
            # Fetch POI data
            pois = osm_service.fetch_pois(bbox, poi_types, tags)
            
            # Convert to serializable format (remove geometry column)
            pois_list = []
            if hasattr(pois, 'to_dict'):
                for record in pois.to_dict('records'):
                    # Remove geometry column if it exists
                    if 'geometry' in record:
                        del record['geometry']
                    pois_list.append(record)
            
            return {
                'success': True,
                'total_pois': len(pois_list),
                'data': pois_list
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class AnalyzeDensity(Resource):
    def post(self):
        """
        Analyze customer demand density
        Request body: {
            "pois": [...],
            "method": "heatmap|clustering|kde",
            "grid_size": 500  # meters
        }
        """
        try:
            data = request.get_json()
            pois = data.get('pois', [])
            method = data.get('method', 'kde')
            grid_size = data.get('grid_size', 500)
            dbscan_eps = data.get('dbscan_eps', 800)
            dbscan_min_pts = data.get('dbscan_min_pts', 5)
            
            # Perform analysis
            result = analysis_service.analyze_density(
                pois, 
                method=method, 
                grid_size=grid_size,
                dbscan_eps=dbscan_eps,
                dbscan_min_pts=dbscan_min_pts
            )
            
            return {
                'success': True,
                'analysis': result
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class GenerateMap(Resource):
    def post(self):
        """
        Generate visualization map
        Request body: {
            "pois": [...],
            "density_data": {...},
            "output_file": "map.html"
        }
        """
        try:
            data = request.get_json()
            pois = data.get('pois', [])
            density_data = data.get('density_data', {})
            output_file = data.get('output_file', 'output_map.html')
            
            # Generate map with density visualization
            map_path = viz_service.create_map(pois, density_data, output_file)
            
            return {
                'success': True,
                'map_path': map_path
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class GenerateReport(Resource):
    def post(self):
        """
        Generate analysis report
        """
        try:
            data = request.get_json()
            analysis_result = data.get('analysis_result', {})
            recommendations = data.get('recommendations', None)
            competitor_count = data.get('competitor_count', 0)
            
            # Generate report
            report_content = analysis_service.generate_report(analysis_result, recommendations, competitor_count)
            
            if not report_content:
                return {'success': False, 'error': 'Lỗi tạo nội dung báo cáo'}, 400
                
            return {
                'success': True,
                'report_content': report_content
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class FetchCompetitors(Resource):
    def get(self):
        """Return list of available competitor brands."""
        return {
            'success': True,
            'brands': competitor_service.get_brand_list()
        }, 200

    def post(self):
        """
        Fetch competitor store locations from OpenStreetMap.
        Request body: {
            "brand_ids": ["fpt_shop", "cellphones", ...],
            "bbox": [south, west, north, east]
        }
        """
        try:
            data = request.get_json()
            brand_ids = data.get('brand_ids')  # None = all brands
            bbox = data.get('bbox')

            result = competitor_service.fetch_competitors(brand_ids, bbox)

            return {
                'success': True,
                'total': result['total'],
                'summary': result['summary'],
                'stores': result['stores'],
                'fetched_at': result['fetched_at']
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class ClearCompetitorCache(Resource):
    def post(self):
        try:
            competitor_service.clear_cache()
            return {'success': True, 'message': 'Competitor cache cleared'}, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

class FindOptimalLocations(Resource):
    def post(self):
        """
        Find optimal store locations using POI density + competitor penalty.
        Request body: {
            "pois": [...],
            "competitors": [...],
            "num_locations": 5
        }
        """
        try:
            data = request.get_json()
            pois = data.get('pois', [])
            competitors = data.get('competitors', [])
            num_locations = data.get('num_locations', 5)
            analysis_result = data.get('analysis_result')  # from prior analysis

            # Convert competitor format for analysis service
            comp_stores = [
                {'lat': c['lat'], 'lon': c['lon']}
                for c in competitors
                if c.get('lat') and c.get('lon')
            ] if competitors else None

            recommendations = analysis_service.find_optimal_locations(
                pois,
                competitor_stores=comp_stores,
                num_locations=num_locations,
                analysis_result=analysis_result
            )

            return {
                'success': True,
                'recommendations': recommendations,
                'competitor_count': len(comp_stores) if comp_stores else 0
            }, 200
        except Exception as e:
            return {'success': False, 'error': str(e)}, 400

# Register API routes
api.add_resource(HealthCheck, '/api/health')
api.add_resource(ClearCache, '/api/cache/clear')
api.add_resource(GetPOIData, '/api/pois/fetch')
api.add_resource(AnalyzeDensity, '/api/analysis/density')
api.add_resource(GenerateMap, '/api/visualization/map')
api.add_resource(GenerateReport, '/api/reports/generate')
api.add_resource(FetchCompetitors, '/api/competitors/fetch')
api.add_resource(ClearCompetitorCache, '/api/competitors/cache/clear')
api.add_resource(FindOptimalLocations, '/api/analysis/optimal-locations')

@app.route('/')
def index():
    return send_from_directory(str(FRONTEND_DIR), 'index.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
