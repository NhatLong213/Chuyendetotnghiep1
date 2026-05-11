"""
Demand Analysis Service
Analyzes customer demand density and optimal store locations
"""

import pandas as pd
import numpy as np
import geopandas as gpd
from scipy.stats import gaussian_kde
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter
from sklearn.cluster import DBSCAN
from sklearn.metrics import silhouette_score
from shapely.geometry import Point
import logging
import textwrap
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DemandAnalysisService:
    """Service for analyzing demand density"""
    
    def __init__(self):
        self.analysis_results = {}
        # POI weight mapping: relevance to TOPZONE retail location analysis
        # Higher weight = more important for determining store locations
        self.poi_weights = {
            'shop': 1.5,       # Most relevant - retail/commercial activity
            'amenity': 1.0,    # General urban amenities (restaurants, banks...)
            'tourism': 1.3,    # High foot traffic (important for Nha Trang)
            'leisure': 1.2,    # Entertainment/gathering places
            'office': 0.8,     # Less relevant for retail customers
        }
    
    def _get_poi_weight(self, tags):
        """Calculate weight for a POI based on its OSM tags.
        Higher weight = more relevant for TOPZONE store location."""
        max_weight = 1.0
        if isinstance(tags, dict):
            for tag_key, weight in self.poi_weights.items():
                if tag_key in tags:
                    max_weight = max(max_weight, weight)
        return max_weight
    
    def _normalize_to_meters(self, coords):
        """Convert lat/lon coordinates to meters for accurate distance calculation.
        At Nha Trang (~12.2°N): 1° lat ≈ 111.3km, 1° lon ≈ 108.9km"""
        ref_lat = coords[:, 0].mean()
        lat_scale = 111320  # meters per degree latitude
        lon_scale = 111320 * np.cos(np.radians(ref_lat))
        return np.column_stack([
            coords[:, 0] * lat_scale,
            coords[:, 1] * lon_scale
        ]), lat_scale, lon_scale
    
    def analyze_density(self, pois, method='kde', grid_size=500, dbscan_eps=800, dbscan_min_pts=5):
        """
        Analyze demand density using specified method
        
        Args:
            pois: List or GeoDataFrame of POI points
            method: Analysis method ('kde', 'heatmap', 'clustering')
            grid_size: Grid resolution in meters
            dbscan_eps: Clustering eps parameter in meters
            dbscan_min_pts: Clustering min_samples parameter
        
        Returns:
            Dictionary with analysis results
        """
        logger.info(f"Analyzing density using method: {method}")
        
        if isinstance(pois, list):
            if not pois:
                return {'error': 'No POI data provided'}
            # Extract coordinates AND weights from POI tags
            poi_records = []
            for p in pois:
                if p.get('lat') and p.get('lon'):
                    tags = p.get('tags', {})
                    weight = self._get_poi_weight(tags)
                    poi_records.append({
                        'lat': p['lat'], 'lon': p['lon'], 'weight': weight
                    })
            pois_df = pd.DataFrame(poi_records)
        else:
            pois_df = pois.copy() if hasattr(pois, 'copy') else pois
            if 'weight' not in pois_df.columns:
                pois_df['weight'] = 1.0
        
        if pois_df.empty:
            return {'error': 'No valid POI coordinates'}
        
        result = {
            'method': method,
            'total_pois': len(pois_df),
            'timestamp': datetime.now().isoformat()
        }
        
        if method == 'kde':
            result['kde_analysis'] = self._kde_analysis(pois_df)
        elif method == 'clustering':
            result['clustering'] = self._clustering_analysis(pois_df, dbscan_eps, dbscan_min_pts)
        elif method == 'heatmap':
            result['heatmap'] = self._grid_density(pois_df, grid_size)
        
        return result
    
    def _kde_analysis(self, pois_df):
        """Kernel Density Estimation with coordinate normalization and POI weighting.
        
        Improvements over original:
        - Coordinates normalized to meters (fixes lat/lon scale mismatch)
        - Automatic bandwidth via Scott's rule (was hardcoded 0.2° ≈ 22km)
        - POI weighting by type relevance to TOPZONE retail
        - Finer grid resolution (100x100 vs 50x50)
        """
        try:
            coords = pois_df[['lat', 'lon']].values
            weights = pois_df['weight'].values if 'weight' in pois_df.columns else None
            
            # Normalize to meters for accurate distance-based density
            coords_m, lat_scale, lon_scale = self._normalize_to_meters(coords)
            
            # KDE with automatic bandwidth (Scott's rule adapts to data spread)
            kde = gaussian_kde(coords_m.T, bw_method='scott', weights=weights)
            
            # Create evaluation grid in lat/lon space (100x100 for finer detail)
            lat_range = np.linspace(coords[:, 0].min(), coords[:, 0].max(), 100)
            lon_range = np.linspace(coords[:, 1].min(), coords[:, 1].max(), 100)
            lat_grid, lon_grid = np.meshgrid(lat_range, lon_range, indexing='ij')
            
            # Convert grid points to meters for KDE evaluation
            positions_m = np.vstack([
                lat_grid.ravel() * lat_scale,
                lon_grid.ravel() * lon_scale
            ])
            
            density = kde(positions_m).reshape(lat_grid.shape)
            
            # Estimate effective bandwidth in meters
            bw_factor = kde.factor
            effective_bw_m = float(bw_factor * coords_m.std(axis=0).mean())
            
            return {
                'density_matrix': density.tolist(),
                'density_range': [float(density.min()), float(density.max())],
                'grid_params': {
                    'lat_range': [float(lat_range.min()), float(lat_range.max())],
                    'lon_range': [float(lon_range.min()), float(lon_range.max())]
                },
                'bandwidth_method': 'scott',
                'effective_bandwidth_meters': round(effective_bw_m, 1),
                'grid_resolution': '100x100',
                'weighted': weights is not None
            }
        except Exception as e:
            logger.error(f"KDE analysis error: {str(e)}")
            return {'error': str(e)}
    
    def _clustering_analysis(self, pois_df, dbscan_eps=800, dbscan_min_pts=5):
        """DBSCAN clustering with metric coordinate normalization.
        
        Improvements over original:
        - Coordinates normalized to meters (eps now meaningful: default 800m)
        - Silhouette score for cluster quality evaluation
        - Returns parameter info for reproducibility
        """
        try:
            coords = pois_df[['lat', 'lon']].values
            
            # Normalize to meters for accurate spatial clustering
            coords_m, _, _ = self._normalize_to_meters(coords)
            
            # DBSCAN with parameters from UI
            clustering = DBSCAN(eps=dbscan_eps, min_samples=dbscan_min_pts).fit(coords_m)
            
            labels = clustering.labels_
            clusters = {}
            for i, label in enumerate(labels):
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(coords[i].tolist())  # Store original lat/lon
            
            cluster_stats = [
                {
                    'cluster_id': int(cid),
                    'size': int(len(points)),
                    'center': [
                        float(np.mean([p[0] for p in points])),
                        float(np.mean([p[1] for p in points]))
                    ]
                }
                for cid, points in clusters.items() if cid != -1
            ]
            
            num_clusters = int(max(labels)) + 1 if int(labels.max()) >= 0 else 0
            noise_points = int((labels == -1).sum())
            
            # Calculate silhouette score (cluster quality: -1 to 1, higher = better)
            silhouette = None
            non_noise_mask = labels != -1
            if num_clusters >= 2 and non_noise_mask.sum() > num_clusters:
                try:
                    silhouette = float(silhouette_score(
                        coords_m[non_noise_mask],
                        labels[non_noise_mask]
                    ))
                except Exception:
                    silhouette = None
            
            return {
                'num_clusters': num_clusters,
                'noise_points': noise_points,
                'clusters': sorted(cluster_stats, key=lambda x: x['size'], reverse=True),
                'silhouette_score': silhouette,
                'params': {
                    'eps_meters': dbscan_eps,
                    'min_samples': dbscan_min_pts,
                    'coordinate_system': 'meters_normalized'
                }
            }
        except Exception as e:
            logger.error(f"Clustering error: {str(e)}")
            return {'error': str(e)}
    
    def _grid_density(self, pois_df, grid_size=500):
        """Grid-based density heatmap with Gaussian smoothing and POI weighting.
        
        Improvements over original:
        - Gaussian smoothing for natural density transitions between cells
        - POI weights applied to histogram (weighted count per cell)
        - Better bin calculation based on data spread
        """
        try:
            coords = pois_df[['lat', 'lon']].values
            weights = pois_df['weight'].values if 'weight' in pois_df.columns else None
            
            if len(coords) == 0:
                return {'error': 'No POI data'}
            
            lat_min, lat_max = coords[:, 0].min(), coords[:, 0].max()
            lon_min, lon_max = coords[:, 1].min(), coords[:, 1].max()
            
            # Ensure bounds are not identical
            if lat_min == lat_max:
                lat_min -= 0.01
                lat_max += 0.01
            if lon_min == lon_max:
                lon_min -= 0.01
                lon_max += 0.01
            
            # Create grid with 20-30 bins in each direction
            num_bins = max(15, min(30, int(len(coords) ** 0.5)))
            
            lat_bins = np.linspace(lat_min - 0.02, lat_max + 0.02, num_bins)
            lon_bins = np.linspace(lon_min - 0.02, lon_max + 0.02, num_bins)
            
            # Create weighted 2D histogram (weights reflect POI importance)
            density_grid, lat_edges, lon_edges = np.histogram2d(
                coords[:, 0], coords[:, 1],
                bins=[lat_bins, lon_bins],
                weights=weights
            )
            
            # Apply Gaussian smoothing for natural density transitions
            # sigma=1.5 creates smooth gradients between adjacent cells
            raw_grid = density_grid.copy()
            density_grid = gaussian_filter(density_grid.astype(float), sigma=1.5)
            
            # Ensure max_density > 0
            max_density = float(density_grid.max())
            if max_density == 0:
                max_density = 1.0
            
            # Convert grid to list of heatmap points (each grid cell center becomes a point)
            heatmap_points = []
            for i in range(len(lat_edges) - 1):
                for j in range(len(lon_edges) - 1):
                    lat_center = (lat_edges[i] + lat_edges[i + 1]) / 2
                    lon_center = (lon_edges[j] + lon_edges[j + 1]) / 2
                    density_value = float(density_grid[i, j])
                    
                    heatmap_points.append({
                        'lat': lat_center,
                        'lon': lon_center,
                        'density': density_value / max_density if max_density > 0 else 0.01
                    })
            
            return {
                'grid_data': density_grid.tolist(),
                'raw_grid_data': raw_grid.tolist(),
                'lat_edges': lat_edges.tolist(),
                'lon_edges': lon_edges.tolist(),
                'max_density': max_density,
                'max_raw_density': float(raw_grid.max()),
                'total_grid_cells': int(np.prod(density_grid.shape)),
                'heatmap_points': heatmap_points,
                'smoothing_sigma': 1.5,
                'weighted': weights is not None
            }
        except Exception as e:
            logger.error(f"Grid density error: {str(e)}")
            return {'error': str(e)}
    
    def find_optimal_locations(self, pois, competitor_stores=None, 
                               num_locations=5, analysis_result=None):
        """
        Find optimal locations for new TOPZONE stores.
        
        Combines multiple signals:
        1. Primary analysis signal (KDE, Heatmap, or Clustering) — primary demand signal
        2. Fallback to simple POI weights (if no prior analysis)
        3. Competitor proximity penalty
        
        Args:
            pois: POI data (list of dicts or DataFrame)
            competitor_stores: Existing competitor store locations
            num_locations: Number of recommended locations
            analysis_result: Previous analysis result dict (from analyze_density)
        
        Returns:
            List of recommended locations with scores
        """
        try:
            if isinstance(pois, list):
                coords = np.array([[p.get('lat'), p.get('lon')] for p in pois 
                                 if p.get('lat') and p.get('lon')])
                weights = np.array([self._get_poi_weight(p.get('tags', {})) for p in pois
                                   if p.get('lat') and p.get('lon')])
            else:
                coords = pois[['lat', 'lon']].values
                weights = pois['weight'].values if 'weight' in pois.columns else np.ones(len(coords))
            
            if coords.size == 0:
                return []
            
            # Normalize coordinates to meters
            coords_m, lat_scale, lon_scale = self._normalize_to_meters(coords)
            
            # --- Signal 1: Primary analysis signal (KDE, Heatmap, or Clustering) ---
            primary_scores = None
            method_used_str = 'Fallback'
            
            # Identify prior analysis method if any
            method = analysis_result.get('method') if analysis_result else None
            
            if method == 'kde' and 'kde_analysis' in analysis_result:
                kde_data = analysis_result['kde_analysis']
                density_matrix = kde_data.get('density_matrix')
                grid_params = kde_data.get('grid_params', {})
                lat_range = grid_params.get('lat_range')
                lon_range = grid_params.get('lon_range')
                
                if density_matrix and lat_range and lon_range:
                    dm = np.array(density_matrix)
                    n_rows, n_cols = dm.shape
                    kde_scores = np.zeros(len(coords))
                    for i, (lat, lon) in enumerate(coords):
                        row = int((lat - lat_range[0]) / (lat_range[1] - lat_range[0]) * (n_rows - 1))
                        col = int((lon - lon_range[0]) / (lon_range[1] - lon_range[0]) * (n_cols - 1))
                        row = np.clip(row, 0, n_rows - 1)
                        col = np.clip(col, 0, n_cols - 1)
                        kde_scores[i] = dm[row, col]
                    if kde_scores.max() > 0:
                        kde_scores = kde_scores / kde_scores.max()
                    primary_scores = kde_scores
                    method_used_str = 'KDE'
                    logger.info("Optimal locations: using KDE density surface from analysis")
                    
            elif method == 'heatmap' and 'heatmap' in analysis_result:
                heatmap_data = analysis_result['heatmap']
                density_matrix = heatmap_data.get('grid_data')
                lat_edges = heatmap_data.get('lat_edges')
                lon_edges = heatmap_data.get('lon_edges')
                
                if density_matrix and lat_edges and lon_edges:
                    dm = np.array(density_matrix)
                    n_rows, n_cols = dm.shape
                    heatmap_scores = np.zeros(len(coords))
                    lat_edges_arr = np.array(lat_edges)
                    lon_edges_arr = np.array(lon_edges)
                    
                    for i, (lat, lon) in enumerate(coords):
                        row_idx = np.searchsorted(lat_edges_arr, lat) - 1
                        col_idx = np.searchsorted(lon_edges_arr, lon) - 1
                        row = np.clip(row_idx, 0, n_rows - 1)
                        col = np.clip(col_idx, 0, n_cols - 1)
                        heatmap_scores[i] = dm[row, col]
                        
                    if heatmap_scores.max() > 0:
                        heatmap_scores = heatmap_scores / heatmap_scores.max()
                    primary_scores = heatmap_scores
                    method_used_str = 'Heatmap'
                    logger.info("Optimal locations: using Heatmap grid density from analysis")
                    
            elif method == 'clustering' and 'clustering' in analysis_result:
                cluster_data = analysis_result['clustering']
                clusters = cluster_data.get('clusters', [])
                
                if clusters:
                    cluster_scores = np.zeros(len(coords))
                    eps_meters = cluster_data.get('params', {}).get('eps_meters', 800)
                    
                    for i, (lat, lon) in enumerate(coords):
                        point_m = np.array([lat * lat_scale, lon * lon_scale])
                        best_score = 0
                        
                        for c in clusters:
                            c_lat, c_lon = c['center']
                            center_m = np.array([c_lat * lat_scale, c_lon * lon_scale])
                            dist_to_center = np.linalg.norm(point_m - center_m)
                            
                            if dist_to_center < eps_meters * 1.5:
                                proximity_factor = max(0, 1 - (dist_to_center / (eps_meters * 1.5)))
                                base_sz = float(c['size'])
                                c_score = base_sz * proximity_factor
                                if c_score > best_score:
                                    best_score = c_score
                                    
                        cluster_scores[i] = best_score
                        
                    if cluster_scores.max() > 0:
                        cluster_scores = cluster_scores / cluster_scores.max()
                    primary_scores = cluster_scores
                    method_used_str = 'Clustering'
                    logger.info(f"Optimal locations: using {len(clusters)} DBSCAN clusters from analysis")
            
            # --- Signal Combine / Fallback ---
            if primary_scores is not None:
                local_density = primary_scores
            else:
                # Without prior analysis, fallback to simple POI weights
                local_density = weights / (weights.max() + 1e-6)
                logger.info("Optimal locations: no valid prior analysis, using simple POI weights only")
            
            # --- Signal 3: Competitor proximity penalty ---
            scores = local_density.copy()
            competitor_applied = False
            min_comp_dist_arr = None
            
            if competitor_stores is not None and len(competitor_stores) > 0:
                if isinstance(competitor_stores, list):
                    comp_coords = np.array([
                        [s.get('lat'), s.get('lon')] for s in competitor_stores
                        if s.get('lat') and s.get('lon')
                    ])
                else:
                    comp_coords = competitor_stores[['lat', 'lon']].values
                
                if comp_coords.size > 0:
                    comp_m = np.column_stack([
                        comp_coords[:, 0] * lat_scale,
                        comp_coords[:, 1] * lon_scale
                    ])
                    comp_distances = cdist(coords_m, comp_m)
                    min_comp_dist_arr = comp_distances.min(axis=1)
                    
                    # Penalty: 0m→0.1x, 500m→0.5x, 1000m+→1.0x
                    proximity_penalty = np.clip(min_comp_dist_arr / 1000, 0.1, 1.0)
                    scores = local_density * proximity_penalty
                    competitor_applied = True
            
            # --- Greedy selection with minimum separation ---
            MIN_SEPARATION_M = 300
            
            sorted_indices = np.argsort(scores)[::-1]
            selected = []
            
            for idx in sorted_indices:
                if len(selected) >= num_locations:
                    break
                
                candidate = coords_m[idx]
                too_close = False
                for sel_idx in selected:
                    dist = np.sqrt(np.sum((candidate - coords_m[sel_idx]) ** 2))
                    if dist < MIN_SEPARATION_M:
                        too_close = True
                        break
                
                if not too_close:
                    selected.append(idx)
            
            recommendations = [
                {
                    'rank': i + 1,
                    'latitude': float(coords[idx][0]),
                    'longitude': float(coords[idx][1]),
                    'score': float(scores[idx]),
                    'density_score': float(local_density[idx]),
                    'primary_analysis_score': float(primary_scores[idx]) if primary_scores is not None else None,
                    'nearest_competitor_m': float(min_comp_dist_arr[idx]) if min_comp_dist_arr is not None else None,
                    'competitor_penalty_applied': competitor_applied,
                    'method_used': method_used_str
                }
                for i, idx in enumerate(selected)
            ]
            
            return recommendations
        except Exception as e:
            logger.error(f"Optimal location error: {str(e)}")
            return []
    
    def generate_report(self, analysis_result, recommendations=None, competitor_count=0):
        """
        Generate analysis report content
        
        Returns:
            String containing the report content
        """
        try:
            # Create report using the analysis results
            report_content = self._create_report_content(analysis_result, recommendations, competitor_count)
            return report_content
        except Exception as e:
            logger.error(f"Report generation error: {str(e)}")
            return None
    
    def _create_report_content(self, analysis_result, recommendations=None, competitor_count=0):
        """Create detailed report content in Vietnamese based on analysis results"""
        method = analysis_result.get('method', 'unknown')
        total_pois = analysis_result.get('total_pois', 0)
        timestamp = analysis_result.get('timestamp', 'N/A')
        
        # Translate method names
        method_names = {
            'clustering': 'PHÂN NHÓM',
            'heatmap': 'LƯỚI NHIỆT',
            'kde': 'ƯỚC TÍNH MẬT ĐỘ KERNEL'
        }
        method_vn = method_names.get(method, method.upper())
        
        report = f"""
        ============================================================
        BÁO CÁO PHÂN TÍCH MẬT ĐỘ NHU CẦU KHÁCH HÀNG - TOPZONE
        Nha Trang, Việt Nam
        ============================================================
        
        Ngày Phân Tích: {timestamp}
        Tổng Số POI Đã Phân Tích: {total_pois}
        Phương Pháp Phân Tích: {method_vn}
        
        ============================================================
        TÓM TẮT QUAN TRỌNG
        ============================================================
        """
        
        # Add method-specific summary in Vietnamese
        if method == 'clustering':
            clustering_data = analysis_result.get('clustering', {})
            num_clusters = clustering_data.get('num_clusters', 0)
            noise_points = clustering_data.get('noise_points', 0)
            clusters = clustering_data.get('clusters', [])
            score = clustering_data.get('silhouette_score')
            score_text = f"{score:.2f}" if score is not None else "Không khả dụng"
            eps = clustering_data.get('params', {}).get('eps_meters', 800)
            
            report += f"""
        KẾT QUẢ PHÂN TÍCH PHÂN NHÓM:
        - Số Cụm Được Tìm Thấy: {num_clusters}
        - Điểm Nhiễu (Ngoại Lệ): {noise_points}
        - Cụm Hợp Lệ: {len(clusters)}
        - Bán Kính Quét Cụm (DBSCAN EPS): {eps}m
        - Điểm Gắn Kết Cụm (Silhouette Score): {score_text}
        
        CÁC CỤM HÀNG ĐẦU (theo kích thước):
        """
            
            # Sort clusters by size and show top 5
            sorted_clusters = sorted(clusters, key=lambda x: x['size'], reverse=True)
            for i, cluster in enumerate(sorted_clusters[:5], 1):
                report += f"""
        {i}. Cụm {cluster['cluster_id']}: {cluster['size']} POI
           Vị trí: {cluster['center'][0]:.4f}, {cluster['center'][1]:.4f}"""
        
        elif method == 'heatmap':
            heatmap_data = analysis_result.get('heatmap', {})
            max_density = heatmap_data.get('max_density', 0)
            max_raw = heatmap_data.get('max_raw_density', 0)
            total_cells = heatmap_data.get('total_grid_cells', 0)
            sigma = heatmap_data.get('smoothing_sigma', 0)
            
            report += f"""
        KẾT QUẢ PHÂN TÍCH LƯỚI NHIỆT:
        - Mật Độ Tối Đa Trên Ô: {max_density:.2f} Điểm (Thô: {max_raw})
        - Tổng Số Ô Lưới: {total_cells}
        - Độ Phân Giải Lưới: {len(heatmap_data.get('lat_edges', []))-1} x {len(heatmap_data.get('lon_edges', []))-1}
        - Hiệu Ứng Làm Mượt (Gaussian Sigma): {sigma}
        
        GIẢI THÍCH MẬT ĐỘ:
        - Khu Vực Mật Độ Cao (Đỏ): {max_density//4 * 3}+ POI - Vị trí hàng đầu
        - Khu Vực Mật Độ Trung Bình (Vàng): {max_density//2}-{max_density//4 * 3} POI - Tiềm năng tốt
        - Khu Vực Mật Độ Thấp (Xanh): {max_density//4}-{max_density//2} POI - Cơ hội phát triển
        - Khu Vực Mật Độ Rất Thấp (Xanh Dương): 0-{max_density//4} POI - Khoảng trống thị trường"""
        
        elif method == 'kde':
            kde_data = analysis_result.get('kde_analysis', {})
            density_range = kde_data.get('density_range', [0, 0])
            bw_m = kde_data.get('effective_bandwidth_meters', 'N/A')
            
            report += f"""
        KẾT QUẢ ƯỚC TÍNH MẬT ĐỘ KERNEL (KDE):
        - Phạm Vi Mật Độ: {density_range[0]:.4f} - {density_range[1]:.4f}
        - Bán Kính Ước Tính (Bandwidth): ~{bw_m}m (Tiêu chuẩn Scott)
        - Khu Vực Mật Độ Đỉnh Điểm: Điểm nóng cho cửa hàng TOPZONE
        - Phân Bố Mật Độ Mượt: Mô hình nhu cầu tự nhiên
        
        ƯU THẾ KDE:
        - Biểu diễn mật độ liên tục
        - Làm mượt thống kê dữ liệu POI
        - Xác định tập trung nhu cầu tự nhiên"""
        
        # Add general findings in Vietnamese
        report += f"""
        
        ============================================================
        NHẬN ĐỊNH KINH DOANH & KHUYẾN NGHỊ
        ============================================================
        
        PHÂN TÍCH THỊ TRƯỜNG:
        - Tổng Bộ Dữ Liệu POI: {total_pois} điểm đã phân tích
        - Hệ Thống Trọng Số: Áp dụng (Ưu tiên: Shop 1.5x, Tourism 1.3x, Leisure 1.2x)
        - Phương Pháp Phân Tích: {method_vn} - {'Nhóm các POI tương tự lại với nhau' if method == 'clustering' else 'Hiển thị mật độ trên toàn khu vực' if method == 'heatmap' else 'Tạo bề mặt mật độ mượt'}"""
        
        if method == 'clustering':
            report += """
        - Phân Tích Cụm: Xác định các nhóm POI tự nhiên
        - Ý Nghĩa Kinh Doanh: Khu vực có cụm lớn = Hoạt động thương mại cao"""
        
        elif method == 'heatmap':
            report += """
        - Phân Tích Lưới: Hiển thị cường độ nhu cầu trên địa lý
        - Ý Nghĩa Kinh Doanh: Vùng đỏ = Cạnh tranh cao, Vùng xanh = Cơ hội thị trường"""
        
        elif method == 'kde':
            report += """
        - Phân Tích KDE: Ước tính mật độ thống kê
        - Ý Nghĩa Kinh Doanh: Biểu diễn mượt các mô hình nhu cầu"""
        
        # Add specific recommendations in Vietnamese
        report += f"""
        
        KHUYẾN NGHỊ CHIẾN LƯỢC:
        1. Tập trung mở rộng ở khu vực có điểm {method_vn} cao nhất
        2. Cân nhắc tình trạng bão hòa thị trường ở cụm POI dày đặc
        3. Đánh giá khả năng tiếp cận giao thông đến vị trí được đề xuất
        4. Theo dõi mô hình du lịch theo mùa ở Nha Trang
        5. Xác thực kết quả với dữ liệu lưu lượng khách hàng
        
        CÁC BƯỚC TIẾP THEO:
        - Xem bản đồ tương tác để lập kế hoạch vị trí chi tiết
        - Thực hiện khảo sát thực địa các khu vực được đề xuất
        - Phân tích vị thế cạnh tranh ở khu vực mục tiêu
        - Phát triển chiến lược định dạng cửa hàng dựa trên mô hình nhu cầu địa phương"""
        
        if recommendations and len(recommendations) > 0:
            report += f"""
        
        ============================================================
        DANH SÁCH VỊ TRÍ TỐI ƯU ĐỀ XUẤT
        ============================================================
        Hệ thống đã đề xuất {len(recommendations)} vị trí tốt nhất dựa trên mật độ nhu cầu
        và tránh né {competitor_count} đối thủ cạnh tranh lân cận:
        """
            for rec in recommendations:
                penalty_str = "Có (gần đối thủ)" if rec.get('competitor_penalty_applied') else "Không"
                comp_dist = f"{rec.get('nearest_competitor_m', 0):.0f}m" if rec.get('nearest_competitor_m') else "N/A"
                report += f"""
        ⭐ Đề xuất #{rec.get('rank')}:
           - Tọa độ: {rec.get('latitude'):.5f}, {rec.get('longitude'):.5f}
           - Điểm tổng hợp: {rec.get('score', 0) * 100:.2f} / 100
           - Cơ sở phân tích: {rec.get('method_used', 'N/A')}
           - Phạt cạnh tranh: {penalty_str} (Đối thủ gần nhất: {comp_dist})
        """
        
        # Add technical details in Vietnamese
        report += f"""
        
        ============================================================
        CHI TIẾT KỸ THUẬT
        ============================================================
        
        Thông Số Phân Tích:
        - Vị Trí: Nha Trang, Việt Nam (12.24°N, 109.18°E)
        - Loại POI: Tiện ích, Cửa hàng, Văn phòng, Du lịch, Giải trí
        - Phương Pháp Phân Tích: {method_vn}
        - Nguồn Dữ Liệu: OpenStreetMap qua Overpass API
        
        Báo Cáo Được Tạo: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        Hệ Thống: TOPZONE Phân Tích Nhu Cầu v1.0
        
        ============================================================
        """
        
        return textwrap.dedent(report).strip() + "\n"
