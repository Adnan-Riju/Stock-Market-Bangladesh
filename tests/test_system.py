# pyright: reportMissingImports=false, reportMissingModuleSource=false
import sys
import os

# Enable UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from graph.workflow import run_dse_analysis
from memory.memory_store import memory_store
from tools.dse_tools import fetch_dse_company_profile, fetch_dse_historical_ohlcv
from tools.quant_tools import analyze_technical_indicators
from tools.bangla_nlp import analyze_bangla_sentiment
from agents.chat_agent import chat_agent

def test_dse_tools():
    """1. Test DSE Profile & Historical Data Generator."""
    profile = fetch_dse_company_profile("SQURPHARMA")
    assert profile["symbol"] == "SQURPHARMA"
    assert profile["category"] == "A"
    
    df = fetch_dse_historical_ohlcv("SQURPHARMA", days=60)
    assert len(df) == 60
    assert "close" in df.columns
    assert "volume" in df.columns

def test_quant_tools():
    """2. Test Quant & Technical Indicators."""
    df = fetch_dse_historical_ohlcv("SQURPHARMA", days=60)
    tech = analyze_technical_indicators(df)
    assert "rsi" in tech
    assert "macd" in tech
    assert "technical_score" in tech
    assert 0.0 <= tech["technical_score"] <= 100.0

def test_bangla_nlp():
    """3. Test Bangla Financial Sentiment & Rumor NLP."""
    bn_test = analyze_bangla_sentiment("স্কয়ার ফার্মার বার্ষিক নিট মুনাফায় রেকর্ড লভ্যাংশ বৃদ্ধি ও নতুন কারখানা স্থাপন")
    assert bn_test["sentiment_en"] == "BULLISH"
    assert "sentiment_bn" in bn_test

def test_workflow_execution():
    """4. Test Full LangGraph Multi-Agent Workflow."""
    result = run_dse_analysis("SQURPHARMA", human_approved=True)
    assert "supervisor_decision" in result
    assert result["supervisor_decision"]["action"] in [
        "ACCUMULATE / BUY", 
        "HOLD / MONITOR", 
        "REDUCE / TAKE PROFIT", 
        "EXIT / AVOID"
    ]
    assert len(result["debate_transcript"]) >= 2
    assert result["token_usage"]["total_tokens"] > 0

def test_memory_persistence():
    """5. Test Persistent Memory Store."""
    mem = memory_store.get_all_memory()
    assert mem.get("total_analyses_conducted", 0) >= 1

def test_chat_agent():
    """6. Test AI Discussion Chat Agent with Personas & Context."""
    state = run_dse_analysis("SQURPHARMA", human_approved=True)
    
    # Test CIO English Query
    cio_res = chat_agent.chat("Should I buy at the current price?", state=state, persona_key="cio")
    assert "response" in cio_res
    assert len(cio_res["response"]) > 20
    assert cio_res["persona"] == "cio"
    
    # Test Floor price query
    floor_res = chat_agent.chat("What is the floor price risk?", state=state, persona_key="bear")
    assert "floor" in floor_res["response"].lower() or "ফ্লোর" in floor_res["response"]
    
    # Test Bangla Expert Query
    bn_res = chat_agent.chat("এই কোম্পানির আর্থিক অবস্থা এবং ক্যাশ ফ্লো কেমন?", state=state, persona_key="bangla")
    assert "response" in bn_res
    assert len(bn_res["response"]) > 20

from tools.valuation_tools import (
    calculate_dse_ex_price,
    calculate_dse_break_even,
    screen_dse_category_nav_risk
)

