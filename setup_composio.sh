#!/bin/bash

echo "🔧 Setting up Composio-compatible environment..."
echo ""

cd /Users/omarlahloumimi/calhacks-peterpan/ai-agent

# Activate venv
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ venv not found!"
    exit 1
fi

# Remove uagents (conflicts with Composio)
echo "Removing uagents (conflicts with Composio pydantic version)..."
pip uninstall uagents -y

# Reinstall everything from requirements.txt
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Now add your Composio API key to .env:"
echo "  COMPOSIO_API_KEY=your_key_here"
echo ""
echo "Get your key from: https://app.composio.dev/settings"
echo ""
echo "Then run: python3 simple_bridge.py"

