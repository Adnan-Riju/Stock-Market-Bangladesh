"""
LangGraph Shared AgentState Definition for Bangladesh Stock Market AI Workforce.
Tracks multi-agent context, analysis results, debate transcripts, HITL state,
execution logs, token counters, and persistent memory pointers.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any, List, Optional, TypedDict, Annotated
import operator

class AgentState(TypedDict):
    # Core Context
    ticker: str
    company_profile: Dict[str, Any]
    market_overview: Dict[str, Any]
    
    # Specialized Agent Outputs
    market_data: Dict[str, Any]
    market_trend: Dict[str, Any]
    macro_economic: Dict[str, Any]
    technical_analysis: Dict[str, Any]
    fundamental_analysis: Dict[str, Any]
    sentiment_analysis: Dict[str, Any]
    manipulation_analysis: Dict[str, Any]
    
    # Debate & Strategy
    bull_thesis: Dict[str, Any]
    bear_thesis: Dict[str, Any]
    debate_transcript: Annotated[List[Dict[str, str]], operator.add]
    
    # Risk & Synthesis
    risk_assessment: Dict[str, Any]
    supervisor_decision: Dict[str, Any]
    
    # Execution & Reflection
    human_approved: bool
    backtest_result: Dict[str, Any]
    learning_reflection: Dict[str, Any]
    
    # Observability & Tracing
    execution_logs: Annotated[List[str], operator.add]
    token_usage: Dict[str, int]
    active_agent: str
    current_step: str
