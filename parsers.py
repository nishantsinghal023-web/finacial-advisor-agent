import re
import pandas as pd
import io
from datetime import datetime

# Simple keyword classifier for Indian expenses
CATEGORY_KEYWORDS = {
    "Food": ["swiggy", "zomato", "restaurant", "cafe", "dhaba", "starbucks", "mcdonalds", "chai", "groceries", "blinkit", "zepto", "instamart", "bigbasket"],
    "Transport": ["uber", "ola", "rapido", "metro", "petrol", "shell", "fuel", "railway", "irctc", "flight", "indigo", "makemytrip"],
    "Shopping": ["amazon", "flipkart", "myntra", "zara", "h&m", "croma", "reliance digital", "decathlon", "nykaa"],
    "Bills": ["electricity", "bescom", "tneb", "mahadiscom", "rent", "recharge", "airtel", "jio", "vi", "broadband", "act", "insurance", "lic"],
    "Entertainment": ["netflix", "spotify", "hotstar", "bookmyshow", "pvr", "cinepolis", "steam", "playstation", "pub", "brewery"],
    "Investment": ["zerodha", "groww", "coin", "sip", "mutual fund", "smallcase", "ppf", "nps", "upstox"]
}

def categorize_by_merchant(merchant_name):
    if not merchant_name:
        return "Others"
    name_lower = merchant_name.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in name_lower:
                return category
    return "Others"

