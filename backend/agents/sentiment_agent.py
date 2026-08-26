"""
Agent 4: Bangla NLP & Retail Sentiment Agent
Processes Bengali financial news, circulars, and social rumor indicators.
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
    logger = logging.getLogger("sentiment_agent")

from graph.state import AgentState
from tools.bangla_nlp import fetch_bangla_news_intelligence

def sentiment_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    sent_results = fetch_bangla_news_intelligence(ticker)
    score = sent_results.get("aggregated_sentiment_score", 0.0)
    rumor_risk = sent_results.get("rumor_risk_pct", 0.0)
    log_msg = f"[{now_str}] 🇧🇩 [BanglaSentimentAgent] Overall Sentiment: {sent_results.get('sentiment_en', 'NEUTRAL')} (Score: {score:+.2f}), Rumor Risk: {rumor_risk:.1f}%."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 220
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 110
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 330
    
    return {
        "sentiment_analysis": sent_results,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "BanglaSentimentAgent",
        "current_step": "Bangla Sentiment Analysis Complete"
    }
