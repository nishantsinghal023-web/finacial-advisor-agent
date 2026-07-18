import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "wealth_guru.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create expenses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        merchant TEXT,
        date TEXT NOT NULL,
        source TEXT NOT NULL,
        bank TEXT,
        notes TEXT
    )
    """)
    
    # Create books table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        text_content TEXT NOT NULL
    )
    """)
    
    # Create chats table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        guru_mode TEXT NOT NULL
    )
    """)
    
    conn.commit()
    conn.close()

# Expense Helpers
def add_expense(amount, category, merchant, date, source="Manual", bank=None, notes=None):
    # Standardize date format YYYY-MM-DD
    try:
        # If it's YYYY-MM-DD already
        datetime.strptime(date, "%Y-%m-%d")
        std_date = date
    except ValueError:
        # Try to parse it and convert it
        try:
            parsed_dt = datetime.strptime(date, "%d-%m-%Y")
            std_date = parsed_dt.strftime("%Y-%m-%d")
        except ValueError:
            std_date = datetime.now().strftime("%Y-%m-%d")
            
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO expenses (amount, category, merchant, date, source, bank, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (amount, category, merchant, std_date, source, bank, notes))
    conn.commit()
    conn.close()

def get_all_expenses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC, id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_expense(expense_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

def clear_all_expenses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses")
    conn.commit()
    conn.close()

# Book Helpers
def add_book(title, text_content):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO books (title, text_content)
    VALUES (?, ?)
    """, (title, text_content))
    conn.commit()
    conn.close()

def get_all_books():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM books")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_book_content(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT text_content FROM books WHERE id = ?", (book_id,))
    row = cursor.fetchone()
    conn.close()
    return row["text_content"] if row else ""

# Chat Helpers
def add_chat_message(role, content, guru_mode):
    timestamp = datetime.now().isoformat()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO chats (role, content, timestamp, guru_mode)
    VALUES (?, ?, ?, ?)
    """, (role, content, timestamp, guru_mode))
    conn.commit()
    conn.close()

def get_chat_history(guru_mode):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM chats WHERE guru_mode = ? ORDER BY id ASC", (guru_mode,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_chat_history(guru_mode):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chats WHERE guru_mode = ?", (guru_mode,))
    conn.commit()
    conn.close()

# Run database setup on import
init_db()
