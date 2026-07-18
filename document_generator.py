import io
import docx
from docx.shared import Inches, Pt, RGBColor
from datetime import datetime

def generate_financial_report(guru_name, advice_text, expenses, budget_limit=50000):
    doc = docx.Document()
    
    # Set Margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Styles Setup
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Arial'
    font.size = Pt(11)
    
    # Colors
    NAVY = RGBColor(16, 44, 87)
    CHARCOAL = RGBColor(51, 51, 51)
    TEAL = RGBColor(0, 128, 128)
    
    # Title
    title = doc.add_paragraph()
    title_run = title.add_run("WEALTHGURU FINANCIAL PLAN")
    title_run.bold = True
    title_run.font.size = Pt(22)
    title_run.font.color.rgb = NAVY
    title.alignment = 1 # Center
    
    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle_run = subtitle.add_run(f"Personalized Wealth Report • Guru Advisor: {guru_name}\nGenerated on: {datetime.now().strftime('%d %B, %Y')}")
    subtitle_run.italic = True
    subtitle_run.font.size = Pt(11)
    subtitle.alignment = 1 # Center
    
    doc.add_paragraph().paragraph_format.space_after = Pt(20)
    
    # Section 1: Executive Summary
    h1 = doc.add_paragraph()
    h1_run = h1.add_run("1. Executive Summary")
    h1_run.bold = True
    h1_run.font.size = Pt(14)
    h1_run.font.color.rgb = NAVY
    
    summary = doc.add_paragraph(
        f"This wealth report compiles your financial spending patterns and contrasts them against the wealth-building philosophy of "
        f"{guru_name}. The personalized advice below targets optimization of monthly expenses, investments in the Indian market "
        f"(SIPs, Mutual Funds), and long-term tax planning."
    )
    
    # Section 2: Expense Analytics
    h2 = doc.add_paragraph()
    h2_run = h2.add_run("2. Expense Analytics Summary")
    h2_run.bold = True
    h2_run.font.size = Pt(14)
    h2_run.font.color.rgb = NAVY
    
    # Calculate Stats
    total_spent = sum(item['amount'] for item in expenses)
    count = len(expenses)
    
    categories = {}
    for item in expenses:
        cat = item['category']
        categories[cat] = categories.get(cat, 0.0) + item['amount']
        
    doc.add_paragraph(
        f"Based on the processed logs (comprising {count} ledger entries), your total tracked expenditure is "
        f"₹{total_spent:,.2f}. Below is the category-wise distribution of your spending:"
    )
    
    # Create Table
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Light Shading Accent 1'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Category'
    hdr_cells[1].text = 'Total Spent (₹)'
    hdr_cells[2].text = 'Percentage (%)'
    
    # Bold the headers
    for cell in hdr_cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = NAVY
                
    for cat_name, amt in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        row_cells = table.add_row().cells
        row_cells[0].text = str(cat_name)
        row_cells[1].text = f"₹{amt:,.2f}"
        pct = (amt / total_spent * 100) if total_spent > 0 else 0
        row_cells[2].text = f"{pct:.1f}%"
        
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # Section 3: Personalized Advice from Guru
    h3 = doc.add_paragraph()
    h3_run = h3.add_run(f"3. Personalized Guidance ({guru_name})")
    h3_run.bold = True
    h3_run.font.size = Pt(14)
    h3_run.font.color.rgb = NAVY
    
    # Splitting response advice text into paragraphs to add cleanly
    paragraphs = advice_text.split('\n\n')
    for p_text in paragraphs:
        if p_text.strip():
            # Format bullets or headers if Gemini returned markdown style
            p_text_clean = p_text.replace("**", "").replace("*", "").strip()
            if p_text.startswith("- ") or p_text.startswith("* "):
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(p_text_clean[2:])
            else:
                p = doc.add_paragraph(p_text_clean)
                
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # Section 4: Indian Financial Strategy & Actions
    h4 = doc.add_paragraph()
    h4_run = h4.add_run("4. Indian Context Action Items")
    h4_run.bold = True
    h4_run.font.size = Pt(14)
    h4_run.font.color.rgb = NAVY
    
    # Add standardized actions based on general guru matches
    doc.add_paragraph("Based on standard guidelines, we recommend executing the following checklist:")
    
    if guru_name == "Dave Ramsey":
        actions = [
            "Set up an Emergency Fund of ₹80,000 immediately in a liquid savings account.",
            "List all your debts (credit cards, personal loans, mobile EMI) and execute the Debt Snowball strategy.",
            "Freeze credit cards and shift purely to UPI/debit transactions linked to a strict budget.",
            "Allocate 15% of salary to long-term Equity Mutual Funds via SIP."
        ]
    elif guru_name == "Ramit Sethi":
        fixed_costs = total_spent
        actions = [
            f"Set up a Conscious Spending Plan: Target Fixed Costs < 60% of income (currently spending ₹{fixed_costs:,.2f}).",
            "Set up automated SIPs on the 1st of every month into Index Funds (e.g. Nifty 50).",
            "Allocate 20-30% of income for guilt-free spending (dining, hobbies) without any stress.",
            "Conduct an annual fee audits on credit cards and bank accounts to maximize rewards."
        ]
    elif guru_name == "Warren Buffett":
        actions = [
            "Avoid speculative trading (Intraday, Futures & Options). Focus purely on long-term investing.",
            "Invest in low-cost index funds or large-cap mutual funds that track the Indian economy.",
            "Build your Circle of Competence: Read company annual reports before buying individual stocks.",
            "Maintain high cash reserves to seize value buying opportunities during market corrections."
        ]
    else: # Robert Kiyosaki or general
        actions = [
            "Calculate your asset-to-liability ratio: Shift capital from liabilities (cars, luxury items) to assets.",
            "Initiate passive income streams (real estate funds/REITs, dividend-paying stocks, side business).",
            "Dedicate 2 hours per week to financial education (reading books uploaded to WealthGuru).",
            "Utilize smart debt only if it creates cash-flow assets that exceed the borrowing interest rate."
        ]
        
    for act in actions:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(act)
        
    doc.add_paragraph().paragraph_format.space_after = Pt(20)
    
    # Footer disclaimer
    disclaimer = doc.add_paragraph()
    disclaimer_run = disclaimer.add_run(
        "Disclaimer: This report is generated by WealthGuru using AI models. "
        "The guidelines from financial gurus are simulation models and do not constitute certified professional financial advice in India."
    )
    disclaimer_run.font.size = Pt(8.5)
    disclaimer_run.font.color.rgb = RGBColor(128, 128, 128)
    disclaimer.alignment = 1 # Center
    
    # Save to memory stream and return bytes
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream.getvalue()
