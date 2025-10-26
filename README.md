# Company Research Agent - Fetch.ai Integration

AI-powered company research agent built with Fetch.ai's uAgents framework, Anthropic Claude, and Composio.

## Features

- 🤖 Fetch.ai uAgent registered on Agentverse
- 🧠 Anthropic Claude 3.5 Sonnet for analysis
- 🔍 Social media verification via Composio
- 💬 Interactive chat interface
- 📄 Detailed PDF report generation
- ⚡ REST API for easy integration

## Setup

### 1. Install Dependencies

```bash
cd ai-agent
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Required API keys:
- `ANTHROPIC_API_KEY`: Get from https://console.anthropic.com/
- `AGENTVERSE_API_KEY`: Get from https://agentverse.ai/ (profile settings)
- `COMPOSIO_API_KEY`: Get from https://composio.dev/
- `AGENT_SEED_PHRASE`: Create a unique seed phrase for your agent

### 3. Run the Agent

**Option A: Run FastAPI Server (Recommended for integration)**
```bash
python -m src.server
```

The API will be available at `http://localhost:8001`

**Option B: Run uAgent directly**
```bash
python -m src.agent
```

## API Endpoints

### Conduct Research
```bash
POST /api/research
Content-Type: application/json

{
  "company": {
    "id": "company-123",
    "name": "Example Corp",
    "symbol": "EXMP",
    "description": "...",
    "website": "https://example.com",
    "twitter": "https://twitter.com/example",
    "team": [...],
    "traction": [...]
  },
  "force_refresh": false
}
```

### Chat
```bash
POST /api/chat
Content-Type: application/json

{
  "company_id": "company-123",
  "message": "What are the main risks?"
}
```

### Download PDF Report
```bash
GET /api/report/{company_id}
```

## Agentverse Registration

To register your agent on Agentverse:

1. Go to https://agentverse.ai/agents
2. Click "Launch an Agent"
3. Choose "Chat Protocol using llm" template
4. Enable Chat Protocol
5. Get your API key from profile settings
6. Update `.env` with your credentials

The agent will automatically register when you run it with the correct credentials.

## Architecture

```
┌─────────────┐
│  Frontend   │
│  (Next.js)  │
└──────┬──────┘
       │
       │ HTTP
       │
┌──────▼──────┐
│   FastAPI   │
│   Server    │
└──────┬──────┘
       │
       ├──► Claude Client (Anthropic)
       ├──► Composio Client (Social Media)
       └──► PDF Generator (ReportLab)
```

## Development

### Testing Locally

```bash
# Test health endpoint
curl http://localhost:8001/health

# Test research endpoint
curl -X POST http://localhost:8001/api/research \
  -H "Content-Type: application/json" \
  -d @test_company.json
```

### Logs

Logs are written to console. In production, configure proper logging:

```python
import logging
logging.basicConfig(level=logging.INFO)
```

## Production Deployment

1. Deploy to a cloud provider (AWS, GCP, Railway, etc.)
2. Use environment variables for all secrets
3. Set up proper logging and monitoring
4. Use Redis or database for caching instead of in-memory
5. Add rate limiting and authentication
6. Configure CORS for your production domain

## Hackathon Requirements

✅ Agent registered on Agentverse  
✅ Chat Protocol enabled  
✅ Anthropic Claude as reasoning engine  
✅ Real-world problem solving (due diligence)  
✅ User-friendly integration

## License

MIT

