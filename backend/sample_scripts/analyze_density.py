#!/usr/bin/env python3
"""
Sample Script 2: Demand Density Analysis
Analyze demand density from POI data
"""

import sys
sys.path.insert(0, '../backend')

import json
from services.analysis import DemandAnalysisService

def main():
    print("=" * 60)
    print("TOPZONE Demand Density Analysis Sample")
    print("=" * 60)
    
    # Load sample POI data
    try:
        with open('../data/processed/pois_nha_trang.json', 'r', encoding='utf-8') as f:
            pois = json.load(f)
        print(f"\n✅ Loaded {len(pois)} POIs from file")
    except FileNotFoundError:
        print("\n❌ POI data file not found")
        print("   Run: python extract_pois.py")
        return
    
    # Initialize analysis service
    analysis_service = DemandAnalysisService()
    
    # Perform different analyses
    methods = ['kde', 'clustering', 'heatmap']
    
    for method in methods:
        print(f"\n{'='*60}")
        print(f"Running {method.upper()} Analysis...")
        print('='*60)
        
        result = analysis_service.analyze_density(pois, method=method, grid_size=500)
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
            continue
        
        print(f"✅ {method.upper()} Analysis Complete")
        print(f"   Total POIs: {result['total_pois']}")
        print(f"   Timestamp: {result['timestamp']}")
        
        # Display method-specific results
        if method == 'kde':
            kde = result.get('kde_analysis', {})
            print(f"   Density Range: {kde.get('density_range', 'N/A')}")
            print(f"   Grid Size: 50x50")
        
        elif method == 'clustering':
            cluster = result.get('clustering', {})
            print(f"   Number of Clusters: {cluster.get('num_clusters', 0)}")
            print(f"   Noise Points: {cluster.get('noise_points', 0)}")
            print(f"   Top 3 Clusters:")
            for i, c in enumerate(cluster.get('clusters', [])[:3]):
                print(f"      Cluster {i+1}: {c['size']} POIs at ({c['center'][0]:.4f}, {c['center'][1]:.4f})")
        
        elif method == 'heatmap':
            heatmap = result.get('heatmap', {})
            print(f"   Grid Cells: {heatmap.get('total_grid_cells', 0)}")
            print(f"   Max Density: {heatmap.get('max_density', 0):.2f}")
        
        # Save result
        output_file = f'../data/processed/analysis_{method}.json'
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"   📾 Saved to: {output_file}")
    
    print("\n" + "="*60)
    print("✅ Analysis Complete")
    print("="*60)

if __name__ == '__main__':
    main()
