# User Guide - TOPZONE Demand Density Analysis System

## Overview
This guide explains how to use the TOPZONE Customer Demand Density Analysis System to identify optimal retail store locations in Nha Trang based on POI (Points of Interest) data from OpenStreetMap.

## Getting Started

### Step 1: Start the Backend Server

```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The server will start on `http://localhost:5000`

### Step 2: Open the Web Interface

Open `frontend/index.html` in your web browser or serve it:

```bash
# Option 1: Direct file access
# Double-click frontend/index.html or open it in browser

# Option 2: Python HTTP server
python -m http.server 8000
# Navigate to http://localhost:8000/frontend/
```

### Step 3: Check System Health

Click "Check System Health" button to verify the backend is running correctly.

---

## Main Workflow

### 1️⃣ Fetch POI Data

**Purpose**: Download points of interest from OpenStreetMap

**Steps**:
1. Select POI types:
   - ☑️ **Amenity** - Essential services (shops, restaurants, offices)
   - ☑️ **Shop** - Retail locations
   - ☑️ **Office** - Business locations

2. Click **"Fetch POI Data"** button

3. Wait for the system to retrieve data from OpenStreetMap
   - Status will show number of POIs fetched
   - Typical time: 10-30 seconds

**What it shows**:
- Total number of POIs found
- Statistics about the data

---

### 2️⃣ Analyze Density

**Purpose**: Identify demand hotspots and patterns

**Analysis Methods**:

**🔹 KDE (Kernel Density Estimation)**
- Best for: Smooth, continuous demand visualization
- Output: Probability density surface
- Use when: You want overall demand distribution

**🔹 Clustering (DBSCAN)**
- Best for: Finding distinct demand hotspots
- Output: Cluster locations and sizes
- Use when: You want to identify specific high-density areas

**🔹 Heatmap Grid**
- Best for: Discrete, cell-based visualization
- Output: Grid cell density values
- Use when: You want simple, grid-based analysis

**Steps**:
1. Select analysis method from dropdown
2. Click **"Analyze Density"** button
3. Review results in popup window

---

### 3️⃣ Generate Interactive Map

**Purpose**: Visualize POI and density data on map

**Features**:
- 📍 POI markers (blue dots)
- 🔥 Heatmap overlay (if density analysis done)
- 🗺️ OpenStreetMap base layer
- 🔍 Zoom and pan controls

**Steps**:
1. Ensure you have fetched POI data
2. Click **"Create Interactive Map"** button
3. Map will be generated and saved to `outputs/maps/`

**Map Files**:
- `nha_trang_analysis.html` - Main interactive map
- Open in any web browser for full interaction

---

### 4️⃣ Generate Report

**Purpose**: Create comprehensive analysis summary

**Report Contents**:
- Analysis date and parameters
- Total POI count
- Key findings and metrics
- Recommendations for store locations

**Steps**:
1. Run analysis (Steps 1-2 above)
2. Click **"Download Report"** button
3. Report saved to `reports/` folder

---

## Understanding the Results

### POI Data
- **Total POIs**: Number of interest points found
- **Geographic Distribution**: Shows where businesses and services concentrate

### Density Analysis Results

**KDE Results**:
- Density range: 0.001 to 0.05 (higher = more concentrated)
- Identifies natural demand patterns
- Smooth transitions between areas

**Clustering Results**:
- Number of clusters identified
- Cluster sizes (larger = more demand)
- Center coordinates of each cluster

**Heatmap Results**:
- Cell density values
- Grid coverage area
- Maximum density values

### Map Visualization
- 🔵 Blue markers = Individual POI
- 🔴 Red zones = High-density areas
- Intensity of color = Density level

---

## Interpreting Analysis for Store Placement

### High-Demand Indicators
✅ Large clusters of POIs
✅ High density in KDE analysis
✅ Many POIs in grid cells
✅ Multiple amenity types concentrated