def test_valuation_tools():
    """7. Test DSE Corporate Action Ex-Price, Howla Break-Even, and Category NAV Screener."""
    # A. Corporate Action Ex-Price
    ex = calculate_dse_ex_price(cum_price=150.0, bonus_pct=10.0, rights_pct=0.0, share_count=100)
    assert ex["ex_price"] == 136.36
    assert ex["new_share_count"] == 110
    assert ex["bonus_shares_received"] == 10
    assert ex["original_capital_bdt"] == 15000.0
    
    # Ex-Price with Rights and Cash Dividend
    ex_rights = calculate_dse_ex_price(cum_price=100.0, bonus_pct=10.0, rights_pct=20.0, rights_price=10.0, cash_div_bdt=2.0)
    assert ex_rights["ex_price"] > 0
    assert ex_rights["new_share_count"] == 130
    
    # B. Howla & Break-Even
    be = calculate_dse_break_even(buy_price=150.0, quantity=500, brokerage_pct=0.40, howla_charge=2.0, ait_pct=0.05)
    assert be["total_buy_cost"] > 75000.0
    assert be["break_even_sell_price"] > 150.0
    assert be["effective_buy_cost_per_share"] > 150.0
    assert be["net_profit_loss_bdt"] is not None
    
    # C. Category & NAV Risk
    cat = screen_dse_category_nav_risk(symbol="SQURPHARMA", category="A", ltp=217.9, nav_per_share=157.88, eps_annual=23.29)
    assert cat["current_category"] == "A"
    assert cat["settlement_cycle"] == "T+2 (2 Business Days)"
    assert cat["p_nav_ratio"] > 0
    assert cat["risk_level"] == "SAFE"

def test_hybrid_chat_agent_cards():
    """8. Test AI Chat Agent Hybrid Calculator Card Triggering."""
    state = run_dse_analysis("SQURPHARMA", human_approved=True)
    
    # Ex-Price trigger
    ex_chat = chat_agent.chat("Calculate theoretical ex-price and corporate action bonus realignment", state=state, persona_key="actuary")
    assert ex_chat["card_type"] == "ex_price"
    assert ex_chat["card_data"] is not None
    assert ex_chat["card_data"]["symbol"] == "SQURPHARMA"
    
    # Break-even trigger
    be_chat = chat_agent.chat("Analyze Howla charge, brokerage commission and break-even price", state=state, persona_key="actuary")
    assert be_chat["card_type"] == "break_even"
    assert be_chat["card_data"] is not None
    
    # Category transition trigger
    cat_chat = chat_agent.chat("Screen category transition risk and NAV erosion audit", state=state, persona_key="actuary")
    assert cat_chat["card_type"] == "category_nav"
    assert cat_chat["card_data"] is not None

from tools.dse_tools import fetch_dse_birds_eye_treemap_data, fetch_dse_live_share_price_matrix

def test_birds_eye_treemap():
    """9. Test DSE Bird's Eye View Treemap Data Engine."""
    tree_res = fetch_dse_birds_eye_treemap_data()
    assert "df" in tree_res
    assert "sectors" in tree_res
    assert len(tree_res["df"]) > 0
    assert "symbol" in tree_res["df"].columns
    assert "sector" in tree_res["df"].columns
    assert "clamped_color" in tree_res["df"].columns
    assert tree_res["total_stocks"] > 0
    assert "Bank" in tree_res["sectors"]
    assert len(tree_res["sectors"]["Bank"]["tickers"]) > 0

def test_live_share_price_matrix():
    """10. Test Unified AmarStock Live Share Price Matrix & 1-Click Filters."""
    # All
    all_rows = fetch_dse_live_share_price_matrix("All")
    assert len(all_rows) > 0
    assert "trading_code" in all_rows[0]
    assert "ltp" in all_rows[0]
    assert "pct" in all_rows[0]
    assert "open" in all_rows[0]
    assert "high" in all_rows[0]
    assert "low" in all_rows[0]
    assert "close" in all_rows[0]
    assert "ycp" in all_rows[0]
    assert "change" in all_rows[0]
    assert "trade" in all_rows[0]
    assert "value_mn" in all_rows[0]
    assert "volume" in all_rows[0]
    assert "cat" in all_rows[0]
    assert "audited_pe" in all_rows[0]

    # Gainers (pct > 0 and descending)
    gainers = fetch_dse_live_share_price_matrix("Gainers")
    if len(gainers) > 1:
        assert gainers[0]["pct"] >= gainers[1]["pct"]
        assert all(g["pct"] > 0 for g in gainers)

    # Losers (pct < 0 and ascending)
    losers = fetch_dse_live_share_price_matrix("Losers")
    if len(losers) > 1:
        assert losers[0]["pct"] <= losers[1]["pct"]
        assert all(l["pct"] < 0 for l in losers)

    # DS30
    ds30 = fetch_dse_live_share_price_matrix("DS30")
    assert len(ds30) > 0

    # SME
    sme = fetch_dse_live_share_price_matrix("SME")
    assert len(sme) > 0

