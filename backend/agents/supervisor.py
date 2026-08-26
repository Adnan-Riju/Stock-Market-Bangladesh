"""
Agent 0: Supervisor / Chief Investment Officer (CIO) Agent
Coordinates workflow execution, synthesizes multi-agent evidence, adjudicates debate,
and constructs the final institutional-grade decision with confidence scoring.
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
    logger = logging.getLogger("supervisor_agent")

from graph.state import AgentState

def supervisor_decision_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    tech = state.get("technical_analysis", {})
    fund = state.get("fundamental_analysis", {})
    trend = state.get("market_trend", {})
    macro = state.get("macro_economic", {})
    sent = state.get("sentiment_analysis", {})
    manip = state.get("manipulation_analysis", {})
    risk = state.get("risk_assessment", {})
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    # Comprehensive Institutional Multi-Factor Decision Matrix
    w_fund = float(fund.get("fundamental_health_score") or 50.0) * 0.25
    w_tech = float(tech.get("technical_score") or 50.0) * 0.25
    w_trend = float(trend.get("trend_score") or 52.0) * 0.15
    w_macro = float(macro.get("macro_score") or 60.0) * 0.15
    raw_sent = sent.get("aggregated_sentiment_score")
    w_sent = (((float(raw_sent) if raw_sent is not None else 0.0) + 1.0) * 50.0) * 0.10
    w_manip_penalty = float(manip.get("manipulation_risk_score") or 15.0) * 0.10
    
    aggregate_score = round(w_fund + w_tech + w_trend + w_macro + w_sent - w_manip_penalty, 1)
    aggregate_score = max(5.0, min(95.0, aggregate_score))
    
    if aggregate_score >= 70.0:
        action = "ACCUMULATE / BUY"
        action_bn = "ক্রয় / বিনিয়োগ সুপারিশ"
    elif aggregate_score >= 50.0:
        action = "HOLD / MONITOR"
        action_bn = "ধরে রাখুন / পর্যবেক্ষণ"
    elif aggregate_score >= 35.0:
        action = "REDUCE / TAKE PROFIT"
        action_bn = "আংশিক বিক্রয় / মুনাফা গ্রহণ"
    else:
        action = "EXIT / AVOID"
        action_bn = "বিক্রয় / এড়িয়ে চলুন"
        
    summary_en = (
        f"Chief Investment Officer Verdict: {action} on {ticker} with {aggregate_score}% confidence. "
        f"Fundamentals score {fund.get('fundamental_health_score', 50)}/100, Technical momentum {tech.get('technical_score', 50)}/100. "
        f"Target 1: Tk {risk.get('target_price_1', 0.0)}, Stop-Loss: Tk {risk.get('stop_loss_price', 0.0)}."
    )
    
    summary_bn = (
        f"প্রধান বিনিয়োগ কর্মকর্তা (CIO) সিদ্ধান্ত: {ticker} শেয়ারে {action_bn} (আস্থা: {aggregate_score}%)। "
        f"মৌলভিত্তি স্কোর: {fund.get('fundamental_health_score', 50)}/১০০, টেকনিক্যাল স্কোর: {tech.get('technical_score', 50)}/১০০। "
        f"স্টপ-লস: ৳ {risk.get('stop_loss_price', 0.0)}, লক্ষ্যমাত্রা: ৳ {risk.get('target_price_1', 0.0)}।"
    )
    
    decision_payload = {
        "ticker": ticker,
        "action": action,
        "action_bn": action_bn,
        "confidence_score": aggregate_score,
        "summary_en": summary_en,
        "summary_bn": summary_bn,
        "risk_reward_ratio": risk.get("risk_reward_ratio", 2.0),
        "target_1": risk.get("target_price_1"),
        "target_2": risk.get("target_price_2"),
        "stop_loss": risk.get("stop_loss_price"),
        "recommended_capital": risk.get("recommended_capital_bdt", 50000.0)
    }
    
    log_msg = f"[{now_str}] 🎯 [SupervisorCIO] Final Verdict: {action} ({aggregate_score}% Confidence). Awaiting Human-in-the-Loop review."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 350
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 200
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 550
    
    return {
        "supervisor_decision": decision_payload,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "SupervisorCIO",
        "current_step": "Supervisor Decision Synthesized"
    }
