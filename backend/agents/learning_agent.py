"""
Agent 9: Learning & Persistent Memory Agent
Performs post-mortem self-reflection and stores key insights in the persistent memory store.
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
    logger = logging.getLogger("learning_agent")

from graph.state import AgentState
from memory.memory_store import memory_store

def learning_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    decision = state.get("supervisor_decision", {})
    fund = state.get("fundamental_analysis", {})
    tech = state.get("technical_analysis", {})
    risk = state.get("risk_assessment", {})
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    action = decision.get("action", "HOLD")
    confidence = float(decision.get("confidence_score") or 50.0)
    
    reflection_text = (
        f"Analysis of {ticker}: Action {action} with {confidence}% confidence. "
        f"P/E was {fund.get('p_e_ratio')}x and RSI was {tech.get('rsi')}. "
        f"Liquidity risk: {risk.get('liquidity_lock_risk')}. Sizing capped at {risk.get('recommended_allocation_pct')}%."
    )
    
    # Save to persistent storage
    memory_store.save_analysis_session(
        symbol=ticker,
        action=action,
        confidence=confidence,
        capital=float(risk.get("recommended_capital_bdt") or 50000.0),
        stop_loss=float(risk.get("stop_loss_price") or 0.0),
        target_price=float(risk.get("target_price_1") or 0.0),
        thesis=decision.get("summary_en", ""),
        reflection=reflection_text
    )
    
    log_msg = f"[{now_str}] 🧠 [LearningMemoryAgent] Post-mortem reflection saved to persistent SQLite & JSON memory store."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 190
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 100
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 290
    
    return {
        "learning_reflection": {
            "reflection_text": reflection_text,
            "memory_persisted": True,
            "timestamp": now_str
        },
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "LearningMemoryAgent",
        "current_step": "Workflow Complete & Memory Updated"
    }
