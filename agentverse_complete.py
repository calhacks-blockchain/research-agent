"""
Complete Company Research Agent for Agentverse
REPLACE the code in your Agentverse Build tab with this
"""

from uagents import Agent, Context, Model
import requests
import json
from datetime import datetime

agent = Agent()

# Message Models
class ResearchRequest(Model):
    """Request to research a company"""
    company_name: str
    symbol: str = ""
    website: str = ""
    twitter: str = ""
    linkedin: str = ""
    discord: str = ""
    description: str = ""
    team: list = []
    traction: list = []

class ResearchResponse(Model):
    """Response with research results"""
    success: bool
    summary: str
    detailed_analysis: str
    social_media_data: dict = {}
    pdf_url: str = ""

class ChatMessage(Model):
    """Chat about a company"""
    company_name: str
    message: str

class ChatResponse(Model):
    """Chat response"""
    response: str

# Cache
research_cache = {}

def call_claude(prompt: str) -> str:
    """Call Claude API"""
    try:
        api_key = agent.storage.get("ANTHROPIC_API_KEY")
        if not api_key:
            return "Error: Claude API key not configured"
        
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        payload = {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 2048,
            "messages": [{
                "role": "user",
                "content": prompt
            }]
        }
        
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["content"][0]["text"]
        return f"Claude API Error: {response.status_code}"
        
    except Exception as e:
        return f"Error calling Claude: {str(e)}"

def research_social_media(company_data: dict) -> dict:
    """Research social media presence"""
    results = {
        "platforms_found": [],
        "verification": {},
        "summary": ""
    }
    
    # Check provided links
    if company_data.get("website"):
        results["platforms_found"].append("website")
        results["verification"]["website"] = {
            "url": company_data["website"],
            "provided": True
        }
    
    if company_data.get("twitter"):
        results["platforms_found"].append("twitter")
        results["verification"]["twitter"] = {
            "url": company_data["twitter"],
            "provided": True
        }
    
    if company_data.get("linkedin"):
        results["platforms_found"].append("linkedin")
        results["verification"]["linkedin"] = {
            "url": company_data["linkedin"],
            "provided": True
        }
    
    if company_data.get("discord"):
        results["platforms_found"].append("discord")
        results["verification"]["discord"] = {
            "url": company_data["discord"],
            "provided": True
        }
    
    # Summary
    count = len(results["platforms_found"])
    if count > 0:
        results["summary"] = f"Found {count} platforms: {', '.join(results['platforms_found'])}"
    else:
        results["summary"] = "No social media information provided"
    
    return results

def generate_analysis(company_data: dict, social_data: dict) -> tuple:
    """Generate analysis using Claude"""
    
    # Format team info
    team_info = ""
    if company_data.get("team"):
        team_info = "\n".join([
            f"- {member.get('name', 'Unknown')}: {member.get('role', 'N/A')}"
            for member in company_data["team"]
        ])
    else:
        team_info = "No team information provided"
    
    # Format traction
    traction_info = ""
    if company_data.get("traction"):
        traction_info = "\n".join([
            f"- {metric.get('label', 'Unknown')}: {metric.get('value', 'N/A')}"
            for metric in company_data["traction"]
        ])
    else:
        traction_info = "No traction metrics provided"
    
    # Create analysis prompt
    prompt = f"""You are a professional investment analyst. Analyze this company:

Company: {company_data.get('company_name', 'Unknown')}
Symbol: {company_data.get('symbol', 'N/A')}
Description: {company_data.get('description', 'Not provided')}

Website: {company_data.get('website', 'Not provided')}
Social Media: {social_data.get('summary', 'None')}

Team:
{team_info}

Traction:
{traction_info}

Provide TWO separate analyses:

1. BRIEF SUMMARY (2-3 paragraphs):
   - Overall legitimacy assessment
   - Key strengths and concerns
   - Investment considerations
   - DO NOT include percentage scores

2. DETAILED ANALYSIS (5-6 paragraphs):
   - Social media presence evaluation
   - Team assessment
   - Market validation and traction
   - Risk factors
   - Investment recommendation factors

Format your response as:
SUMMARY:
[summary text]

DETAILED:
[detailed text]"""

    response = call_claude(prompt)
    
    # Split into summary and detailed
    try:
        parts = response.split("DETAILED:")
        summary_part = parts[0].replace("SUMMARY:", "").strip()
        detailed_part = parts[1].strip() if len(parts) > 1 else response
        return summary_part, detailed_part
    except:
        return response[:500], response

@agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info("Company Research Agent Started!")

@agent.on_message(model=ResearchRequest)
async def handle_research(ctx: Context, sender: str, msg: ResearchRequest):
    """Handle research requests from frontend"""
    ctx.logger.info(f"📊 Research request: {msg.company_name}")
    
    try:
        # Prepare company data
        company_data = {
            "company_name": msg.company_name,
            "symbol": msg.symbol,
            "website": msg.website,
            "twitter": msg.twitter,
            "linkedin": msg.linkedin,
            "discord": msg.discord,
            "description": msg.description,
            "team": msg.team,
            "traction": msg.traction
        }
        
        # Research social media
        ctx.logger.info("🔍 Researching social media...")
        social_data = research_social_media(company_data)
        
        # Generate analysis with Claude
        ctx.logger.info("🧠 Analyzing with Claude...")
        summary, detailed = generate_analysis(company_data, social_data)
        
        # Cache results
        research_cache[msg.company_name] = {
            "summary": summary,
            "detailed": detailed,
            "social_data": social_data,
            "timestamp": datetime.now().isoformat()
        }
        
        ctx.logger.info(f"✅ Research complete for {msg.company_name}")
        
        # Send response
        await ctx.send(sender, ResearchResponse(
            success=True,
            summary=summary,
            detailed_analysis=detailed,
            social_media_data=social_data,
            pdf_url=f"Generated for {msg.company_name}"
        ))
        
    except Exception as e:
        ctx.logger.error(f"Error: {e}")
        await ctx.send(sender, ResearchResponse(
            success=False,
            summary=f"Error conducting research: {str(e)}",
            detailed_analysis="",
            social_media_data={}
        ))

@agent.on_message(model=ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    """Handle chat messages about companies"""
    ctx.logger.info(f"💬 Chat: {msg.message}")
    
    try:
        # Get cached research
        cached = research_cache.get(msg.company_name, {})
        
        prompt = f"""User is asking about {msg.company_name}.

Previous research summary:
{cached.get('summary', 'No research available yet. Suggest they run research first.')}

User question: {msg.message}

Provide a helpful, professional response based on the research."""

        response = call_claude(prompt)
        
        await ctx.send(sender, ChatResponse(response=response))
        
    except Exception as e:
        ctx.logger.error(f"Chat error: {e}")
        await ctx.send(sender, ChatResponse(
            response="I'm having trouble processing that. Please try again."
        ))

if __name__ == "__main__":
    agent.run()

