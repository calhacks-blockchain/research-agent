"""
SAFE Document Generator
Generates customized SAFE (Simple Agreement for Future Equity) documents
using Claude AI and python-docx
"""
import os
import requests
from docx import Document
from datetime import datetime
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_JUSTIFY
from dotenv import load_dotenv

load_dotenv()

def call_claude(prompt: str) -> str:
    """Call Claude API for generating custom legal content"""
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
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=60
        )
        
        if response.status_code == 200:
            return response.json()["content"][0]["text"]
        return f"Claude API error: {response.status_code}"
    except Exception as e:
        return f"Error calling Claude: {str(e)}"


def load_safe_template() -> Document:
    """Load the SAFE template DOCX file"""
    template_path = os.path.join(
        os.path.dirname(__file__), 
        'templates', 
        'safe_template.docx'
    )
    
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"SAFE template not found at {template_path}")
    
    return Document(template_path)


def generate_safe_content(campaign: dict, blockchain_data: dict) -> dict:
    """Generate customized SAFE content using Claude"""
    
    # Prepare team info
    team_info = ""
    if campaign.get('team_members'):
        team_info = "\n".join([
            f"- {member.get('name', 'Unknown')}: {member.get('role', 'N/A')}"
            for member in campaign['team_members']
        ])
    else:
        team_info = "Team information will be provided separately"
    
    # Calculate key financial terms
    sol_raised = float(blockchain_data.get('solRaised', 0)) / 1_000_000_000
    target_sol = float(blockchain_data.get('solTarget', 0)) / 1_000_000_000
    tokens_sold = float(blockchain_data.get('tokensSold', 0))
    
    # Use actual valuation from campaign or calculate from target
    valuation_cap = float(campaign.get('initial_valuation_sol', target_sol * 10))  # 10x of target as default
    equity_percentage = float(campaign.get('equity_offered', 10.0))
    
    sol_to_usd = 195  # Current SOL price approximately
    amount_raised_usd = sol_raised * sol_to_usd
    valuation_cap_usd = valuation_cap * sol_to_usd
    target_usd = target_sol * sol_to_usd
    
    company_name = campaign.get('name', 'Unknown Company')
    description = campaign.get('elevator_pitch') or campaign.get('description', 'Technology company')
    
    # Calculate approximate number of token holders (tokens sold / average purchase)
    avg_purchase = 1000  # Average tokens per holder
    num_holders = max(1, int(tokens_sold / avg_purchase))
    
    prompt = f"""You are preparing a SAFE (Simple Agreement for Future Equity) document for a company that completed a successful fundraising campaign through blockchain tokens.

COMPANY DETAILS:
Company Name: {company_name}
Description: {description}
Industry: Technology / Blockchain
Website: {campaign.get('website_url', 'Not provided')}

TEAM MEMBERS:
{team_info}

FUNDRAISING SUCCESS:
- Target Amount: ${target_usd:,.2f} USD ({target_sol:.2f} SOL)
- Amount Raised: ${amount_raised_usd:,.2f} USD ({sol_raised:.2f} SOL) ✅ GOAL REACHED
- Funding Success Rate: {(sol_raised/target_sol*100):.1f}%
- Number of Token Holders: ~{num_holders} investors
- Tokens Distributed: {tokens_sold:,.0f}

EQUITY TERMS:
- Valuation Cap: ${valuation_cap_usd:,.2f} USD
- Equity to Token Holders: {equity_percentage}%
- Investment Per Holder: ~${amount_raised_usd/num_holders:,.2f} average

Your task: Generate the specific values needed for the SAFE document fields. Be professional and accurate.

Respond with ONLY these lines (no extra text, no explanations):

COMPANY_LEGAL_NAME: {company_name}, Inc.
INVESTOR_NAME: TOKEN HOLDERS (representing {num_holders} blockchain investors)
PURCHASE_AMOUNT: ${amount_raised_usd:,.2f}
COMPANY_STATE: Delaware
DATE: {datetime.now().strftime('%B %d, %Y')}

Important: Keep it exactly in this format. This will be parsed automatically."""

    response = call_claude(prompt)
    print(f"📝 Claude response:\n{response}")
    
    # Parse Claude's response - try to extract values
    company_legal_name = company_name
    investor_name = "TOKEN HOLDERS"
    company_state = "Delaware"
    
    # Try to parse the response
    if response and "COMPANY_LEGAL_NAME:" in response:
        try:
            for line in response.split('\n'):
                line = line.strip()
                if line.startswith('COMPANY_LEGAL_NAME:'):
                    company_legal_name = line.split(':', 1)[1].strip()
                elif line.startswith('INVESTOR_NAME:'):
                    investor_name = line.split(':', 1)[1].strip()
                elif line.startswith('COMPANY_STATE:'):
                    company_state = line.split(':', 1)[1].strip()
        except Exception as e:
            print(f"⚠️  Warning: Could not parse Claude response: {e}")
    
    # Ensure company name ends with Inc.
    if not (company_legal_name.endswith("Inc.") or company_legal_name.endswith("Inc")):
        company_legal_name = f"{company_legal_name}, Inc."
    
    return {
        "company_full_name": company_legal_name,
        "company_name": company_name,
        "investment_amount": f"${amount_raised_usd:,.2f}",
        "valuation_cap": f"${valuation_cap_usd:,.2f}",
        "equity_percentage": f"{equity_percentage}%",
        "date": datetime.now().strftime('%B %d, %Y'),
        "investor_name": investor_name,
        "purchase_amount": f"${amount_raised_usd:,.2f}",
        "company_state": company_state,
        "sol_raised": f"{sol_raised:.4f} SOL",
        "sol_target": f"{target_sol:.4f} SOL",
        "num_holders": num_holders,
        "tokens_sold": f"{tokens_sold:,.0f}",
    }