from agents.market_trend_agent import market_trend_node
from agents.macro_economic_agent import macro_economic_node
from tools.macro_tools import fetch_bangladesh_macro_indicators, evaluate_sector_macro_climate

def test_market_trend_agent():
    """11. Test Market Trend & DSEX Index Breadth Agent."""
    state = {"ticker": "SQURPHARMA", "market_overview": {}}
    res = market_trend_node(state)
    assert "market_trend" in res
    assert "dsex_index" in res["market_trend"]
    assert "market_regime" in res["market_trend"]
    assert res["market_trend"]["market_breadth_ratio"] > 0

def test_macro_economic_agent():
    """12. Test Macro-Economic & Policy Transmission Agent."""
    state = {"ticker": "SQURPHARMA", "company_profile": {"sector": "Pharmaceuticals & Chemicals"}}
    res = macro_economic_node(state)
    assert "macro_economic" in res
    assert res["macro_economic"]["cpi_inflation_pct"] > 0
    assert res["macro_economic"]["repo_rate_pct"] == 10.00
    assert "sector_impact_rating" in res["macro_economic"]

from tools.rumor_verifier import verify_dse_rumor_and_predict

def test_rumor_verifier_tool():
    """13. Test DSE Fake News & Rumor Forensic Engine."""
    claim = "People on Facebook/Telegram are saying SQURPHARMA is signing a 500 Crore export deal and will give 50% bonus share!"
    res = verify_dse_rumor_and_predict(claim_text=claim, ticker="SQURPHARMA")
    assert res["ticker"] == "SQURPHARMA"
    assert "credibility_score" in res
    assert "rumor_risk_score" in res
    assert "verdict" in res
    assert "short_term_prediction" in res
    assert "medium_term_prediction" in res
    assert len(res["red_flags"]) > 0

    # Test in Chat Agent
    chat_res = chat_agent.chat(claim, persona_key="manipulation")
    assert chat_res["card_type"] == "rumor_forensic"
    assert chat_res["card_data"] is not None
    assert "verdict" in chat_res["card_data"]

from tools.signals_tools import generate_dse_buy_sell_signals, calculate_portfolio_pnl_metrics
from tools.dse_tools import fetch_live_dse_prices

def test_buy_sell_signals_and_portfolio_pnl():
    """14. Test AI Buy/Sell Signals & Portfolio Real-Time P&L Engine."""
    # A. Buy/Sell Signals
    signals = generate_dse_buy_sell_signals()
    assert "buy_signals" in signals
    assert "sell_signals" in signals
    assert len(signals["buy_signals"]) >= 3
    assert len(signals["sell_signals"]) >= 2
    
    # Check top buy signal structure
    top_buy = signals["buy_signals"][0]
    assert "symbol" in top_buy
    assert "target_price" in top_buy
    assert "profit_potential_pct" in top_buy
    assert "stop_loss" in top_buy
    assert top_buy["action"] == "BUY"
    
    # Check top sell signal structure
    top_sell = signals["sell_signals"][0]
    assert "symbol" in top_sell
    assert "target_price" in top_sell
    assert "profit_potential_pct" in top_sell
    assert top_sell["action"] == "SELL"

    # B. Portfolio Holdings & P&L Calculation
    demo_email = "adnan@dse.com.bd"
    holdings = memory_store.get_user_holdings(demo_email)
    assert len(holdings) > 0
    
    live_px = fetch_live_dse_prices()
    pnl_res = calculate_portfolio_pnl_metrics(holdings, live_px)
    assert "total_invested_bdt" in pnl_res
    assert "total_current_value_bdt" in pnl_res
    assert "total_pnl_bdt" in pnl_res
    assert "total_pnl_pct" in pnl_res
    assert "enriched_holdings" in pnl_res
    assert len(pnl_res["enriched_holdings"]) == len(holdings)
    
    first_h = pnl_res["enriched_holdings"][0]
    assert "pnl_bdt" in first_h
    assert "status" in first_h
    assert first_h["status"] in ["PROFIT", "LOSS", "BREAKEVEN"]

    # C. Test Buy & Sell trade execution in memory store
    test_email = "pnl_test_user@dse.com.bd"
    # Buy 100 shares
    buy_res = memory_store.add_or_update_holding(test_email, "SQURPHARMA", 100, 200.0, "Test Position")
    assert buy_res["success"] is True
    
    user_h = memory_store.get_user_holdings(test_email)
    assert len(user_h) == 1
    assert user_h[0]["symbol"] == "SQURPHARMA"
    assert user_h[0]["shares"] == 100
    
    # Sell 50 shares
    sell_res = memory_store.sell_holding(test_email, "SQURPHARMA", 50, 220.0)
    assert sell_res["success"] is True
    assert sell_res["realized_pnl"] == 1000.0  # (220 - 200) * 50
    assert sell_res["realized_pnl_pct"] == 10.0
    
    # Verify remaining 50 shares
    rem_h = memory_store.get_user_holdings(test_email)
    assert len(rem_h) == 1
    assert rem_h[0]["shares"] == 50
    
    # Clean up test user
    memory_store.delete_holding(test_email, rem_h[0]["id"])

