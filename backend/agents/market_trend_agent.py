"""
Agent: Market Trend Agent
Analyzes overall DSE market conditions, including DSEX/DS30/DSES index trends,
market breadth (advances/declines/unchanged issues), aggregate turnover, and overall market momentum regime.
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
    logger = logging.getLogger("market_trend_agent")

from graph.state import AgentState
from tools.dse_tools import fetch_dse_market_overview

def market_trend_node(state: AgentState) -> dict:
    """Evaluates macro market regime, index momentum, and breadth across DSE."""
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    overview = state.get("market_overview") or fetch_dse_market_overview()
    
    dsex = float(overview.get("dsex", 5640.09))
    dsex_chg = float(overview.get("dsex_change", 0.0))
    dsex_pct = float(overview.get("dsex_change_pct", 0.0))
    
    turnover = float(overview.get("total_turnover_bdt_crore", 506.72))
    adv = int(overview.get("issues_advanced", 175))
    dec = int(overview.get("issues_declined", 152))
    unc = int(overview.get("issues_unchanged", 64))
    
    total_issues = adv + dec + unc
    breadth_ratio = round(adv / max(1, dec), 2)
    adv_pct = round((adv / max(1, total_issues)) * 100, 1)
    
    # Classify Market Trend Regime
    if dsex_pct > 0.3 and breadth_ratio >= 1.2:
        regime = "BULLISH EXPANSION"
        trend_score = 80.0
        stance = "RISK-ON / ACCUMULATE"
    elif dsex_pct < -0.3 or breadth_ratio <= 0.8:
        regime = "BEARISH CONTRACTION"
        trend_score = 35.0
        stance = "DEFENSIVE / CAPITAL PRESERVATION"
    elif turnover > 600.0 and breadth_ratio >= 1.0:
        regime = "ACCUMULATION & LIQUIDITY EXPANSION"
        trend_score = 70.0
        stance = "SELECTIVE STOCK PICKING"
    else:
        regime = "RANGE-BOUND CONSOLIDATION"
        trend_score = 52.0
        stance = "NEUTRAL / WAIT FOR CATALYST"
        
    summary_en = (
        f"DSE Market Trend Regime: {regime}. DSEX stands at {dsex:,.2f} ({dsex_pct:+.2f}%), "
        f"with total turnover of ৳ {turnover:.1f} Crore. Market breadth is {breadth_ratio}:1 "
        f"({adv} Advancing vs {dec} Declining)."
    )
    
    summary_bn = (
        f"ডিএসই সার্বিক বাজার ট্রেন্ড: {regime}। ডিএসইএক্স সূচক {dsex:,.2f} পয়েন্টে ({dsex_pct:+.2f}%), "
        f"মোট লেনদেন ৳ {turnover:.1f} কোটি টাকা। মার্কেট ব্রেডথ {breadth_ratio}:১ ({adv}টি বৃদ্ধি বনাম {dec}টি পতন)।"
    )
    
    log_msg = f"[{now_str}] 📊 [MarketTrendAgent] Market Regime: {regime} | DSEX: {dsex:,.2f} ({dsex_pct:+.2f}%) | Turnover: Tk {turnover:.1f} Cr | Breadth: {breadth_ratio}:1."
    logger.info(log_msg)
    
    trend_payload = {
        "dsex_index": dsex,
        "dsex_change": dsex_chg,
        "dsex_change_pct": dsex_pct,
        "ds30_index": float(overview.get("ds30", 2126.11)),
        "total_turnover_bdt_crore": turnover,
        "issues_advanced": adv,
        "issues_declined": dec,
        "issues_unchanged": unc,
        "market_breadth_ratio": breadth_ratio,
        "advance_percentage": adv_pct,
        "market_regime": regime,
        "market_stance": stance,
        "trend_score": trend_score,
        "summary_en": summary_en,
        "summary_bn": summary_bn
    }
    
    return {
        "market_trend": trend_payload,
        "execution_logs": [log_msg],
        "active_agent": "MarketTrendAgent",
        "current_step": "Market Trend Analysis Complete"
    }
