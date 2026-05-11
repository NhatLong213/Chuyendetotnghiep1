"""
Visualization Service
Creates maps and visualizations for demand analysis
"""

import folium
from folium.plugins import HeatMap, FastMarkerCluster
import pandas as pd
import geopandas as gpd
import logging
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VisualizationService:
    """Service for creating visualizations"""
    
    # Nha Trang center coordinates
    NHA_TRANG_CENTER = [12.24, 109.18]
    
    def __init__(self):
        os.makedirs('outputs/maps', exist_ok=True)

    def _timestamped_output_path(self, output_file):
        """Return a file path under outputs/maps with YYYYMMDD_HHMMSS timestamp appended before extension."""
        name, ext = os.path.splitext(output_file)
        if not ext:
            ext = '.html'
        date = datetime.now().strftime('%Y%m%d_%H%M%S')
        timestamped = f"{name}_{date}{ext}"
        return os.path.join('outputs', 'maps', timestamped)
    
    def create_map(self, pois, density_data=None, output_file='map.html'):
        """
        Create interactive map with POI data and analysis visualization
        
        Args:
            pois: List or GeoDataFrame of POIs
            density_data: Optional density analysis data with 'method' key
            output_file: Output HTML filename
        
        Returns:
            Path to generated map
        """
        try:
            logger.info(f"Creating map: {output_file}")
            
            # Create base map
            m = folium.Map(
                location=self.NHA_TRANG_CENTER,
                zoom_start=12,
                tiles='OpenStreetMap'
            )
            
            # Convert pois to list if needed
            if isinstance(pois, list):
                pois_list = pois
            else:
                pois_list = pois.to_dict('records') if hasattr(pois, 'to_dict') else []
            
            # Determine analysis method
            method = density_data.get('method', 'generic') if isinstance(density_data, dict) else 'generic'
            
            # Add visualization based on analysis method
            if method == 'kde' and density_data:
                self._visualize_kde(m, density_data, pois_list)
            elif method == 'clustering' and density_data:
                self._visualize_clustering(m, density_data, pois_list)
            elif method == 'heatmap' and density_data:
                self._visualize_heatmap_grid(m, density_data, pois_list)
            else:
                # Default: just show POI markers and basic heatmap
                self._visualize_default(m, pois_list)
            
            # Save map
            output_path = self._timestamped_output_path(output_file)
            m.save(output_path)
            
            logger.info(f"Map saved to: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Map creation error: {str(e)}")
            return None
    
    def _visualize_default(self, m, pois_list):
        """Default visualization: POI markers + heatmap"""
        if not pois_list:
            return
        
        heat_data = []
        for poi in pois_list:
            lat = poi.get('lat') if isinstance(poi, dict) else getattr(poi, 'lat', None)
            lon = poi.get('lon') if isinstance(poi, dict) else getattr(poi, 'lon', None)
            
            if lat and lon:
                heat_data.append([lat, lon])
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=3,
                    popup="POI",
                    color='blue',
                    fill=True,
                    fillOpacity=0.7
                ).add_to(m)
        
        if heat_data:
            # Slightly reduced radius/blur for crisper visualization
            HeatMap(heat_data, radius=10, blur=10, max_zoom=1).add_to(m)
    
    def _visualize_kde(self, m, density_data, pois_list):
        """KDE visualization: density heatmap from continuous KDE data"""
        logger.info("Visualizing KDE density analysis")
        
        # Extract KDE data
        kde_analysis = density_data.get('kde_analysis', {})
        density_matrix = kde_analysis.get('density_matrix', [])
        grid_params = kde_analysis.get('grid_params', {})
        lat_range = grid_params.get('lat_range', [])
        lon_range = grid_params.get('lon_range', [])
        
        if not density_matrix or not lat_range or not lon_range:
            logger.warning("KDE data incomplete, using default visualization")
            self._visualize_default(m, pois_list)
            return
        
        # Create heatmap from density matrix
        heat_data = []
        lat_vals = [lat_range[0] + (lat_range[1] - lat_range[0]) * i / len(density_matrix) 
                   for i in range(len(density_matrix))]
        
        for i, row in enumerate(density_matrix):
            for j, density_val in enumerate(row):
                if density_val > 0:
                    lon_val = lon_range[0] + (lon_range[1] - lon_range[0]) * j / len(row)
                    # KDE gives continuous density; use intensity
                    heat_data.append([lat_vals[i], lon_val, float(density_val)])
        
        if heat_data:
            # Reduced radius/blur and keep gradient for KDE
            HeatMap(heat_data, radius=10, blur=10, max_zoom=1,
                   gradient={0: 'blue', 0.5: 'lime', 1: 'red'}).add_to(m)
        
        # Add POI markers
        for poi in pois_list:
            lat = poi.get('lat') if isinstance(poi, dict) else getattr(poi, 'lat', None)
            lon = poi.get('lon') if isinstance(poi, dict) else getattr(poi, 'lon', None)
            if lat and lon:
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=2,
                    popup="POI",
                    color='gray',
                    fill=True,
                    fillOpacity=0.5
                ).add_to(m)

        # If clustering data present, overlay cluster centers for guidance
        clustering = density_data.get('clustering') if isinstance(density_data, dict) else None
        if clustering and clustering.get('clusters'):
            colors = ['black', 'white', 'darkblue', 'darkred', 'purple']
            for idx, cluster in enumerate(clustering.get('clusters', [])):
                center = cluster.get('center')
                size = cluster.get('size', 0)
                if center and len(center) >= 2:
                    folium.CircleMarker(
                        location=center,
                        radius=6 + min(size / 30, 20),
                        popup=f"Cluster center #{idx+1} ({size} POIs)",
                        color=colors[idx % len(colors)],
                        fill=True,
                        fillColor=colors[idx % len(colors)],
                        fillOpacity=0.9
                    ).add_to(m)
        
        # Add legend
        folium.Marker(
            location=self.NHA_TRANG_CENTER,
            popup="KDE Density Analysis: Red=High, Green=Medium, Blue=Low",
            icon=folium.Icon(color='green', icon='info-sign')
        ).add_to(m)
    
    def _visualize_clustering(self, m, density_data, pois_list):
        """Clustering visualization: clusters with different colors and hotspot markers"""
        logger.info("Visualizing DBSCAN clustering")
        
        clustering = density_data.get('clustering', {})
        clusters = clustering.get('clusters', [])
        num_clusters = clustering.get('num_clusters', 0)
        
        if not clusters:
            logger.warning("Clustering data incomplete, using default visualization")
            self._visualize_default(m, pois_list)
            return
        
        # Color palette for clusters
        colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'darkblue', 'cadetblue']
        
        # Draw cluster hotspots
        for idx, cluster in enumerate(clusters):
            cluster_id = cluster.get('cluster_id')
            center = cluster.get('center', [])
            size = cluster.get('size', 0)
            
            if center and len(center) >= 2:
                color = colors[idx % len(colors)]
                
                # Large marker for cluster center
                folium.CircleMarker(
                    location=center,
                    radius=10 + min(size / 20, 20),  # Size based on POI count
                    popup=f"Hotspot {idx + 1}<br>POIs: {size}",
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.6,
                    weight=2
                ).add_to(m)
                
                # Label
                folium.Marker(
                    location=center,
                    popup=f"Cluster {cluster_id} ({size} POIs)",
                    icon=folium.Icon(color=color, icon='info-sign')
                ).add_to(m)
        
        # Add small POI markers
        for poi in pois_list:
            lat = poi.get('lat') if isinstance(poi, dict) else getattr(poi, 'lat', None)
            lon = poi.get('lon') if isinstance(poi, dict) else getattr(poi, 'lon', None)
            if lat and lon:
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=2,
                    popup="POI",
                    color='gray',
                    fill=True,
                    fillOpacity=0.3
                ).add_to(m)
    
    def _visualize_heatmap_grid(self, m, density_data, pois_list):
        """Heatmap grid visualization: grid cells colored by density"""
        logger.info("Visualizing heatmap grid analysis")
        
        heatmap = density_data.get('heatmap', {})
        grid_data = heatmap.get('grid_data', [])
        lat_edges = heatmap.get('lat_edges', [])
        lon_edges = heatmap.get('lon_edges', [])
        max_density = heatmap.get('max_density', 1)
        
        if not grid_data or not lat_edges or not lon_edges:
            logger.warning("Heatmap grid data incomplete, using default visualization")
            self._visualize_default(m, pois_list)
            return
        
        # Draw grid cells
        for i in range(len(grid_data) - 1):
            for j in range(len(grid_data[i]) - 1):
                density_val = grid_data[i][j]
                
                if density_val > 0:
                    # Normalize density to 0-1
                    norm_density = density_val / max_density if max_density > 0 else 0
                    
                    # Color: red for high, yellow for medium, green for low
                    if norm_density > 0.7:
                        color = '#d62728'  # Red
                        opacity = 0.8
                    elif norm_density > 0.4:
                        color = '#ff7f0e'  # Orange
                        opacity = 0.7
                    elif norm_density > 0.2:
                        color = '#ffdd57'  # Yellow
                        opacity = 0.6
                    else:
                        color = '#2ca02c'  # Green
                        opacity = 0.5
                    
                    # Create rectangle for grid cell
                    lat_min, lat_max = lat_edges[i], lat_edges[i + 1]
                    lon_min, lon_max = lon_edges[j], lon_edges[j + 1]
                    
                    folium.Rectangle(
                        bounds=[[lat_min, lon_min], [lat_max, lon_max]],
                        color=color,
                        fill=True,
                        fillColor=color,
                        fillOpacity=opacity,
                        weight=1,
                        popup=f"Density: {density_val:.0f}"
                    ).add_to(m)
        
        # Add POI markers
        for poi in pois_list:
            lat = poi.get('lat') if isinstance(poi, dict) else getattr(poi, 'lat', None)
            lon = poi.get('lon') if isinstance(poi, dict) else getattr(poi, 'lon', None)
            if lat and lon:
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=2,
                    popup="POI",
                    color='navy',
                    fill=True,
                    fillOpacity=0.7
                ).add_to(m)
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; right: 50px; width: 200px; height: 180px; 
                    background-color: white; border:2px solid grey; z-index:9999; font-size:14px;
                    padding: 10px">
        <p style="margin: 0; font-weight: bold;">Heatmap Density Legend</p>
        <p style="margin: 5px 0;"><span style="background-color: #d62728; padding: 5px; border-radius: 3px;">Very High (&gt;70%)</span></p>
        <p style="margin: 5px 0;"><span style="background-color: #ff7f0e; padding: 5px; border-radius: 3px;">High (40-70%)</span></p>
        <p style="margin: 5px 0;"><span style="background-color: #ffdd57; padding: 5px; border-radius: 3px;">Medium (20-40%)</span></p>
        <p style="margin: 5px 0;"><span style="background-color: #2ca02c; padding: 5px; border-radius: 3px;">Low (&lt;20%)</span></p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
    
    def create_heatmap(self, density_grid, output_file='heatmap.html'):
        """
        Create heatmap visualization from density grid
        
        Args:
            density_grid: Grid density data
            output_file: Output HTML filename
        
        Returns:
            Path to generated heatmap
        """
        try:
            logger.info(f"Creating heatmap: {output_file}")
            
            m = folium.Map(
                location=self.NHA_TRANG_CENTER,
                zoom_start=12,
                tiles='OpenStreetMap'
            )
            
            # Add density data visualization
            # This would integrate density_grid data
            
            output_path = self._timestamped_output_path(output_file)
            m.save(output_path)
            
            logger.info(f"Heatmap saved to: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Heatmap creation error: {str(e)}")
            return None
    
    def create_competitor_map(self, competitor_stores, pois=None, 
                            output_file='competitor_analysis.html'):
        """
        Create map comparing TOPZONE with competitors
        
        Args:
            competitor_stores: Competitor store locations
            pois: POI data for context
            output_file: Output HTML filename
        
        Returns:
            Path to generated map
        """
        try:
            logger.info(f"Creating competitor analysis map: {output_file}")
            
            m = folium.Map(
                location=self.NHA_TRANG_CENTER,
                zoom_start=12,
                tiles='OpenStreetMap'
            )
            
            # Add all POIs
            if pois:
                for poi in pois:
                    folium.CircleMarker(
                        location=[poi.get('lat'), poi.get('lon')],
                        radius=2,
                        color='gray',
                        fill=True,
                        fillOpacity=0.5
                    ).add_to(m)
            
            # Add competitor stores with different color
            for store in competitor_stores:
                folium.CircleMarker(
                    location=[store.get('latitude'), store.get('longitude')],
                    radius=8,
                    popup=store.get('name', 'Competitor'),
                    color='red',
                    fill=True,
                    fillOpacity=0.8
                ).add_to(m)
            
            output_path = self._timestamped_output_path(output_file)
            m.save(output_path)
            
            logger.info(f"Competitor map saved to: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Competitor map error: {str(e)}")
            return None
