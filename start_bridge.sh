#!/bin/bash

# Frontend Bridge Startup Script
# This runs the Flask server that connects your frontend to the Agentverse agent

echo "=================================================="
echo "🌉 Starting Frontend Bridge Server"
echo "=================================================="
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env with:"
    echo "  AGENT_ADDRESS=your_agent_address"
    echo "  ANTHROPIC_API_KEY=your_api_key"
    exit 1
fi

# Activate virtual environment
if [ -d "venv" ]; then
    echo "✅ Activating virtual environment..."
    source venv/bin/activate
else
    echo "❌ Error: venv not found! Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if requirements are installed
echo "✅ Checking dependencies..."
python3 -c "import flask; import uagents; from flask_cors import CORS" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Dependencies missing! Installing..."
    pip install -r requirements.txt
fi

echo ""
echo "✅ Starting bridge on http://localhost:8000"
echo "📡 Frontend should connect to this URL"
echo "🔗 Agent communication via uAgents library"
echo ""
echo "Press Ctrl+C to stop"
echo "=================================================="
echo ""

# Run the bridge
python3 frontend_bridge.py

