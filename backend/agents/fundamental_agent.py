"""
Agent 2: Fundamental & Corporate Disclosure Auditor Agent
Audits Quarterly EPS, NAV, NOCFPS (Cash Flow vs Profit), and Auditor Opinions.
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
    logger = logging.getLogger("fundamental_agent")

from graph.state import AgentState
from tools.disclosure_tools import audit_corporate_disclosures

def fundamental_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    profile = state.get("company_profile", {})
    ltp = float(profile.get("base_ltp") or 100.0)
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    fund_results = audit_corporate_disclosures(ticker, ltp)
    score = fund_results.get("fundamental_health_score", 70.0)
    
    paper_profit_warning = "⚠️ Paper Profit Risk!" if fund_results.get("is_paper_profit_warning") else "✅ Clean Cash Conversion"
    
    log_msg = f"[{now_str}] 📑 [FundamentalAgent] EPS: Tk {fund_results.get('eps_annual')}, NAV: Tk {fund_results.get('nav_per_share')}, Health Score: {score}/100. {paper_profit_warning}."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 260
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 140
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 400
    
    return {
        "fundamental_analysis": fund_results,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "FundamentalAgent",
        "current_step": "Fundamental Analysis Complete"
    }
