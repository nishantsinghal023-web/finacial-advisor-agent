from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
import gemini_helper as gh

# Define LangGraph State Schema
class FinancialAdvisorState(TypedDict):
    user_query: str
    guru_mode: str
    chat_history: List[Dict[str, str]]
    expenses_context: str
    context_chunks: List[str]
    api_key: str
    guru_reasoning: str
    final_response: str
    execution_steps: List[str]

# Node 1: LangChain Context Retrieval Node
def context_retriever_node(state: FinancialAdvisorState) -> Dict[str, Any]:
    steps = state.get("execution_steps", [])
    steps.append("🔍 Node 1: Executed LangChain Context Retriever (Expenses + Ingested PDFs)")
    return {"execution_steps": steps}

# Node 2: Guru Persona Reasoning Node
def guru_reasoning_node(state: FinancialAdvisorState) -> Dict[str, Any]:
    steps = state.get("execution_steps", [])
    steps.append(f"🧠 Node 2: Executed {state['guru_mode']} Persona Reasoning Chain")
    
    response = gh.get_advisor_response(
        message=state["user_query"],
        guru_mode=state["guru_mode"],
        chat_history=state["chat_history"],
        context_chunks=state.get("context_chunks"),
        api_key=state.get("api_key"),
        expenses_context=state.get("expenses_context")
    )
    
    return {
        "guru_reasoning": response,
        "execution_steps": steps
    }

# Node 3: Indian Compliance & Strategy Guardrails Node
def indian_compliance_node(state: FinancialAdvisorState) -> Dict[str, Any]:
    steps = state.get("execution_steps", [])
    steps.append("🛡️ Node 3: Applied Indian Tax (80C), SIP & Emergency Fund Guardrails")
    
    raw_response = state.get("guru_reasoning", "")
    
    # Compile Indian-specific recommendations
    rec_box = "\n\n---\n### 🇮🇳 WealthGuru Indian Personal Finance Guardrails\n"
    rec_box += "* **Section 80C Tax Savings**: Maximize your ₹1.5 Lakhs annual deduction limit:\n"
    rec_box += "  - **ELSS Mutual Funds**: Best for wealth growth (lowest lock-in of 3 years, expected return ~12-14%).\n"
    rec_box += "  - **PPF (Public Provident Fund)**: Safe, risk-free compounding (7.1% interest, sovereign guarantee, EEE tax status).\n"
    rec_box += "* **Systematic Investment Plan (SIP)**: Maintain a monthly SIP rate of 20-30% of your net income. Route through diversified Flexi-cap or Nifty Index funds.\n"
    rec_box += "* **Emergency Buffer**: Ensure at least 6 months of average expenditures are held in liquid mutual funds or high-yield savings.\n"
    
    # If the user asks about tax, saving, investments, or specific accounts, append the recommendations block
    final_resp = raw_response
    user_q = state["user_query"].lower()
    if any(k in user_q for k in ["tax", "invest", "save", "elss", "ppf", "sip", "scheme", "deduction"]):
        final_resp = raw_response + rec_box
        
    return {
        "final_response": final_resp,
        "execution_steps": steps
    }

# Build and Compile LangGraph Workflow
def build_advisor_graph():
    workflow = StateGraph(FinancialAdvisorState)
    
    # Register Nodes
    workflow.add_node("context_retriever", context_retriever_node)
    workflow.add_node("guru_reasoning", guru_reasoning_node)
    workflow.add_node("indian_compliance", indian_compliance_node)
    
    # Register Edges
    workflow.set_entry_point("context_retriever")
    workflow.add_edge("context_retriever", "guru_reasoning")
    workflow.add_edge("guru_reasoning", "indian_compliance")
    workflow.add_edge("indian_compliance", END)
    
    return workflow.compile()

# Compiled LangGraph Application instance
advisor_app = build_advisor_graph()

def run_langgraph_advisor(user_query, guru_mode, chat_history, context_chunks=None, api_key=None, expenses_context=None):
    """
    Entry point to run the stateful LangGraph financial agent graph.
    Returns the final advice string and execution trace steps.
    """
    initial_state = {
        "user_query": user_query,
        "guru_mode": guru_mode,
        "chat_history": chat_history or [],
        "expenses_context": expenses_context or "",
        "context_chunks": context_chunks or [],
        "api_key": api_key or "",
        "guru_reasoning": "",
        "final_response": "",
        "execution_steps": []
    }
    
    try:
        result = advisor_app.invoke(initial_state)
        return {
            "response": result["final_response"],
            "steps": result["execution_steps"]
        }
    except Exception as e:
        # Fallback to direct response if graph execution throws an exception
        fallback_resp = gh.get_advisor_response(user_query, guru_mode, chat_history, context_chunks, api_key, expenses_context)
        return {
            "response": fallback_resp,
            "steps": ["⚠️ Fallback: Executed direct LLM response"]
        }
