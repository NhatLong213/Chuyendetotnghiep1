# API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication
Currently, no authentication required. All endpoints are public.

---

## Endpoints

### 1. System Health Check
**Endpoint**: `GET /health`

**Description**: Check if the system is running and healthy.

**Response**:
```json
{
  "status": "healthy",
  "message": "System is running"
}
```

---

### 2. Fetch POI Data
**Endpoint**: `POST /pois/fetch`

**Description**: Fetch Points of Interest from OpenStreetMap.

**Request Body**:
```json
{
  "bbox": [11.9, 109.1, 12.3, 110.0],
  "poi_types": ["amenity", "shop", "office"],
  "tags": {
    "amenity": ["supermarket", "restaurant"]
  }
}
```

**Parameters**:
- `bbox` (array): Bounding box [min_lat, min_lon, max_lat, max_lon]
- `poi_types` (array): OSM tag types to fetch
- `tags` (object): Specific tags to filter by

**Response**:
```json
{
  "success": true,
  "total_pois": 250,
  "data": [
    {
      "id": 12345,
      "type": "node",
      "lat": 12.24,
      "lon": 109.18,
      "tags": {
        "name": "Store Name",
        "amenity": "shop"
      }
    }
  ]
}
```

---

### 3. Analyze Demand Density
**Endpoint**: `POST /analysis/density`

**Description**: Perform demand density analysis on POI data.

**Request Body**:
```json
{
  "pois": [...POI data...],
  "method": "kde",
  "grid_size": 500
}
```

**Parameters**:
- `pois` (array): Array of POI objects
- `method` (string): Analysis method - "kde", "clustering", or "heatmap"
- `grid_size` (integer): Grid cell size in meters (for heatmap method)

**Response** (KDE method):
```json
{
  "success": true,
  "analysis": {
    "method": "kde",
    "total_pois": 250,
    "timestamp": "2026-02-07T10:30:00",
    "kde_analysis": {
      "density_matrix": [...],
      "density_range": [0.001, 0.05],
      "grid_params": {
        "lat_range": [11.9, 12.3],
        "lon_range": [109.1, 110.0]
      }
    }
  }
}
```

**Response** (Clustering method):
```json
{
  "success": true,
  "analysis": {
    "method": "clustering",
    "total_pois": 250,
    "timestamp": "2026-02-07T10:30:00",
    "clustering": {
      "num_clusters": 8,
      "noise_points": 5,
      "clusters": [
        {
          "cluster_id": 0,
          "size": 45,
          "center": [12.24, 109.18]
        }
      ]
    }
  }
}
```

---

### 4. Generate Map
**Endpoint**: `POST /visualization/map`

**Description**: Create an interactive HTML map with visualizations.

**Request Body**:
```json
{
  "pois": [...POI data...],
  "density_data": {...analysis results...},
  "output_file": "map.html"
}
```

**Parameters**:
- `pois` (array): POI data to visualize
- `density_data` (object): Results from density analysis
- `output_file` (string): Output filename

**Response**:
```json
{
  "success": true,
  "map_path": "outputs/maps/map.html"
}
```

---

### 5. Generate Report
**Endpoint**: `POST /reports/generate`

**Description**: Generate a comprehensive analysis report.

**Request Body**:
```json
{
  "analysis_result": {...analysis results...}
}
```

**Response**:
```json
{
  "success": true,
  "report_path": "reports/analysis_report_20260207_103000.txt"
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "success": false,
  "error": "Error message describing what went wrong"
}
```

**HTTP Status Codes**:
- `200 OK` - Successful request
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Endpoint not found
- `500 Internal Server Error` - Server error

---

## Rate Limiting

The OpenStreetMap Overpass API has built-in rate limits:
- Maximum 1 request per second
- Maximum 10GB data per day
- Queries timeout after 30 seconds

---

## Examples

### Example 1: Complete Analysis Workflow

```bash
# 1. Fetch POI data
curl -X POST http://localhost:5000/api/pois/fetch \
  -H "Content-Type: application/json" \
  -d '{
    "bbox": [11.9, 109.1, 12.3, 110.0],
    "poi_types": ["amenity", "shop"]
  }'

# 2. Analyze density
curl -X POST http://localhost:5000/api/analysis/density \
  -H "Content-Type: application/json" \
  -d '{
    "pois": [...data from step 1...],
    "method": "kde",
    "grid_size": 500
  }'

# 3. Generate map
curl -X POST http://localhost:5000/api/visualization/map \
  -H "Content-Type: application/json" \
  -d '{
    "pois": [...],
    "density_data": {...},
    "output_file": "analysis.html"
  }'
```

### Example 2: JavaScript (Fetch API)

```javascript
async function fetchPOIData() {
  const response = await fetch('http://localhost:5000/api/pois/fetch', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      bbox: [11.9, 109.1, 12.3, 110.0],
      poi_types: ['amenity', 'shop']
    })
  });
  
  const data = await response.json();
  console.log(`Fetched ${data.total_pois} POIs`);
  return data.data;
}
```

---

## OpenStreetMap Tags Reference

### Common POI Types

**Amenity**:
- supermarket, restaurant, cafe, bar
- bank, atm, post_office
- pharmacy, hospital, doctor
- school, library, theatre
- parking, fuel, car_wash

**Shop**:
- supermarket, grocery, convenience
- electronics, department_store
- clothes, shoes, sports
- book, toy, hardware

**Office**:
- government, company, academic
- ngo, administrative

---

## Data Format

### POI Object Format
```json
{
  "id": 12345,
  "type": "node|way|relation",
  "lat": 12.24,
  "lon": 109.18,
  "tags": {
    "name": "Store Name",
    "amenity": "supermarket",
    "opening_hours": "08:00-22:00"
  }
}
```

### Analysis Result Format
```json
{
  "method": "kde|clustering|heatmap",
  "total_pois": 250,
  "timestamp": "ISO 8601 datetime",
  "kde_analysis|clustering|heatmap": {
    // Method-specific data
  }
}
```

---

## Performance Notes

- Fetching POIs can take 10-30 seconds depending on area size
- Analysis on 1000+ points takes 5-10 seconds
- Map generation is near-instant
- Report generation takes 1-2 seconds

---

## Support

For issues or questions, check:
1. System health: `GET /api/health`
2. Browser console for frontend errors
3. Backend logs for server errors
4. OpenStreetMap Overpass status for data fetch issues
