# Technical Documentation

## System Architecture

### Backend Architecture

```
Flask App (Port 5000)
   ├── API Layer (REST endpoints)
   │   ├── /api/health
   │   ├── /api/pois/fetch
   │   ├── /api/analysis/density
   │   ├── /api/visualization/map
   │   └── /api/reports/generate
   │
   └── Service Layer
       ├── OSMDataService
       │   ├── Overpass API integration
       │   ├── POI parsing
       │   └── GeoDataFrame conversion
       │
       ├── DemandAnalysisService
       │   ├── KDE analysis
       │   ├── DBSCAN clustering
       │   ├── Grid-based heatmap
       │   └── Location optimization
       │
       └── VisualizationService
           ├── Folium map generation
           ├── Heatmap overlay
           └── Marker clustering
```

### Frontend Architecture

```
Web Browser
   ├── HTML Interface
   │   └── index.html
   │
   ├── Map Layer
   │   ├── Leaflet.js
   │   ├── OpenStreetMap tiles
   │   └── Marker/Heatmap layers
   │
   └── Control Panel
       ├── POI Selection
       ├── Analysis Controls
       ├── Visualization Options
       └── Report Generation
```

### Data Flow

```
1. User Interface (Browser)
   ↓
2. API Call (REST)
   ↓
3. Backend Processing
   ├── OSM API (Data Source)
   ├── Analysis Engine
   └── Visualization
   ↓
4. Response (JSON)
   ↓
5. Frontend Display (Map/Report)
```

---

## Technical Stack Details

### Backend Dependencies

#### Data Processing
- **Pandas 2.0.3** - Data manipulation and analysis
- **GeoPandas 0.13.2** - Spatial data handling
- **Shapely 2.0.1** - Geometric operations

#### Analysis
- **NumPy 1.24.3** - Numerical computing
- **SciPy 1.11.2** - Scientific computing (KDE)
- **Scikit-learn 1.3.1** - Machine learning (clustering)

#### Visualization
- **Folium 0.14.0** - Map visualization
- **Matplotlib 3.7.2** - Statistical plots
- **Seaborn 0.12.2** - Data visualization

#### Web Framework
- **Flask 2.3.3** - Web framework
- **Flask-CORS 4.0.0** - CORS handling
- **Flask-RESTful 0.3.10** - REST API

#### Other
- **Requests 2.31.0** - HTTP library
- **Osmium 3.6.0** - OSM data processing
- **python-dotenv 1.0.0** - Environment variables

### Frontend Dependencies

#### Mapping
- **Leaflet.js 1.9.4** - Interactive maps
- **OpenStreetMap** - Map tiles

#### UI Framework
- **Bootstrap 5.3.0** - CSS framework
- **Chart.js 4.4.0** - Data visualization

#### Languages
- **HTML5** - Structure
- **CSS3** - Styling
- **JavaScript (ES6)** - Interactivity

---

## Algorithm Details

### 1. Kernel Density Estimation (KDE)

**Overview**: Non-parametric density estimation using Gaussian kernels

**Implementation**:
```python
from scipy.stats import gaussian_kde

# Input: Array of coordinates (lat, lon)
kde = gaussian_kde(coordinates.T)

# Evaluate on grid
positions = np.vstack([lat_grid.ravel(), lon_grid.ravel()])
density = kde(positions).reshape(grid.shape)
```

**Properties**:
- Bandwidth: 0.01 degrees (~1.1 km)
- Grid resolution: 50x50
- Continuous output surface
- Sensitive to bandwidth parameter

**Time Complexity**: O(n*m) where n=points, m=grid cells
**Space Complexity**: O(m) for grid storage

---

### 2. DBSCAN Clustering

**Overview**: Density-based spatial clustering

**Parameters**:
- **eps**: 0.01 degrees (~1.1 km)
- **min_samples**: 5 points per cluster
- **metric**: Euclidean distance

**Implementation**:
```python
from sklearn.cluster import DBSCAN

clustering = DBSCAN(eps=0.01, min_samples=5).fit(coordinates)
labels = clustering.labels_
```

**Output**:
- Cluster labels (-1 = noise)
- Center coordinates
- Cluster sizes

**Advantages**:
- No need to specify number of clusters
- Finds arbitrary-shaped clusters
- Identifies outliers as noise

**Time Complexity**: O(n²) worst case, ~O(n log n) with spatial indexing

---

### 3. Grid-Based Heatmap

**Overview**: Simple 2D histogram-based density

**Implementation**:
```python
# Create bins for latitude and longitude
density_grid, lat_edges, lon_edges = np.histogram2d(
    coordinates[:, 0], coordinates[:, 1],
    bins=bins
)
```

**Grid Parameters**:
- Cell size: ~1 km² per cell
- Grid extent: Full bounding box
- Output: Dense matrix

