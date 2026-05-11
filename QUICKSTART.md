# Quick Start in 5 Minutes

## 🚀 Installation

### Step 1: Setup Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Start Server

```bash
python app.py
```

You'll see:
```
* Running on http://0.0.0.0:5000
```

### Step 3: Open Web Interface

Open `frontend/index.html` in your web browser (or serve with HTTP server)

---

## 📊 Using the System

### Complete Analysis in 5 Steps

1. **Check Health**
   - Click "Check System Health" button
   - Should show ✓ System is healthy

2. **Fetch POI Data**
   - Select POI types (Amenity, Shop, Office)
   - Click "Fetch POI Data"
   - Wait 10-30 seconds
   - See: "✓ Fetched 250+ POIs"

3. **Analyze Density**
   - Select method: KDE, Clustering, or Heatmap
   - Click "Analyze Density"
   - Review results in popup

4. **Generate Map**
   - Click "Create Interactive Map"
   - Map saved to `outputs/maps/nha_trang_analysis.html`

5. **Generate Report**
   - Click "Download Report"
   - Report saved to `reports/analysis_report_*.txt`

---

## 📁 Important Files

```
chuyendetotnghiep1/
├── backend/
│   ├── app.py                 ← Start this
│   ├── requirements.txt
│   └── services/
│       ├── osm_data.py       ← Fetch POI data
│       ├── analysis.py       ← Analyze density
│       └── visualization.py  ← Create maps
├── frontend/
│   └── index.html            ← Open in browser
├── data/
│   └── processed/            ← Analysis results
├── outputs/
│   └── maps/                 ← Generated maps
├── reports/                  ← Generated reports
└── README.md                 ← Full documentation
```

---

## 🔧 Troubleshooting

**"System is unhealthy"**
- Backend server not running
- Solution: Run `python app.py` in backend folder

**"Network error"**
- Can't reach OpenStreetMap
- Solution: Check internet connection, try again later

**"No POIs found"**
- Overpass API busy
- Solution: Try again in a few minutes

---

## 📚 Full Documentation

- **User Guide**: `docs/USER_GUIDE.md`
- **API Docs**: `docs/API_DOCUMENTATION.md`
- **Tech Guide**: `docs/TECHNICAL_GUIDE.md`
- **Main README**: `README.md`

---

## 💡 Sample Scripts

Learn from examples:

```bash
# Extract some POI data
python backend/sample_scripts/extract_pois.py

# Run analysis
python backend/sample_scripts/analyze_density.py

# Find store locations
python backend/sample_scripts/find_locations.py
```

---

## 🎯 Next Steps

1. ✅ Complete the 5-step analysis
2. ✅ Explore different analysis methods
3. ✅ Try sample scripts
4. ✅ Read full documentation
5. ✅ Customize for your needs

---

**Stuck?** 
- Check `README.md` for full setup
- Review `docs/USER_GUIDE.md` for detailed help
- Check browser console (F12) for errors

**Happy analyzing!** 🎉