def run_all_tests():
    print("=== Running System Integration Tests ===")
    print("1. Testing DSE Profile & Historical Data...")
    test_dse_tools()
    print("   -> DSE Tools Passed!")
    
    print("2. Testing Technical Indicators (RSI, MACD, EMA)...")
    test_quant_tools()
    print("   -> Quant Tools Passed!")
    
    print("3. Testing Bangla Financial Sentiment...")
    test_bangla_nlp()
    print("   -> Bangla NLP Passed!")
    
    print("4. Executing Full 12-Agent LangGraph Multi-Agent Graph...")
    test_workflow_execution()
    print("   -> LangGraph Multi-Agent Workflow (12 Agents) Passed!")
    
    print("5. Testing Persistent Memory Store...")
    test_memory_persistence()
    print("   -> Memory Store Persistence Passed!")
    
    print("6. Testing AI Discussion Chat Agent & Personas...")
    test_chat_agent()
    print("   -> AI Discussion Chatbot Passed!")
    
    print("7. Testing DSE Valuation & Corporate Actions Engine...")
    test_valuation_tools()
    print("   -> Valuation Tools Passed!")
    
    print("8. Testing Hybrid In-Chat Calculator Cards...")
    test_hybrid_chat_agent_cards()
    print("   -> Hybrid In-Chat Calculator Cards Passed!")
    
    print("9. Testing DSE Bird's Eye View Treemap Engine...")
    test_birds_eye_treemap()
    print("   -> Bird's Eye View Treemap Passed!")
    
    print("10. Testing AmarStock Live Share Price Matrix & 1-Click Filters...")
    test_live_share_price_matrix()
    print("   -> AmarStock Live Share Price Matrix Passed!")
    
    print("11. Testing 📊 Market Trend Agent (DSEX & Breadth)...")
    test_market_trend_agent()
    print("   -> Market Trend Agent Passed!")
    
    print("12. Testing 🏦 Macro-Economic Agent (Inflation, Policy Rate, FX)...")
    test_macro_economic_agent()
    print("   -> Macro-Economic Agent Passed!")
    
    print("13. Testing 🕵️ DSE Fake News & Rumor Forensic Engine...")
    test_rumor_verifier_tool()
    print("   -> Rumor & Fake News Forensic Analyzer Passed!")

    print("14. Testing 💰 AI Buy/Sell Signals & Real-Time Profit/Loss (P&L) Engine...")
    test_buy_sell_signals_and_portfolio_pnl()
    print("   -> Buy/Sell & Profit/Loss Engine Passed!")
    
    print("\n✅ ALL 14 TESTS PASSED SUCCESSFULLY! (100/100 SYSTEM READY)")

if __name__ == "__main__":
    run_all_tests()


