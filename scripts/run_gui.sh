#!/bin/bash

# Transcendent Communication Protocol GUI Launcher
# This script launches the Streamlit GUI application

echo "🌟 Starting Transcendent Communication Protocol GUI..."
echo "=================================================="

# Change to project directory
cd /home/w1/Project/DAO/transcendent-comm-project

# Check if Streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing..."
    pip install streamlit
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
python3 -c "import matplotlib, pandas, numpy" 2>/dev/null || {
    echo "📦 Installing required packages..."
    pip install matplotlib pandas numpy
}

# Launch the GUI
echo "🚀 Launching GUI on http://localhost:8501"
echo "📱 Open your browser and navigate to the URL above"
echo "🛑 Press Ctrl+C to stop the GUI"
echo ""

streamlit run app/gui_app.py --server.headless true --server.port 8501 --server.address 0.0.0.0
