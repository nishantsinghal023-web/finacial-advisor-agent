import unittest
from parsers import parse_transaction_sms, categorize_by_merchant

class TestParsers(unittest.TestCase):
    
    def test_sms_hdfc_debit(self):
        sms = "Rs. 1,200.00 debited from HDFC Bank A/c XXXXXX on 16-Jul-26 to ZOMATO via UPI."
        res = parse_transaction_sms(sms)
        self.assertTrue(res["success"])
        self.assertEqual(res["amount"], 1200.0)
        self.assertEqual(res["merchant"], "Zomato")
        self.assertEqual(res["category"], "Food")
        self.assertEqual(res["bank"], "HDFC")
        
    def test_sms_icici_debit(self):
        sms = "Amt debited Rs.500.00 from ICICI Bank A/c ... at SWIGGY on 16-07-2026."
        res = parse_transaction_sms(sms)
        self.assertTrue(res["success"])
        self.assertEqual(res["amount"], 500.0)
        self.assertEqual(res["merchant"], "Swiggy")
        self.assertEqual(res["category"], "Food")
        self.assertEqual(res["bank"], "ICICI")
        
    def test_sms_sbi_debit(self):
        sms = "Sent Rs. 350 to rahul@okaxis via PhonePe from SBI A/c ... on 16-07-26."
        res = parse_transaction_sms(sms)
        self.assertTrue(res["success"])
        self.assertEqual(res["amount"], 350.0)
        self.assertEqual(res["merchant"], "Rahul")
        self.assertEqual(res["category"], "Others")
        self.assertEqual(res["bank"], "SBI")
        
    def test_categorization(self):
        self.assertEqual(categorize_by_merchant("Swiggy Delivery"), "Food")
        self.assertEqual(categorize_by_merchant("Uber Rider"), "Transport")
        self.assertEqual(categorize_by_merchant("Amazon Seller"), "Shopping")
        self.assertEqual(categorize_by_merchant("Airtel Recharge"), "Bills")
        self.assertEqual(categorize_by_merchant("Netflix.com"), "Entertainment")
        self.assertEqual(categorize_by_merchant("Zerodha Mutual Fund"), "Investment")
        self.assertEqual(categorize_by_merchant("Random Shop"), "Others")

if __name__ == "__main__":
    unittest.main()
