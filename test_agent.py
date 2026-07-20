import unittest
import agent as ag
import gemini_helper as gh

class TestLangGraphAgent(unittest.TestCase):
    
    def test_text_splitter(self):
        sample_text = "Finance rule 1: Save money.\n\nFinance rule 2: Invest early.\n\nFinance rule 3: Avoid bad debt."
        chunks = gh.chunk_text_with_langchain(sample_text, chunk_size=50, chunk_overlap=10)
        self.assertTrue(len(chunks) > 0)

    def test_langgraph_workflow_execution(self):
        user_query = "How should I invest ₹10,000 for tax saving under 80C?"
        res = ag.run_langgraph_advisor(
            user_query=user_query,
            guru_mode="Ramit Sethi",
            chat_history=[],
            context_chunks=["Section 80C lets you save up to 1.5 Lakhs in ELSS Mutual Funds."],
            api_key=None, # Will test state machine step construction even without live API
            expenses_context="Total spent: ₹5,000"
        )
        
        self.assertIn("response", res)
        self.assertIn("steps", res)
        self.assertEqual(len(res["steps"]), 3)
        self.assertIn("Node 1", res["steps"][0])
        self.assertIn("Node 2", res["steps"][1])
        self.assertIn("Node 3", res["steps"][2])

if __name__ == "__main__":
    unittest.main()
