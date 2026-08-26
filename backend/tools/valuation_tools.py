"""
Valuation, Corporate Actions, and DSE Compliance Tools.
Provides:
1. Real-Time DSE Corporate Action Valuation & Ex-Price Predictor (Bonus, Rights, Cash Dividend, Capital Realignment)
2. End-to-End Howla, Brokerage Commission, AIT, and Break-Even Analyzer
3. A-to-Z Category Transition & Net Asset Value (NAV) Risk Screener
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any, Optional

def calculate_dse_ex_price(
    cum_price: float,
    bonus_pct: float = 10.0,
    rights_pct: float = 0.0,
    rights_price: float = 10.0,
    cash_div_bdt: float = 0.0,
    share_count: int = 100,
    reported_eps: Optional[float] = None,
    reported_nav: Optional[float] = None
) -> Dict[str, Any]:
    """
    Computes DSE Theoretical Ex-Price and Capital Structure Realignment.
    
    Formula:
      P_ex = (P_cum + (r * P_R) - Cash_Div) / (1 + b + r)
    where:
      b = bonus_pct / 100
      r = rights_pct / 100
      P_R = rights subscription price
      Cash_Div = cash dividend per share in BDT
    """
    cum_price = max(0.1, float(cum_price))
    bonus_pct = max(0.0, float(bonus_pct))
    rights_pct = max(0.0, float(rights_pct))
    rights_price = max(0.0, float(rights_price))
    cash_div_bdt = max(0.0, float(cash_div_bdt))
    share_count = max(1, int(share_count))
    
    b_ratio = bonus_pct / 100.0
    r_ratio = rights_pct / 100.0
    
    # Ex-Price Calculation
    denominator = 1.0 + b_ratio + r_ratio
    numerator = cum_price + (r_ratio * rights_price) - cash_div_bdt
    
    ex_price = round(max(0.1, numerator / max(0.001, denominator)), 2)
    
    # Share Realignment
    bonus_shares_received = round(share_count * b_ratio, 2)
    rights_shares_subscribed = round(share_count * r_ratio, 2)
    new_share_count = round(share_count + bonus_shares_received + rights_shares_subscribed, 2)
    
    # Portfolio Capital Reconciliation
    original_capital_bdt = round(share_count * cum_price, 2)
    rights_subscription_cost_bdt = round(rights_shares_subscribed * rights_price, 2)
    total_cash_invested_bdt = round(original_capital_bdt + rights_subscription_cost_bdt, 2)
    
    total_cash_div_received_bdt = round(share_count * cash_div_bdt, 2)
    realigned_holding_value_bdt = round(new_share_count * ex_price, 2)
    net_holding_value_plus_cash = round(realigned_holding_value_bdt + total_cash_div_received_bdt, 2)
    
    # Dilution impact on fundamentals
    diluted_eps = round(float(reported_eps) / denominator, 2) if reported_eps is not None else None
    diluted_nav = round(float(reported_nav) / denominator, 2) if reported_nav is not None else None
    
    # Price adjustment delta
    price_adjustment_pct = round(((ex_price - cum_price) / cum_price) * 100.0, 2)
    
    return {
        "cum_price": cum_price,
        "bonus_pct": bonus_pct,
        "rights_pct": rights_pct,
        "rights_price": rights_price,
        "cash_div_bdt": cash_div_bdt,
        "initial_share_count": share_count,
        "ex_price": ex_price,
        "bonus_shares_received": bonus_shares_received,
        "rights_shares_subscribed": rights_shares_subscribed,
        "new_share_count": int(new_share_count) if new_share_count.is_integer() else new_share_count,
        "price_adjustment_pct": price_adjustment_pct,
        "original_capital_bdt": original_capital_bdt,
        "rights_subscription_cost_bdt": rights_subscription_cost_bdt,
        "total_cash_invested_bdt": total_cash_invested_bdt,
        "total_cash_div_received_bdt": total_cash_div_received_bdt,
        "realigned_holding_value_bdt": realigned_holding_value_bdt,
        "net_holding_value_plus_cash": net_holding_value_plus_cash,
        "reported_eps": reported_eps,
        "diluted_eps": diluted_eps,
        "reported_nav": reported_nav,
        "diluted_nav": diluted_nav
    }

def calculate_dse_break_even(
    buy_price: float,
    quantity: int = 500,
    brokerage_pct: float = 0.40,
    howla_charge: float = 2.0,
    ait_pct: float = 0.05,
    cdbl_pct: float = 0.015,
    target_sell_price: Optional[float] = None
) -> Dict[str, Any]:
    """
    End-to-End Howla, Brokerage Commission, AIT, and Break-Even Analyzer for DSE trades.
    
    Friction breakdown:
    - Brokerage Commission (e.g. 0.40% on Buy and Sell)
    - Howla Charge (Fixed BDT 2.00 - 4.00 per execution slip)
    - AIT (Advance Income Tax 0.05% on sales turnover, Section 53BBB)
    - CDBL / Exchange Settlement levy (approx 0.015% - 0.02%)
    """
    buy_price = max(0.1, float(buy_price))
    quantity = max(1, int(quantity))
    brokerage_pct = max(0.05, float(brokerage_pct))
    howla_charge = max(0.0, float(howla_charge))
    ait_pct = max(0.0, float(ait_pct))
    cdbl_pct = max(0.0, float(cdbl_pct))
    
    comm_rate = brokerage_pct / 100.0
    ait_rate = ait_pct / 100.0
    cdbl_rate = cdbl_pct / 100.0
    
    # 1. Buy Outlay
    gross_buy_value = round(buy_price * quantity, 2)
    buy_commission = round(gross_buy_value * comm_rate, 2)
    buy_cdbl = round(gross_buy_value * cdbl_rate, 2)
    buy_howla = howla_charge
    total_buy_cost = round(gross_buy_value + buy_commission + buy_cdbl + buy_howla, 2)
    effective_buy_cost_per_share = round(total_buy_cost / quantity, 2)
    
    # 2. Break-Even Selling Price Formula
    # Total Buy Cost + Sell Howla = Qty * P_sell * (1 - comm_rate - ait_rate - cdbl_rate)
    sell_deduction_rate = 1.0 - (comm_rate + ait_rate + cdbl_rate)
    if sell_deduction_rate <= 0:
        sell_deduction_rate = 0.99
        
    break_even_sell_price = round((total_buy_cost + howla_charge) / (quantity * sell_deduction_rate), 2)
    min_ticks_to_break_even = int(max(0, round((break_even_sell_price - buy_price) / 0.10)))
    
    # 3. Target Sell Simulation
    if target_sell_price is None or target_sell_price <= 0:
        target_sell_price = round(buy_price * 1.08, 2)
        
    gross_sell_value = round(target_sell_price * quantity, 2)
    sell_commission = round(gross_sell_value * comm_rate, 2)
    sell_ait = round(gross_sell_value * ait_rate, 2)
    sell_cdbl = round(gross_sell_value * cdbl_rate, 2)
    sell_howla = howla_charge
    total_sell_deductions = round(sell_commission + sell_ait + sell_cdbl + sell_howla, 2)
    net_sell_proceeds = round(gross_sell_value - total_sell_deductions, 2)
    
    # Net P&L
    net_profit_loss_bdt = round(net_sell_proceeds - total_buy_cost, 2)
    net_roi_pct = round((net_profit_loss_bdt / total_buy_cost) * 100.0, 2)
    gross_gain_bdt = round(gross_sell_value - gross_buy_value, 2)
    total_friction_fees = round(buy_commission + buy_cdbl + buy_howla + total_sell_deductions, 2)
    
    return {
        "buy_price": buy_price,
        "quantity": quantity,
        "brokerage_pct": brokerage_pct,
        "howla_charge": howla_charge,
        "ait_pct": ait_pct,
        "cdbl_pct": cdbl_pct,
        "gross_buy_value": gross_buy_value,
        "buy_commission": buy_commission,
        "buy_cdbl": buy_cdbl,
        "buy_howla": buy_howla,
        "total_buy_cost": total_buy_cost,
        "effective_buy_cost_per_share": effective_buy_cost_per_share,
        "break_even_sell_price": break_even_sell_price,
        "min_ticks_to_break_even": min_ticks_to_break_even,
        "target_sell_price": target_sell_price,
        "gross_sell_value": gross_sell_value,
        "sell_commission": sell_commission,
        "sell_ait": sell_ait,
        "sell_cdbl": sell_cdbl,
        "sell_howla": sell_howla,
        "total_sell_deductions": total_sell_deductions,
        "net_sell_proceeds": net_sell_proceeds,
        "gross_gain_bdt": gross_gain_bdt,
        "net_profit_loss_bdt": net_profit_loss_bdt,
        "net_roi_pct": net_roi_pct,
        "total_friction_fees": total_friction_fees
    }

def screen_dse_category_nav_risk(
    symbol: str,
    category: str = "A",
    ltp: float = 100.0,
    nav_per_share: float = 120.0,
    eps_annual: float = 10.0,
    dividend_yield_pct: float = 5.0,
    consecutive_zero_div_years: int = 0,
    agm_compliant: bool = True,
    sponsor_director_pct: float = 35.0,
    nocfps: Optional[float] = None
) -> Dict[str, Any]:
    """
    A-to-Z Category Transition & Net Asset Value (NAV) Risk Screener.
    
    Evaluates:
    - Category Rules (A: AGM + Div>=10%, B: AGM + Div<10%, N: New, Z: AGM failure / 2-yr no div / negative equity)
    - Settlement Cycles (A/B/N: T+2, Z: T+3)
    - Margin Eligibility (A/B: Marginable if PE<40, Z: 100% Cash only)
    - Price-to-NAV (P/NAV) Valuation & Capital Impairment (NAV < Tk 10 face value)
    - Transition Downgrade / Upgrade Probability Score
    """
    symbol = str(symbol or "DSE Stock").upper()
    category = str(category or "A").upper()
    ltp = max(0.1, float(ltp))
    nav = float(nav_per_share) if nav_per_share is not None else 100.0
    eps = float(eps_annual) if eps_annual is not None else 5.0
    div_yield = float(dividend_yield_pct) if dividend_yield_pct is not None else 0.0
    sponsor_pct = float(sponsor_director_pct) if sponsor_director_pct is not None else 30.0
    
    # 1. P/NAV Valuation
    p_nav_ratio = round(ltp / max(0.01, nav), 2) if nav > 0 else 999.0
    nav_discount_premium_pct = round(((ltp - nav) / max(0.01, nav)) * 100.0, 1) if nav > 0 else 0.0
    is_capital_impaired = nav < 10.0 # NAV fell below Face Value Tk 10
    is_negative_equity = nav <= 0.0
    
    # 2. Category Compliance Audit
    compliance_flags = []
    risk_points = 0
    
    if not agm_compliant:
        compliance_flags.append("❌ Non-compliant: AGM not held within regulatory statutory timeframe")
        risk_points += 40
    else:
        compliance_flags.append("✅ Compliant: AGM held regularly")
        
    if consecutive_zero_div_years >= 2:
        compliance_flags.append(f"❌ Critical Alert: {consecutive_zero_div_years} consecutive years with 0% dividend (Automatic Z-Category Trigger)")
        risk_points += 50
    elif consecutive_zero_div_years == 1:
        compliance_flags.append("⚠️ Warning: 1 year with 0% dividend (1 year away from Z-Category downgrade)")
        risk_points += 20
    else:
        compliance_flags.append("✅ Dividend track record intact")
        
    if is_negative_equity:
        compliance_flags.append("🚨 Severe: Negative Net Asset Value / Balance Sheet insolvency")
        risk_points += 45
    elif is_capital_impaired:
        compliance_flags.append("⚠️ Capital Impairment: NAV below Face Value (৳ 10.00)")
        risk_points += 15
        
    if sponsor_pct < 30.0:
        compliance_flags.append(f"⚠️ Sponsor quota non-compliance: {sponsor_pct:.1f}% vs BSEC 30% rule")
        risk_points += 10
    else:
        compliance_flags.append(f"✅ Sponsor holding compliant ({sponsor_pct:.1f}% >= 30%)")
        
    if eps < 0:
        compliance_flags.append(f"⚠️ Loss-making operation: Reported Annual EPS is ৳ {eps:.2f}")
        risk_points += 15
        
    if nocfps is not None and nocfps < 0:
        compliance_flags.append(f"⚠️ Negative Operating Cash Flow (NOCFPS = ৳ {nocfps:.2f})")
        risk_points += 10
        
    # 3. Transition Probability & Risk Rating
    downgrade_risk_pct = min(98.0, max(2.0, float(risk_points)))
    
    # Category Specs
    if category == "Z":
        settlement_cycle = "T+3 (3 Business Days)"
        margin_loan_eligibility = "⛔ STRICT CASH ONLY (0% Margin by BSEC Rule)"
        netting_allowed = False
        circuit_breaker_band = "Restricted (Max 3% - 5%)"
        transition_projection = "Needs 10%+ dividend + regular AGM to upgrade to Category B/A"
    elif category == "B":
        settlement_cycle = "T+2 (2 Business Days)"
        margin_loan_eligibility = "⚠️ Conditionally Eligible (Subject to PE < 40 and broker policy)"
        netting_allowed = True
        circuit_breaker_band = "Standard DSE Circuit Breakers"
        transition_projection = "Upgrade to 'A' if next dividend >= 10%; Risk to 'Z' if 2-yr no div"
    elif category == "N":
        settlement_cycle = "T+2 (2 Business Days)"
        margin_loan_eligibility = "⛔ Cash Only during IPO stabilization"
        netting_allowed = True
        circuit_breaker_band = "Initial Listing Rules"
        transition_projection = "Will transition to A or B based on maiden annual dividend declaration"
    else: # Category A
        settlement_cycle = "T+2 (2 Business Days)"
        margin_loan_eligibility = "✅ Eligible for Margin Facility (up to 1:0.5 leverage)"
        netting_allowed = True
        circuit_breaker_band = "Standard DSE Circuit Breakers"
        transition_projection = "Stable Blue-Chip / Category A status unless dividend drops below 10%"
        
    return {
        "symbol": symbol,
        "current_category": category,
        "ltp": ltp,
        "nav_per_share": nav,
        "eps_annual": eps,
        "p_nav_ratio": p_nav_ratio,
        "nav_discount_premium_pct": nav_discount_premium_pct,
        "is_capital_impaired": is_capital_impaired,
        "is_negative_equity": is_negative_equity,
        "downgrade_risk_pct": downgrade_risk_pct,
        "settlement_cycle": settlement_cycle,
        "margin_loan_eligibility": margin_loan_eligibility,
        "netting_allowed": netting_allowed,
        "circuit_breaker_band": circuit_breaker_band,
        "transition_projection": transition_projection,
        "compliance_flags": compliance_flags,
        "risk_level": "CRITICAL" if downgrade_risk_pct >= 70 else ("ELEVATED" if downgrade_risk_pct >= 40 else "SAFE")
    }
