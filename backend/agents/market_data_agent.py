"""
Agent 1: Market Data & Scraper Agent
Scrapes DSE real-time prices, historical OHLCV, and calculates circuit breaker limits.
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
    logger = logging.getLogger("market_data_agent")

from graph.state import AgentState
from tools.dse_tools import fetch_dse_company_profile, fetch_dse_historical_ohlcv, fetch_dse_market_overview

def market_data_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    # 1. Fetch company profile & market overview
    profile = fetch_dse_company_profile(ticker)
    market_overview = fetch_dse_market_overview()
    df_ohlcv = fetch_dse_historical_ohlcv(ticker, days=90)
    
    ltp = float(profile.get("base_ltp") or 100.0)
    
    log_msg = f"[{now_str}] 📊 [MarketDataAgent] Ingested 90-day OHLCV for {ticker}. Current LTP: Tk {ltp:.2f}. Category: {profile.get('category')}."
    logger.info(log_msg)
    
    # Record token usage estimation
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 180
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 90
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 270
    
    return {
        "company_profile": profile,
        "market_overview": market_overview,
        "market_data": {
            "ltp": ltp,
            "floor_price": profile.get("floor_price", ltp * 0.95),
            "category": profile.get("category", "A"),
            "data_points": len(df_ohlcv)
        },
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "MarketDataAgent",
        "current_step": "Market Data Ingested"
    }