### Store Placement Recommendations
1. **Primary Locations**: Center of largest clusters
2. **Secondary Locations**: Secondary density hotspots
3. **Competition Analysis**: Avoid dense existing store areas
4. **Accessibility**: Check POI clustering patterns for foot traffic

### Example Interpretation
```
If analysis shows:
- 3 major clusters in downtown area
- 2 medium clusters near shopping centers
- Density decreases toward residential areas

Recommendation:
- Primary store in downtown cluster center
- Secondary stores in shopping center clusters
- Monitor residential area density growth
```

---

## Tips & Tricks

### For Best Results
1. **Start with default settings** - They're optimized for Nha Trang
2. **Use all POI types** - More data = better analysis
3. **Compare methods** - Run multiple analysis types to validate
4. **Review maps together** - Combine map and data insights

### Troubleshooting

**"System is unhealthy"**
- Ensure Flask server is running
- Check that Python app.py was started
- Verify port 5000 is not blocked

**"No POI data found"**
- OpenStreetMap server might be busy
- Try again in a few minutes
- Check internet connection

**"Analysis error"**
- Make sure you fetched POI data first
- Try with fewer POI types
- Reduce grid size for heatmap

**Map not loading**
- Check browser console (F12)
- Ensure frontend can access backend
- Try refreshing the page

---

## Advanced Features

### Custom POI Filtering
Edit the control panel to select specific POI types:
- Amenity types: supermarket, restaurant, bank, etc.
- Shop types: electronics, clothing, grocery, etc.
- Office types: government, corporate, etc.

### Exporting Data
Analysis results can be exported:
- **Maps**: HTML files for sharing/presenting
- **Reports**: Text files for documentation
- **Raw Data**: JSON format in data/ folder

### API Direct Access
For developers, access API directly:

```javascript
// Fetch POI data
fetch('http://localhost:5000/api/pois/fetch', {
  method: 'POST',
  body: JSON.stringify({
    bbox: [11.9, 109.1, 12.3, 110.0],
    poi_types: ['amenity', 'shop']
  })
})
```

---

## File Organization

```
chuyendetotnghiep1/
├── outputs/
│   └── maps/              ← Generated map files
├── reports/               ← Analysis reports
├── data/
│   └── processed/         ← Processed POI data
└── frontend/
    └── index.html         ← Web interface
```

---

## Common Scenarios

### Scenario 1: Choosing Location for New Store
1. Fetch POI data (all types)
2. Run clustering analysis
3. Generate map
4. Examine largest clusters
5. Select cluster center as primary location
6. Generate report for documentation

### Scenario 2: Analyzing Competition
1. Fetch amenity + shop data
2. Run KDE analysis
3. Generate map
4. Compare with known competitor locations
5. Identify underserved areas

### Scenario 3: Seasonal Planning
1. Run analysis quarterly
2. Compare density changes
3. Identify growth areas
4. Plan expansion accordingly

---

## Performance Notes

| Operation | Time | Data Size |
|-----------|------|-----------|
| Fetch POI | 10-30s | ~500-2000 POIs |
| KDE Analysis | 5-10s | Up to 10,000 POIs |
| Clustering | 2-5s | Up to 10,000 POIs |
| Map Generation | 1-2s | Any size |
| Report Generation | 1s | Any size |

---

## Support & Questions

### Getting Help
1. Check the README.md for setup instructions
2. Review API_DOCUMENTATION.md for technical details
3. Check browser console (F12) for error messages
4. Verify backend is running: `http://localhost:5000/api/health`

### Known Limitations
- Requires internet connection for OpenStreetMap data
- Overpass API may have rate limits during peak hours
- Analysis limited to Nha Trang area (adjustable in config)

### Reporting Issues
When reporting issues, include:
- Screenshot of error message
- Browser console errors (F12)
- Steps you took before error
- Backend log messages

---

## Next Steps

After completing basic analysis:
1. ✅ Try different POI types
2. ✅ Compare analysis methods
3. ✅ Export and share maps
4. ✅ Generate scheduled reports
5. ✅ Integrate with business data

---

**Last Updated**: February 2026
**Version**: 1.0.0
