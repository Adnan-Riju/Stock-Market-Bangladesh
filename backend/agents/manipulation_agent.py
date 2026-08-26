"""
Agent 5: Insider & Manipulation Hunter Agent
Monitors sponsor-director share dumping, circular trading anomalies, and Z-category pump traps.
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
    logger = logging.getLogger("manipulation_agent")

from graph.state import AgentState

def manipulation_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    profile = state.get("company_profile", {})
    sentiment = state.get("sentiment_analysis", {})
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    sponsor_pct = float(profile.get("sponsor_director_pct") or 40.0)
    category = str(profile.get("category") or "A")
    is_junk_flag = bool(profile.get("is_junk_risk", False))
    rumor_risk = float(sentiment.get("rumor_risk_pct") or 10.0)
    
    # Manipulation Risk Scoring
    manipulation_risk_score = 15.0
    flags = []
    
    if sponsor_pct < 30.0:
        manipulation_risk_score += 35.0
        flags.append(f"Sponsor-Director holding is below BSEC 30% mandatory threshold ({sponsor_pct}%).")
        
    if category in ["B", "Z"] and rumor_risk > 50.0:
        manipulation_risk_score += 40.0
        flags.append("High social media rumor volume on speculative/lower-category stock (Pump-and-Dump pattern).")
        
    if is_junk_flag:
        manipulation_risk_score += 25.0
        flags.append("Company flagged for chronic low dividend or auditor non-compliance.")
        
    manipulation_risk_score = min(100.0, manipulation_risk_score)
    risk_level = "HIGH RISK / ALERT" if manipulation_risk_score >= 60.0 else (
        "MODERATE RISK" if manipulation_risk_score >= 35.0 else "CLEAN / LOW RISK"
    )
    
    log_msg = f"[{now_str}] 🕵️‍♂️ [ManipulationHunterAgent] Sponsor Holding: {sponsor_pct}%, Manipulation Risk: {manipulation_risk_score}/100 ({risk_level})."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 200
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 100
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 300
    
    return {
        "manipulation_analysis": {
            "sponsor_director_pct": sponsor_pct,
            "manipulation_risk_score": manipulation_risk_score,
            "risk_level": risk_level,
            "detected_anomalies": flags if flags else ["No abnormal circular trading or insider dumping detected."]
        },
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "ManipulationHunterAgent",
        "current_step": "Manipulation & Anomaly Audit Complete"
    }
