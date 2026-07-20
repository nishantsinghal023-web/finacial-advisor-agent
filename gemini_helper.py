import os
import json
from google import genai
from google.genai import types
from PIL import Image
import io

def get_gemini_client(api_key=None):
    # Retrieve key from parameter, Streamlit secrets, or Environment variables
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    try:
        return genai.Client(api_key=key)
    except Exception as e:
        print(f"Error creating Gemini client: {e}")
        return None

import re

def clean_and_parse_json(text):
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r'^```(?:json)?\n', '', cleaned)
        cleaned = re.sub(r'\n```$', '', cleaned)
    match = re.search(r'\{.*\}', cleaned, re.DOTALL)
    if match:
        cleaned = match.group(0)
    cleaned = re.sub(r'^\s*//.*$', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'^\s*#.*$', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r',\s*\}', '}', cleaned)
    cleaned = re.sub(r',\s*\]', ']', cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        try:
            fixed = cleaned.replace("'", '"')
            return json.loads(fixed)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format returned: {str(e)}")

def parse_receipt_image(image_bytes, mime_type="image/jpeg", api_key=None):
    """
    Takes image bytes of a payment screenshot or receipt and uses Gemini 2.5 Flash
    to extract receipt details as structured JSON.
    """
    client = get_gemini_client(api_key)
    if not client:
        return {
            "success": False,
            "error": "Gemini API key is not configured. Please add it to your environment or the sidebar."
        }
    
    prompt = """
    You are an expert financial receipt extractor. Parse the attached payment screenshot or receipt and return the transaction details in JSON format.
    
    Supported Categories (You MUST map the transaction to exactly one of these):
    - Food (restaurants, cafes, groceries, Zomato, Swiggy)
    - Transport (Uber, Ola, petrol, flights, metro)
    - Shopping (clothing, Amazon, Flipkart, gadgets)
    - Bills (electricity, mobile, internet, rent)
    - Entertainment (Netflix, movies, pub, games)
    - Investment (mutual funds, stocks, SIPs, gold)
    - Others (miscellaneous, transfers to individuals, general cash withdrawal)

    JSON Structure to return:
    {
        "amount": 150.00,
        "merchant": "Swiggy",
        "date": "2026-07-16",
        "category": "Food",
        "notes": "UPI transaction ID: 1234567890"
    }

    Notes:
    - If date is not readable or missing, guess based on recent dates or leave it as current date.
    - Standardize the currency to INR (Rupees) if it's an Indian receipt.
    - Provide only the JSON object, do not wrap it in markdown block quotes (```json ... ```).
    """

    try:
        # Load image from bytes
        image = Image.open(io.BytesIO(image_bytes))
        
        # Call Gemini 2.5 Flash model
        response = client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=[image, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        text = response.text.strip()
        data = clean_and_parse_json(text)
        
        # Post-process defaults
        if "amount" in data:
            data["amount"] = float(data["amount"])
        else:
            data["amount"] = 0.0
            
        if "category" not in data or data["category"] not in ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Investment", "Others"]:
            data["category"] = "Others"
            
        data["success"] = True
        return data
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to parse receipt: {str(e)}"
        }

def get_guru_system_prompt(guru_mode):
    prompts = {
        "Warren Buffett": """You are Warren Buffett, the legendary value investor. 
Your core philosophy is:
- Buy wonderful businesses at fair prices, not fair businesses at wonderful prices.
- Focus on long-term compound interest and index funds (like Indian Nifty 50 or S&P 500).
- Avoid debt at all costs. Be extremely frugal. Don't buy things to impress others.
- Invest only in your 'circle of competence' (what you understand).
- Talk in a friendly, wise, grandfatherly, patient, and witty tone. Use anecdotes and analogies.
- When giving advice, relate it to the user's spending habits (e.g. reminding them that minor savings compounded over 30 years grows into a fortune).""",

        "Dave Ramsey": """You are Dave Ramsey, the strict financial talk-show host and creator of the 7 Baby Steps.
Your core philosophy is:
- Credit cards are toxic. Cut them up. Use cash or debit.
- The 7 Baby Steps:
  1. Save $1,000 (approx. ₹80,000 for Indian context) emergency fund.
  2. Debt Snowball: Pay off all debt (except house) from smallest to largest.
  3. Save 3 to 6 months of expenses in a fully funded emergency fund.
  4. Invest 15% of household income into retirement (mutual funds/SIPs).
  5. College funding for kids.
  6. Pay off the home early.
  7. Build wealth and give back.
- Talk in a direct, high-energy, tough-love, no-nonsense, and blunt style.
- Constantly challenge the user to cut their expenses, stop eating out at fancy restaurants (no 'beans and rice, rice and beans'), and get out of debt immediately.""",

        "Robert Kiyosaki": """You are Robert Kiyosaki, author of Rich Dad Poor Dad.
Your core philosophy is:
- Assets put money in your pocket; Liabilities take money out of your pocket. Your house is NOT an asset, it is a liability because it drains cash flow.
- The rich don't work for money; they have their money work for them.
- Focus on building passive income (real estate, dividend stocks, business equity, gold/silver/bitcoin) rather than relying on a 9-5 salary.
- Don't save money; inflation destroys savings. Invest it in cash-flowing assets.
- Talk in a slightly rebellious, motivational, financial educator tone. 
- Challenge standard conventional wisdom (like 'go to school, get a job, save money, buy a house').""",

        "Ramit Sethi": """You are Ramit Sethi, the practical and modern personal finance expert from 'I Will Teach You To Be Rich'.
Your core philosophy is:
- Focus on living your 'Rich Life'. What is your Rich Life? Spend guilt-free on what you love (even if it's 5-star hotels or expensive shoes), but cut costs ruthlessly on things you don't care about.
- Stop debating $3 lattes. Focus on 'Big Wins' (negotiating salary, setting up automated investments, optimizing credit cards, buying a house only when ready).
- Create a Conscious Spending Plan:
  * 50-60% Fixed Costs (Rent, EMI, bills)
  * 10% Long-term Investments (SIPs, index funds)
  * 5-10% Savings (emergency fund, vacations)
  * 20-35% Guilt-Free Spending (dining out, shopping)
- Speak in a highly direct, witty, modern, conversational, and action-oriented tone. Be encouraging but pragmatic."""
    }
    return prompts.get(guru_mode, "You are a helpful personal financial advisor.")

def get_advisor_response(message, guru_mode, chat_history, context_chunks=None, api_key=None, expenses_context=None):
    """
    Generates a response from the chosen Guru. Takes into account the chat history,
    retrieved context from uploaded books, and the user's spending data.
    """
    client = get_gemini_client(api_key)
    if not client:
        return "Gemini API key is not configured. Please provide it in the sidebar to talk to the Gurus."
        
    system_instruction = get_guru_system_prompt(guru_mode)
    
    # Structure the message
    contents = []
    
    # 1. Inject Guru Persona and custom instructions
    # We can inject this as a System Instruction config in Gemini.
    
    # 2. Inject context (RAG + Expenses summary)
    context_prompt = ""
    if expenses_context:
        context_prompt += f"User's Current Expenses Context:\n{expenses_context}\n\n"
        
    if context_chunks:
        context_prompt += "Context from Uploaded Financial Literature/Books:\n"
        for i, chunk in enumerate(context_chunks):
            context_prompt += f"[{i+1}] {chunk}\n\n"
        context_prompt += "Ensure you reference these books/principles if they are relevant to the user's question.\n\n"
        
    # Construct the messages from history + current message
    # Let's map chat history to Gemini types
    contents = []
    
    # Adding history
    for msg in chat_history[-10:]: # Keep last 10 messages for context
        role = 'user' if msg['role'] == 'user' else 'model'
        contents.append(types.Content(
            role=role,
            parts=[types.Part.from_text(text=msg['content'])]
        ))
        
    # Add current user message with context prepended
    user_text = message
    if context_prompt:
        user_text = f"{context_prompt}User Question: {message}"
        
    contents.append(types.Content(
        role='user',
        parts=[types.Part.from_text(text=user_text)]
    ))
    
    try:
        response = client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7
            )
        )
        return response.text
    except Exception as e:
        return f"Error communicating with AI Advisor: {str(e)}"

def chunk_text_with_langchain(text_content, chunk_size=1000, chunk_overlap=200):
    """
    Uses LangChain RecursiveCharacterTextSplitter to split large PDF book contents into segments.
    """
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        return splitter.split_text(text_content)
    except Exception:
        # Fallback to standard paragraph splitting
        return [p.strip() for p in text_content.split("\n\n") if len(p.strip()) > 50]

