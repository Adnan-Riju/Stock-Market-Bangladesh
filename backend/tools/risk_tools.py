"""
DSE Risk & Compliance Engine.
Evaluates Floor Price distance, Circuit Breaker bounds, Margin Loan safety buffers,
Liquidity Lock Risk, and calculates Position Sizing & Stop-Loss.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any

def evaluate_dse_risk(
    symbol: str,
    category: str = "A",
    ltp: float = 100.0,
    floor_price: float = 95.0,
    fundamental_score: float = 50.0,
    technical_score: float = 50.0,
    portfolio_capital_bdt: float = 500000.0,
    margin_ratio: float = 0.5 # 1:0.5 margin loan
) -> Dict[str, Any]:
    """Calculates DSE-compliant risk parameters, position size, and forced-sale alerts."""
    
    # Safe float conversions
    ltp = float(ltp) if ltp is not None else 100.0
    floor_price = float(floor_price) if floor_price is not None else (ltp * 0.95)
    fundamental_score = float(fundamental_score) if fundamental_score is not None else 50.0
    technical_score = float(technical_score) if technical_score is not None else 50.0
    category = str(category or "A").upper()
    portfolio_capital_bdt = float(portfolio_capital_bdt) if portfolio_capital_bdt is not None else 500000.0
    margin_ratio = float(margin_ratio) if margin_ratio is not None else 0.5
    
    # 1. Floor Price Proximity & Liquidity Lock Risk
    floor_distance_pct = round(((ltp - floor_price) / max(0.01, floor_price)) * 100, 2)
    
    if floor_distance_pct <= 2.0:
        liquidity_lock_risk = "HIGH (Trapped near Floor Price / Low Exit Liquidity)"
        liquidity_score = 85.0
    elif floor_distance_pct <= 6.0:
        liquidity_lock_risk = "MODERATE"
        liquidity_score = 50.0
    else:
        liquidity_lock_risk = "LOW (Ample Liquidity Buffer)"
        liquidity_score = 20.0
        
    # 2. Category Adjustment
    category_multiplier = 1.0
    if category == "A":
        category_multiplier = 1.0
    elif category == "B":
        category_multiplier = 0.7
    elif category == "Z":
        category_multiplier = 0.2
        
    # 3. Position Sizing (Kelly / Fixed Fractional risk)
    composite_quality = (fundamental_score * 0.5) + (technical_score * 0.5)
    base_allocation_pct = min(20.0, max(2.0, (composite_quality / 100.0) * 20.0)) * category_multiplier
    
    recommended_allocation_bdt = round(portfolio_capital_bdt * (base_allocation_pct / 100.0), 2)
    max_shares_to_buy = int(recommended_allocation_bdt / max(0.01, ltp))
    
    # 4. Stop-Loss and Target Prices
    stop_loss_pct = 5.0 if category == "A" else 7.5
    stop_loss_price = max(floor_price, round(ltp * (1 - stop_loss_pct / 100.0), 2))
    
    target_1 = round(ltp * 1.08, 2)
    target_2 = round(ltp * 1.18, 2)
    risk_diff = max(0.01, ltp - stop_loss_price)
    risk_reward_ratio = round(max(0.1, min(50.0, (target_1 - ltp) / risk_diff)), 2)
    
    # 5. Margin Call Simulation
    # On 1:0.5 margin loan, forced sale occurs if equity drops below 125% of loan
    margin_call_drop_pct = round(100.0 * (1 - (margin_ratio / 0.8)), 1)
    
    return {
        "symbol": symbol.upper(),
        "ltp": ltp,
        "floor_price": floor_price,
        "floor_distance_pct": floor_distance_pct,
        "liquidity_lock_risk": liquidity_lock_risk,
        "liquidity_risk_score": liquidity_score,
        "recommended_allocation_pct": round(base_allocation_pct, 1),
        "recommended_capital_bdt": recommended_allocation_bdt,
        "recommended_shares": max_shares_to_buy,
        "stop_loss_price": stop_loss_price,
        "target_price_1": target_1,
        "target_price_2": target_2,
        "risk_reward_ratio": risk_reward_ratio,
        "margin_call_trigger_drop_pct": margin_call_drop_pct,
        "risk_rating": "LOW" if composite_quality >= 75 and liquidity_score < 40 else (
            "MODERATE" if composite_quality >= 50 else "HIGH"
        )
    }
