# TOPZONE Project Structure

```
chuyendetotnghiep1/
│
├── 📄 README.md                      Main project documentation
├── 📄 QUICKSTART.md                  5-minute quick start guide
├── 📄 QUICKSTART.sh                  Automated setup script
│
├── 📁 backend/                       Python Flask Backend
│   ├── 📄 app.py                    Main Flask application (START HERE)
│   ├── 📄 requirements.txt           Python dependencies
│   ├── 📄 .env                      Environment configuration
│   ├── 📄 data_processor.py         Data processing utilities
│   │
│   ├── 📁 services/                 Business logic services
│   │   ├── __init__.py
│   │   ├── osm_data.py              OpenStreetMap integration
│   │   ├── analysis.py              Demand analysis algorithms
│   │   └── visualization.py         Map generation
│   │
│   └── 📁 sample_scripts/           Example usage scripts
│       ├── __init__.py
│       ├── extract_pois.py          Extract POI data
│       ├── analyze_density.py        Run analysis
│       └── find_locations.py         Find optimal locations
│
├── 📁 frontend/                      Web Browser Interface
│   └── 📄 index.html                Interactive web dashboard (OPEN IN BROWSER)
│
├── 📁 data/                          Data Storage
│   ├── 📁 raw/                      Raw POI data
│   ├── 📁 processed/                Processed analysis results
│   │   ├── pois_nha_trang.json
│   │   ├── analysis_kde.json
│   │   ├── analysis_clustering.json
│   │   └── store_recommendations.json
│   └── 📁 samples/                  Sample datasets
│
├── 📁 outputs/                       Generated Output Files
│   └── 📁 maps/                     Generated HTML maps
│       └── nha_trang_analysis.html
│
├── 📁 reports/                       Analysis Reports
│   └── analysis_report_YYYYMMDD_HHMMSS.txt
│
└── 📁 docs/                          Documentation
    ├── 📄 README.md                 (same as root)
    ├── 📄 API_DOCUMENTATION.md      Detailed API reference
    ├── 📄 USER_GUIDE.md             User manual
    └── 📄 TECHNICAL_GUIDE.md        Technical architecture
```

## 🎯 Key Entry Points

### For First-Time Users
1. Read: **[QUICKSTART.md](QUICKSTART.md)** (5 minutes)
2. Read: **[README.md](README.md)** (Overview)
3. Install: Follow steps in backend `requirements.txt`
4. Run: `python backend/app.py`
5. Open: `frontend/index.html` in browser

### For Users
- **How to use**: [User Guide](docs/USER_GUIDE.md)
- **Step by step**: [Quick Start](QUICKSTART.md)
- **Understanding results**: [User Guide - Interpreting Results](docs/USER_GUIDE.md#understanding-the-results)

### For Developers
- **API Reference**: [API Documentation](docs/API_DOCUMENTATION.md)
- **Technical Details**: [Technical Guide](docs/TECHNICAL_GUIDE.md)
- **Code Examples**: Look in `backend/sample_scripts/`

### For System Admin / Deployment
- **Configuration**: Edit `backend/.env`
- **Dependencies**: See `backend/requirements.txt`
- **Performance**: Check [Technical Guide - Performance](docs/TECHNICAL_GUIDE.md#performance-optimization)

## 📊 System Components

```
┌─────────────────────────────────────────────────────┐
│           Web Browser (Frontend)                     │
│  ├─ HTML Interface (index.html)                     │
│  ├─ Leaflet Maps                                    │
│  └─ Bootstrap UI                                    │
└──────────────┬──────────────────────────────────────┘
               │ HTTP / JSON
┌──────────────▼──────────────────────────────────────┐
│        Flask Backend (app.py / port 5000)            │
│  ├─ REST API Endpoints                              │
│  ├─ osm_data.py      (Fetch POI from OSM)          │
│  ├─ analysis.py      (3 analysis methods)           │
│  └─ visualization.py (Generate maps)                │
└──────────────┬──────────────────────────────────────┘
               │ External API Calls
┌──────────────▼──────────────────────────────────────┐
│    OpenStreetMap (Overpass API)                      │
│    Returns: POI data for Nha Trang                  │
└──────────────────────────────────────────────────────┘
```

## 🔄 Workflow

```
User Interface
    ↓
[Fetch POI Data]
    ↓ (Store in memory + file)
[Analyze Density] (Choose method: KDE/Clustering/Heatmap)
    ↓ (Get analysis results)
[Visualize on Map] (Layer on Leaflet)
    ↓
[Generate Report] (Save to file)
```

## 📦 Deployment Ready

The system is ready for deployment on:
- Local machine (development)
- Docker container
- Cloud platforms (AWS, Google Cloud, Azure)
- Traditional servers (Nginx + Gunicorn)

See [Technical Guide - Deployment](docs/TECHNICAL_GUIDE.md#deployment) for details.

## 🎓 Learning Path

1. **Beginner**: Read QUICKSTART.md → Run system → Explore UI
2. **Intermediate**: Read README.md → Read User Guide → Try different analyses
3. **Advanced**: Read API docs → Run sample scripts → Modify code
4. **Expert**: Read Technical Guide → Deploy on cloud → Extend features

## 🆘 Getting Help

| Question | Answer |
|----------|--------|
| How do I start? | → [QUICKSTART.md](QUICKSTART.md) |
| How do I use it? | → [User Guide](docs/USER_GUIDE.md) |
| What's the API? | → [API Documentation](docs/API_DOCUMENTATION.md) |
| How does it work? | → [Technical Guide](docs/TECHNICAL_GUIDE.md) |
| I have an error | → Check [Troubleshooting](docs/USER_GUIDE.md#troubleshooting) |
| I want to deploy | → [Deployment Guide](docs/TECHNICAL_GUIDE.md#deployment) |

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: Production Ready
