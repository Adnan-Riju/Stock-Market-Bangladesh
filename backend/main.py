# pyright: reportMissingImports=false, reportMissingModuleSource=false
import os
import sys
from typing import List, Optional, Dict, Any

# Ensure backend root directory is on sys.path
backend_dir = os.path.abspath(os.path.dirname(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config.settings import settings
from graph.workflow import run_dse_analysis
from tools.dse_tools import (
    fetch_dse_market_overview,
    fetch_dse_company_profile,
    fetch_live_dse_prices,
    fetch_dse_ticker_list,
    fetch_dse_top_movers
)
from memory.memory_store import memory_store
from agents.chat_agent import chat_agent, PERSONAS

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Multi-Agent AI Platform for Bangladesh Stock Market (DSE & CSE)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    query: str
    ticker: Optional[str] = "SQURPHARMA"
    persona: Optional[str] = "cio"
    history: Optional[List[ChatMessage]] = []

@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "Bangladesh Stock Market Multi-Agent AI System",
        "market": "Dhaka Stock Exchange (DSE) & Chittagong Stock Exchange (CSE)",
        "active_agents": [
            "SupervisorCIO",
            "MarketDataAgent",
            "MarketTrendAgent",
            "MacroEconomicAgent",
            "FundamentalAuditorAgent",
            "TechnicalQuantAgent",
            "BanglaSentimentAgent",
            "ManipulationHunterAgent",
            "BullBearDebateAgent",
            "RiskComplianceAgent",
            "BacktestExecutionAgent",
            "LearningMemoryAgent",
            "DiscussionChatAgent"
        ]
    }

@app.get("/api/market/overview")
async def get_market_overview():
    """Returns real-time DSE market indices and turnover."""
    return fetch_dse_market_overview()

@app.get("/api/live/prices")
async def get_live_prices():
    """Returns real-time prices for all active DSE stocks."""
    return fetch_live_dse_prices()

@app.get("/api/live/tickers")
async def get_live_tickers():
    """Returns list of all active ticker symbols."""
    return fetch_dse_ticker_list()

@app.get("/api/live/top-movers")
async def get_top_movers():
    """Returns live top gainers, losers, and most active stocks."""
    return fetch_dse_top_movers()

@app.get("/api/stock/{ticker}/profile")
async def get_company_profile(ticker: str):
    """Returns company profile and categorization."""
    return fetch_dse_company_profile(ticker)

@app.post("/api/stock/{ticker}/analyze")
async def analyze_stock(ticker: str, auto_approve: bool = True):
    """Executes the full LangGraph Multi-Agent analysis on a stock."""
    result = run_dse_analysis(ticker, human_approved=auto_approve) or {}
    return {
        "ticker": ticker.upper(),
        "supervisor_decision": result.get("supervisor_decision"),
        "market_trend": result.get("market_trend"),
        "macro_economic": result.get("macro_economic"),
        "bull_thesis": result.get("bull_thesis"),
        "bear_thesis": result.get("bear_thesis"),
        "technical_score": result.get("technical_analysis", {}).get("technical_score"),
        "fundamental_score": result.get("fundamental_analysis", {}).get("fundamental_health_score"),
        "sentiment_score": result.get("sentiment_analysis", {}).get("aggregated_sentiment_score"),
        "manipulation_risk": result.get("manipulation_analysis", {}).get("risk_level"),
        "risk_assessment": result.get("risk_assessment"),
        "backtest_result": result.get("backtest_result")
    }

@app.get("/api/memory/lessons")
async def get_memory_lessons():
    """Returns persistent memory database lessons and rules."""
    return memory_store.get_all_memory()

@app.get("/api/chat/personas")
async def get_chat_personas():
    """Returns available AI discussion personas."""
    return PERSONAS

class RumorVerifyRequest(BaseModel):
    query: str
    ticker: Optional[str] = None

@app.post("/api/rumor/verify")
async def verify_rumor_endpoint(req: RumorVerifyRequest):
    """Forensically analyzes rumor/fake news claims and predicts DSE market price impact."""
    from tools.rumor_verifier import verify_dse_rumor_and_predict
    state = run_dse_analysis(req.ticker or "SQURPHARMA", human_approved=True) if req.ticker else None
    return verify_dse_rumor_and_predict(req.query, req.ticker, state)

@app.post("/api/chat")
async def chat_with_agents(req: ChatRequest):
    """Interactively discusses stock analysis, market risks, and DSE trading strategies."""
    # Fetch active analysis state for the ticker
    state = run_dse_analysis(req.ticker or "SQURPHARMA", human_approved=True) if req.ticker else None
    history_dicts = [{"role": m.role, "content": m.content} for m in (req.history or [])]
    return chat_agent.chat(
        query=req.query,
        state=state,
        persona_key=req.persona or "cio",
        conversation_history=history_dicts
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
