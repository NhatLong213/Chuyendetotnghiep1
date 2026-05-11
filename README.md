# TOPZONE Demand Density Analysis System

## Project Overview

**Xây dựng hệ thống phân tích mật độ nhu cầu khách hàng phục vụ mô hình chuỗi bán lẻ TOPZONE dựa trên dữ liệu POI từ OpenStreetMap tại Nha Trang**

This system analyzes customer demand density for TOPZONE retail chain using POI (Points of Interest) data from OpenStreetMap, focused on Nha Trang, Vietnam.

## Features

✅ **POI Data Collection** - Extract points of interest from OpenStreetMap
✅ **Demand Density Analysis** - Multiple analysis methods (KDE, Clustering, Heatmap)
✅ **Interactive Map Visualization** - Folium-based maps with analysis overlays
✅ **Location Optimization** - Identify best locations for new stores
✅ **Analysis Reports** - Generate comprehensive reports

## System Architecture

### Backend (Python + Flask)
- **Framework**: Flask with Flask-CORS & Flask-RESTful
- **Data Processing**: Pandas, GeoPandas, Shapely
- **Spatial Analysis**: Scipy, Scikit-learn
- **Visualization**: Folium, Matplotlib, Seaborn
- **API**: RESTful endpoints for all operations

### Frontend (Web)
- **HTML5/CSS3/JavaScript**
- **Mapping**: Leaflet.js with OpenStreetMap tiles
- **UI Framework**: Bootstrap 5
- **Interactive Controls**: Real-time analysis controls

## Project Structure

```
chuyendetotnghiep1/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── requirements.txt        # Python dependencies
│   ├── .env                   # Environment configuration
│   ├── data_processor.py      # Data processing utilities
│   └── services/
│       ├── __init__.py
│       ├── osm_data.py        # OpenStreetMap data service
│       ├── analysis.py        # Demand analysis service
│       └── visualization.py   # Visualization service
├── frontend/
│   ├── index.html             # Main web interface
│   └── assets/               # CSS, JS, images
├── data/
│   ├── raw/                  # Raw POI data
│   ├── processed/            # Processed data
│   └── output/               # Analysis results
├── docs/
│   ├── API_DOCUMENTATION.md
│   ├── USER_GUIDE.md
│   └── TECHNICAL_GUIDE.md
└── README.md
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js (optional, for frontend enhancements)
- Git

### Backend Setup

1. **Clone/Setup Project**
```bash
cd backend
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/Scripts/activate  # Windows
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Environment**
```bash
# Edit .env with your settings
# Defaults are set for Nha Trang analysis
```

5. **Run Flask Server**
```bash
python app.py
# Server runs on http://localhost:5000
```

### Frontend Setup

1. **Open Web Interface**
```bash
# Open frontend/index.html in browser
# Or serve with Python:
python -m http.server 8000
# Navigate to http://localhost:8000/frontend/index.html
```

## API Endpoints

### Health Check
```
GET /api/health
```
Check if system is running.

### Fetch POI Data
```
POST /api/pois/fetch
Content-Type: application/json

{
    "bbox": [min_lat, min_lon, max_lat, max_lon],
    "poi_types": ["amenity", "shop", "office"],
    "tags": {}
}
```

### Analyze Demand Density
```
POST /api/analysis/density
Content-Type: application/json

{
    "pois": [...POI data...],
    "method": "kde|clustering|heatmap",
    "grid_size": 500
}
```

### Generate Map
```
POST /api/visualization/map
Content-Type: application/json

{
    "pois": [...],
    "density_data": {...},
    "output_file": "map.html"
}
```

### Generate Report
```
POST /api/reports/generate
Content-Type: application/json

{
    "analysis_result": {...}
}
```

## Analysis Methods

### 1. Kernel Density Estimation (KDE)
- Smooth probability density estimation
- Best for: Overall demand distribution
- Output: Continuous density surface

### 2. DBSCAN Clustering
- Groups high-density areas
- Best for: Identifying demand hotspots
- Output: Cluster locations and sizes

### 3. Grid-Based Heatmap
- Divides area into grid cells
- Best for: Discrete density visualization
- Output: Cell-wise density counts

## Usage Workflow

1. **System Health Check**
   - Verify API is running

2. **Fetch POI Data**
   - Select POI types (Amenity, Shop, Office, etc.)
   - Fetch from OpenStreetMap

3. **Analyze Density**
   - Choose analysis method
   - View analysis results

4. **Visualize on Map**
   - Interactive map with POI overlay
   - Density heatmap layer

5. **Generate Report**
   - Comprehensive analysis report
   - Recommendations for store locations

## Configuration

Edit `backend/.env`:

```
# OpenStreetMap API
OSM_API_TIMEOUT=30
OSM_MAX_RETRIES=3

# Study Area (Nha Trang)
NHA_TRANG_MIN_LAT=11.9
NHA_TRANG_MAX_LAT=12.3
NHA_TRANG_MIN_LON=109.1
NHA_TRANG_MAX_LON=110.0

# Analysis Parameters
GRID_SIZE_METERS=500
KDE_BANDWIDTH=0.01
```

## Data Sources

- **OpenStreetMap** - POI, street network, building data
- **Analysis**: Real-time from OSM via Overpass API
- **Study Area**: Nha Trang, Khanh Hoa Province, Vietnam

## Analysis Output

### Files Generated
- `outputs/maps/*.html` - Interactive maps
- `reports/analysis_report_*.txt` - Analysis reports
- `data/processed/*.json` - Processed POI data

### Key Metrics
- Total POI count
- Density distributions
- Hotspot locations
- Optimal store location recommendations

## Technical Stack

### Backend
- **Framework**: Flask 2.3.3
- **GIS**: GeoPandas 0.13.2, Shapely 2.0.1
- **Analysis**: Scipy, Scikit-learn
- **Data**: Pandas 2.0.3
- **Mapping**: Folium 0.14.0

### Frontend
- **Mapping**: Leaflet.js
- **UI**: Bootstrap 5
- **Charts**: Chart.js
- **API**: Fetch API

## Performance Considerations

- POI fetch limited to ~5000 nodes per call (Overpass API limits)
- Analysis methods scale to 10,000+ points
- Heatmap grid: 50x50 cells (configurable)
- Map rendering: real-time updates

## Limitations & Future Improvements

### Current Limitations
- Overpass API rate limits
- Web interface requires backend running
- Single study area (Nha Trang)

### Future Enhancements
- [x] Multi-polygon support
- [ ] Time-series demand analysis
- [ ] Seasonal patterns
- [ ] Integration with actual TOPZONE sales data
- [ ] Mobile app version
- [ ] Real-time data updates
- [ ] Machine learning predictions

## Troubleshooting

### Backend Port Already in Use
```bash
# Change port in app.py or:
lsof -i :5000
kill -9 <PID>
```

### CORS Issues
- Ensure Flask-CORS is installed
- Check CORS configuration in app.py

### Overpass API Timeout
- Wait and retry
- Check Overpass server status
- Reduce bbox size

### Map Not Loading
- Check browser console for errors
- Verify API endpoint accessibility
- Ensure CORS is enabled

## Contributing

Contributions welcome! Please:
1. Fork the project
2. Create feature branch
3. Submit pull request

## License

MIT License - See LICENSE file

## Contact & Support

**Project**: TOPZONE Demand Density Analysis
**Created**: 2026
**Study Area**: Nha Trang, Vietnam

For questions or suggestions, please contact the development team.

---

**Note**: This system requires active internet connection for OpenStreetMap data access.
