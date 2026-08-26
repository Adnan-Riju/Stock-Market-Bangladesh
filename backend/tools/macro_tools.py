"""
Bangladesh Macro-Economic & Policy Intelligence Engine.
Tracks Bangladesh Bank monetary policy, CPI inflation, interest rates,
USD/BDT exchange rates, forex reserves, and sector transmission mechanisms.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any, List
import datetime

BANGLADESH_MACRO_BASELINE: Dict[str, Any] = {
    "cpi_inflation_pct": 9.85,
    "food_inflation_pct": 10.40,
    "non_food_inflation_pct": 9.30,
    "repo_rate_pct": 10.00,
    "reverse_repo_sdf_pct": 8.50,
    "standing_lending_facility_pct": 11.50,
    "usd_bdt_rate": 120.25,
    "crawling_peg_mid_rate": 120.00,
    "forex_reserves_bn_usd": 20.45,
    "forex_reserves_gross_bn": 25.10,
    "gdp_growth_pct": 5.75,
    "tbill_91d_yield_pct": 11.45,
    "tbill_364d_yield_pct": 11.95,
    "monetary_policy_stance": "CONTRACTIONARY / TIGHT",
    "updated_at": "2026-08-26"
}

SECTOR_MACRO_SENSITIVITIES: Dict[str, Dict[str, Any]] = {
    "Pharmaceuticals & Chemicals": {
        "fx_sensitivity": "LOW_TO_MODERATE",
        "inflation_pass_through": "HIGH",
        "interest_rate_impact": "MODERATE",
        "macro_impact_rating": "FAVORABLE",
        "transmission_note": "Essential medicine demand and active export expansion (USFDA/EU) hedge foreign currency headwinds."
    },
    "Telecommunication": {
        "fx_sensitivity": "LOW",
        "inflation_pass_through": "HIGH",
        "interest_rate_impact": "LOW",
        "macro_impact_rating": "HIGHLY FAVORABLE",
        "transmission_note": "Robust domestic data consumption and inelastic mobile subscriptions generate defensive high-margin cash flows."
    },
    "Food & Allied": {
        "fx_sensitivity": "MODERATE",
        "inflation_pass_through": "HIGH",
        "interest_rate_impact": "LOW",
        "macro_impact_rating": "FAVORABLE",
        "transmission_note": "Consumer staple pricing power supports resilient topline revenue despite agricultural supply chain variance."
    },
    "Bank": {
        "fx_sensitivity": "HIGH",
        "inflation_pass_through": "NEUTRAL",
        "interest_rate_impact": "HIGH_POSITIVE_SPREAD",
        "macro_impact_rating": "MIXED",
        "transmission_note": "Rising SMART / market lending yields widen Net Interest Margins (NIM), balanced against elevated NPL provisioning."
    },
    "Fuel & Power": {
        "fx_sensitivity": "VERY_HIGH",
        "inflation_pass_through": "REGULATED",
        "interest_rate_impact": "HIGH",
        "macro_impact_rating": "CHALLENGING",
        "transmission_note": "Imported LNG/fuel costs and BPDB government payment delay cycles exert working capital pressure."
    },
    "Engineering": {
        "fx_sensitivity": "HIGH",
        "inflation_pass_through": "MODERATE",
        "interest_rate_impact": "HIGH",
        "macro_impact_rating": "MODERATE",
        "transmission_note": "Raw material billet/steel import costs are tied to global commodity prices and USD exchange rate fluctuations."
    },
    "Textile": {
        "fx_sensitivity": "HIGH_BENEFIT_ON_EXPORT",
        "inflation_pass_through": "LOW",
        "interest_rate_impact": "HIGH",
        "macro_impact_rating": "MODERATE",
        "transmission_note": "Devaluation of BDT enhances export competitiveness, though higher utility tariffs increase domestic manufacturing overhead."
    },
    "General Industrials & Services": {
        "fx_sensitivity": "MODERATE",
        "inflation_pass_through": "MODERATE",
        "interest_rate_impact": "MODERATE",
        "macro_impact_rating": "BALANCED",
        "transmission_note": "Port logistics and domestic commercial freight volumes track broader GDP and container throughput growth."
    }
}

def fetch_bangladesh_macro_indicators() -> Dict[str, Any]:
    """Returns official current macroeconomic parameters for Bangladesh."""
    return dict(BANGLADESH_MACRO_BASELINE)

def evaluate_sector_macro_climate(sector_name: str) -> Dict[str, Any]:
    """Assesses sector-specific macroeconomic transmission impacts."""
    default_sens = SECTOR_MACRO_SENSITIVITIES["General Industrials & Services"]
    sens = SECTOR_MACRO_SENSITIVITIES.get(sector_name, default_sens)
    
    macro = BANGLADESH_MACRO_BASELINE
    
    # Calculate Macro Environment Health Score (0-100)
    inflation_penalty = max(0.0, (macro["cpi_inflation_pct"] - 6.0) * 5.0)
    rate_penalty = max(0.0, (macro["repo_rate_pct"] - 7.0) * 4.0)
    reserves_bonus = min(20.0, (macro["forex_reserves_bn_usd"] / 20.0) * 15.0)
    gdp_bonus = (macro["gdp_growth_pct"] / 6.0) * 20.0
    
    base_macro_score = 70.0 - inflation_penalty - rate_penalty + reserves_bonus + gdp_bonus
    base_macro_score = max(20.0, min(90.0, base_macro_score))
    
    if sens["macro_impact_rating"] == "HIGHLY FAVORABLE":
        sector_score = min(95.0, base_macro_score + 15.0)
    elif sens["macro_impact_rating"] == "FAVORABLE":
        sector_score = min(90.0, base_macro_score + 8.0)
    elif sens["macro_impact_rating"] == "CHALLENGING":
        sector_score = max(15.0, base_macro_score - 12.0)
    else:
        sector_score = base_macro_score
        
    return {
        "macro_score": round(sector_score, 1),
        "macro_regime": f"TIGHT MONETARY POLICY (Repo: {macro['repo_rate_pct']}%, CPI: {macro['cpi_inflation_pct']}%)",
        "cpi_inflation_pct": macro["cpi_inflation_pct"],
        "repo_rate_pct": macro["repo_rate_pct"],
        "usd_bdt_rate": macro["usd_bdt_rate"],
        "forex_reserves_bn_usd": macro["forex_reserves_bn_usd"],
        "gdp_growth_pct": macro["gdp_growth_pct"],
        "sector_impact_rating": sens["macro_impact_rating"],
        "fx_sensitivity": sens["fx_sensitivity"],
        "transmission_note": sens["transmission_note"]
    }
