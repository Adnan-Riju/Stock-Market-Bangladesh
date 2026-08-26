# 🇧🇩 Stock Market Bangladesh — Institutional Agentic AI Trading Platform (DSE & CSE)

An institutional-grade, 12-agent autonomous AI investment committee and trading intelligence platform engineered specifically for the **Bangladesh Capital Markets (Dhaka Stock Exchange - DSE & Chittagong Stock Exchange - CSE)**.

Built with **LangGraph**, **FastAPI**, and **Streamlit**.

---

## 🏛️ 12-Agent Autonomous Workforce Architecture

```
                                      ┌───────────────────────────────┐
                                      │    Investor Query / Ticker    │
                                      │   (e.g., "Analyze SQURPHARMA")│
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 📊 01. Market Data & Scraper  │  ◄── Ingests real-time prices & 90-day OHLCV
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 📊 02. Market Trend Agent     │  ◄── DSEX Index momentum, Turnover & Breadth
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🏦 03. Macro-Economic Agent   │  ◄── Inflation (9.85%), Repo (10%), USD/BDT & FX
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 📑 04. Fundamental Auditor    │  ◄── Audits EPS, NAV & NOCFPS Cash Flow
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 📈 05. Technical Quant Agent  │  ◄── RSI(14), MACD, EMA Ribbons & Breakouts
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🇧🇩 06. Bangla Sentiment Agent │  ◄── News NLP & Social Media Rumor Hype
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🕵️ 07. Manipulation Hunter    │  ◄── BSEC 30% Sponsor Holding & Pump Radar
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ ⚔️ 08. Bull vs. Bear Debate   │  ◄── Adversarial Dialectical Debate
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🛡️ 09. Risk & Compliance Agent│  ◄── Dynamic Sizing, Stop-Loss & Margin Ratio
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🎯 10. Supervisor CIO Synthesizer ◄── Final Institutional Decision & Score
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🛑 11. Human-in-the-Loop Gate │  ◄── Institutional Authorization Gate
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ ⚡ 12. Backtest Execution     │  ◄── Order simulation with 0.4% DSE friction
                                      └───────────────┬───────────────┘
                                                      │
                                                      ▼
                                      ┌───────────────────────────────┐
                                      │ 🧠 13. Learning Memory Agent  │  ◄── SQLite & JSON Persistent Reflexion Store
                                      └───────────────────────────────┘
```

---

## 👥 The 12 Specialized Autonomous Agents

| # | Agent Name | Core Responsibility & DSE Specialty |
|---|---|---|
| **01** | 📊 **Market Data Agent** | Ingests real-time prices, 90-day OHLCV, and category baseline. |
| **02** | 📊 **Market Trend Agent** | Analyzes DSEX index momentum, turnover (Cr BDT), and market breadth ratio (`1.15:1`). |
| **03** | 🏦 **Macro-Economic Agent** | Tracks Bangladesh CPI inflation, repo rates (10%), USD/BDT (৳120.25), and sector transmission. |
| **04** | 📑 **Fundamental Auditor** | Audits quarterly EPS, NAV, and cross-checks paper profits against Operating Cash Flow (NOCFPS). |
| **05** | 📈 **Technical Quant Agent** | Computes RSI, MACD histograms, 20/50/200 EMA ribbons, and Bollinger Bands. |
| **06** | 🇧🇩 **Media Sentiment Agent** | Analyzes Bengali financial news (*Prothom Alo, Bonik Barta, Financial Express*) and tracks retail rumor risk. |
| **07** | 🕵️ **Manipulation Hunter** | Enforces BSEC statutory 30% sponsor-director shareholding compliance & screens pump-and-dump anomalies. |
| **08** | ⚔️ **Bull vs. Bear Arena** | Conducts dialectical debate between growth catalysts and downside risk vulnerabilities. |
| **09** | 🛡️ **Risk & Margin Agent** | Sets dynamic stop-losses, position sizing, and margin loan ratios (1:0.5). |
| **10** | 🎯 **Supervisor CIO Synthesizer**| Weighs all agent evidence streams to generate the final institutional thesis and confidence score. |
| **11** | ⚡ **Backtest Execution Agent**| Simulates order fills accounting for DSE friction (brokerage commission, Howla charges, AIT 53BBB). |
| **12** | 🧠 **Learning Memory Agent** | Extracts reflections and saves post-mortem trade lessons to SQLite persistent database. |

---

## 🚀 Key Feature Modules

1. **🔥 AmarStock Live Share Price Matrix**: Real-time market watch with 1-click filter pills (`Gainers`, `Losers`, `DSEX`, `DS30`, `SME`, `Turnover`).
2. **🦅 Bird's Eye View Treemap Heatmap**: Visual market-wide capital distribution grouped by sector.
3. **🕵️ DSE Rumor & Fake News Forensic Analyzer**:
   * Cross-checks social media / Telegram rumors against official DSE Price Sensitive Information (PSI).
   * Predicts 1-3 day speculative surge vs. 4-15 day dump and floor price liquidity lock risk.
   * Exposed via REST endpoint `POST /api/rumor/verify`.
4. **💬 Interactive AI Discussion Chat with Hybrid In-Chat Calculators**:
   * **Corporate Action Ex-Price Realignment**: Bonus & Rights theoretical adjustment.
   * **Howla & Break-Even Analyzer**: Exact tick calculations accounting for brokerage commissions and Section 53BBB AIT.
   * **Category & NAV Risk Screener**: A-to-Z category transition and capital impairment diagnostic.
5. **🛑 Human-in-the-Loop (HITL) Execution Gate**: Strict safety checkpoint before simulated capital dispatch.
6. **🧠 Persistent SQLite & JSON Memory Store**: Multi-user authentication, audit logs, and institutional trading rules.

---

## 💻 Quick Start & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Adnan-Riju/Stock-Market-Bangladesh.git
cd Stock-Market-Bangladesh
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On Linux/macOS:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Dashboard
```bash
streamlit run frontend/app.py
```
*Open your browser at `http://localhost:8501`*

### 5. (Optional) Run the FastAPI Backend
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
*API documentation available at `http://localhost:8000/docs`*

---

## 🧪 Running System Integration Tests

Run the complete 13-component test suite:
```bash
python tests/test_system.py
```
**Expected Output**: `✅ ALL 13 TESTS PASSED SUCCESSFULLY! (100/100 SYSTEM READY)`

---

## 📜 License
MIT License. Engineered for institutional quant research and educational purposes in Bangladesh Capital Markets.
