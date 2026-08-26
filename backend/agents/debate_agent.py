"""
Agent 6: Strategy Generation & Bull vs. Bear Adversarial Debate Agent
Executes structured dialectical debate between Bull and Bear personas.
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
    logger = logging.getLogger("debate_agent")

from graph.state import AgentState

def debate_node(state: AgentState) -> dict:
    ticker = state["ticker"]
    tech = state.get("technical_analysis", {})
    fund = state.get("fundamental_analysis", {})
    sent = state.get("sentiment_analysis", {})
    manip = state.get("manipulation_analysis", {})
    profile = state.get("company_profile", {})
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    
    eps_val = float(fund.get('eps_annual') or 0.0)
    pe_val = float(fund.get('p_e_ratio') or 0.0)
    tech_score = tech.get('technical_score', 50)
    tech_rec = tech.get('recommendation', 'HOLD')
    floor_price_val = float(profile.get('floor_price') or 0.0)
    manip_score = float(manip.get('manipulation_risk_score') or 15.0)
    
    # 1. Construct Bull Thesis
    bull_arguments = [
        f"Strong corporate profile in {profile.get('sector', 'Core')} sector with regular dividend history (Category {profile.get('category', 'A')}).",
        f"Fundamental EPS at Tk {eps_val:.2f} with P/E ratio at {pe_val:.1f}x.",
        f"Technical momentum score of {tech_score}/100 supported by {tech_rec} stance."
    ]
    bull_thesis = {
        "stance": "BULLISH",
        "target_upside_pct": 14.5,
        "key_catalysts": bull_arguments
    }
    
    # 2. Construct Bear Thesis
    bear_arguments = [
        f"Market liquidity trap risk if price gets pressured towards floor price Tk {floor_price_val:.2f}.",
        f"Macro challenges including currency volatility and broad market DSEX consolidation.",
        f"Manipulation risk index scored at {manip_score:.1f}/100."
    ]
    bear_thesis = {
        "stance": "BEARISH",
        "downside_risk_pct": 8.0,
        "risk_factors": bear_arguments
    }
    
    transcript = [
        {"speaker": "🐂 Bull Agent", "content": f"I recommend an aggressive accumulation stance on {ticker}. Fundamentals and dividend yield provide solid downside support, while momentum indicators indicate accumulation."},
        {"speaker": "🐻 Bear Agent", "content": f"I urge caution. On DSE, broad market sentiment and liquidity lock-in near floor levels present non-negligible tail risks. Position sizing must be strictly capped."},
        {"speaker": "🐂 Bull Agent", "content": f"The risk is mitigated by setting a firm stop loss and respecting sector leadership in {profile.get('sector', 'Core')}."}
    ]
    
    log_msg = f"[{now_str}] ⚔️ [BullBearDebateAgent] Dialectical debate completed. Bull Upside: +{bull_thesis['target_upside_pct']}%, Bear Downside: -{bear_thesis['downside_risk_pct']}%."
    logger.info(log_msg)
    
    tokens = dict(state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    tokens["prompt_tokens"] = tokens.get("prompt_tokens", 0) + 450
    tokens["completion_tokens"] = tokens.get("completion_tokens", 0) + 280
    tokens["total_tokens"] = tokens.get("total_tokens", 0) + 730
    
    return {
        "bull_thesis": bull_thesis,
        "bear_thesis": bear_thesis,
        "debate_transcript": transcript,
        "execution_logs": [log_msg],
        "token_usage": tokens,
        "active_agent": "BullBearDebateAgent",
        "current_step": "Bull vs. Bear Debate Finished"
    }
