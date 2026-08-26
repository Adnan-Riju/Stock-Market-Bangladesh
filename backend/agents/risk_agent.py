"""
Agent 7: Risk & Compliance Agent
Enforces DSE-specific margin constraints, floor price distance, and stop-loss levels.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import sys
import os
import datetime

# Ensure backend root is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger("risk_agent")

from graph.state import AgentState
from tools.risk_tools import evaluate_dse_risk

def risk_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    profile = state.get("company_profile", {})
    tech = state.get("technical_analysis", {})
    fund = state.get("fundamental_analysis", {})
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    ltp = float(profile.get("base_ltp") or 100.0)
    floor_price = float(profile.get("floor_price") or (ltp * 0.95))
    category = str(profile.get("category") or "A")
    
    risk_data = evaluate_dse_risk(
        symbol=ticker,
        category=category,
        ltp=ltp,
        floor_price=floor_price,
        fundamental_score=float(fund.get("fundamental_health_score") or 50.0),
        technical_score=float(tech.get("technical_score") or 50.0),
        portfolio_capital_bdt=500000.0,
        margin_ratio=0.5
    )
    
    log_msg = f"[{now_str}] 🛡️ [RiskComplianceAgent] Sizing: {risk_data.get('recommended_allocation_pct')}% (Tk {risk_data.get('recommended_capital_bdt', 0.0):,.0f}), Stop-Loss: Tk {risk_data.get('stop_loss_price')}, Liquidity Lock: {risk_data.get('liquidity_lock_risk')}."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 220
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 120
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 340
    
    return {
        "risk_assessment": risk_data,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "RiskComplianceAgent",
        "current_step": "Risk Assessment Complete"
    }
