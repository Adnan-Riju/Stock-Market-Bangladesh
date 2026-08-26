"""
Agent: Macro-Economic Agent
Examines Bangladesh inflation (CPI), Bangladesh Bank policy/repo interest rates,
USD/BDT exchange rates, foreign exchange reserves, GDP growth projections,
and their direct transmission mechanisms to DSE sector valuations.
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
    logger = logging.getLogger("macro_economic_agent")

from graph.state import AgentState
from tools.macro_tools import evaluate_sector_macro_climate

def macro_economic_node(state: AgentState) -> dict:
    """Evaluates sovereign macro-financial indicators and equity transmission impact."""
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    ticker = state["ticker"]
    profile = state.get("company_profile", {})
    sector = profile.get("sector", "Pharmaceuticals & Chemicals")
    
    macro_eval = evaluate_sector_macro_climate(sector)
    
    summary_en = (
        f"Macro Climate: {macro_eval['macro_regime']}. Inflation at {macro_eval['cpi_inflation_pct']}%, "
        f"USD/BDT rate at ৳ {macro_eval['usd_bdt_rate']}, Forex Reserves at ${macro_eval['forex_reserves_bn_usd']}B. "
        f"Sector Impact on {sector}: {macro_eval['sector_impact_rating']}. {macro_eval['transmission_note']}"
    )
    
    summary_bn = (
        f"সামষ্টিক অর্থনৈতিক পরিস্থিতি: মুদ্রাস্ফীতি {macro_eval['cpi_inflation_pct']}%, পলিসি রেপো রেট {macro_eval['repo_rate_pct']}%, "
        f"রিজার্ভ ${macro_eval['forex_reserves_bn_usd']} বিলিয়ন। {sector} খাতের ওপর প্রভাব: {macro_eval['sector_impact_rating']}।"
    )
    
    log_msg = (
        f"[{now_str}] 🏦 [MacroEconomicAgent] Macro Score: {macro_eval['macro_score']}/100 | "
        f"CPI: {macro_eval['cpi_inflation_pct']}% | Repo: {macro_eval['repo_rate_pct']}% | "
        f"USD/BDT: ৳{macro_eval['usd_bdt_rate']} | Sector Rating: {macro_eval['sector_impact_rating']}."
    )
    logger.info(log_msg)
    
    macro_payload = {
        "cpi_inflation_pct": macro_eval["cpi_inflation_pct"],
        "repo_rate_pct": macro_eval["repo_rate_pct"],
        "usd_bdt_rate": macro_eval["usd_bdt_rate"],
        "forex_reserves_bn_usd": macro_eval["forex_reserves_bn_usd"],
        "gdp_growth_pct": macro_eval["gdp_growth_pct"],
        "macro_regime": macro_eval["macro_regime"],
        "macro_score": macro_eval["macro_score"],
        "sector_impact_rating": macro_eval["sector_impact_rating"],
        "fx_sensitivity": macro_eval["fx_sensitivity"],
        "transmission_note": macro_eval["transmission_note"],
        "summary_en": summary_en,
        "summary_bn": summary_bn
    }
    
    return {
        "macro_economic": macro_payload,
        "execution_logs": [log_msg],
        "active_agent": "MacroEconomicAgent",
        "current_step": "Macro-Economic Evaluation Complete"
    }