def populate_safe_document(doc: Document, safe_data: dict, campaign: dict) -> Document:
    """Populate the SAFE template with customized data while maintaining formatting"""
    
    from docx.enum.text import WD_COLOR_INDEX
    
    # Define all possible replacement mappings for SAFE templates
    replacements = {
        # Company variations
        "[Company Name]": safe_data['company_full_name'],
        "[COMPANY NAME]": safe_data['company_full_name'].upper(),
        "[Company]": safe_data['company_full_name'],
        "[company name]": safe_data['company_full_name'],
        "[the Company]": safe_data['company_full_name'],
        "[Company Legal Name]": safe_data['company_full_name'],
        
        # Investor variations
        "[Investor Name]": safe_data['investor_name'],
        "[INVESTOR NAME]": safe_data['investor_name'],
        "[Investor]": safe_data['investor_name'],
        "[investor name]": safe_data['investor_name'],
        "[the Investor]": safe_data['investor_name'],
        
        # Financial terms
        "[Investment Amount]": safe_data['investment_amount'],
        "[Purchase Amount]": safe_data['purchase_amount'],
        "[Valuation Cap]": safe_data['valuation_cap'],
        "[valuation cap]": safe_data['valuation_cap'],
        "[Discount Rate]": "None",  # Standard for valuation cap only
        
        # Date
        "[Date]": safe_data['date'],
        "[date]": safe_data['date'],
        "[Effective Date]": safe_data['date'],
        
        # Other
        "[State]": safe_data['company_state'],
        "[Incorporation State]": safe_data['company_state'],
    }
    
    # Replace in paragraphs with highlighting
    for paragraph in doc.paragraphs:
        for key, value in replacements.items():
            if key in paragraph.text:
                inline = paragraph.runs
                for i in range(len(inline)):
                    if key in inline[i].text:
                        inline[i].text = inline[i].text.replace(key, str(value))
                        # Highlight the replaced text in yellow
                        inline[i].font.highlight_color = WD_COLOR_INDEX.YELLOW
    
    # Replace in tables with highlighting
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for key, value in replacements.items():
                        if key in paragraph.text:
                            for run in paragraph.runs:
                                if key in run.text:
                                    run.text = run.text.replace(key, str(value))
                                    # Highlight the replaced text in yellow
                                    run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    
    return doc


