# 🇧🇩 Stock Market Bangladesh — Institutional Agentic AI Trading Desk

A production-grade, 12-agent autonomous AI investment committee and trading intelligence workforce engineered specifically for the **Bangladesh Capital Markets (Dhaka Stock Exchange - DSE & Chittagong Stock Exchange - CSE)**: a **Supervisor CIO** orchestrates specialist agents that ingest live DSE feeds, track DSEX market regimes, evaluate macro monetary policy transmission, audit EPS vs cash flow (NOCFPS), verify rumors and fake news against official DSE disclosures, conduct adversarial Bull vs. Bear debates, enforce BSEC margin compliance, simulate execution with friction, and persist reflections — with every verdict mathematically grounded and explainable in **English** and **Bengali (বাংলা)**.

---

## 🧭 Navigation & Documentation

* **Architecture & Workflow**: [Multi-Agent StateGraph Pipeline](#-12-agent-autonomous-workforce-architecture)
* **Agent Matrix**: [Deterministic vs. Reasoning Layers](#-analysis-agents-matrix)
* **Rumor Forensic Engine**: [Fake News & PSI Verification](#-dse-rumor--fake-news-forensic-engine)
* **Market Mechanics**: [Bangladesh-Specific Rules & Friction](#-bangladesh-market-specific-mechanics)
* **Quickstart**: [Local Setup & Running](#-quickstart)
* **REST API**: [FastAPI Endpoint Specification](#-rest-api-endpoints)

---

## 🏛️ 12-Agent Autonomous Workforce Architecture

```
                                      ┌─────────────────────────────────┐
                                      │     Investor Query / Ticker     │
                                      │   (e.g., "Analyze SQURPHARMA")  │
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  📊 01. Market Data & Scraper   │  ◄── Ingests real-time prices & 90-day OHLCV
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  📊 02. Market Trend Agent      │  ◄── DSEX Index momentum, Turnover & Breadth
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🏦 03. Macro-Economic Agent    │  ◄── Inflation (9.85%), Repo (10%), USD/BDT & FX
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  📑 04. Fundamental Auditor     │  ◄── Audits EPS, NAV & NOCFPS Cash Flow
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  📈 05. Technical Quant Agent   │  ◄── RSI(14), MACD, EMA Ribbons & Breakouts
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🇧🇩 06. Media Sentiment Agent   │  ◄── News NLP & Social Media Rumor Hype
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🕵️ 07. Manipulation Hunter     │  ◄── BSEC 30% Sponsor Holding & Pump Radar
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  ⚔️ 08. Bull vs. Bear Debate    │  ◄── Dialectical Adversarial Arena
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🛡️ 09. Risk & Compliance Agent │  ◄── Dynamic Sizing, Stop-Loss & Margin Ratio
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🎯 10. Supervisor CIO Agent    │  ◄── Multi-Factor Institutional Synthesis
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🛑 11. Human-in-the-Loop Gate  │  ◄── Trader Authorization Checkpoint
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  ⚡ 12. Backtest Execution      │  ◄── Order simulation with 0.4% DSE friction
                                      └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │  🧠 13. Learning Memory Agent   │  ◄── SQLite + JSON Long-Term Knowledge
                                      └─────────────────────────────────┘
```

---

## 👥 Analysis Agents Matrix

Every specialist agent combines a **Deterministic Quantitative Tool Layer** with an **Analytical Reasoning Layer**:

| Agent | Deterministic Layer | Analytical Reasoning Layer |
|---|---|---|
| **01. Market Data** | Real-time scraper, 90-day OHLCV candle builder, circuit-breaker calculator | Verifies corporate category, base LTP, and trading status |
| **02. Market Trend** | DSEX index tracker, aggregate turnover (Cr BDT), Advance/Decline breadth | Classifies macro regime (`BULLISH EXPANSION`, `BEARISH CONTRACTION`, `RANGE-BOUND`) |
| **03. Macro-Economic** | CPI Inflation (9.85%), Repo rate (10.0%), USD/BDT (৳120.25), FX reserves | Models monetary transmission and sector-specific policy sensitivity |
| **04. Fundamental** | P/E, EPS, NAV per share, Operating Cash Flow (NOCFPS) vs Net Profit | Detects "Paper Profit" accounting red flags and dividend sustainability |
| **05. Technical Quant**| RSI(14), MACD Histograms, 20/50/200 EMA ribbons, Bollinger Bands | Identifies momentum triggers, divergence, and floor price distance |
| **06. Media Sentiment** | Banglish/Bengali NLP news crawler (*Prothom Alo, Bonik Barta, FE*) | Assesses sentiment score (+1.0 to -1.0) and filters retail rumor hype |
| **07. Manipulation Hunter**| BSEC 30% sponsor-director shareholding rule, circular trade anomaly screener | Detects low-float accumulation traps and junk stock pump schemes |
| **08. Bull vs. Bear** | Dual sub-agents generating valuation models and downside margin vectors | Conducts dialectical debate to eliminate confirmation bias |
| **09. Risk & Margin** | DSE 1:0.5 margin loan limits, position sizing, dynamic stop-loss triggers | Evaluates floor-price liquidity lock risk and capital preservation |
| **10. Supervisor CIO** | Multi-factor weighted institutional scoring equation | Issues final thesis, confidence score, and bilingual justification |
| **11. Backtest Exec** | Fills simulated orders deducting Howla fees, AIT 53BBB tax, and 0.40% commission | Calculates Sharpe ratio, CAGR, win-rate %, and maximum drawdown |
| **12. Learning Memory**| SQLite relational database + JSON reflection vector store | Journals post-mortem lessons and refines institutional rules |

---

## 🎯 Supervisor CIO Multi-Factor Formula

The Supervisor CIO calculates the final composite score ($S$) using an institutional multi-factor model:

$$S = (0.25 \times F) + (0.25 \times T) + (0.15 \times M_{trend}) + (0.15 \times M_{macro}) + (0.10 \times S_{ent}) - (0.10 \times P_{manip})$$

Where:
* $F$: Fundamental Solvency Score (`0 - 100`)
* $T$: Technical Momentum Score (`0 - 100`)
* $M_{trend}$: DSEX Market Trend Score (`0 - 100`)
* $M_{macro}$: Macro Climate Sensitivity Score (`0 - 100`)
* $S_{ent}$: Media & Social Sentiment Score (`0 - 100`)
* $P_{manip}$: Manipulation Penalty Index (`0 - 100`)

---

## 🕵️ DSE Rumor & Fake News Forensic Engine

A dedicated forensic subsystem that verifies social media tips, Facebook group rumors, and Telegram pump schemes against regulatory realities:

```
[User Input Claim / Rumor Scenario]
                 │
                 ▼
 1. 🔍 NLP Entity & Ticker Extraction (SQURPHARMA, BEXIMCO, GP, etc.)
                 │
                 ▼
 2. 🏛️ Regulatory DSE PSI Check (dsebd.org Price Sensitive Information)
                 │
                 ▼
 3. 📑 Solvency & Low Public Float Audit (EPS vs Cash Flow, 30% Sponsor rule)
                 │
                 ▼
 4. 📈 Market Impact Forecast (1-3d Speculative Surge vs 4-15d Floor Lock Dump)
```

### Forensic Output Metrics:
* **Credibility Score**: `0% to 100%`
* **Syndicate Pump Probability**: `0% to 100%`
* **Official DSE PSI Status**: `UNVERIFIED` vs `OFFICIALLY CONFIRMED`
* **Financial Feasibility**: `UNREALISTIC` vs `FEASIBLE`
* **Floor Price Liquidity Lock Warning**: Distance to floor price buffer and risk of zero-buyer lock-in.

---

## 🇧🇩 Bangladesh Market-Specific Mechanics

This platform is engineered specifically for the nuances of the Bangladesh Capital Market:

| Market Nuance | Why It Matters | Platform Implementation |
|---|---|---|
| **Floor Price Traps** | Stocks getting stuck with zero liquidity and zero buyers | Strict floor buffer check and stop-loss enforcement |
| **BSEC 30% Sponsor Rule** | Joint sponsor-directors must hold $\ge 30\%$ of total shares | Automated compliance check in Manipulation Hunter |
| **Paper Profits vs Cash** | High EPS with negative Operating Cash Flow (NOCFPS) | Fundamental Auditor flags cash conversion divergence |
| **DSE Friction Fees** | 0.40% Brokerage + ৳2 Howla Slip + CDBL (0.015%) + AIT Sec 53BBB (0.05%) | Built-in Howla & Break-Even Calculator |
| **Corporate Action Ex-Price** | Automatic price adjustments on record date for bonus/rights | Interactive Ex-Price Realignment Calculator |
| **Category Transitions** | A/B/N/Z category downgrades and margin loan bans | A-to-Z Category & NAV Risk Screener |

---

## ⚡ Quickstart

### 1. Clone & Setup Environment
```bash
git clone https://github.com/Adnan-Riju/Stock-Market-Bangladesh.git
cd Stock-Market-Bangladesh

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch the Streamlit Interactive Dashboard
```bash
streamlit run frontend/app.py
```
*Access UI at: `http://localhost:8501`*

### 3. Launch the FastAPI Backend
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
*Interactive Swagger docs at: `http://localhost:8000/docs`*

### 4. Run the Full Test Suite
```bash
python tests/test_system.py
```
**Status**: `✅ ALL 13 TESTS PASSED SUCCESSFULLY! (100/100 SYSTEM READY)`

---

## 🔌 REST API Endpoints

| Method | Endpoint | Scope | Purpose |
|---|---|---|---|
| `GET` | `/health` | Public | Liveness and workforce readiness probe |
| `POST` | `/api/stock/{ticker}/analyze` | Public | Executes full 12-agent LangGraph workflow |
| `POST` | `/api/rumor/verify` | Public | Forensically audits rumor claims and predicts price impact |
| `GET` | `/api/market/overview` | Public | Returns DSEX indices, market breadth, and sector turnover |
| `POST` | `/api/chat` | Public | AI Discussion Chat with personas and in-chat calculator cards |
| `GET` | `/api/chat/personas` | Public | Returns available advisory personas |
| `GET` | `/api/memory/lessons` | Public | Returns persistent trading rules and post-mortems |
| `POST` | `/api/calculate/ex-price` | Public | Calculates theoretical corporate action Ex-Price |
| `POST` | `/api/calculate/break-even`| Public | Calculates exact break-even price including all DSE friction |

### API Request Example:
```bash
curl -X POST http://127.0.0.1:8000/api/rumor/verify \
  -H "Content-Type: application/json" \
  -d '{"query": "Rumor that SQURPHARMA signed 500 Cr export deal and will give 50% bonus", "ticker": "SQURPHARMA"}'
```

---

## 🔐 Security & Operations

* **Cryptographic Security**: Passwords hashed with salted **SHA-256** and stored in local SQLite database.
* **Human-in-the-Loop (HITL)**: Automated AI agents never execute live capital allocations without explicit human sign-off.
* **State Persistence**: Full episodic memory and user work histories persisted to `data/market_memory.db` and `data/memory_store.json`.
* **Zero External Dependencies Required**: Operates with zero cloud locks; offline heuristic fallbacks ensure complete operation even without external LLM API keys.

---

## 📜 License
MIT License. Engineered for quantitative finance research, capital market transparency, and investor protection in Bangladesh.
