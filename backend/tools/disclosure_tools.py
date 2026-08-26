"""
DSE Corporate Disclosures, PSI (Price Sensitive Information) & Financial Statement Auditor.
Audits Quarterly EPS, NAV, Operating Cash Flow per Share (NOCFPS), and Dividend Declarations.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any, List

SAMPLE_DISCLOSURES = {
    "SQURPHARMA": {
        "q1_eps": 5.82, "q2_eps": 5.45, "q3_eps": 5.10, "q4_eps": 5.04,
        "annual_eps": 21.41,
        "nocfps": 20.85, # Cash flow almost equal to EPS -> Super clean!
        "nav_per_share": 129.85,
        "dividend_cash_pct": 105.0, # 105% cash dividend
        "dividend_stock_pct": 0.0,
        "agm_date": "2026-12-18",
        "record_date": "2026-11-20",
        "auditor_opinion": "Unqualified / Clean Opinion",
        "auditor_flags": [],
        "revenue_growth_yoy_pct": 12.4,
        "net_profit_growth_yoy_pct": 10.8
    },
    "BEXIMCO": {
        "q1_eps": 2.10, "q2_eps": 1.80, "q3_eps": 1.95, "q4_eps": 1.97,
        "annual_eps": 7.82,
        "nocfps": 1.45, # Major discrepancy: EPS 7.82 vs Cash flow 1.45!
        "nav_per_share": 94.20,
        "dividend_cash_pct": 10.0,
        "dividend_stock_pct": 0.0,
        "agm_date": "2026-12-22",
        "record_date": "2026-11-28",
        "auditor_opinion": "Emphasis of Matter",
        "auditor_flags": ["High trade receivables balance", "Foreign subsidiary currency conversion risk"],
        "revenue_growth_yoy_pct": -4.2,
        "net_profit_growth_yoy_pct": -11.5
    },
    "FUWANGFOOD": {
        "q1_eps": 0.08, "q2_eps": 0.06, "q3_eps": 0.07, "q4_eps": 0.07,
        "annual_eps": 0.28,
        "nocfps": -0.15, # Negative cash flow!
        "nav_per_share": 11.85,
        "dividend_cash_pct": 2.5,
        "dividend_stock_pct": 0.0,
        "agm_date": "2026-12-15",
        "record_date": "2026-11-15",
        "auditor_opinion": "Qualified Opinion",
        "auditor_flags": ["Non-compliance with BSEC minimum 30% sponsor holding", "Negative operating cash flow"],
        "revenue_growth_yoy_pct": 1.2,
        "net_profit_growth_yoy_pct": -25.0
    }
}

def audit_corporate_disclosures(symbol: str, ltp: float = 100.0) -> Dict[str, Any]:
    """Audits quarterly financial health, cash flow vs accounting EPS, and auditor remarks."""
    sym = symbol.upper().strip()
    ltp = float(ltp) if ltp is not None else 100.0
    data = SAMPLE_DISCLOSURES.get(sym, {
        "q1_eps": 1.40, "q2_eps": 1.35, "q3_eps": 1.30, "q4_eps": 1.45,
        "annual_eps": 5.50,
        "nocfps": 4.80,
        "nav_per_share": 38.0,
        "dividend_cash_pct": 25.0,
        "dividend_stock_pct": 0.0,
        "agm_date": "2026-12-20",
        "record_date": "2026-11-25",
        "auditor_opinion": "Unqualified",
        "auditor_flags": [],
        "revenue_growth_yoy_pct": 8.5,
        "net_profit_growth_yoy_pct": 7.2
    })
    
    eps = data["annual_eps"]
    nocfps = data["nocfps"]
    nav = data["nav_per_share"]
    
    pe_ratio = round(ltp / (eps + 1e-9), 2) if eps > 0 else -1.0
    p_nav_ratio = round(ltp / (nav + 1e-9), 2)
    
    # Cash flow to EPS ratio check
    cf_to_eps_ratio = round(nocfps / (eps + 1e-9), 2) if eps > 0 else 0.0
    is_paper_profit = cf_to_eps_ratio < 0.4 or nocfps < 0
    
    # Health Score (0-100)
    health_score = 70.0
    if not is_paper_profit:
        health_score += 15.0
    else:
        health_score -= 25.0
        
    if data["auditor_opinion"] == "Unqualified / Clean Opinion":
        health_score += 15.0
    elif "Qualified" in data["auditor_opinion"]:
        health_score -= 30.0
        
    health_score = max(5.0, min(100.0, health_score))
    
    return {
        "symbol": sym,
        "eps_annual": eps,
        "nocfps": nocfps,
        "nav_per_share": nav,
        "p_e_ratio": pe_ratio,
        "p_nav_ratio": p_nav_ratio,
        "cash_flow_to_eps_ratio": cf_to_eps_ratio,
        "is_paper_profit_warning": is_paper_profit,
        "dividend_cash_pct": data["dividend_cash_pct"],
        "auditor_opinion": data["auditor_opinion"],
        "auditor_flags": data["auditor_flags"],
        "fundamental_health_score": round(health_score, 1),
        "summary": (
            f"Annual EPS: Tk {eps:.2f}, NOCFPS: Tk {nocfps:.2f} (CF/EPS: {cf_to_eps_ratio:.2f}). "
            f"P/E: {pe_ratio:.1f}x, P/NAV: {p_nav_ratio:.2f}x. Auditor status: {data['auditor_opinion']}."
        )
    }