**Advantages**:
- Fast computation
- Simple to understand
- Good for discrete analysis

---

## Spatial Data Handling

### Coordinate Systems

The system uses **WGS84 (EPSG:4326)**:
- Standard for OpenStreetMap
- Latitude: -90° to +90°
- Longitude: -180° to +180°

### Bounding Box Format

```
bbox = [min_lat, min_lon, max_lat, max_lon]
       [South,   West,    North,   East]
```

Nha Trang:
```
[11.9, 109.1, 12.3, 110.0]
```

### Distance Calculations

Approximate conversions:
- 1° latitude ≈ 111 km
- 1° longitude ≈ 111 km * cos(latitude)

For Nha Trang (lat ~12°):
- 0.01° ≈ 1.1 km

---

## API Rate Limiting

### OpenStreetMap Overpass API

**Rate Limits**:
- 1 request per second maximum
- 10 GB data per day
- 30-second query timeout

**Handling**:
- Implement exponential backoff
- Queue requests
- Cache results

---

## Performance Optimization

### Current Bottlenecks

1. **POI Fetching**: Network latency (10-30s)
2. **KDE Analysis**: O(n*m) with large grids
3. **Map Generation**: Folium rendering

### Optimization Strategies

1. **Caching**
   - Cache OSM queries by bbox
   - Cache analysis results

2. **Spatial Indexing**
   - Use spatial indexes for queries
   - R-tree for nearest neighbor

3. **Parallel Processing**
   - Multiprocessing for analysis
   - Async API calls

4. **Data Reduction**
   - Simplify geometries
   - Reduce grid resolution

---

## Error Handling

### Exception Types

```python
# Network errors
- requests.RequestException
- Timeout errors

# Data errors
- ValueError (invalid coordinates)
- KeyError (missing fields)
- GeoIndexError

# OSM errors
- OverpassAPIError
- Query timeout
```

### Error Response Format

```json
{
  "success": false,
  "error": "Human-readable error message"
}
```

---

## Security Considerations

### Current Implementation

✅ **Implemented**:
- CORS enabled for development
- Input validation on API endpoints
- Error messages don't expose internals

⚠️ **Not Implemented** (for production):
- API authentication
- Rate limiting per user
- Input sanitization
- SQL injection prevention (N/A - no DB)

### Production Recommendations

1. Add API key authentication
2. Implement request rate limiting
3. Use HTTPS only
4. Validate all inputs
5. Add request logging
6. Setup monitoring/alerts

---

## Database Structure

Currently using **file-based storage**:
```
data/
├── raw/
│   └── *.json (raw OSM data)
├── processed/
│   ├── pois_nha_trang.json
│   ├── analysis_kde.json
│   ├── analysis_clustering.json
│   └── store_recommendations.json
└── output/
    └── *.html (maps)
```

### Future: SQL Database

```sql
CREATE TABLE pois (
    id INTEGER PRIMARY KEY,
    osm_type VARCHAR(10),
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6),
    tags JSON,
    fetch_date TIMESTAMP
);

CREATE SPATIAL INDEX pois_geom 
ON pois (latitude, longitude);

CREATE TABLE analysis_results (
    id INTEGER PRIMARY KEY,
    analysis_date TIMESTAMP,
    method VARCHAR(20),
    total_pois INTEGER,
    result_file VARCHAR(255)
);
```

---

## Logging & Monitoring

### Current Logging

```python
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

**Logged Events**:
- Service initialization
- API requests
- Data fetching progress
- Analysis completion
- Errors with stack traces

### Future Monitoring

- Request response times
- POI count trends
- API error rates
- System health metrics
- User activity tracking

---

## Testing

### Unit Tests (TODO)

```python
# Test individual services
test_osm_service.py
test_analysis_service.py
test_visualization_service.py
```

### Integration Tests (TODO)

```python
# Test API endpoints
test_api_endpoints.py

# Test full workflow
test_workflow.py
```

### Test Data

Sample POI datasets in `data/samples/`

---

## Deployment

### Development
```bash
python app.py
```

### Production Options

1. **Docker**
   - Containerize backend
   - Docker Compose for services

2. **Cloud Platforms**
   - AWS Lambda + API Gateway
   - Google Cloud Functions
   - Azure Functions

3. **Traditional Servers**
   - Gunicorn + Nginx
   - Load balancing
   - Auto-scaling

---

## Version History

### v1.0.0 (Feb 2026)
- Initial release
- POI data fetching
- Three analysis methods
- Web frontend
- Report generation

### Planned Features
- Time-series analysis
- Real sales data integration
- Mobile app
- Advanced forecasting
- Multi-region support

---

## References

- [OpenStreetMap Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API)
- [GeoPandas Documentation](https://geopandas.org/)
- [Scikit-learn DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html)
- [Folium Documentation](https://python-visualization.github.io/folium/)
- [SciPy KDE](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gaussian_kde.html)