def parse_transaction_sms(sms_text):
    """
    Parses standard transactional SMS text for Indian Banks and payment apps.
    Examples:
    - "Rs. 1,000.00 debited from HDFC Bank A/c XXXXXX on 16-Jul-26 to ZOMATO via UPI."
    - "Amt debited Rs.500.00 from ICICI Bank A/c ... at SWIGGY on 16-07-2026."
    - "Sent Rs. 350 to rahul@okaxis via PhonePe from SBI A/c ... on 16/07/26."
    """
    # Initialize defaults
    amount = 0.0
    merchant = "Unknown Merchant"
    date_str = datetime.now().strftime("%Y-%m-%d")
    bank = "Unknown"
    
    # 1. Extract Bank Name (Look for 'from Bank/A/c' or prefix like 'Paytm:' first)
    bank_match = re.search(r'(?:from|at)\s+(HDFC|SBI|ICICI|AXIS|KOTAK|PNB|Paytm|PhonePe|GPay)(?:\s+Bank|\s+A/c|\s+Account)?', sms_text, re.IGNORECASE)
    if not bank_match:
        # Check prefix e.g., "Paytm: Paid..."
        bank_match = re.search(r'^(HDFC|SBI|ICICI|AXIS|KOTAK|PNB|Paytm|PhonePe|GPay)\b', sms_text, re.IGNORECASE)
    if not bank_match:
        # Fallback to general search
        bank_match = re.search(r'\b(HDFC|SBI|ICICI|AXIS|KOTAK|PNB|Paytm|PhonePe|GPay)\b', sms_text, re.IGNORECASE)
        
    if bank_match:
        bank = bank_match.group(1).upper()
        
    # 2. Extract Amount
    # Matches patterns like: Rs. 100, Rs.100.00, Rs 100, INR 100, Amt debited Rs.500
    amount_match = re.search(r'(?:Rs\.?|INR|debited Amt|Amt debited Rs\.?)\s*([\d,]+\.?\d*)', sms_text, re.IGNORECASE)
    if amount_match:
        # Remove commas and convert to float
        amount_clean = amount_match.group(1).replace(",", "")
        try:
            amount = float(amount_clean)
        except ValueError:
            pass
            
    # 3. Extract Merchant
    # Matches patterns like: "to ZOMATO", "at SWIGGY", "info: SWIGGY", "paid to AMZN"
    merchant_match = re.search(r'(?:to|at|paid to|spent on)\s+([A-Za-z0-9\s&@\.\-_]+?)(?:\s+via|\s+on|\s+using|\s+from|\s+Ref|\.|\s*$)', sms_text, re.IGNORECASE)
    if merchant_match:
        merchant = merchant_match.group(1).strip()
        # Clean up UPI addresses if captured
        if "@" in merchant:
            merchant = merchant.split("@")[0]
        # Replace dot with spaces and Title Case
        merchant = merchant.replace(".", " ").strip().title()
        # Cap length
        merchant = merchant[:30]
        
    # 4. Extract Date
    # Matches patterns like: 16-Jul-26, 16-07-2026, 16/07/26, 16-07-26
    date_match = re.search(r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})', sms_text)
    if date_match:
        raw_date = date_match.group(1)
        # Standardize separators
        raw_date = raw_date.replace("/", "-")
        for fmt in ("%d-%m-%Y", "%d-%m-%y", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(raw_date, fmt)
                date_str = dt.strftime("%Y-%m-%d")
                break
            except ValueError:
                pass
    else:
        # Check written month e.g., 16-Jul-26 or 16 Jul 2026
        written_date_match = re.search(r'(\d{1,2}\s+[A-Za-z]{3}\s+\d{2,4})', sms_text)
        if written_date_match:
            try:
                dt = datetime.strptime(written_date_match.group(1), "%d %b %Y")
                date_str = dt.strftime("%Y-%m-%d")
            except ValueError:
                pass

    category = categorize_by_merchant(merchant)

    return {
        "success": amount > 0,
        "amount": amount,
        "merchant": merchant,
        "date": date_str,
        "category": category,
        "bank": bank,
        "notes": f"Parsed from SMS: \"{sms_text[:40]}...\""
    }

def parse_bank_statement(file_bytes, bank_name):
    """
    Parses bank statements in CSV format and returns a list of expense dicts.
    Identifies header rows automatically and parses transaction lines.
    """
    try:
        csv_str = file_bytes.decode('utf-8', errors='ignore')
        
        # Read all lines to find where headers start
        lines = csv_str.splitlines()
        header_idx = 0
        
        # Look for headers containing typical keywords
        keywords = ["date", "narration", "description", "debit", "withdrawal", "amount"]
        for idx, line in enumerate(lines[:30]):  # search first 30 lines
            line_lower = line.lower()
            matches = sum(1 for kw in keywords if kw in line_lower)
            if matches >= 2:  # Found header candidate
                header_idx = idx
                break
                
        # Read CSV starting from detected header
        df = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])))
        
        # Clean columns names
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        # Detect relevant columns
        date_col = None
        desc_col = None
        debit_col = None
        
        for col in df.columns:
            if "date" in col and "value" not in col:
                date_col = col
            elif "description" in col or "narration" in col or "particulars" in col or "remarks" in col:
                desc_col = col
            elif "debit" in col or "withdrawal" in col or "dr" in col:
                debit_col = col
                
        # Fallbacks if columns not named perfectly
        if not date_col:
            date_col = df.columns[0]
        if not desc_col:
            # check columns
            for col in df.columns:
                if df[col].dtype == object and df[col].str.contains('[a-zA-Z]', na=False).any():
                    desc_col = col
                    break
        if not debit_col:
            # Check for column with "amount" or check columns with numeric values
            for col in df.columns:
                if "amount" in col:
                    debit_col = col
                    break

        if not desc_col or not debit_col:
            return []
            
        transactions = []
        for _, row in df.iterrows():
            # Skip empty rows
            if pd.isna(row[desc_col]) or pd.isna(row[debit_col]):
                continue
                
            raw_val = str(row[debit_col]).replace(",", "").strip()
            # If value is negative or positive debit
            try:
                val = float(raw_val)
                # Ignore credits or zero values
                if val <= 0:
                    continue
            except ValueError:
                continue
                
            # Clean date
            raw_date = str(row[date_col]).strip()
            date_str = datetime.now().strftime("%Y-%m-%d")
            
            # Remove any timestamps
            raw_date = raw_date.split(" ")[0]
            # Try to convert standard Indian formats
            for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%d-%b-%y", "%d-%b-%Y", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(raw_date, fmt)
                    date_str = dt.strftime("%Y-%m-%d")
                    break
                except ValueError:
                    pass
            
            merchant_raw = str(row[desc_col]).strip()
            # Clean merchant descriptions (remove ref numbers like UPI/12345/...)
            merchant_clean = re.sub(r'(?:UPI/|IMPS/|NEFT/|FT/|[\d]{5,})', '', merchant_raw)
            merchant_clean = merchant_clean.replace("-", " ").strip()
            merchant_clean = re.split(r'\s{2,}', merchant_clean)[0] # take first chunk before large space
            merchant_clean = merchant_clean[:30].strip().title()
            
            if not merchant_clean:
                merchant_clean = "Bank Transaction"
                
            category = categorize_by_merchant(merchant_clean)
            
            transactions.append({
                "amount": val,
                "merchant": merchant_clean,
                "date": date_str,
                "category": category,
                "bank": bank_name,
                "notes": f"Imported via {bank_name} statement. Raw narration: {merchant_raw[:40]}"
            })
            
        return transactions
        
    except Exception as e:
        print(f"Error parsing statement: {e}")
        return []
