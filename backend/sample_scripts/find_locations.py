#!/usr/bin/env python3
"""
Sample Script 3: Optimal Location Recommendation
Find best locations for new TOPZONE stores
"""

import sys
sys.path.insert(0, '../backend')

import json
from services.analysis import DemandAnalysisService
from services.visualization import VisualizationService

def main():
    print("=" * 60)
    print("TOPZONE Optimal Store Location Recommendation")
    print("=" * 60)
    
    # Load POI data
    try:
        with open('../data/processed/pois_nha_trang.json', 'r') as f:
            pois = json.load(f)
        print(f"\n✅ Loaded {len(pois)} POIs")
    except FileNotFoundError:
        print("\n❌ POI data file not found")
        return
    
    # Initialize services
    analysis_service = DemandAnalysisService()
    viz_service = VisualizationService()
    
    # Find optimal locations
    print("\n🎯 Finding optimal store locations...")
    recommendations = analysis_service.find_optimal_locations(
        pois=pois,
        num_locations=5
    )
    
    print(f"\n✅ Found {len(recommendations)} recommended locations:")
    print("-" * 60)
    
    for rec in recommendations:
        print(f"Rank #{rec['rank']}")
        print(f"  📍 Location: ({rec['latitude']:.6f}, {rec['longitude']:.6f})")
        print(f"  📊 Demand Score: {rec['score']:.4f}")
        print()
    
    # Create map with recommendations
    print("\n🗺️ Creating map with recommendations...")
    
    # Add top 3 as competitor stores for visualization
    top_stores = [
        {
            'name': f"Recommended Location #{i+1}",
            'latitude': rec['latitude'],
            'longitude': rec['longitude']
        }
        for i, rec in enumerate(recommendations[:3])
    ]
    
    map_path = viz_service.create_competitor_map(
        competitor_stores=top_stores,
        pois=pois,
        output_file='recommended_locations.html'
    )
    
    if map_path:
        print(f"✅ Map saved to: {map_path}")
    
    # Save recommendations
    output_file = '../data/processed/store_recommendations.json'
    with open(output_file, 'w') as f:
        json.dump(recommendations, f, indent=2)
    print(f"💾 Recommendations saved to: {output_file}")
    
    print("\n" + "="*60)
    print("📋 Summary")
    print("="*60)
    print(f"Top Recommendation:")
    top = recommendations[0]
    print(f"  Location: ({top['latitude']:.6f}, {top['longitude']:.6f})")
    print(f"  Demand Score: {top['score']:.4f}")
    print(f"  Rank: {top['rank']}")
    
    print("\n✅ Complete! Check 'recommended_locations.html' for visualization")

if __name__ == '__main__':
    main()
