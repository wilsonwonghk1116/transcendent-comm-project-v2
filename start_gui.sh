#!/bin/bash

# Transcendent Communication Protocol GUI Launcher
echo "🌟 Starting Transcendent Communication Protocol GUI..."
echo "=================================================="

# Kill any existing Streamlit processes
echo "🛑 Stopping any existing processes..."
pkill -f streamlit 2>/dev/null || true
sleep 2

# Change to project directory
cd /home/w1/Project/DAO/transcendent-comm-project

# Start the GUI
echo "🚀 Launching GUI on http://localhost:8501"
echo "📱 Open your browser and navigate to the URL above"
echo "🛑 Press Ctrl+C to stop the GUI"
echo ""

streamlit run app/gui_app.py --server.headless true --server.port 8501 --server.address 0.0.0.0
