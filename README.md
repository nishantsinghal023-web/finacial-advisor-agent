# WealthGuru: AI Financial Advisor & Expense Manager

WealthGuru is a Python-based wealth management assistant designed for the Indian financial context. Built with **Streamlit** and powered by the **Google Gemini API**, it provides custom expense dashboards, automates receipt processing via OCR, parses UPI banking SMS notifications, and matches spending habits with custom simulated financial guru personas.

---

## 🛠️ Project Structure

- `app.py`: Main Streamlit web application.
- `database.py`: Handles SQLite database initialization, CRUD operations for expenses, books, and chats.
- `gemini_helper.py`: Wraps Gemini 2.5 Flash API calls for receipt OCR and guru persona chats.
- `parsers.py`: Custom Regex parser for Indian payment SMS alerts and Pandas parser for HDFC/SBI/ICICI CSV bank statements.
- `document_generator.py`: Generates custom wealth reports in MS Word `.docx` format using `python-docx`.
- `requirements.txt`: Python package dependencies.
- `seed_data.py`: Pre-populates the database with 10 sample Indian transactions for immediate dashboard visualization.
- `test_parsers.py`: Unit tests verifying Regex SMS parsing and category classification.

---

## 🚀 Local Installation & Execution

### 1. Prerequisite
Ensure you have Python 3.8+ installed.

### 2. Set Up a Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Your API Key
Get a Google Gemini API Key from [Google AI Studio](https://aistudio.google.com/). You can either:
- Create a `.env` file in the project folder:
  ```text
  GEMINI_API_KEY=your_gemini_api_key_here
  ```
- Or paste it directly in the Sidebar inside the Streamlit web application during execution.

### 5. Seed Sample Data (For Instant Dashboard Visuals)
Before opening the web app, populate the database with dummy transactions:
```bash
python seed_data.py
```

### 6. Run the App
```bash
streamlit run app.py
```
This will open the application in your default browser at `http://localhost:8501`.

---

## ☁️ Deploying to Streamlit Cloud

Follow these steps to deploy this app online for free:

1. **Commit and Push to GitHub**:
   Ensure all files (`app.py`, `database.py`, `gemini_helper.py`, `parsers.py`, `document_generator.py`, `requirements.txt`) are pushed to a public GitHub repository.

2. **Sign In to Streamlit Community Cloud**:
   Go to [share.streamlit.io](https://share.streamlit.io/) and log in using your GitHub account.

3. **Deploy a New App**:
   - Click **"New app"**.
   - Select your Repository, Branch (`main`), and set Main file path to `app.py`.
   - Click **"Advanced settings"** before deploying.

4. **Configure Secrets**:
   Under the Secrets textbox, input your Gemini API Key so the app can fetch it automatically:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key_here"
   ```
   Click **Save**.

5. **Launch**:
   Click **"Deploy!"**. Within a minute, your app will be live and shareable!

---

## 📹 Recording a 2-Minute Demo

Here is a recommended script/walkthrough to record your 2-minute project submission demo:

1. **Dashboard (0:00 - 0:30)**:
   - Show the glassmorphic dashboard cards: Total Outflow, Budget, Emergency Fund, and the dynamic Plotly charts.
   - Point out the "Conscious Spending Audit" showcasing category percentages mapped against Ramit Sethi's rules.

2. **Expense Ledger & SMS Parse (0:30 - 1:00)**:
   - Add a transaction manually.
   - Copy-paste a sample transactional SMS (e.g. *"Rs. 450 debited from HDFC Bank to Swiggy on 16-Jul-26"*), click "Analyze SMS", and import it. Show it appearing in the ledger.

3. **Screenshot Scanner OCR (1:00 - 1:30)**:
   - Upload a payment receipt screenshot (like a Google Pay success ticket).
   - Let the Gemini API process it, showing the extracted amount, merchant, and category. Save it.

4. **AI Guru Advisor Chat & Docx Export (1:30 - 2:00)**:
   - Switch to **AI Guru Advisor**, pick a guru (e.g. *Dave Ramsey* or *Ramit Sethi*), and ask a financial advice question (e.g. *"Should I buy a new phone on EMI?"*).
   - Show the guru-specific response referencing your spending patterns.
   - Click **"Download Financial Plan"** and open the generated Word document to show the formatted plan.
