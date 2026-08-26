"""
Agent 3: Technical & Quantitative Momentum Agent
Computes RSI, MACD, 20/50/200 EMAs, Bollinger Bands, and Support/Resistance.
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
    logger = logging.getLogger("technical_agent")

from graph.state import AgentState
from tools.dse_tools import fetch_dse_historical_ohlcv
from tools.quant_tools import analyze_technical_indicators

def technical_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    df = fetch_dse_historical_ohlcv(ticker, days=90)
    tech_results = analyze_technical_indicators(df)
    
    score = tech_results.get("technical_score", 50.0)
    rec = tech_results.get("recommendation", "HOLD")
    rsi = tech_results.get("rsi", 50.0)
    macd = float(tech_results.get("macd") or 0.0)
    
    log_msg = f"[{now_str}] 📈 [TechnicalAgent] RSI: {rsi}, MACD: {macd:.2f}, Tech Score: {score}/100. Stance: {rec}."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 240
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 120
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 360
    
    return {
        "technical_analysis": tech_results,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "TechnicalAgent",
        "current_step": "Technical Analysis Complete"
    }
