# Quick Start Guide - AI Agent

Get the Fetch.ai Company Research Agent running in 5 minutes!

## Prerequisites

- Python 3.11 or higher
- API keys (see below)

## Step 1: Get API Keys (2 minutes)

1. **Anthropic Claude** (Required):
   - Visit: https://console.anthropic.com/
   - Sign up and create an API key
   - Free tier available

2. **Agentverse** (Required for registration):
   - Visit: https://agentverse.ai/
   - Sign in and go to profile settings
   - Copy your API key

3. **Composio** (Optional):
   - Visit: https://composio.dev/
   - Sign up for enhanced social media search
   - Can skip if just testing

## Step 2: Configure (1 minute)

```bash
cd ai-agent
cp .env.example .env
```

Edit `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-xxxxx
AGENTVERSE_API_KEY=xxxxx
COMPOSIO_API_KEY=xxxxx  # Optional
AGENT_SEED_PHRASE=my-unique-seed-phrase-12345
```

## Step 3: Run (2 minutes)

**Option A: Quick Start Script**
```bash
chmod +x start.sh
./start.sh
```

**Option B: Manual**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m src.server
```

**Option C: Docker**
```bash
docker-compose up
```

## Step 4: Test

Open another terminal:
```bash
curl http://localhost:8001/health
```

You should see: `{"status": "healthy"}`

## Step 5: Integrate with Frontend

1. Make sure the agent is running on port 8001
2. Start your frontend: `cd ../frontend && npm run dev`
3. Navigate to any coin page
4. Click "AI Research" tab
5. Watch the magic happen! ✨

## Troubleshooting

**"ANTHROPIC_API_KEY not found"**
- Check `.env` file exists in `ai-agent/` directory
- Verify the key is correct (starts with `sk-ant-`)

**Port already in use**
- Change in `.env`: `AGENT_PORT=8002`
- Update frontend: `AI_AGENT_URL=http://localhost:8002`

**Can't install dependencies**
- Make sure Python 3.11+ is installed: `python --version`
- Try: `pip install --upgrade pip`

## Next Steps

1. ✅ Test with sample company: 
   ```bash
   curl -X POST http://localhost:8001/api/research \
     -H "Content-Type: application/json" \
     -d @test_company.json
   ```

2. ✅ Register on Agentverse (see `INTEGRATION_GUIDE.md`)

3. ✅ Customize analysis prompts in `src/claude_client.py`

## Need Help?

- Full guide: `../INTEGRATION_GUIDE.md`
- Agent docs: `README.md`
- API docs: http://localhost:8001/docs (when running)

Happy hacking! 🚀