def convert_docx_to_pdf_reportlab(docx_path: str, campaign: dict, safe_data: dict) -> str:
    """Convert DOCX content to PDF using reportlab (simplified version)"""
    
    # Generate PDF filename
    company_name = campaign.get('name', 'Unknown').replace(' ', '_')
    pdf_filename = f"SAFE_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf_path = os.path.join(tempfile.gettempdir(), pdf_filename)
    
    # Create PDF
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    elements = []
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
    
    # Title
    title = Paragraph("<b>SIMPLE AGREEMENT FOR FUTURE EQUITY</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 24))
    
    # Company info
    company_title = Paragraph(f"<b>{safe_data['company_full_name']}</b>", styles['Heading1'])
    elements.append(company_title)
    elements.append(Spacer(1, 12))
    
    # Date
    date_text = Paragraph(f"<i>Date: {safe_data['date']}</i>", styles['Normal'])
    elements.append(date_text)
    elements.append(Spacer(1, 20))
    
    # Key Terms
    elements.append(Paragraph("<b>KEY TERMS</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    
    terms_text = f"""
    <b>Investment Amount:</b> {safe_data['investment_amount']}<br/>
    <b>Valuation Cap:</b> {safe_data['valuation_cap']}<br/>
    <b>Equity Offered:</b> {safe_data['equity_percentage']}<br/>
    <b>Investors:</b> {safe_data['investors_list']}<br/>
    """
    elements.append(Paragraph(terms_text, styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Company Description
    elements.append(Paragraph("<b>COMPANY OVERVIEW</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(safe_data['company_description'], styles['Justify']))
    elements.append(Spacer(1, 20))
    
    # Claude's Analysis
    elements.append(Paragraph("<b>AI-GENERATED ANALYSIS</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    
    # Split Claude's response into paragraphs
    for para in safe_data['claude_analysis'].split('\n\n'):
        if para.strip():
            elements.append(Paragraph(para.strip(), styles['Justify']))
            elements.append(Spacer(1, 12))
    
    elements.append(Spacer(1, 20))
    
    # Standard SAFE Terms (Simplified)
    elements.append(Paragraph("<b>STANDARD SAFE TERMS</b>", styles['Heading2']))
    elements.append(Spacer(1, 12))
    
    standard_terms = """
    This Simple Agreement for Future Equity (SAFE) is entered into between the Company and the Investors listed above.
    The Investors are investing the amounts specified in exchange for the right to certain shares of the Company's capital stock,
    subject to the terms and conditions described herein.
    
    This SAFE is one of the forms available at http://ycombinator.com/documents and the Company and the Investors agree that
    neither one has modified the form, except to fill in blanks and bracketed terms.
    """
    elements.append(Paragraph(standard_terms, styles['Justify']))
    elements.append(Spacer(1, 20))
    
    # Disclaimer
    elements.append(Paragraph("<b>DISCLAIMER</b>", styles['Heading3']))
    elements.append(Spacer(1, 12))
    disclaimer = """
    This document was generated by AI (Fetch.ai agent powered by Anthropic Claude) based on blockchain fundraising data.
    This is a preliminary document for review purposes. Before execution, this agreement should be reviewed by qualified
    legal counsel. This document does not constitute legal advice.
    """
    elements.append(Paragraph(disclaimer, styles['Justify']))
    
    # Build PDF
    doc.build(elements)
    
    print(f"✅ PDF generated: {pdf_filename}")
    return pdf_filename


def generate_safe_document(campaign: dict, blockchain_data: dict, launchpad_address: str) -> str:
    """
    Main function to generate a SAFE document
    
    Args:
        campaign: Campaign data from database
        blockchain_data: Blockchain data (solRaised, tokensSold, etc.)
        launchpad_address: The launchpad public key
        
    Returns:
        DOCX filename (not PDF for now - can be converted later)
    """
    print(f"📄 Generating SAFE document for {campaign.get('name', 'Unknown')}")
    
    try:
        # Step 1: Generate customized content using Claude
        print("🧠 Generating content with Claude...")
        safe_data = generate_safe_content(campaign, blockchain_data)
        
        # Step 2: Load template
        print("📋 Loading SAFE template...")
        doc = load_safe_template()
        
        # Step 3: Populate template
        print("✍️  Populating document...")
        doc = populate_safe_document(doc, safe_data, campaign)
        
        # Step 4: Save the populated DOCX
        # Use launchpad address for consistent filename (so we can find it later)
        company_name = campaign.get('name', 'Unknown').replace(' ', '_').replace('/', '_')
        launchpad_short = launchpad_address[:8] if launchpad_address else 'unknown'
        docx_filename = f"SAFE_{company_name}_{launchpad_short}.docx"
        docx_path = os.path.join(tempfile.gettempdir(), docx_filename)
        
        # Check if file already exists
        if os.path.exists(docx_path):
            print(f"📋 SAFE document already exists: {docx_filename}")
            return docx_filename
        
        doc.save(docx_path)
        print(f"💾 Saved DOCX: {docx_filename}")
        
        print(f"✅ SAFE document generated successfully: {docx_filename}")
        return docx_filename
        
    except Exception as e:
        print(f"❌ Error generating SAFE document: {e}")
        import traceback
        traceback.print_exc()
        raise

