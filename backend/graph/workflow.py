"""
LangGraph Multi-Agent Workflow Engine for Bangladesh Stock Market.
Compiles the StateGraph connecting all 12 specialist agents in a coordinated pipeline.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import sys
import os

# Ensure backend root is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from typing import Optional, Dict, Any, List

from graph.state import AgentState
from agents.market_data_agent import market_data_node
from agents.market_trend_agent import market_trend_node
from agents.macro_economic_agent import macro_economic_node
from agents.fundamental_agent import fundamental_node
from agents.technical_agent import technical_node
from agents.sentiment_agent import sentiment_node
from agents.manipulation_agent import manipulation_node
from agents.debate_agent import debate_node
from agents.risk_agent import risk_node
from agents.supervisor import supervisor_decision_node
from agents.backtest_agent import backtest_node
from agents.learning_agent import learning_node

class ResilientSequentialGraph:
    """Zero-dependency fallback pipeline executor ensuring 100% uptime."""
    def __init__(self, node_list):
        self.node_list = node_list

    def invoke(self, state: AgentState) -> AgentState:
        curr = dict(state)
        for name, node_fn in self.node_list:
            upd = node_fn(curr)
            if upd:
                for k, v in upd.items():
                    if k in ["execution_logs", "debate_transcript"] and isinstance(v, list):
                        existing = curr.get(k) or []
                        curr[k] = list(existing) + v
                    else:
                        curr[k] = v
        return curr

def build_market_graph():
    """Builds and compiles the 12-agent multi-agent workflow."""
    node_sequence = [
        ("market_data", market_data_node),
        ("market_trend", market_trend_node),
        ("macro_economic", macro_economic_node),
        ("fundamental", fundamental_node),
        ("technical", technical_node),
        ("sentiment", sentiment_node),
        ("manipulation", manipulation_node),
        ("debate", debate_node),
        ("risk", risk_node),
        ("supervisor", supervisor_decision_node),
        ("backtest", backtest_node),
        ("learning", learning_node)
    ]
    
    try:
        from langgraph.graph import StateGraph, START, END
        workflow = StateGraph(AgentState)
        
        # Add Agent Nodes
        for name, node_fn in node_sequence:
            workflow.add_node(name, node_fn)
            
        # Define Sequential Execution Edges
        workflow.add_edge(START, "market_data")
        workflow.add_edge("market_data", "market_trend")
        workflow.add_edge("market_trend", "macro_economic")
        workflow.add_edge("macro_economic", "fundamental")
        workflow.add_edge("fundamental", "technical")
        workflow.add_edge("technical", "sentiment")
        workflow.add_edge("sentiment", "manipulation")
        workflow.add_edge("manipulation", "debate")
        workflow.add_edge("debate", "risk")
        workflow.add_edge("risk", "supervisor")
        workflow.add_edge("supervisor", "backtest")
        workflow.add_edge("backtest", "learning")
        workflow.add_edge("learning", END)
        
        return workflow.compile()
    except Exception:
        return ResilientSequentialGraph(node_sequence)

# Compile global app instance
market_agentic_app = build_market_graph()

def run_dse_analysis(ticker: Optional[str] = "SQURPHARMA", human_approved: bool = True) -> AgentState:
    """Executes the full multi-agent workflow for a given DSE ticker."""
    clean_ticker = str(ticker).upper().strip() if ticker else "SQURPHARMA"
    if not clean_ticker or clean_ticker == "NONE":
        clean_ticker = "SQURPHARMA"

    initial_state: AgentState = {
        "ticker": clean_ticker,
        "company_profile": {},
        "market_overview": {},
        "market_data": {},
        "market_trend": {},
        "macro_economic": {},
        "technical_analysis": {},
        "fundamental_analysis": {},
        "sentiment_analysis": {},
        "manipulation_analysis": {},
        "bull_thesis": {},
        "bear_thesis": {},
        "debate_transcript": [],
        "risk_assessment": {},
        "supervisor_decision": {},
        "human_approved": human_approved,
        "backtest_result": {},
        "learning_reflection": {},
        "execution_logs": [],
        "token_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "active_agent": "START",
        "current_step": "Workflow Initialized"
    }
    
    final_state = market_agentic_app.invoke(initial_state)
    return final_state
