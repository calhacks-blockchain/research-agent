#!/bin/bash

# Setup script to create .env file

echo "=================================================="
echo "🔧 Fetch.ai Agent Bridge Setup"
echo "=================================================="
echo ""

# Check if .env already exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists!"
    read -p "Do you want to overwrite it? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 0
    fi
fi

# Prompt for agent address
echo "📋 Please enter your Agentverse agent address:"
echo "   (Get it from: https://agentverse.ai → My Agents → Click your agent)"
echo ""
read -p "Agent Address: " AGENT_ADDRESS

# Validate it starts with agent1
if [[ ! $AGENT_ADDRESS =~ ^agent1 ]]; then
    echo "❌ Error: Agent address should start with 'agent1'"
    exit 1
fi

# Create .env file
cat > .env << EOF
# Agentverse Agent Configuration
# Generated on $(date)

# Your agent's address from Agentverse
AGENT_ADDRESS=$AGENT_ADDRESS

# Anthropic API Key (optional, only if testing locally)
ANTHROPIC_API_KEY=
EOF

echo ""
echo "✅ .env file created successfully!"
echo ""
echo "📝 You can edit it anytime: nano .env"
echo ""
echo "Next steps:"
echo "  1. ./start_bridge.sh    # Start the bridge"
echo "  2. cd ../frontend && npm run dev   # Start frontend"
echo ""

