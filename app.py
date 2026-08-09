import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


# Import local modules
import database as db
import gemini_helper as gh
import parsers as pr
import document_generator as dg
import agent as ag

# Page configuration
st.set_page_config(
    page_title="WealthGuru: AI-Powered Financial Advisor",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    /* Core Font Override & Theme */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif !important;
        background-color: #0B0F19;
        color: #F1F5F9;
    }
    
    /* Hide default Streamlit deploy button and header menu in the corner */
    header, [data-testid="stHeader"] {
        display: none !important;
        visibility: hidden !important;
        height: 0px !important;
    }
    
    /* Elegant Title Banner */
    .main-title {
        font-size: 3.5rem !important;
        font-weight: 800;
        background: linear-gradient(135deg, #38BDF8, #818CF8, #C084FC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        letter-spacing: -0.03em;
        text-shadow: 0 10px 40px rgba(56, 189, 248, 0.15);
    }
    
    /* Glassmorphic Premium Cards with Floating Animations */
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-6px); }
        100% { transform: translateY(0px); }
    }

    .card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.45), rgba(15, 23, 42, 0.55));
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        margin-bottom: 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .card:hover {
        border-color: rgba(56, 189, 248, 0.35);
        transform: translateY(-4px) scale(1.015) !important;
        box-shadow: 0 15px 40px 0 rgba(56, 189, 248, 0.18), 0 0 25px rgba(129, 140, 248, 0.12);
        animation-play-state: paused; /* Pause float on hover */
    }

    .float-card-1 { animation: float 6s ease-in-out infinite; }
    .float-card-2 { animation: float 6s ease-in-out infinite; animation-delay: 1.5s; }
    .float-card-3 { animation: float 6s ease-in-out infinite; animation-delay: 3s; }
    .float-card-4 { animation: float 6s ease-in-out infinite; animation-delay: 4.5s; }

    /* Hover Zoom & Glow for Images */
    [data-testid="stImage"] img, img {
        border-radius: 16px !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    [data-testid="stImage"] img:hover, img:hover {
        transform: scale(1.025) translateY(-3px) !important;
        box-shadow: 0 15px 30px rgba(56, 189, 248, 0.25) !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
    }
    
    /* Metric Typography */
    .metric-value {
        font-size: 2.3rem;
        font-weight: 800;
        color: #38BDF8;
        letter-spacing: -0.02em;
        text-shadow: 0 0 12px rgba(56, 189, 248, 0.2);
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #94A3B8;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.4rem;
    }
    
    /* Modern Floating Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #0E1322 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Interactive Tab Headers */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: rgba(15, 23, 42, 0.4);
        padding: 6px 12px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        margin-bottom: 1.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 8px;
        color: #94A3B8;
        font-weight: 500;
        transition: all 0.2s ease;
        border: none;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #E2E8F0;
        background-color: rgba(255, 255, 255, 0.03);
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(56, 189, 248, 0.12) !important;
        color: #38BDF8 !important;
        font-weight: 700 !important;
    }
    
    /* Custom Scrollbars */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #0B0F19;
    }
    ::-webkit-scrollbar-thumb {
        background: #334155;
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #475569;
    }
    
    /* Sleek Inputs Style */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stSelectbox>div>div>div, .stTextArea>div>div>textarea {
        background-color: #111827 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        color: #F3F4F6 !important;
        transition: all 0.2s ease !important;
    }
    
    .stTextInput>div>div>input:focus, .stNumberInput>div>div>input:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 10px rgba(56, 189, 248, 0.25) !important;
    }
    
    /* Custom Styled Action Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #38BDF8, #818CF8) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.6rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(56, 189, 248, 0.25) !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100%;
        margin-top: 5px;
    }
    
    .stButton>button:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.4) !important;
        background: linear-gradient(135deg, #0EA5E9, #6366F1) !important;
    }
    
    .stButton>button:active {
        transform: scale(0.98) !important;
    }
    
    /* Danger Button Override */
    .stButton[data-testid="stFormSubmitButton"] button, [data-testid="stSidebar"] .stButton button {
        background: linear-gradient(135deg, #10B981, #059669) !important;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.2) !important;
    }
    .stButton[data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(135deg, #059669, #047857) !important;
    }
    
    /* Clean alert banners */
    .stAlert {
        background-color: rgba(30, 41, 59, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE -----------------
if "gemini_key" not in st.session_state or not st.session_state["gemini_key"]:
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        try:
            if "GEMINI_API_KEY" in st.secrets:
                key = st.secrets["GEMINI_API_KEY"]
            elif "gemini_key" in st.secrets:
                key = st.secrets["gemini_key"]
        except Exception:
            pass
    st.session_state["gemini_key"] = key
    if key:
        os.environ["GEMINI_API_KEY"] = key

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.image("logo.jpg", width=80)
    st.markdown("<h2 style='color:#38BDF8; margin-top: 0;'>WealthGuru</h2>", unsafe_allow_html=True)
    st.markdown("Your Indian AI Wealth Manager & Guru Financial Advisor.")
    
    st.markdown("---")
    st.subheader("💡 Guru Profiles")
    st.markdown("""
    - **Warren Buffett**: Compound interest & value investing.
    - **Dave Ramsey**: Debt Snowball & envelope budgeting.
    - **Robert Kiyosaki**: Assets vs Liabilities & passive income.
    - **Ramit Sethi**: Conscious Spending & guilt-free dining.
    """)

# ----------------- MAIN VIEW -----------------
st.markdown("<h1 class='main-title'>WealthGuru</h1>", unsafe_allow_html=True)
st.markdown("<p style='font-size:1.15rem; color:#94A3B8;'>AI Financial Planner & Expense Tracker (Indian Financial Context)</p>", unsafe_allow_html=True)

# Main Navigation Tabs
tab_dash, tab_ledger, tab_ocr, tab_chat, tab_books, tab_splitwise, tab_tax = st.tabs([
    "📊 Dashboard", 
    "💸 Expense Ledger", 
    "📸 Screenshot Scanner (OCR)", 
    "💬 AI Guru Advisor", 
    "📚 Book Ingestion", 
    "🤝 Splitwise Sync",
    "🇮🇳 Tax & SIP Planner"
])

# Fetch expenses from DB
all_expenses = db.get_all_expenses()
if len(all_expenses) == 0:
    df_expenses = pd.DataFrame(columns=["id", "amount", "category", "merchant", "date", "source", "bank", "notes"])
else:
    df_expenses = pd.DataFrame(all_expenses)

# Helper to format Indian Rupee
def format_rupee(val):
    return f"₹{val:,.2f}"

# ----------------- TAB 1: DASHBOARD -----------------
with tab_dash:
    st.markdown("### 📊 Financial Insights")
    
    if len(all_expenses) == 0:
        st.info("No expense logs found. Start logging transactions in the 'Expense Ledger' or 'Screenshot Scanner' tabs!")
    else:
        # Create metrics columns
        col1, col2, col3, col4 = st.columns(4)
        
        total_spent = df_expenses["amount"].sum()
        manual_spent = df_expenses[df_expenses["source"] == "Manual"]["amount"].sum()
        ocr_spent = df_expenses[df_expenses["source"] == "OCR"]["amount"].sum()
        sms_spent = df_expenses[df_expenses["source"] == "SMS"]["amount"].sum()
        
        with col1:
            st.markdown(f"""
            <div class="card float-card-1" style="position: relative; overflow: hidden;">
                <div style="position: absolute; right: 15px; top: 15px; font-size: 2.2rem; opacity: 0.15;">💸</div>
                <div class="metric-label">Total Outflow</div>
                <div class="metric-value">{format_rupee(total_spent)}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 5px;">Net tracked spending</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            budget_limit = 50000.0
            rem_budget = budget_limit - total_spent
            status_color = "#34D399" if rem_budget > 0 else "#F87171"
            subtext = "Budget Under Limit" if rem_budget > 0 else "Over Limit Alert!"
            st.markdown(f"""
            <div class="card float-card-2" style="position: relative; overflow: hidden;">
                <div style="position: absolute; right: 15px; top: 15px; font-size: 2.2rem; opacity: 0.15;">🎯</div>
                <div class="metric-label">Budget Remaining</div>
                <div class="metric-value" style="color: {status_color};">{format_rupee(rem_budget)}</div>
                <div style="font-size: 0.8rem; color: {status_color}; margin-top: 5px;">{subtext} (Limit: ₹50K)</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            auto_count = len(df_expenses[df_expenses["source"].isin(["OCR", "SMS", "Splitwise"])])
            st.markdown(f"""
            <div class="card float-card-3" style="position: relative; overflow: hidden;">
                <div style="position: absolute; right: 15px; top: 15px; font-size: 2.2rem; opacity: 0.15;">🤖</div>
                <div class="metric-label">Automated Entries</div>
                <div class="metric-value" style="color: #A78BFA;">{auto_count} / {len(df_expenses)}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 5px;">OCR & SMS logs imported</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col4:
            emergency_fund_target = 6 * (total_spent / 12 if total_spent > 0 else 15000)
            st.markdown(f"""
            <div class="card float-card-4" style="position: relative; overflow: hidden;">
                <div style="position: absolute; right: 15px; top: 15px; font-size: 2.2rem; opacity: 0.15;">🛡️</div>
                <div class="metric-label">Emergency Buffer</div>
                <div class="metric-value" style="color: #FBBF24;">{format_rupee(emergency_fund_target)}</div>
                <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 5px;">6 Months expenses target</div>
            </div>
            """, unsafe_allow_html=True)
            
        # Graphical Analysis
        gcol1, gcol2 = st.columns(2)
        
        with gcol1:
            st.markdown("#### Category Distribution")
            cat_sum = df_expenses.groupby("category")["amount"].sum().reset_index()
            fig_pie = px.pie(
                cat_sum, 
                values="amount", 
                names="category", 
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#E2E8F0"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with gcol2:
            st.markdown("#### Spending Timeline")
            # Group by date
            time_sum = df_expenses.groupby("date")["amount"].sum().reset_index().sort_values("date")
            fig_line = px.bar(
                time_sum, 
                x="date", 
                y="amount", 
                labels={"amount": "Amount spent (₹)", "date": "Date"},
                color_discrete_sequence=["#38BDF8"]
            )
            fig_line.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#E2E8F0"
            )
            st.plotly_chart(fig_line, use_container_width=True)
            
        # Guru Alignment scoring
        st.markdown("---")
        st.markdown("### 🎯 Guru Conscious Spending Audit (Ramit Sethi Framework)")
        
        # Calculate Category groupings: Fixed Costs vs Investments vs Guilt-Free vs Savings
        # Fixed costs: Bills + Food
        # Guilt free: Shopping + Transport + Entertainment
        # Investments: Investment
        # Savings: others
        fixed = df_expenses[df_expenses["category"].isin(["Bills", "Food"])]["amount"].sum()
        fun = df_expenses[df_expenses["category"].isin(["Shopping", "Entertainment", "Transport"])]["amount"].sum()
        invest = df_expenses[df_expenses["category"] == "Investment"]["amount"].sum()
        others = df_expenses[df_expenses["category"] == "Others"]["amount"].sum()
        
        tot = fixed + fun + invest + others
        if tot > 0:
            fixed_pct = (fixed / tot) * 100
            fun_pct = (fun / tot) * 100
            invest_pct = (invest / tot) * 100
            savings_pct = (others / tot) * 100
            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Fixed Costs (Target: 50-60%)", f"{fixed_pct:.1f}%", help="Rent, bills, grocery utilities")
            c2.metric("Guilt-Free Spending (Target: 20-35%)", f"{fun_pct:.1f}%", help="Dining out, shopping, movies")
            c3.metric("Investments (Target: 10%)", f"{invest_pct:.1f}%", help="SIPs, stocks, gold, PPF")
            c4.metric("Savings/Emergency (Target: 5-10%)", f"{savings_pct:.1f}%")
            
            # Advice
            if fixed_pct > 60:
                st.warning("⚠️ **Ramit Sethi says**: Your Fixed Costs exceed 60%! You are house-poor or car-poor. Look to renegotiate large bills or cut fixed overheads.")
            elif invest_pct < 10:
                st.info("📈 **Warren Buffett says**: Do not save what is left after spending; spend what is left after saving. Boost your automated SIPs to cross the 10% mark.")
            else:
                st.success("🎉 **Ramit Sethi says**: Excellent! Your conscious spending plan aligns perfectly with a Rich Life. Carry on guilt-free!")

# ----------------- TAB 2: EXPENSE LEDGER -----------------
with tab_ledger:
    st.markdown("### 💸 Transaction Manager")
    
    col_input, col_regex, col_csv = st.columns([1, 1, 1.2])
    
    # 1. Manual Form
    with col_input:
        st.markdown("#### ✍️ Add Expense Manually")
        with st.form("manual_expense_form", clear_on_submit=True):
            amt = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
            merchant = st.text_input("Merchant / Recipient Name", placeholder="e.g. Swiggy, Uber, Rent")
            cat = st.selectbox("Category", ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Investment", "Others"])
            date_val = st.date_input("Transaction Date", value=datetime.now())
            bank = st.selectbox("Paid via (Account)", ["SBI", "HDFC", "ICICI", "Paytm Wallet", "Cash"])
            notes = st.text_area("Notes", placeholder="Additional remarks...")
            
            submitted = st.form_submit_button("Add Entry")
            if submitted:
                if not merchant:
                    st.error("Please specify a merchant name.")
                else:
                    db.add_expense(amt, cat, merchant, date_val.strftime("%Y-%m-%d"), "Manual", bank, notes)
                    st.toast("Expense added successfully!", icon="✅")
                    st.rerun()

    # 2. Text Message Ingestion
    with col_regex:
        st.markdown("#### 💬 Parse Transaction SMS / Alert")
        sms_text = st.text_area("Paste transaction SMS message here...", height=150, placeholder="e.g. Rs. 250.00 debited from SBI A/c ... on 16-Jul-26 to SWIGGY via UPI.")
        
        if st.button("Analyze SMS"):
            if sms_text:
                res = pr.parse_transaction_sms(sms_text)
                if res["success"]:
                    st.success("Transaction Extracted successfully!")
                    st.json(res)
                    if st.button("Confirm & Add SMS Transaction"):
                        db.add_expense(
                            res["amount"], 
                            res["category"], 
                            res["merchant"], 
                            res["date"], 
                            "SMS", 
                            res["bank"], 
                            res["notes"]
                        )
                        st.toast("SMS transaction imported!", icon="✅")
                        st.rerun()
                else:
                    st.error("Regex pattern did not match a valid transaction. Check format.")
            else:
                st.warning("Please paste SMS text.")

    # 3. CSV Statement Import
    with col_csv:
        st.markdown("#### 📄 Ingest Indian Bank Statement (CSV)")
        bank_name = st.selectbox("Select Bank Format", ["SBI", "HDFC", "ICICI"])
        uploaded_csv = st.file_uploader("Upload Bank Statement CSV File", type=["csv"])
        
        if uploaded_csv:
            file_bytes = uploaded_csv.read()
            transactions = pr.parse_bank_statement(file_bytes, bank_name)
            
            if len(transactions) > 0:
                st.success(f"Parsed {len(transactions)} transactions from CSV!")
                df_preview = pd.DataFrame(transactions)
                st.dataframe(df_preview[["date", "merchant", "amount", "category"]].head(10))
                
                if st.button("Import All Transactions"):
                    for tx in transactions:
                        db.add_expense(
                            tx["amount"],
                            tx["category"],
                            tx["merchant"],
                            tx["date"],
                            "Statement",
                            tx["bank"],
                            tx["notes"]
                        )
                    st.toast(f"Successfully imported {len(transactions)} entries!", icon="✅")
                    st.rerun()
            else:
                st.error("Could not parse transactions. Check if the CSV format matches the selected bank columns.")
                
    # Transaction History List
    st.markdown("---")
    st.markdown("#### 📜 Expense Logs")
    
    if len(all_expenses) > 0:
        # Options to delete
        del_col1, del_col2 = st.columns([3, 1])
        with del_col1:
            st.dataframe(df_expenses[["id", "date", "merchant", "amount", "category", "source", "bank", "notes"]], use_container_width=True)
        with del_col2:
            st.markdown("##### Remove Entry")
            id_to_del = st.number_input("Enter Transaction ID to delete", min_value=1, step=1)
            if st.button("Delete Transaction", use_container_width=True):
                db.delete_expense(id_to_del)
                st.toast(f"Deleted Transaction #{id_to_del}", icon="🗑️")
                st.rerun()
                
            st.markdown("##### Bulk Operations")
            if st.button("Clear Ledger (Reset Database)", type="primary", use_container_width=True):
                db.clear_all_expenses()
                st.toast("Database reset completed!", icon="🗑️")
                st.rerun()
    else:
        st.info("Ledger is empty.")

# ----------------- TAB 3: SCREENSHOT SCANNER (OCR) -----------------
with tab_ocr:
    st.markdown("### 📸 Automated OCR Payment Screenshot Parser")
    st.markdown("Upload screenshots of Google Pay, PhonePe, Paytm payment success screens or paper receipts. Gemini API will extract transaction parameters automatically.")
    
    ocr_file = st.file_uploader("Upload Receipt / Payment Screenshot", type=["png", "jpg", "jpeg"])
    
    if ocr_file:
        col_img, col_ocr_res = st.columns([1, 1])
        
        with col_img:
            st.image(ocr_file, caption="Uploaded Screenshot", width="stretch")
            
        with col_ocr_res:
            st.markdown("#### OCR Extraction Results")
            if not st.session_state["gemini_key"]:
                st.warning("⚠️ Please configure your Gemini API Key in the sidebar to perform OCR.")
            else:
                with st.spinner("Gemini reading receipt text and identifying parameters..."):
                    img_bytes = ocr_file.getvalue()
                    extracted_data = gh.parse_receipt_image(img_bytes, api_key=st.session_state["gemini_key"])
                    
                if "error" in extracted_data:
                    st.error(extracted_data["error"])
                else:
                    st.success("Successfully processed receipt parameters!")
                    
                    # Editable form with parsed values
                    with st.form("ocr_verify_form"):
                        val_amt = st.number_input("Parsed Amount (₹)", value=float(extracted_data.get("amount", 0.0)))
                        val_merch = st.text_input("Parsed Merchant", value=extracted_data.get("merchant", "Unknown"))
                        val_cat = st.selectbox(
                            "Parsed Category", 
                            ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Investment", "Others"],
                            index=["Food", "Transport", "Shopping", "Bills", "Entertainment", "Investment", "Others"].index(extracted_data.get("category", "Others"))
                        )
                        val_date = st.text_input("Parsed Date (YYYY-MM-DD)", value=extracted_data.get("date", datetime.now().strftime("%Y-%m-%d")))
                        val_notes = st.text_area("Parsed Notes", value=extracted_data.get("notes", ""))
                        
                        ocr_confirm = st.form_submit_button("Save to Expenses")
                        if ocr_confirm:
                            db.add_expense(val_amt, val_cat, val_merch, val_date, "OCR", "UPI", val_notes)
                            st.toast("Saved OCR parsed expense!", icon="✅")
                            st.rerun()

# ----------------- TAB 4: AI GURU ADVISOR -----------------
with tab_chat:
    st.markdown("### 💬 AI Guru Financial Advisor")
    
    guru_mode = st.selectbox("Select Guru Persona", ["Warren Buffett", "Dave Ramsey", "Robert Kiyosaki", "Ramit Sethi"])
    
    # Guru intro cards
    intros = {
        "Warren Buffett": "👴 *'Rules of Investing: Rule No.1: Never lose money. Rule No.2: Never forget rule No.1.'* Buffett focuses on long-term compound gains, index tracking, value, and extreme frugality.",
        "Dave Ramsey": "📣 *'If you live like no one else, later you can live like no one else.'* Dave Ramsey is strict on debt. He helps you execute the Debt Snowball and build emergency funds.",
        "Robert Kiyosaki": "📈 *'It's not how much money you make. It's how much money you keep.'* Kiyosaki teaches you to buy assets that generate passive cash flow, rather than working for wages.",
        "Ramit Sethi": "🕶️ *'I want you to live a Rich Life. Spend guilt-free on the things you love, and cut costs ruthlessly on what you don't.'* Sethi focuses on conscious spending and automating portfolios."
    }
    
    st.info(intros[guru_mode])
    
    # Chat controls
    chat_col1, chat_col2 = st.columns([4, 1])
    
    with chat_col2:
        if st.button("Clear Chat History", use_container_width=True):
            db.clear_chat_history(guru_mode)
            st.rerun()
            
    # Load and display history
    chat_history = db.get_chat_history(guru_mode)
    
    for msg in chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # Compile Expense Context
    expense_ctx = "No expenses logged yet."
    if len(all_expenses) > 0:
        total_sum = df_expenses["amount"].sum()
        summary_lines = []
        cat_sums = df_expenses.groupby("category")["amount"].sum().to_dict()
        for c, a in cat_sums.items():
            summary_lines.append(f"- {c}: ₹{a:,.2f}")
        expense_ctx = f"Total tracked spending: ₹{total_sum:,.2f}\nCategory Breakdown:\n" + "\n".join(summary_lines)
        
    # Book context lookup (Basic RAG simulation)
    def query_rag_context(user_query):
        books = db.get_all_books()
        if len(books) == 0:
            return None
        # Simple text matching RAG: scan uploaded texts for keywords from user query
        keywords = [w.lower() for w in user_query.split() if len(w) > 3]
        matches = []
        for b in books:
            text = db.get_book_content(b["id"])
            # Use LangChain Text Splitter to segment text into RAG chunks
            paragraphs = gh.chunk_text_with_langchain(text)
            for para in paragraphs:
                para_lower = para.lower()
                matched_kws = sum(1 for kw in keywords if kw in para_lower)
                if matched_kws > 0:
                    matches.append((matched_kws, f"From book '{b['title']}': ... {para.strip()[:300]} ..."))
        
        # Sort by matched keywords count
        matches.sort(key=lambda x: x[0], reverse=True)
        return [m[1] for m in matches[:3]] if matches else None

    # Handle input
    user_prompt = st.chat_input(f"Ask {guru_mode} a financial question...")
    
    if user_prompt:
        # Display user bubble
        with st.chat_message("user"):
            st.markdown(user_prompt)
        db.add_chat_message("user", user_prompt, guru_mode)
        
        # Retrieve context
        rag_context = query_rag_context(user_prompt)
        
        # Execute stateful LangGraph Agent Workflow
        with st.spinner(f"LangGraph Agent running 3-node state graph for {guru_mode}..."):
            agent_result = ag.run_langgraph_advisor(
                user_query=user_prompt,
                guru_mode=guru_mode,
                chat_history=chat_history,
                context_chunks=rag_context,
                api_key=st.session_state["gemini_key"],
                expenses_context=expense_ctx
            )
            response_text = agent_result["response"]
            execution_steps = agent_result["steps"]
            
        # Display assistant bubble with LangGraph trace
        with st.chat_message("assistant"):
            with st.expander("🦜🕸️ LangGraph Agent Execution Graph Steps", expanded=True):
                for step in execution_steps:
                    st.markdown(f"- **{step}**")
            st.markdown(response_text)
        db.add_chat_message("assistant", response_text, guru_mode)
        
        st.rerun()

    # Generate document action
    st.markdown("---")
    st.markdown("#### 📄 Document Report Generator")
    st.markdown("Generate and download a comprehensive personal financial advisor report incorporating your current logs and the Guru's advice.")
    
    # Retrieve last advisor chat response as advice text
    advisor_msgs = [m for m in chat_history if m["role"] == "assistant"]
    last_advice = advisor_msgs[-1]["content"] if len(advisor_msgs) > 0 else "No active advice session found. Chat with the Guru to get customized recommendations first."
    
    if len(all_expenses) > 0:
        if len(advisor_msgs) > 0:
            docx_data = dg.generate_financial_report(guru_mode, last_advice, all_expenses)
            st.download_button(
                label=f"📥 Download {guru_mode} Financial Plan (.docx)",
                data=docx_data,
                file_name=f"WealthGuru_{guru_mode.replace(' ', '_')}_Plan.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            st.info("Chat with the advisor first so we can include custom recommendations in the report!")
    else:
        st.warning("Please log some expenses under the 'Expense Ledger' to generate a report.")

# ----------------- TAB 5: BOOK INGESTION (RAG) -----------------
with tab_books:
    st.markdown("### 📚 Financial Literature Library")
    st.markdown("Upload reference finance books or tax documents (PDF). WealthGuru will parse them and reference their strategies during advice sessions.")
    
    book_file = st.file_uploader("Upload Finance PDF Book", type=["pdf"])
    
    if book_file:
        from pypdf import PdfReader
        
        with st.spinner("Extracting book content and indexing database..."):
            try:
                reader = PdfReader(book_file)
                full_text = ""
                # Parse up to first 50 pages to prevent memory crashes on Streamlit Cloud
                max_pages = min(len(reader.pages), 50)
                for idx in range(max_pages):
                    page_txt = reader.pages[idx].extract_text()
                    if page_txt:
                        full_text += page_txt + "\n\n"
                        
                db.add_book(book_file.name, full_text)
                st.success(f"Successfully processed '{book_file.name}' ({max_pages} pages indexed)!")
            except Exception as e:
                st.error(f"Error parsing PDF: {e}")
                
    st.markdown("---")
    st.markdown("#### Ingested Documents Library")
    books_list = db.get_all_books()
    if len(books_list) > 0:
        for b in books_list:
            st.markdown(f"📖 **{b['title']}** (ID: {b['id']})")
    else:
        st.info("Library is empty. Upload PDFs to feed Guru background knowledge.")

# ----------------- TAB 6: SPLITWISE SYNC -----------------
with tab_splitwise:
    st.markdown("### 🤝 Interactive Splitwise Group Expense & Split Analysis")
    st.markdown("Easily calculate group bill splits, visualize sharing ratios, and sync personal dues directly to your Ledger.")
    
    calc_col, chart_col = st.columns([1, 1])
    
    with calc_col:
        st.markdown("<div class='card'><h4>💸 Group Split Calculator</h4>", unsafe_allow_html=True)
        with st.form("splitwise_calculator_form"):
            bill_title = st.text_input("Bill Title", placeholder="e.g. Electricity, Zomato Dinner, Goa Taxi")
            bill_amount = st.number_input("Total Bill Amount (₹)", min_value=0.0, step=50.0)
            friend_name = st.text_input("Friend's Name", placeholder="e.g. Amit, Ajay, Preeti")
            
            payer = st.selectbox("Who Paid?", ["You paid the full bill", f"Friend ({friend_name}) paid the full bill"])
            split_ratio = st.selectbox("Split Mode", [
                "Split Equally (50% / 50%)",
                "You pay 60% / Friend pays 40%",
                "You pay 40% / Friend pays 60%",
                "You pay 100% (Friend owes nothing)",
                "Friend pays 100% (You owe nothing)"
            ])
            
            submit_calc = st.form_submit_button("Calculate Split")
            
        if submit_calc and bill_amount > 0 and friend_name:
            # Parse split ratios
            if "Equally" in split_ratio:
                your_ratio, friend_ratio = 0.5, 0.5
            elif "60% / Friend pays 40%" in split_ratio:
                your_ratio, friend_ratio = 0.6, 0.4
            elif "40% / Friend pays 60%" in split_ratio:
                your_ratio, friend_ratio = 0.4, 0.6
            elif "You pay 100%" in split_ratio:
                your_ratio, friend_ratio = 1.0, 0.0
            else:
                your_ratio, friend_ratio = 0.0, 1.0
                
            your_share = bill_amount * your_ratio
            friend_share = bill_amount * friend_ratio
            
            if "You paid" in payer:
                balance_msg = f"🎉 **{friend_name} owes you {format_rupee(friend_share)}**"
                balance_color = "#34D399"
                amount_to_log = your_share  # Your net personal expense
                log_note = f"Shared bill: '{bill_title}' (Total ₹{bill_amount}). You paid, {friend_name} owes you ₹{friend_share}."
            else:
                balance_msg = f"⚠️ **You owe {friend_name} {format_rupee(your_share)}**"
                balance_color = "#F87171"
                amount_to_log = your_share  # Your net personal expense
                log_note = f"Shared bill: '{bill_title}' (Total ₹{bill_amount}). {friend_name} paid, you owe {friend_name} ₹{your_share}."
                
            st.session_state["last_split_result"] = {
                "title": bill_title,
                "total": bill_amount,
                "friend": friend_name,
                "your_share": your_share,
                "friend_share": friend_share,
                "balance_msg": balance_msg,
                "balance_color": balance_color,
                "amount_to_log": amount_to_log,
                "log_note": log_note
            }
            
    # Display calculation result & chart
    if "last_split_result" in st.session_state:
        res = st.session_state["last_split_result"]
        
        with calc_col:
            st.markdown(f"""
            <div class="card" style="border: 1px solid {res['balance_color']};">
                <h4>Calculation Result</h4>
                <p style="font-size: 1.15rem; color: {res['balance_color']};">{res['balance_msg']}</p>
                <p>Your net personal expense: <b>{format_rupee(res['your_share'])}</b></p>
                <p>{res['friend']}'s share: <b>{format_rupee(res['friend_share'])}</b></p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"📥 Sync Your Share ({format_rupee(res['amount_to_log'])}) to Ledger"):
                db.add_expense(
                    res["amount_to_log"],
                    "Bills",
                    f"{res['title']} (Splitwise)",
                    datetime.now().strftime("%Y-%m-%d"),
                    "Splitwise",
                    "HDFC",
                    res["log_note"]
                )
                st.toast("Successfully synced shared bill share to Ledger!", icon="✅")
                del st.session_state["last_split_result"]
                st.rerun()
                
        with chart_col:
            st.markdown("<div class='card'><h4>📊 Sharing Breakdown</h4>", unsafe_allow_html=True)
            fig_split = px.pie(
                names=["Your Share", f"{res['friend']}'s Share"],
                values=[res["your_share"], res["friend_share"]],
                color_discrete_sequence=["#38BDF8", "#FBBF24"],
                hole=0.4
            )
            fig_split.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(t=10, b=10, l=10, r=10),
                height=250
            )
            st.plotly_chart(fig_split, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
    else:
        with chart_col:
            st.info("Input transaction details and click Calculate to visualize group split sharing dynamics.")
            
    # List of group expenses currently tracked
    st.markdown("---")
    st.markdown("#### 🤝 Group Expense Ledger Logs")
    
    splitwise_expenses = df_expenses[df_expenses["source"] == "Splitwise"]
    if len(splitwise_expenses) > 0:
        st.dataframe(splitwise_expenses[["id", "date", "merchant", "amount", "notes"]], use_container_width=True)
    else:
        st.info("No Splitwise group entries synced yet. Use the calculator above to sync a group bill.")

# ----------------- TAX CALCULATION HELPERS -----------------
def calculate_old_regime_tax(gross_income, deductions_80c, deductions_80d, deductions_nps, deductions_home_loan):
    std_ded = 50000.0
    ded_80c = min(deductions_80c, 150000.0)
    ded_80d = min(deductions_80d, 50000.0)
    ded_nps = min(deductions_nps, 50000.0)
    ded_hl = min(deductions_home_loan, 200000.0)
    
    total_deductions = std_ded + ded_80c + ded_80d + ded_nps + ded_hl
    taxable_income = max(0.0, gross_income - total_deductions)
    
    if taxable_income <= 500000.0:
        return 0.0, taxable_income, total_deductions
        
    temp_income = taxable_income
    tax = 0.0
    if temp_income > 250000:
        tax += min(temp_income - 250000, 250000) * 0.05
    if temp_income > 500000:
        tax += min(temp_income - 500000, 500000) * 0.20
    if temp_income > 1000000:
        tax += (temp_income - 1000000) * 0.30
        
    cess = tax * 0.04
    total_tax = tax + cess
    return total_tax, taxable_income, total_deductions

def calculate_new_regime_tax(gross_income):
    std_ded = 75000.0
    taxable_income = max(0.0, gross_income - std_ded)
    
    if taxable_income <= 700000.0:
        return 0.0, taxable_income, std_ded
        
    temp_income = taxable_income
    tax = 0.0
    if temp_income > 300000:
        tax += min(temp_income - 300000, 400000) * 0.05
    if temp_income > 700000:
        tax += min(temp_income - 700000, 300000) * 0.10
    if temp_income > 1000000:
        tax += min(temp_income - 1000000, 200000) * 0.15
    if temp_income > 1200000:
        tax += min(temp_income - 1200000, 300000) * 0.20
    if temp_income > 1500000:
        tax += (temp_income - 1500000) * 0.30
        
    cess = tax * 0.04
    total_tax = tax + cess
    return total_tax, taxable_income, std_ded

# ----------------- TAB 7: INDIAN TAX & SIP PLANNER -----------------
with tab_tax:
    st.markdown("### 🇮🇳 Indian Tax & SIP Planner")
    st.markdown("Make optimal tax-saving choices under Indian tax laws and plan your Systematic Investment Plans (SIP) for compounding wealth.")
    
    tax_section, sip_section = st.tabs(["📊 Tax Regime Optimizer", "🎯 SIP Goal Planner"])
    
    with tax_section:
        st.markdown("#### Old vs. New Tax Regime Optimizer (FY 2025-26)")
        st.markdown("Input your gross income and tax-saving investments to check which regime works best for you.")
        
        tax_col1, tax_col2 = st.columns([1, 1])
        
        with tax_col1:
            st.markdown("<div class='card'><h4>💼 Income & Investments</h4>", unsafe_allow_html=True)
            gross_inc = st.number_input("Gross Annual Salary (₹)", min_value=0.0, value=1200000.0, step=50000.0)
            
            with st.expander("Deductions for Old Regime (80C, 80D, etc.)", expanded=True):
                ded_80c = st.number_input("Section 80C (PPF, ELSS, EPF, LIC) (₹)", min_value=0.0, value=150000.0, max_value=150000.0, step=10000.0, help="Max Limit: ₹1.5 Lakhs")
                ded_80d = st.number_input("Section 80D (Health Insurance) (₹)", min_value=0.0, value=25000.0, max_value=50000.0, step=5000.0, help="Max Limit: ₹25,000 for self, ₹50,000 including senior parents")
                ded_nps = st.number_input("Section 80CCD(1B) (NPS Extra contribution) (₹)", min_value=0.0, value=0.0, max_value=50000.0, step=5000.0, help="Max extra limit: ₹50,000")
                ded_hl = st.number_input("Section 24(b) (Home Loan Interest) (₹)", min_value=0.0, value=0.0, max_value=200000.0, step=10000.0, help="Max Limit: ₹2 Lakhs")
            
            st.markdown("</div>", unsafe_allow_html=True)
            
        old_tax, old_taxable, old_ded = calculate_old_regime_tax(gross_inc, ded_80c, ded_80d, ded_nps, ded_hl)
        new_tax, new_taxable, new_ded = calculate_new_regime_tax(gross_inc)
        
        with tax_col2:
            st.markdown("<div class='card'><h4>📊 Comparison & Recommendation</h4>", unsafe_allow_html=True)
            
            diff = abs(old_tax - new_tax)
            if old_tax < new_tax:
                st.markdown(f"""
                <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); padding: 12px; border-radius: 10px; color: #34D399; font-weight: bold; font-size: 1rem; margin-bottom: 20px;">
                    💡 Recommend: OLD REGIME (Saves {format_rupee(diff)} annually!)
                </div>
                """, unsafe_allow_html=True)
            elif new_tax < old_tax:
                st.markdown(f"""
                <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); padding: 12px; border-radius: 10px; color: #34D399; font-weight: bold; font-size: 1rem; margin-bottom: 20px;">
                    💡 Recommend: NEW REGIME (Saves {format_rupee(diff)} annually!)
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); padding: 12px; border-radius: 10px; color: #38BDF8; font-weight: bold; font-size: 1rem; margin-bottom: 20px;">
                    💡 Recommend: Both regimes result in equal tax payable!
                </div>
                """, unsafe_allow_html=True)
                
            fig_tax = go.Figure(data=[
                go.Bar(name='Old Regime', x=['Taxable Income', 'Total Tax Payable'], y=[old_taxable, old_tax], marker_color='#818CF8'),
                go.Bar(name='New Regime', x=['Taxable Income', 'Total Tax Payable'], y=[new_taxable, new_tax], marker_color='#38BDF8')
            ])
            fig_tax.update_layout(
                barmode='group',
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(t=10, b=10, l=10, r=10),
                height=220,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_tax, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
        st.markdown("<div class='card'><h4>📋 Tax Computation Sheet</h4>", unsafe_allow_html=True)
        comparison_df = pd.DataFrame({
            "Particulars": ["Gross Income", "Total Deductions Allowed", "Net Taxable Income", "Net Tax Payable (with Cess)"],
            "Old Regime (₹)": [f"₹{gross_inc:,.2f}", f"₹{old_ded:,.2f}", f"₹{old_taxable:,.2f}", f"₹{old_tax:,.2f}"],
            "New Regime (₹)": [f"₹{gross_inc:,.2f}", f"₹{new_ded:,.2f}", f"₹{new_taxable:,.2f}", f"₹{new_tax:,.2f}"]
        })
        st.table(comparison_df)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with sip_section:
        st.markdown("#### 🎯 Mutual Fund SIP & Goal Planner")
        st.markdown("Calculate the monthly investment required to reach your key financial goals.")
        
        sip_col1, sip_col2 = st.columns([1, 1])
        
        with sip_col1:
            st.markdown("<div class='card'><h4>🎯 Goal Definition</h4>", unsafe_allow_html=True)
            goal_name = st.text_input("Goal Name", value="Buy a House")
            target_amt = st.number_input("Target Wealth Amount (₹)", min_value=1000.0, value=2500000.0, step=50000.0)
            horizon_yrs = st.slider("Time Horizon (Years)", min_value=1, max_value=30, value=10)
            exp_return = st.slider("Expected Annual Return (%)", min_value=5, max_value=20, value=12)
            st.markdown("</div>", unsafe_allow_html=True)
            
        r = exp_return / 100.0
        i_rate = r / 12.0
        n_months = horizon_yrs * 12
        
        compounding_factor = (((1.0 + i_rate) ** n_months - 1.0) / i_rate) * (1.0 + i_rate)
        required_sip = target_amt / compounding_factor
        
        total_invested = required_sip * n_months
        wealth_gain = target_amt - total_invested
        
        with sip_col2:
            st.markdown("<div class='card'><h4>📈 SIP Requirements</h4>", unsafe_allow_html=True)
            st.markdown(f"To reach **{goal_name}** target of **{format_rupee(target_amt)}** in {horizon_yrs} years:")
            st.markdown(f"Required Monthly SIP: <span style='font-size:1.8rem; color:#FBBF24; font-weight:800;'>{format_rupee(required_sip)}</span>", unsafe_allow_html=True)
            st.markdown(f"Total Principal Invested: **{format_rupee(total_invested)}**")
            st.markdown(f"Estimated Compounded Wealth Gain: **{format_rupee(wealth_gain)}**")
            st.markdown("</div>", unsafe_allow_html=True)
            
        sip_chart_col1, sip_chart_col2 = st.columns(2)
        with sip_chart_col1:
            st.markdown("<div class='card'><h4>📊 Wealth Share</h4>", unsafe_allow_html=True)
            fig_sip_share = px.pie(
                names=["Principal Invested", "Compounded Gain"],
                values=[total_invested, wealth_gain],
                color_discrete_sequence=["#818CF8", "#FBBF24"],
                hole=0.4
            )
            fig_sip_share.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(t=10, b=10, l=10, r=10),
                height=220
            )
            st.plotly_chart(fig_sip_share, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with sip_chart_col2:
            st.markdown("<div class='card'><h4>📈 Projected Growth Timeline</h4>", unsafe_allow_html=True)
            years = list(range(1, horizon_yrs + 1))
            principal_prog = []
            growth_prog = []
            for y in years:
                m_count = y * 12
                c_factor = (((1.0 + i_rate) ** m_count - 1.0) / i_rate) * (1.0 + i_rate)
                total_val = required_sip * c_factor
                princ = required_sip * m_count
                principal_prog.append(princ)
                growth_prog.append(total_val)
                
            fig_sip_prog = go.Figure()
            fig_sip_prog.add_trace(go.Scatter(x=years, y=principal_prog, name='Principal Invested', line=dict(color='#818CF8', width=2)))
            fig_sip_prog.add_trace(go.Scatter(x=years, y=growth_prog, name='Total Expected Value', line=dict(color='#FBBF24', width=3)))
            fig_sip_prog.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(t=10, b=10, l=10, r=10),
                height=220,
                xaxis_title="Years",
                yaxis_title="Value (₹)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_sip_prog, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

