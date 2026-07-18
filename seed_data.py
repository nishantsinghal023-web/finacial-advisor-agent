import database as db
from datetime import datetime, timedelta

def seed_sample_data():
    # Clear current expenses first to have a clean slate
    db.clear_all_expenses()
    
    today = datetime.now()
    
    samples = [
        (520.0, "Food", "Swiggy Delivery", (today - timedelta(days=0)).strftime("%Y-%m-%d"), "Manual", "Paytm Wallet", "Dinner order"),
        (649.0, "Entertainment", "Netflix India", (today - timedelta(days=1)).strftime("%Y-%m-%d"), "SMS", "HDFC", "Monthly streaming plan"),
        (12500.0, "Bills", "HDFC Credit Card Payment", (today - timedelta(days=2)).strftime("%Y-%m-%d"), "Manual", "HDFC", "Credit card clearance"),
        (350.0, "Transport", "Uber Auto Ride", (today - timedelta(days=3)).strftime("%Y-%m-%d"), "SMS", "SBI", "Commute to office"),
        (2499.0, "Shopping", "Amazon India", (today - timedelta(days=4)).strftime("%Y-%m-%d"), "Manual", "SBI", "Running shoes"),
        (5000.0, "Investment", "Zerodha SIP (Nifty 50)", (today - timedelta(days=5)).strftime("%Y-%m-%d"), "Manual", "SBI", "Monthly index fund SIP"),
        (840.0, "Food", "Blinkit Groceries", (today - timedelta(days=6)).strftime("%Y-%m-%d"), "SMS", "Paytm Wallet", "Weekly grocery stock"),
        (380.0, "Food", "Zomato Dineout", (today - timedelta(days=7)).strftime("%Y-%m-%d"), "Manual", "HDFC", "Lunch with colleagues"),
        (1000.0, "Transport", "Shell Fuel Station", (today - timedelta(days=8)).strftime("%Y-%m-%d"), "SMS", "SBI", "Petrol top up"),
        (4500.0, "Bills", "BESCOM Electricity", (today - timedelta(days=10)).strftime("%Y-%m-%d"), "Manual", "HDFC", "Electricity bill"),
    ]
    
    for amount, category, merchant, date, source, bank, notes in samples:
        db.add_expense(amount, category, merchant, date, source, bank, notes)
        
    print("Database seeded with 10 sample transactions successfully!")

if __name__ == "__main__":
    seed_sample_data()
