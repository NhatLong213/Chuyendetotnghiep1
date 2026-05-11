#!/bin/bash
# Quick Start Script for TOPZONE Demand Analysis System
# Windows PowerShell version

echo "=========================================="
echo "TOPZONE Demand Analysis System"
echo "Quick Start Setup"
echo "=========================================="
echo ""

# Navigate to backend
cd backend

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed"
    exit 1
fi

echo "✅ Python detected"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🚀 Activating virtual environment..."
source venv/Scripts/activate

# Install dependencies
echo "⬇️  Installing Python packages..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p outputs/maps
mkdir -p reports
mkdir -p data/processed

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Start Flask server: python app.py"
echo "2. Open browser: frontend/index.html"
echo ""
