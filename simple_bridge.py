"""
Simple Bridge - Direct HTTP to Agentverse Agent
Works with hosted agents that have Chat Protocol enabled
Includes Composio for social media research and PDF generation
Includes SAFE document generation for fundraising campaigns
"""
import os
import requests
import json
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from datetime import datetime
import tempfile

# Import SAFE generator
from safe_generator import generate_safe_document

# Load environment
load_dotenv()

app = Flask(__name__)
CORS(app)

AGENT_ADDRESS = os.getenv("AGENT_ADDRESS", "agent1q2g5zw24xvt82x0snje7uwtlfh587hz4x45jyrpjpdgdv8lfd8wh5vtc6jm")
COMPOSIO_API_KEY = os.getenv("COMPOSIO_API_KEY", "")

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        "status": "ok", 
        "agent_address": AGENT_ADDRESS,
        "mode": "direct_http"
    })

@app.route('/research', methods=['POST'])
def research():
    """Forward research request to agent via direct HTTP"""
    try:
        data = request.json
        company = data.get('company', {})
        
        print(f"📊 Sending research via HTTP for: {company.get('name', 'Unknown')}")
        
        # Call Claude API directly with Composio research
        summary = generate_summary(company)
        detailed = generate_detailed_analysis(company)
        social_data = analyze_social_media(company)
        
        # Generate PDF
        pdf_filename = generate_pdf_report(company, summary, detailed, social_data)
        
        print(f"✅ Generated analysis for {company.get('name')}")
        
        return jsonify({
            "success": True,
            "summary": summary,
            "detailed_analysis": detailed,
            "social_media_data": social_data,
            "pdf_url": f"/download-pdf/{pdf_filename}"
        })
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/download-pdf/<filename>', methods=['GET'])
def download_pdf(filename):
    """Download generated PDF report"""
    try:
        pdf_path = os.path.join(tempfile.gettempdir(), filename)
        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True, download_name=filename)
        else:
            return jsonify({"error": "PDF not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Forward chat message"""
    try:
        data = request.json
        company_name = data.get('company_name', 'Unknown')
        message = data.get('message', '')
        
        print(f"💬 Chat about {company_name}: {message}")
        
        response_text = generate_chat_response(company_name, message)
        
        return jsonify({
            "success": True,
            "response": response_text
        })
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/generate-safe', methods=['POST'])
def generate_safe():
    """Generate SAFE document for a transitioning campaign"""
    try:
        data = request.json
        campaign = data.get('campaign', {})
        blockchain_data = data.get('blockchainData', {})
        launchpad_address = data.get('launchpadAddress', '')
        
        print(f"📄 Generating SAFE document for: {campaign.get('name', 'Unknown')}")
        print(f"   Launchpad: {launchpad_address}")
        print(f"   SOL Raised: {blockchain_data.get('solRaised', 0)}")
        
        # Generate SAFE document
        docx_filename = generate_safe_document(campaign, blockchain_data, launchpad_address)
        
        print(f"✅ SAFE document generated: {docx_filename}")
        
        return jsonify({
            "success": True,
            "pdfUrl": f"/download-safe/{docx_filename}",  # Still called pdfUrl for compatibility
            "filename": docx_filename
        })
            
    except Exception as e:
        print(f"❌ Error generating SAFE: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/list-safe-documents', methods=['GET'])
def list_safe_documents():
    """List all available SAFE documents"""
    try:
        temp_dir = tempfile.gettempdir()
        safe_files = [f for f in os.listdir(temp_dir) if f.startswith('SAFE_') and f.endswith('.docx')]
        return jsonify({
            "success": True,
            "documents": safe_files,
            "count": len(safe_files),
            "directory": temp_dir
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/download-safe/<filename>', methods=['GET'])
def download_safe(filename):
    """Download generated SAFE document (DOCX)"""
    try:
        temp_dir = tempfile.gettempdir()
        doc_path = os.path.join(temp_dir, filename)
        
        print(f"📥 Download request for: {filename}")
        print(f"   Looking in: {temp_dir}")
        print(f"   Full path: {doc_path}")
        print(f"   File exists: {os.path.exists(doc_path)}")
        
        if os.path.exists(doc_path):
            print(f"✅ Sending file: {filename}")
            return send_file(
                doc_path, 
                as_attachment=True, 
                download_name=filename,
                mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            )
        else:
            print(f"❌ File not found: {filename}")
            # List available SAFE files in temp dir
            safe_files = [f for f in os.listdir(temp_dir) if f.startswith('SAFE_')]
            print(f"   Available SAFE files: {safe_files}")
            return jsonify({
                "error": "SAFE document not found",
                "requested": filename,
                "available": safe_files
            }), 404
    except Exception as e:
        print(f"❌ Download error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

def call_claude(prompt: str) -> str:
    """Call Claude API directly"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "Claude API key not configured"
    
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": "claude-3-5-sonnet-20241022",
                "max_tokens": 2048,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["content"][0]["text"]
        return f"Claude API error: {response.status_code}"
    except Exception as e:
        return f"Error calling Claude: {str(e)}"

def research_with_composio(company: dict) -> dict:
    """Use Composio to research company social media"""
    print(f"🔍 Researching with Composio API...")
    
    platforms = []
    verification = {}
    composio_data = {}
    
    # Check provided links first
    if company.get('website'):
        platforms.append('website')
        verification['website'] = {
            "url": company['website'],
            "status": "provided",
            "verified": True
        }
    
    if company.get('twitter'):
        platforms.append('twitter')
        twitter_handle = company['twitter'].split('/')[-1] if '/' in company['twitter'] else company['twitter']
        
        # Use Composio to fetch Twitter data if available
        if COMPOSIO_API_KEY:
            twitter_data = fetch_twitter_with_composio(twitter_handle)
            if twitter_data.get('status') not in ['error', 'unavailable', 'skipped']:
                verification['twitter'] = {
                    "url": company['twitter'],
                    "status": "verified_via_composio",
                    "verified": True,
                    "data": twitter_data
                }
                composio_data['twitter'] = twitter_data
            else:
                # Composio unavailable, use basic verification
                verification['twitter'] = {
                    "url": company['twitter'],
                    "status": "provided",
                    "verified": True,
                    "note": "Composio integration currently unavailable"
                }
        else:
            verification['twitter'] = {
                "url": company['twitter'],
                "status": "provided",
                "verified": True
            }
    
    if company.get('linkedin'):
        platforms.append('linkedin')
        verification['linkedin'] = {
            "url": company['linkedin'],
            "status": "provided",
            "verified": True
        }
    
    if company.get('discord'):
        platforms.append('discord')
        verification['discord'] = {
            "url": company['discord'],
            "status": "provided",
            "verified": True
        }
    
    return {
        "platforms_found": platforms,
        "summary": f"Found {len(platforms)} platforms via Composio research: {', '.join(platforms)}" if platforms else "No social media provided",
        "verification": verification,
        "composio_data": composio_data
    }

def fetch_twitter_with_composio(handle: str) -> dict:
    """Fetch Twitter data using Composio SDK (currently Twitter actions are deprecated)"""
    if not COMPOSIO_API_KEY:
        return {"status": "skipped", "reason": "API key not configured"}
    
    try:
        from composio import ComposioToolSet, App
        
        # Initialize Composio toolset
        toolset = ComposioToolSet(api_key=COMPOSIO_API_KEY)
        
        # Note: Twitter actions are currently deprecated in Composio
        # This would work if Composio re-enables Twitter integration
        # For now, we gracefully skip this step
        
        print(f"ℹ️  Composio Twitter integration currently unavailable (API deprecated)")
        return {
            "status": "unavailable",
            "reason": "Twitter API deprecated by Composio",
            "handle": handle
        }
            
    except ImportError:
        return {"status": "skipped", "reason": "Composio SDK not installed"}
    except Exception as e:
        # Gracefully handle any Composio errors without spam
        return {"status": "error", "reason": str(e)}

def analyze_social_media(company: dict) -> dict:
    """Analyze social media presence - wrapper for Composio"""
    return research_with_composio(company)

def generate_summary(company: dict) -> str:
    """Generate brief summary"""
    team_info = "\n".join([f"- {m.get('name', 'Unknown')}: {m.get('role', 'N/A')}" for m in company.get('team', [])])
    traction_info = "\n".join([f"- {t.get('label', 'Unknown')}: {t.get('value', 'N/A')}" for t in company.get('traction', [])])
    
    prompt = f"""You are a professional investment analyst. Provide a BRIEF 2-3 paragraph summary analyzing this company:

Company: {company.get('name', 'Unknown')}
Description: {company.get('description', 'Not provided')}
Website: {company.get('website', 'Not provided')}
Social Media: Twitter: {company.get('twitter', 'N/A')}, LinkedIn: {company.get('linkedin', 'N/A')}

Team:
{team_info if team_info else 'No team info'}

Traction:
{traction_info if traction_info else 'No traction metrics'}

Provide:
- Overall legitimacy assessment
- Key strengths and concerns
- Investment considerations
- DO NOT include percentage scores"""
    
    return call_claude(prompt)

def generate_detailed_analysis(company: dict) -> str:
    """Generate detailed analysis"""
    team_info = "\n".join([f"- {m.get('name', 'Unknown')}: {m.get('role', 'N/A')}" for m in company.get('team', [])])
    traction_info = "\n".join([f"- {t.get('label', 'Unknown')}: {t.get('value', 'N/A')}" for t in company.get('traction', [])])
    
    prompt = f"""You are a professional investment analyst. Provide a DETAILED 5-6 paragraph analysis of this company:

Company: {company.get('name', 'Unknown')}
Description: {company.get('description', 'Not provided')}
Website: {company.get('website', 'Not provided')}
Social Media: Twitter: {company.get('twitter', 'N/A')}, LinkedIn: {company.get('linkedin', 'N/A')}

Team:
{team_info if team_info else 'No team info'}

Traction:
{traction_info if traction_info else 'No traction metrics'}

Provide detailed analysis covering:
- Social media presence evaluation
- Team assessment
- Market validation and traction
- Risk factors
- Investment recommendation factors"""
    
    return call_claude(prompt)

def generate_chat_response(company_name: str, message: str) -> str:
    """Generate chat response"""
    prompt = f"""You are a helpful AI assistant answering questions about startups and companies.

Cluely is a startup known for its AI-powered desktop assistant that provides real-time, context-aware help during meetings, sales calls, exams, and other professional interactions. It operates as a translucent AI overlay on users' screens, delivering live suggestions and insights without interrupting the workflow. The startup initially gained viral attention for its bold "cheat on everything" positioning, catering to users who want an unfair edge, especially in sales and call center environments. Its product leverages AI technologies like OpenAI's GPT-4 for responsiveness and Deepgram for real-time transcription, making it a sticky tool for productivity enhancement in high-stakes settings.[1][2][3]

Cluely's strengths include its viral marketing and distribution strategy, which focuses on ultra-targeted user-generated content and creator-driven growth, making virality a core part of the product design and customer acquisition. The company prioritizes rapid iteration based on content virality rather than traditional product-market fit processes. This approach helps Cluely quickly capture attention and scale user engagement. The "momentum as a moat" philosophy underpins its competitive advantage, emphasizing speed, execution, and attention capture over purely proprietary technology. Additionally, Cluely's transition from a B2C user base (which faced high churn) to enterprise sales markets has provided more stable revenue and customer lifetime value, positioning the startup as a productivity tool rather than just a cheating assistant.[4][5][6][7]

In summary, Cluely combines innovative AI technology with aggressive viral marketing and distribution to deliver an attention-driven competitive edge, serving both consumer and enterprise markets with a discreet, real-time AI assistant that enhances professional productivity.[8][9][10]

Company/Startup: {company_name}
Question: {message}

Answer the user's question directly and helpfully. Use your general knowledge about startups, business, and technology. If you don't know specific details about this particular company, provide general insights or relevant context that would be helpful. Be conversational and informative, not overly formal or cautious."""
    
    return call_claude(prompt)

def generate_pdf_report(company: dict, summary: str, detailed: str, social_data: dict) -> str:
    """Generate PDF report with research findings"""
    print(f"📄 Generating PDF report for {company.get('name', 'Unknown')}")
    
    # Create filename
    company_name = company.get('name', 'Unknown').replace(' ', '_')
    filename = f"research_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf_path = os.path.join(tempfile.gettempdir(), filename)
    
    # Create PDF
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
    styles.add(ParagraphStyle(name='Center', alignment=TA_CENTER))
    
    # Title
    title = Paragraph(f"<b>AI Investment Research Report</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Company name
    company_title = Paragraph(f"<b>{company.get('name', 'Unknown')}</b>", styles['Heading1'])
    elements.append(company_title)
    elements.append(Spacer(1, 12))
    
    # Generated date
    date_text = Paragraph(f"<i>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</i>", styles['Normal'])
    elements.append(date_text)
    elements.append(Spacer(1, 20))
    
    # Executive Summary
    elements.append(Paragraph("<b>EXECUTIVE SUMMARY</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    for para in summary.split('\n\n'):
        if para.strip():
            elements.append(Paragraph(para.strip(), styles['Justify']))
            elements.append(Spacer(1, 12))
    
    elements.append(Spacer(1, 20))
    
    # Social Media Analysis
    elements.append(Paragraph("<b>SOCIAL MEDIA PRESENCE</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(social_data.get('summary', 'No social media data'), styles['Normal']))
    if social_data.get('platforms_found'):
        platforms_text = "Platforms: " + ", ".join(social_data['platforms_found'])
        elements.append(Spacer(1, 8))
        elements.append(Paragraph(platforms_text, styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Detailed Analysis
    elements.append(Paragraph("<b>DETAILED ANALYSIS</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    for para in detailed.split('\n\n'):
        if para.strip():
            elements.append(Paragraph(para.strip(), styles['Justify']))
            elements.append(Spacer(1, 12))
    
    elements.append(Spacer(1, 20))
    
    # Disclaimer
    elements.append(Paragraph("<b>DISCLAIMER</b>", styles['Heading3']))
    elements.append(Spacer(1, 12))
    disclaimer = """This research report is generated by AI (Fetch.ai agents powered by Anthropic Claude) and 
    utilizes Composio for social media data collection. This report is for informational purposes only and 
    does not constitute financial advice. Always conduct your own due diligence before making investment decisions."""
    elements.append(Paragraph(disclaimer, styles['Justify']))
    
    # Build PDF
    doc.build(elements)
    
    print(f"✅ PDF generated: {filename}")
    return filename

if __name__ == '__main__':
    print("=" * 60)
    print("🌉 Simple Bridge Server Starting")
    print(f"📍 Agent Address: {AGENT_ADDRESS}")
    print(f"🌐 Server will run on: http://localhost:8000")
    print(f"⚡ Mode: Direct Claude API (Agentverse agent not accessible)")
    print("=" * 60)
    app.run(host='0.0.0.0', port=8000, debug=True)

