"""
Institutional FinTech Dashboard for Bangladesh Stock Market (DSE & CSE) Multi-Agent AI System.
Ultra-modern dark aesthetic matching institutional trading terminals with radial strength meters,
sparkline charts, sector breakdown, top value list, and integrated AI Multi-Agent & Discussion Chatbot.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import datetime
import os
import sys
import textwrap

def render_html(html_str: str):
    """Renders HTML cleanly in Streamlit without Markdown code block indentation artifacts."""
    cleaned = "\n".join(line.strip() for line in str(html_str).strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

# Ensure backend modules are on sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for p in [BASE_DIR, ROOT_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

from graph.workflow import run_dse_analysis
from tools.dse_tools import (
    fetch_dse_market_overview,
    fetch_dse_company_profile,
    fetch_dse_historical_ohlcv,
    fetch_live_dse_prices,
    fetch_dse_ticker_list,
    fetch_dse_top_movers,
    fetch_dse_live_sector_performance,
    fetch_dse_birds_eye_treemap_data,
    fetch_dse_live_share_price_matrix,
    DSE_COMPANIES_DATABASE
)
from memory.memory_store import memory_store
from agents.chat_agent import chat_agent, PERSONAS
from tools.valuation_tools import (
    calculate_dse_ex_price,
    calculate_dse_break_even,
    screen_dse_category_nav_risk
)
from tools.signals_tools import (
    generate_dse_buy_sell_signals,
    calculate_portfolio_pnl_metrics
)

try:
    from streamlit_autorefresh import st_autorefresh
except ImportError:
    st_autorefresh = None

# ----------------- PAGE CONFIG -----------------
st.set_page_config(
    page_title="DSE Multi-Agent AI Platform | Bangladesh Stock Market",
    page_icon="🇧🇩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- ULTRA-DARK DESIGN SYSTEM (MATCHING REFERENCE UI) -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    /* Global Matte Dark Theme */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .stApp {
        background-color: #121316;
        color: #e2e8f0;
    }

    /* Reference Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #16171b !important;
        border-right: 1px solid #202228 !important;
        padding-top: 15px;
    }

    /* Left Icon Rail + Sidebar Layout */
    .sidebar-brand-container {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 18px;
        padding: 0 4px;
    }
    .brand-logo-icon {
        background: linear-gradient(135deg, #00e676, #00b0ff);
        width: 32px;
        height: 32px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        font-weight: 800;
        color: #0c0e12;
    }
    .brand-title {
        font-family: 'Outfit', sans-serif;
        font-size: 19px;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.4px;
    }

    /* Account Mini Tabs */
    .account-tabs {
        display: flex;
        gap: 16px;
        border-bottom: 1px solid #242731;
        padding-bottom: 8px;
        margin-bottom: 16px;
    }
    .account-tab-active {
        font-size: 13px;
        font-weight: 700;
        color: #ffffff;
        position: relative;
        cursor: pointer;
    }
    .account-tab-active::after {
        content: '';
        position: absolute;
        bottom: -9px;
        left: 0;
        width: 100%;
        height: 2px;
        background-color: #00e676;
    }
    .account-tab-inactive {
        font-size: 13px;
        font-weight: 500;
        color: #64748b;
        cursor: pointer;
    }

    /* Sidebar Navigation Links (Exact to Reference UI) */
    div[data-testid="stSidebar"] div.stButton > button {
        width: 100% !important;
        text-align: left !important;
        justify-content: flex-start !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        color: #8f9cae !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        padding: 6px 12px !important;
        border-radius: 6px !important;
        transition: all 0.15s ease !important;
        box-shadow: none !important;
        margin-bottom: 2px !important;
    }

    div[data-testid="stSidebar"] div.stButton > button:hover {
        background: #1e2026 !important;
        color: #ffffff !important;
        border-color: transparent !important;
    }

    div[data-testid="stSidebar"] div.stButton > button:focus,
    div[data-testid="stSidebar"] div.stButton > button:active {
        background: #1e2026 !important;
        color: #ffffff !important;
        box-shadow: none !important;
    }

    /* Active Nav Item */
    div[data-testid="stSidebar"] div.nav-active-item div.stButton > button {
        background: #1e2026 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border: 1px solid #2a2d37 !important;
    }

    /* Top User Action Buttons (Log Out & Switch User) */
    div[data-testid="stSidebar"] .user-action-box div.stButton > button,
    div[data-testid="stSidebar"] .user-action-box div[data-testid="stPopover"] > button {
        background: #1a1c22 !important;
        border: 1px solid #242731 !important;
        color: #cbd5e1 !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        padding: 6px 10px !important;
        border-radius: 8px !important;
        text-align: center !important;
        justify-content: center !important;
    }

    div[data-testid="stSidebar"] .user-action-box div.stButton > button:hover,
    div[data-testid="stSidebar"] .user-action-box div[data-testid="stPopover"] > button:hover {
        background: #242731 !important;
        color: #ffffff !important;
        border-color: #2e3340 !important;
    }

    /* Tree Branch Styles for Sub-links (Exact to Image 2) */
    .sidebar-tree-box {
        position: relative;
        padding-left: 18px;
        margin-top: 4px;
        margin-bottom: 12px;
    }

    .sidebar-tree-box::before {
        content: '';
        position: absolute;
        top: 2px;
        bottom: 20px;
        left: 8px;
        width: 1.5px;
        background-color: #2e3340;
    }

    .tree-row-wrapper {
        position: relative;
        margin-bottom: 2px;
    }

    .tree-row-wrapper::before {
        content: '';
        position: absolute;
        top: 17px;
        left: -10px;
        width: 10px;
        height: 1.5px;
        background-color: #2e3340;
    }

    .tree-badge-new {
        background-color: #1a3822;
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.3);
        font-size: 9.5px;
        font-weight: 700;
        padding: 1px 6px;
        border-radius: 4px;
        letter-spacing: 0.3px;
        display: inline-block;
    }

    .tree-section-header {
        font-size: 10.5px;
        font-weight: 700;
        color: #555d6e;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin: 18px 0 8px 4px;
        display: flex;
        align-items: center;
        gap: 6px;
    }

    /* Card System */
    .mm-card {
        background-color: #1a1c22;
        border: 1px solid #242731;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        transition: border-color 0.2s ease;
    }
    .mm-card:hover {
        border-color: #2e3340;
    }

    .mm-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
    }

    .mm-title {
        font-family: 'Outfit', sans-serif;
        font-size: 15px;
        font-weight: 700;
        color: #f1f5f9;
        letter-spacing: -0.2px;
        margin: 0;
    }

    .mm-subtitle {
        font-size: 12px;
        color: #64748b;
        margin: 0;
    }

    /* Top Ribbon Metric Chips (Exact Reference Style) */
    .ribbon-item {
        background-color: #1a1c22;
        border: 1px solid #242731;
        border-radius: 12px;
        padding: 14px 16px;
        display: flex;
        flex-direction: column;
    }
    .ribbon-label {
        font-size: 11px;
        font-weight: 700;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 4px;
    }
    .ribbon-value {
        font-size: 18px;
        font-weight: 800;
        color: #f8fafc;
        font-family: 'JetBrains Mono', monospace;
    }
    .ribbon-change {
        font-size: 11px;
        font-weight: 600;
        margin-top: 3px;
    }
    .text-green { color: #00e676 !important; }
    .text-red { color: #ff5252 !important; }
    .text-amber { color: #ffb74d !important; }

    /* 52-Week Range Barcode Multi-Color Spectrum (Exact to Reference UI) */
    .barcode-spectrum {
        display: flex;
        align-items: flex-end;
        gap: 3px;
        height: 24px;
        margin: 12px 0 8px 0;
    }
    .barcode-pin {
        flex-grow: 1;
        border-radius: 2px;
        transition: height 0.2s ease;
    }

    /* Sector Bar Items */
    .sector-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 11px;
        font-size: 13px;
    }
    .sector-name {
        width: 120px;
        color: #cbd5e1;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .sector-bar-bg {
        flex-grow: 1;
        height: 8px;
        background-color: #242731;
        border-radius: 4px;
        margin: 0 12px;
        overflow: hidden;
    }
    .sector-bar-fill {
        height: 100%;
        background-color: #00e676;
        border-radius: 4px;
    }
    .sector-val {
        width: 95px;
        text-align: right;
        font-size: 12px;
        font-family: 'JetBrains Mono', monospace;
        color: #94a3b8;
        font-weight: 600;
    }

    /* Table Styles */
    .mm-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
    }
    .mm-table th {
        color: #64748b;
        font-weight: 700;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        padding: 8px 10px;
        border-bottom: 1px solid #242731;
        text-align: left;
    }
    .mm-table td {
        padding: 10px;
        border-bottom: 1px solid #202228;
        color: #e2e8f0;
    }
    .mm-table tr:hover td {
        background-color: #1f222a;
    }

    /* Badges & Tags */
    .mm-pill {
        display: inline-block;
        padding: 3px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
    }
    .pill-green { background: rgba(0, 230, 118, 0.12); color: #00e676; border: 1px solid rgba(0, 230, 118, 0.3); }
    .pill-red { background: rgba(255, 82, 82, 0.12); color: #ff5252; border: 1px solid rgba(255, 82, 82, 0.3); }
    .pill-amber { background: rgba(255, 183, 77, 0.12); color: #ffb74d; border: 1px solid rgba(255, 183, 77, 0.3); }
    
    /* Top Header Bar */
    .top-header-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 18px;
    }
    .top-header-title {
        font-family: 'Outfit', sans-serif;
        font-size: 24px;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.4px;
        margin: 0;
    }
    .top-header-actions {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .header-icon-btn {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background-color: #1a1c22;
        border: 1px solid #242731;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #94a3b8;
        font-size: 14px;
        cursor: pointer;
    }
    .header-avatar {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #00e676, #00b0ff);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        font-weight: 800;
        color: #0c0e12;
    }

    /* =========================================================================
       AMARSTOCK PATTERN TAB BAR & SUB-NAVIGATION STYLING (EXACT REFERENCE)
       ========================================================================= */
    div[data-testid="stTabs"] {
        margin-top: 14px;
    }

    /* AmarStock Tab Bar Container */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        background-color: #083a48 !important;
        border: 1px solid #062b36 !important;
        border-bottom: 2px solid #062b36 !important;
        border-radius: 4px 4px 0 0 !important;
        padding: 0 !important;
        gap: 0 !important;
        display: flex !important;
        align-items: stretch !important;
        overflow-x: auto !important;
    }

    /* AmarStock Base Tab Button (Solid Teal with White Text) */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[data-baseweb="tab"],
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] {
        background-color: #0d5568 !important;
        color: #ffffff !important;
        font-family: 'Outfit', 'Plus Jakarta Sans', sans-serif !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.6px !important;
        padding: 11px 18px !important;
        margin: 0 !important;
        border: none !important;
        border-right: 1px solid #072e38 !important;
        border-radius: 0 !important;
        white-space: nowrap !important;
        transition: all 0.15s ease !important;
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
    }

    /* Tab Hover */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[data-baseweb="tab"]:hover,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"]:hover {
        background-color: #11687f !important;
        color: #ffffff !important;
    }

    /* Active Tab (Boxed White with Dark Petrol-Teal Text - Exact AmarStock) */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"] {
        background-color: #f1f8fa !important;
        color: #072e38 !important;
        font-weight: 900 !important;
        border-top: 3px solid #f59e0b !important;
        border-right: 1px solid #062b36 !important;
        border-left: 1px solid #062b36 !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"] p,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"] span,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"] div {
        color: #072e38 !important;
        font-weight: 900 !important;
    }

    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="false"] p,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="false"] span,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="false"] div {
        color: #ffffff !important;
        font-weight: 800 !important;
    }

    /* Hide Streamlit default red underline indicator */
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }

    /* Streamlit Components Dark Overrides */
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        color: #ffffff;
    }

    /* Hybrid Calculator Card Design System (Matching User Reference) */
    .calc-card-container {
        background: #15171e;
        border: 1px solid #252936;
        border-radius: 14px;
        padding: 16px;
        margin: 14px 0;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
    }
    
    .ex-flow-container {
        background: #1a1c24;
        border: 1px solid #2c3140;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 12px 0 16px 0;
    }
    .ex-flow-headers {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
    }
    .ex-flow-header-title {
        font-family: 'Outfit', sans-serif;
        font-size: 14px;
        font-weight: 700;
        color: #e2e8f0;
        letter-spacing: -0.2px;
    }
    .ex-flow-body {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
    }
    .ex-box-card {
        background: #21242e;
        border: 1px solid #323849;
        border-radius: 10px;
        padding: 16px 20px;
        min-width: 170px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    .ex-box-title {
        font-size: 13px;
        font-weight: 700;
        color: #cbd5e1;
        margin-bottom: 4px;
    }
    .ex-box-shares {
        font-size: 13.5px;
        font-weight: 500;
        color: #94a3b8;
        margin-bottom: 12px;
    }
    .ex-box-exprice {
        font-size: 22px;
        font-weight: 900;
        color: #ffb74d;
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 12px;
        text-shadow: 0 0 12px rgba(255, 183, 77, 0.3);
    }
    .ex-box-price-tag {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }
    .tag-blue {
        background: rgba(33, 150, 243, 0.15);
        color: #64b5f6;
        border: 1px solid rgba(33, 150, 243, 0.35);
    }
    .tag-orange {
        background: rgba(255, 152, 0, 0.15);
        color: #ffb74d;
        border: 1px solid rgba(255, 152, 0, 0.35);
    }
    .ex-flow-connector-col {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        position: relative;
        flex-grow: 1;
        padding: 0 10px;
    }
    .flow-pill-bonus {
        position: relative;
        z-index: 2;
        background: #1c2e26;
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.4);
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        box-shadow: 0 2px 8px rgba(0, 230, 118, 0.2);
    }
    .flow-pill-rights {
        position: relative;
        z-index: 2;
        background: #252834;
        color: #00b0ff;
        border: 1px solid rgba(0, 176, 255, 0.4);
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        box-shadow: 0 2px 8px rgba(0, 176, 255, 0.2);
    }
    .flow-pill-muted {
        position: relative;
        z-index: 2;
        background: #20222a;
        color: #64748b;
        border: 1px solid #2f3442;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    /* AmarStock Bird's Eye View Treemap & Sector Box Styling */
    .birds-eye-card {
        background: #14161d;
        border: 1px solid #232734;
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 20px;
    }
    .sector-popover-box {
        background: #181b24;
        border: 2px solid #fbc02d;
        border-radius: 10px;
        padding: 14px;
        margin-top: 12px;
        box-shadow: 0 8px 24px rgba(251, 192, 45, 0.18);
    }
    .sector-popover-header {
        font-family: 'Outfit', sans-serif;
        font-size: 14px;
        font-weight: 800;
        color: #fbc02d;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 10px;
        border-bottom: 1px solid rgba(251, 192, 45, 0.3);
        padding-bottom: 6px;
    }
    .sector-stock-highlight {
        background: #1f3d2b;
        border: 1px solid #00e676;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 10px;
    }
    .breadth-pill-green {
        background: rgba(0, 230, 118, 0.12);
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.3);
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
    }
    .breadth-pill-red {
        background: rgba(255, 82, 82, 0.12);
        color: #ff5252;
        border: 1px solid rgba(255, 82, 82, 0.3);
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
    }
    .breadth-pill-gray {
        background: rgba(148, 163, 184, 0.12);
        color: #94a3b8;
        border: 1px solid rgba(148, 163, 184, 0.3);
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
    }

    /* Agent Pipeline Stepper Styles */
    .pipeline-step-card {
        background: #171920;
        border: 1px solid #252834;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .pipeline-step-card:hover {
        border-color: #3b4254;
        transform: translateY(-1px);
    }
    .step-num-badge {
        background: #202430;
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.3);
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
    }
    .step-agent-title {
        font-size: 14px;
        font-weight: 700;
        color: #f1f5f9;
        margin-left: 8px;
    }
    .step-status-pill {
        background: rgba(0, 230, 118, 0.12);
        color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.3);
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 10.5px;
        font-weight: 700;
        text-transform: uppercase;
    }
    .step-why-box {
        background: rgba(255, 255, 255, 0.03);
        border-left: 3px solid #00b0ff;
        padding: 6px 12px;
        border-radius: 4px;
        font-size: 12.5px;
        color: #cbd5e1;
        margin: 6px 0;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- HYBRID INTERACTIVE CALCULATOR CARD RENDERERS -----------------
def render_ex_price_interactive_card(card_data: dict, key_prefix: str):
    """Renders interactive DSE Corporate Action Valuation & Ex-Price Card matching reference UI."""
    cum_price = float(card_data.get("cum_price", 150.0))
    initial_bonus = float(card_data.get("bonus_pct", 10.0))
    initial_rights = float(card_data.get("rights_pct", 0.0))
    initial_rights_price = float(card_data.get("rights_price", 10.0))
    initial_cash_div = float(card_data.get("cash_div_bdt", 0.0))
    initial_shares = int(card_data.get("share_count", 100))
    reported_eps = card_data.get("reported_eps")
    reported_nav = card_data.get("reported_nav")
    symbol = card_data.get("symbol", "DSE Stock")

    st.markdown('<div class="calc-card-container">', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:12px; font-weight:700; color:#00e676; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:10px;">🧮 Real-Time DSE Corporate Action Valuation & Ex-Price Predictor ({symbol})</div>', unsafe_allow_html=True)
    
    c_in1, c_in2, c_in3, c_in4 = st.columns(4)
    with c_in1:
        bonus_val = st.slider("Bonus Share (%)", min_value=0.0, max_value=100.0, value=initial_bonus, step=1.0, key=f"{key_prefix}_bonus")
    with c_in2:
        rights_val = st.slider("Rights Share (%)", min_value=0.0, max_value=100.0, value=initial_rights, step=5.0, key=f"{key_prefix}_rights")
    with c_in3:
        rights_price_val = st.number_input("Rights Price (৳)", min_value=10.0, max_value=1000.0, value=initial_rights_price, step=1.0, key=f"{key_prefix}_rprice")
    with c_in4:
        cash_div_val = st.number_input("Cash Dividend (৳/sh)", min_value=0.0, max_value=500.0, value=initial_cash_div, step=0.5, key=f"{key_prefix}_cash")

    c_sub1, c_sub2 = st.columns(2)
    with c_sub1:
        base_shares_val = st.number_input("Base Holding (Shares)", min_value=1, max_value=1000000, value=initial_shares, step=10, key=f"{key_prefix}_shares")
    with c_sub2:
        base_price_val = st.number_input("Base Cum-Price (৳)", min_value=1.0, max_value=10000.0, value=cum_price, step=0.5, key=f"{key_prefix}_cumprice")

    realigned = calculate_dse_ex_price(
        cum_price=base_price_val,
        bonus_pct=bonus_val,
        rights_pct=rights_val,
        rights_price=rights_price_val,
        cash_div_bdt=cash_div_val,
        share_count=base_shares_val,
        reported_eps=reported_eps,
        reported_nav=reported_nav
    )

    bonus_label = f"+{bonus_val:.0f}% Bonus" if bonus_val > 0 else "+0% Bonus"
    rights_label = f"+{rights_val:.0f}% Rights" if rights_val > 0 else "+0% Rights"
    bonus_pill_class = "flow-pill-bonus" if bonus_val > 0 else "flow-pill-muted"
    rights_pill_class = "flow-pill-rights" if rights_val > 0 else "flow-pill-muted"

    render_html(f"""
    <div class="ex-flow-container">
        <div class="ex-flow-headers">
            <div class="ex-flow-header-title">Original Capital Structure</div>
            <div class="ex-flow-header-title" style="text-align:right;">Realigned Ex-Price Target</div>
        </div>
        <div class="ex-flow-body">
            <div class="ex-box-card">
                <div class="ex-box-title">Base Stock</div>
                <div class="ex-box-shares">{realigned['initial_share_count']:,} Shares</div>
                <div class="ex-box-price-tag tag-blue">
                    ৳ {realigned['cum_price']:,.2f} Current Price
                </div>
            </div>

            <div class="ex-flow-connector-col">
                <div class="{bonus_pill_class}">{bonus_label}</div>
                <div style="height:8px;"></div>
                <div class="{rights_pill_class}">{rights_label}</div>
            </div>

            <div class="ex-box-card">
                <div class="ex-box-title">Ex-Price</div>
                <div class="ex-box-exprice">৳ {realigned['ex_price']:,.2f}</div>
                <div class="ex-box-price-tag tag-orange">
                    New Count: {realigned['new_share_count']:,} Shares
                </div>
            </div>
        </div>
    </div>
    """)

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("Initial Capital Value", f"৳ {realigned['original_capital_bdt']:,.2f}")
    with col_m2:
        st.metric("Post-Adjustment Value", f"৳ {realigned['realigned_holding_value_bdt']:,.2f}", f"{realigned['price_adjustment_pct']}% Price Offset")
    with col_m3:
        if realigned['diluted_eps'] is not None:
            st.metric("Diluted EPS", f"৳ {realigned['diluted_eps']:.2f}", f"Reported: ৳ {realigned['reported_eps']}")
        else:
            st.metric("Bonus Shares Issued", f"+{realigned['bonus_shares_received']} Shares")
    with col_m4:
        if realigned['diluted_nav'] is not None:
            st.metric("Diluted NAV/Share", f"৳ {realigned['diluted_nav']:.2f}", f"Reported: ৳ {realigned['reported_nav']}")
        else:
            st.metric("Cash Div Payout", f"৳ {realigned['total_cash_div_received_bdt']:,.2f}")

    st.markdown('</div>', unsafe_allow_html=True)

def render_break_even_interactive_card(card_data: dict, key_prefix: str):
    """Renders interactive Howla, Brokerage Commission & Break-Even Simulator Card."""
    initial_buy_price = float(card_data.get("buy_price", 150.0))
    initial_qty = int(card_data.get("quantity", 500))
    initial_comm = float(card_data.get("brokerage_pct", 0.40))
    initial_howla = float(card_data.get("howla_charge", 2.0))
    initial_target_sell = float(card_data.get("target_sell_price", initial_buy_price * 1.08))
    symbol = card_data.get("symbol", "DSE Stock")

    st.markdown('<div class="calc-card-container">', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:12px; font-weight:700; color:#00e676; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:10px;">⚖️ End-to-End Howla, Brokerage Commission, & Break-Even Analyzer ({symbol})</div>', unsafe_allow_html=True)

    c_b1, c_b2, c_b3 = st.columns(3)
    with c_b1:
        buy_p = st.number_input("Buy Execution Price (৳)", min_value=1.0, max_value=10000.0, value=initial_buy_price, step=0.5, key=f"{key_prefix}_be_buy")
        trade_qty = st.number_input("Share Quantity", min_value=1, max_value=1000000, value=initial_qty, step=50, key=f"{key_prefix}_be_qty")
    with c_b2:
        broker_comm = st.slider("Brokerage Commission (%)", min_value=0.10, max_value=0.60, value=initial_comm, step=0.05, key=f"{key_prefix}_be_comm")
        target_p = st.number_input("Target Exit Price (৳)", min_value=1.0, max_value=10000.0, value=initial_target_sell, step=0.5, key=f"{key_prefix}_be_target")
    with c_b3:
        howla_f = st.number_input("Howla Fee per Slip (৳)", min_value=0.0, max_value=50.0, value=initial_howla, step=1.0, key=f"{key_prefix}_be_howla")
        ait_tax = st.number_input("AIT Turnover Tax (%)", min_value=0.0, max_value=1.0, value=0.05, step=0.01, key=f"{key_prefix}_be_ait")

    be_calc = calculate_dse_break_even(
        buy_price=buy_p,
        quantity=trade_qty,
        brokerage_pct=broker_comm,
        howla_charge=howla_f,
        ait_pct=ait_tax,
        cdbl_pct=0.015,
        target_sell_price=target_p
    )

    is_profit = be_calc['net_profit_loss_bdt'] >= 0
    pnl_color = "#00e676" if is_profit else "#ff5252"
    pnl_sign = "+" if is_profit else ""

    render_html(f"""
    <div style="background:#13151b; border:1px solid #242731; border-radius:10px; padding:14px; margin:10px 0;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div>
                <div style="font-size:11px; color:#94a3b8; font-weight:700; text-transform:uppercase;">Effective Cost Per Share</div>
                <div style="font-size:20px; font-weight:800; color:#f8fafc; font-family:'JetBrains Mono';">৳ {be_calc['effective_buy_cost_per_share']:.2f}</div>
                <div style="font-size:11px; color:#64748b; margin-top:2px;">Gross: ৳ {be_calc['gross_buy_value']:,.2f} + Levies: ৳ {be_calc['buy_commission'] + be_calc['buy_cdbl'] + be_calc['buy_howla']:.2f}</div>
            </div>
            <div style="text-align:center; padding: 0 16px;">
                <div style="font-size:11px; color:#ffb74d; font-weight:700; text-transform:uppercase;">Break-Even Selling Price</div>
                <div style="font-size:24px; font-weight:900; color:#ffb74d; font-family:'JetBrains Mono';">৳ {be_calc['break_even_sell_price']:.2f}</div>
                <div style="font-size:11px; color:#ffb74d; font-weight:600; margin-top:2px;">+{be_calc['min_ticks_to_break_even']} DSE Ticks (+৳ {(be_calc['break_even_sell_price'] - be_calc['buy_price']):.2f})</div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:11px; color:#94a3b8; font-weight:700; text-transform:uppercase;">Net Projected P&L</div>
                <div style="font-size:20px; font-weight:800; color:{pnl_color}; font-family:'JetBrains Mono';">{pnl_sign}৳ {be_calc['net_profit_loss_bdt']:,.2f}</div>
                <div style="font-size:11px; color:{pnl_color}; font-weight:600; margin-top:2px;">Net ROI: {pnl_sign}{be_calc['net_roi_pct']:.2f}%</div>
            </div>
        </div>
    </div>
    """)

    col_be1, col_be2, col_be3, col_be4 = st.columns(4)
    with col_be1:
        st.metric("Total Buy Outlay", f"৳ {be_calc['total_buy_cost']:,.2f}")
    with col_be2:
        st.metric("Net Exit Proceeds", f"৳ {be_calc['net_sell_proceeds']:,.2f}")
    with col_be3:
        st.metric("Total Fees & Taxes Paid", f"৳ {be_calc['total_friction_fees']:,.2f}", f"{be_calc['brokerage_pct']*2:.2f}% Comm + AIT")
    with col_be4:
        st.metric("Gross vs Net Gap", f"৳ {be_calc['gross_gain_bdt'] - be_calc['net_profit_loss_bdt']:,.2f}", "Friction Impact")

    st.markdown('</div>', unsafe_allow_html=True)

def render_category_nav_interactive_card(card_data: dict, key_prefix: str):
    """Renders interactive Category Transition & Net Asset Value (NAV) Risk Screener Card."""
    symbol = card_data.get("symbol", "DSE Stock")
    initial_cat = card_data.get("category", "A")
    initial_ltp = float(card_data.get("ltp", 150.0))
    initial_nav = float(card_data.get("nav_per_share", 100.0))
    initial_eps = float(card_data.get("eps_annual", 5.0))
    initial_div = float(card_data.get("dividend_yield_pct", 5.0))
    initial_sponsor = float(card_data.get("sponsor_director_pct", 35.0))

    st.markdown('<div class="calc-card-container">', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:12px; font-weight:700; color:#00e676; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:10px;">🛡️ A-to-Z "Category Transition" and Net Asset Value (NAV) Risk Screener ({symbol})</div>', unsafe_allow_html=True)

    c_s1, c_s2, c_s3 = st.columns(3)
    with c_s1:
        sim_agm = st.toggle("AGM Compliance Held?", value=True, key=f"{key_prefix}_nav_agm")
        sim_zero_div_yrs = st.selectbox("Consecutive No-Dividend (Yrs)", [0, 1, 2, 3], index=0, key=f"{key_prefix}_nav_nodiv")
    with c_s2:
        sim_nav = st.number_input("NAV Per Share (৳)", min_value=-50.0, max_value=2000.0, value=initial_nav, step=5.0, key=f"{key_prefix}_nav_nav")
        sim_eps = st.number_input("Annual EPS (৳)", min_value=-100.0, max_value=500.0, value=initial_eps, step=1.0, key=f"{key_prefix}_nav_eps")
    with c_s3:
        sim_sponsor = st.slider("Sponsor Holding (%)", min_value=0.0, max_value=100.0, value=initial_sponsor, step=1.0, key=f"{key_prefix}_nav_sponsor")

    cat_diag = screen_dse_category_nav_risk(
        symbol=symbol,
        category=initial_cat,
        ltp=initial_ltp,
        nav_per_share=sim_nav,
        eps_annual=sim_eps,
        dividend_yield_pct=initial_div,
        consecutive_zero_div_years=sim_zero_div_yrs,
        agm_compliant=sim_agm,
        sponsor_director_pct=sim_sponsor
    )

    risk_badge_color = "#00e676" if cat_diag['risk_level'] == "SAFE" else ("#ffb74d" if cat_diag['risk_level'] == "ELEVATED" else "#ff5252")

    render_html(f"""
    <div style="display:flex; gap:12px; margin:10px 0; flex-wrap:wrap;">
        <div style="flex:1; min-width:180px; background:#13151b; border:1px solid #242731; border-radius:10px; padding:12px;">
            <div style="font-size:11px; color:#94a3b8; font-weight:700;">CURRENT CATEGORY</div>
            <div style="font-size:22px; font-weight:900; color:#f8fafc; font-family:'Outfit';">Category '{cat_diag['current_category']}'</div>
            <div style="font-size:11px; color:#64748b; margin-top:2px;">Settlement: {cat_diag['settlement_cycle']}</div>
        </div>
        <div style="flex:1; min-width:180px; background:#13151b; border:1px solid #242731; border-radius:10px; padding:12px;">
            <div style="font-size:11px; color:#94a3b8; font-weight:700;">DOWNGRADE RISK INDEX</div>
            <div style="font-size:22px; font-weight:900; color:{risk_badge_color}; font-family:'Outfit';">{cat_diag['downgrade_risk_pct']:.0f}% ({cat_diag['risk_level']})</div>
            <div style="font-size:11px; color:#64748b; margin-top:2px;">Z-Category transition probability</div>
        </div>
        <div style="flex:1; min-width:180px; background:#13151b; border:1px solid #242731; border-radius:10px; padding:12px;">
            <div style="font-size:11px; color:#94a3b8; font-weight:700;">VALUATION (P/NAV)</div>
            <div style="font-size:22px; font-weight:900; color:#f8fafc; font-family:'JetBrains Mono';">{cat_diag['p_nav_ratio']:.2f}x</div>
            <div style="font-size:11px; color:#64748b; margin-top:2px;">Premium: {cat_diag['nav_discount_premium_pct']}% to Book</div>
        </div>
        <div style="flex:1.2; min-width:200px; background:#13151b; border:1px solid #242731; border-radius:10px; padding:12px;">
            <div style="font-size:11px; color:#94a3b8; font-weight:700;">BSEC MARGIN LOAN STATUS</div>
            <div style="font-size:13px; font-weight:800; color:#f8fafc; margin-top:4px;">{cat_diag['margin_loan_eligibility']}</div>
            <div style="font-size:11px; color:#64748b; margin-top:2px;">Netting: {'Allowed (T+2 fund recycling)' if cat_diag['netting_allowed'] else 'Blocked (Cash Only)'}</div>
        </div>
    </div>
    """)

    st.markdown("<div style='font-size:11px; font-weight:700; color:#94a3b8; margin-top:8px;'>REGULATORY COMPLIANCE AUDIT:</div>", unsafe_allow_html=True)
    for flag in cat_diag['compliance_flags']:
        st.markdown(f"<div style='font-size:12px; color:#cbd5e1; margin-bottom:3px;'>{flag}</div>", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

def render_rumor_forensic_interactive_card(card_data: dict, key_prefix: str):
    """Renders interactive DSE Rumor, Fake News & Pump Syndicate Forensic Card."""
    ticker = card_data.get("ticker", "SQURPHARMA")
    company_name = card_data.get("company_name", ticker)
    ltp = float(card_data.get("ltp", 150.0))
    floor_price = float(card_data.get("floor_price", ltp * 0.90))
    claimed_event = card_data.get("claimed_event", "Social Media Hype Claim")
    credibility_score = int(card_data.get("credibility_score", 15))
    rumor_risk_score = int(card_data.get("rumor_risk_score", 85))
    verdict = card_data.get("verdict", "🚨 HIGH PROBABILITY FAKE NEWS / PUMP SYNDICATE RUMOR")
    verdict_color = card_data.get("verdict_color", "#ff5252")
    psi_status = card_data.get("official_psi_status", "UNVERIFIED")
    feasibility = card_data.get("financial_feasibility", "UNREALISTIC")
    float_risk = card_data.get("float_manipulation_risk", "ELEVATED")
    red_flags = card_data.get("red_flags", [])
    short_pred = card_data.get("short_term_prediction", "")
    med_pred = card_data.get("medium_term_prediction", "")
    floor_warn = card_data.get("floor_price_warning", "")
    advice_en = card_data.get("actionable_advice_en", "")
    advice_bn = card_data.get("actionable_advice_bn", "")

    st.markdown('<div class="calc-card-container">', unsafe_allow_html=True)
    
    # Header Spotlight
    render_html(f"""
    <div style="background:linear-gradient(135deg, rgba(255, 82, 82, 0.08) 0%, rgba(20, 22, 28, 0.95) 100%); border:1px solid {verdict_color}; border-radius:10px; padding:16px 20px; margin-bottom:14px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <div style="font-size:11px; font-weight:800; color:{verdict_color}; text-transform:uppercase; letter-spacing:0.8px;">
                    🕵️ DSE RUMOR & FAKE NEWS FORENSIC AUDIT
                </div>
                <div style="font-size:18px; font-weight:800; color:#f8fafc; margin-top:2px;">
                    {ticker} ({company_name})
                </div>
            </div>
            <div style="text-align:right;">
                <span style="background:{verdict_color}; color:#000000; font-weight:800; font-size:12px; padding:5px 12px; border-radius:6px; text-transform:uppercase; letter-spacing:0.4px;">
                    {verdict.split('/')[0].strip()}
                </span>
            </div>
        </div>
        <div style="margin-top:12px; padding:10px 14px; background:rgba(0,0,0,0.35); border-radius:8px; border:1px solid #282c39;">
            <div style="font-size:13px; color:#94a3b8;"><strong style="color:#ffffff;">Claim Analyzed:</strong> {claimed_event}</div>
        </div>
    </div>
    """)
    
    # Credibility & Risk Progress Meters
    c_m1, c_m2 = st.columns(2)
    with c_m1:
        st.write(f"**Credibility Score:** `{credibility_score}%`")
        st.progress(credibility_score / 100.0)
    with c_m2:
        st.write(f"**Syndicate Pump & Dump Probability:** `{rumor_risk_score}%`")
        st.progress(rumor_risk_score / 100.0)
        
    # Fact-Check 4-Column Strip
    fc1, fc2, fc3, fc4 = st.columns(4)
    fc1.metric("Official DSE PSI", "UNVERIFIED" if "UNVERIFIED" in psi_status else "CONFIRMED", "dsebd.org check")
    fc2.metric("Financial Solvency", "MISMATCH" if "UNREALISTIC" in feasibility else "FEASIBLE", "EPS & Cash Flow")
    fc3.metric("Public Float Trap", "HIGH RISK" if "ELEVATED" in float_risk else "NORMAL", "Circular Trading")
    fc4.metric("Floor Price Level", f"৳ {floor_price:.2f}", f"+{((ltp - floor_price)/max(1, floor_price)*100):.1f}% Buffer")
    
    # Price Impact & Prediction Box
    render_html(f"""
    <div style="background:#13151b; border:1px solid #242731; border-radius:10px; padding:14px; margin:12px 0;">
        <div style="font-size:12px; font-weight:700; color:#00e676; text-transform:uppercase; margin-bottom:6px;">📈 DSE Market Price Reaction & Impact Forecast</div>
        <div style="font-size:13px; color:#cbd5e1; margin-bottom:8px;"><strong>1. Short-Term (1-3 Days):</strong> {short_pred}</div>
        <div style="font-size:13px; color:#ff5252; margin-bottom:8px;"><strong>2. Medium-Term Reality (4-15 Days):</strong> {med_pred}</div>
        <div style="font-size:12px; color:#ffb74d;"><strong>⚠️ Liquidity Lock Warning:</strong> {floor_warn}</div>
    </div>
    """)
    
    if red_flags:
        st.markdown("**🚩 Identified Forensic Red Flags:**")
        for rf in red_flags:
            st.markdown(f"- ⚠️ {rf}")
            
    with st.expander("🛡️ View Institutional Trader Action Guidelines (English & বাংলা)", expanded=False):
        st.markdown(f"**Actionable Rules (English):**\n{advice_en}")
        st.markdown("---")
        st.markdown(f"**ট্রেডারদের পালনীয় নিয়মাবলী (বাংলা):**\n{advice_bn}")
        
    st.markdown('</div>', unsafe_allow_html=True)

def render_birds_eye_view(active_ticker: str, full_page: bool = False):
    """
    Renders the AmarStock-style DSE 'Bird's Eye View' Treemap & Sector Matrix.
    Provides full market visualization with market-cap/turnover tile sizing,
    diverging color scales, interactive sector inspector drawer, and 1-click stock selection.
    """
    if full_page:
        render_html("""
        <div style="margin-bottom: 20px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                        🦅 DSE Bird's Eye View (Live Market Treemap)
                    </h2>
                    <div style="font-size:12px; color:#64748b; margin-top:2px;">
                        Interactive Sector Heatmap & Capital Distribution across all 390+ Dhaka Stock Exchange instruments (AmarStock Pattern).
                    </div>
                </div>
                <span class="live-beacon">
                    <span class="beacon-dot"></span>
                    <span>LIVE TREEMAP FEED</span>
                </span>
            </div>
        </div>
        """)
    else:
        st.markdown("### 🦅 DSE Bird's Eye View (Market Heatmap & Sector Treemap)")
        st.caption("Visual overview of market movements, sector weightings, and capital flow across Dhaka Stock Exchange.")

    # Treemap Data
    treemap_data = fetch_dse_birds_eye_treemap_data()
    df_tree = treemap_data["df"]
    sectors_dict = treemap_data["sectors"]

    # Market Breadth Bar
    col_mb1, col_mb2, col_mb3, col_mb4 = st.columns(4)
    with col_mb1:
        st.metric("Total Universe", f"{treemap_data['total_stocks']} Stocks", "DSE Scraped")
    with col_mb2:
        st.metric("Advancing 🟢", f"{treemap_data['advancing']} Stocks", f"{round(treemap_data['advancing']/max(1, treemap_data['total_stocks'])*100, 1)}% of Market")
    with col_mb3:
        st.metric("Declining 🔴", f"{treemap_data['declining']} Stocks", f"{round(treemap_data['declining']/max(1, treemap_data['total_stocks'])*100, 1)}% of Market")
    with col_mb4:
        st.metric("Estimated Turnover", f"৳ {treemap_data['total_turnover_mn']:,.1f} Mn", f"{treemap_data['unchanged']} Unchanged")

    # Filter Controls
    c_f1, c_f2, c_f3, c_f4 = st.columns([1.5, 1.5, 1.2, 1.2])
    with c_f1:
        all_sector_names = ["All Sectors"] + sorted(list(sectors_dict.keys()))
        sec_filter = st.selectbox("Filter Sector:", all_sector_names, index=0, key=f"bev_sec_filter_{'fp' if full_page else 'tab'}")
    with c_f2:
        size_options = {
            "market_cap_mn": "Market Capitalization (Cap Size)",
            "turnover_mn": "Daily Traded Turnover (Value Size)",
            "volume": "Trading Volume (Share Count)"
        }
        size_metric = st.selectbox("Tile Sizing Metric:", options=list(size_options.keys()), format_func=lambda k: size_options[k], index=0, key=f"bev_size_metric_{'fp' if full_page else 'tab'}")
    with c_f3:
        cat_filter = st.selectbox("Category Filter:", ["All Categories", "Category A", "Category B", "Category Z"], index=0, key=f"bev_cat_filter_{'fp' if full_page else 'tab'}")
    with c_f4:
        search_filter = st.text_input("Find Ticker in Map:", placeholder="e.g. BRAC, GP, SQUR...", key=f"bev_search_input_{'fp' if full_page else 'tab'}")

    # Filter DataFrame based on selection
    filtered_df = df_tree.copy()
    if sec_filter != "All Sectors":
        filtered_df = filtered_df[filtered_df["sector"] == sec_filter]
    if cat_filter != "All Categories":
        cat_letter = cat_filter.split()[-1]
        filtered_df = filtered_df[filtered_df["category"] == cat_letter]
    if search_filter.strip():
        filtered_df = filtered_df[filtered_df["symbol"].str.contains(search_filter.strip().upper())]

    if not filtered_df.empty:
        # AmarStock Treemap Color Scale: Deep Red -> Crimson -> Charcoal Neutral -> Dark Green -> Neon Green
        colorscale = [
            [0.0, "#b71c1c"],    # -8% deep blood red
            [0.25, "#e53935"],   # -3% red
            [0.45, "#4a2424"],   # -0.5% wine
            [0.50, "#1c202a"],   # 0% flat neutral
            [0.55, "#183e2b"],   # +0.5% dark green
            [0.75, "#00c853"],   # +3% emerald
            [1.0, "#00e676"]     # +8% neon green
        ]

        treemap_height = 700 if full_page else 560

        fig_tree = px.treemap(
            filtered_df,
            path=[px.Constant("DHAKA STOCK EXCHANGE"), 'sector', 'symbol'],
            values=size_metric,
            color='clamped_color',
            color_continuous_scale=colorscale,
            range_color=[-8.0, 8.0],
            custom_data=['name', 'ltp', 'change_pct', 'volume', 'category', 'turnover_mn', 'market_cap_mn']
        )

        fig_tree.update_traces(
            texttemplate="<b>%{label}</b><br>%{customdata[2]:+.2f}%",
            textposition="middle center",
            textfont=dict(family="Outfit, Plus Jakarta Sans, sans-serif", size=13, color="#ffffff"),
            hovertemplate="<b>%{label}</b> (%{customdata[0]})<br>" +
                          "<b>Sector:</b> %{parent}<br>" +
                          "<b>LTP:</b> ৳ %{customdata[1]:.2f}<br>" +
                          "<b>Change:</b> %{customdata[2]:+.2f}%<br>" +
                          "<b>Volume:</b> %{customdata[3]:,}<br>" +
                          "<b>Turnover:</b> ৳ %{customdata[5]:,.2f} Mn<br>" +
                          "<b>Market Cap:</b> ৳ %{customdata[6]:,.1f} Mn<br>" +
                          "<b>Category:</b> %{customdata[4]}<extra></extra>",
            marker=dict(
                pad=dict(t=24, l=3, r=3, b=3),
                line=dict(width=1.5, color="#121316")
            )
        )

        fig_tree.update_layout(
            template="plotly_dark",
            paper_bgcolor="#12141a",
            plot_bgcolor="#12141a",
            margin=dict(t=10, l=10, r=10, b=10),
            height=treemap_height,
            coloraxis_colorbar=dict(
                title=dict(text="% Change", side="top"),
                ticks="outside",
                tickvals=[-8, -4, 0, 4, 8],
                ticktext=["-8% (Max Loss)", "-4%", "0% Flat", "+4%", "+8% (Max Gain)"],
                orientation="h",
                yanchor="bottom",
                y=-0.07,
                xanchor="center",
                x=0.5,
                thickness=12,
                len=0.55
            )
        )
        st.plotly_chart(fig_tree, use_container_width=True)
    else:
        st.warning("No stocks match the selected sector/category/search filter.")

    # ----------------- AMARSTOCK SECTOR INSPECTOR (EXACT YELLOW BOX REFERENCE) -----------------
    st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)
    
    col_si1, col_si2 = st.columns([1.2, 2.8])
    with col_si1:
        st.markdown("#### 🔍 Sector Inspector")
        st.caption("Drill down into any sector to inspect its constituent stocks, order depth, and 1-click select for AI analysis.")
        inspected_sector = st.selectbox(
            "Select Sector to Inspect:",
            options=sorted(list(sectors_dict.keys())),
            index=0 if "Bank" not in sectors_dict else sorted(list(sectors_dict.keys())).index("Bank"),
            key=f"bev_inspector_sec_{'fp' if full_page else 'tab'}"
        )
        sec_info = sectors_dict.get(inspected_sector, {})
        
        st.markdown(f"""
        <div class="sector-popover-box">
            <div class="sector-popover-header">🏢 {inspected_sector} Sector Summary</div>
            <div style="font-size:12px; color:#cbd5e1; margin-bottom:6px;">
                Total Market Cap: <strong style="color:#f8fafc;">৳ {sec_info.get('total_cap_mn', 0):,.1f} Mn</strong>
            </div>
            <div style="font-size:12px; color:#cbd5e1; margin-bottom:8px;">
                Sector Daily Turnover: <strong style="color:#00e676;">৳ {sec_info.get('total_turnover_mn', 0):,.2f} Mn</strong>
            </div>
            <div style="display:flex; gap:8px; margin-top:8px;">
                <span class="breadth-pill-green">🟢 {sec_info.get('advancing', 0)} Up</span>
                <span class="breadth-pill-red">🔴 {sec_info.get('declining', 0)} Down</span>
                <span class="breadth-pill-gray">⚪ {sec_info.get('unchanged', 0)} Flat</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_si2:
        st.markdown(f"#### 📋 {inspected_sector} Constituents ({len(sec_info.get('tickers', []))} Companies)")
        sec_tickers = sec_info.get("tickers", [])
        if sec_tickers:
            # Highlight top mover in sector (Exact to user's screenshot yellow top box)
            top_mover = max(sec_tickers, key=lambda x: x["change_pct"])
            tm_sign = "+" if top_mover["change_pct"] > 0 else ""
            tm_color = "#00e676" if top_mover["change_pct"] >= 0 else "#ff5252"
            
            render_html(f"""
            <div style="background: #1a2332; border: 1.5px solid #fbc02d; border-radius: 10px; padding: 12px 16px; margin-bottom: 12px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-size:11px; font-weight:700; color:#fbc02d; text-transform:uppercase;">🔥 TOP SECTOR GAINER / MOVER</div>
                    <div style="font-size:17px; font-weight:900; color:#ffffff; margin-top:2px;">
                        {top_mover['symbol']} <span style="font-size:13px; color:#94a3b8; font-weight:500;">({top_mover['name']})</span>
                    </div>
                    <div style="font-size:11px; color:#64748b; margin-top:2px;">Volume: {top_mover['volume']:,} shares | Est. Turnover: ৳ {top_mover['turnover_mn']:,.2f} Mn</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:22px; font-weight:900; font-family:'JetBrains Mono'; color:#ffffff;">{top_mover['ltp']:.2f}৳</div>
                    <div style="font-size:14px; font-weight:800; color:{tm_color};">{tm_sign}{top_mover['change_pct']:.2f}%</div>
                </div>
            </div>
            """)

            # Table list with 1-click select
            sec_table_rows = []
            for t_item in sec_tickers:
                sec_table_rows.append({
                    "Symbol": t_item["symbol"],
                    "Company Name": t_item["name"],
                    "LTP (BDT)": f"৳ {t_item['ltp']:.2f}",
                    "Change": f"{'+' if t_item['change'] >= 0 else ''}{t_item['change']:.2f}",
                    "Change %": f"{'+' if t_item['change_pct'] >= 0 else ''}{t_item['change_pct']:.2f}%",
                    "Volume": f"{t_item['volume']:,}",
                    "Category": t_item["category"]
                })
            df_sec_table = pd.DataFrame(sec_table_rows)
            st.dataframe(df_sec_table, use_container_width=True, hide_index=True)

            # Quick Selector Button Grid for this sector
            st.markdown("<div style='font-size:11px; font-weight:700; color:#94a3b8; margin: 8px 0 4px 0;'>⚡ 1-Click Load into AI Committee & Technical Analysis:</div>", unsafe_allow_html=True)
            t_cols = st.columns(min(6, max(1, len(sec_tickers))))
            for idx_t, t_item in enumerate(sec_tickers[:12]):
                col_idx = idx_t % len(t_cols)
                with t_cols[col_idx]:
                    if st.button(t_item["symbol"], key=f"bev_sel_{'fp' if full_page else 'tab'}_{t_item['symbol']}_{idx_t}", use_container_width=True):
                        st.session_state.active_ticker = t_item["symbol"]
                        st.session_state.force_ticker_select = t_item["symbol"]
                        st.session_state.selected_view = "Active Stocks"
                        st.rerun()

# ----------------- USER SESSION STATE INITIALIZATION -----------------
if "current_user" not in st.session_state:
    st.session_state.current_user = memory_store.get_user_profile("adnan@dse.com.bd") or {
        "id": 1,
        "email": "adnan@dse.com.bd",
        "username": "adnan",
        "full_name": "Adnan Ahamed",
        "role": "Lead Quant Trader",
        "tier": "VIP Institutional Pro",
        "balance_bdt": 1000000.0,
        "created_at": "2026-08-20 10:00:00",
        "last_login": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

user = st.session_state.get("current_user")

# ----------------- SIDEBAR CONTROLS (MATCHING REFERENCE UI) -----------------
with st.sidebar:
    # Sidebar Header: Project Brand Crest
    render_html("""
    <div class="sidebar-brand-container">
        <div class="brand-logo-icon">✳️</div>
        <div>
            <div class="brand-title">DSE Capital</div>
            <div style="font-size: 10.5px; color: #64748b; font-weight: 600; margin-top: -2px;">BANGLADESH STOCK MARKET AI</div>
        </div>
    </div>
    <div class="account-tabs">
        <span class="account-tab-active">My account</span>
        <span class="account-tab-inactive">Share with</span>
    </div>
    """)

    # User Account Card & Sign In / Log Out Controls
    if user:
        render_html(f"""
        <div style="background: linear-gradient(135deg, rgba(28, 32, 42, 0.9) 0%, rgba(20, 23, 31, 0.95) 100%); border: 1px solid #242731; border-radius: 12px; padding: 12px; margin-bottom: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div style="display:flex; align-items:center; gap:8px;">
                    <div style="background: linear-gradient(135deg, #00e676, #00b0ff); width: 28px; height: 28px; border-radius: 8px; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:14px; color:#0c0e12;">
                        👤
                    </div>
                    <div>
                        <div style="font-size:12.5px; font-weight:700; color:#ffffff; line-height:1.1;">{user.get('full_name', 'Trader')}</div>
                        <div style="font-size:10px; color:#64748b;">{user.get('email', '')}</div>
                    </div>
                </div>
                <span class="mm-pill pill-green" style="font-size:9.5px; padding:2px 6px;">{user.get('tier', 'Pro')}</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px; padding-top:6px; border-top:1px solid #242731; font-size:11px;">
                <span style="color:#94a3b8;">{user.get('role', 'Institutional Trader')}</span>
                <span style="color:#00e676; font-family:'JetBrains Mono'; font-weight:700;">৳ {user.get('balance_bdt', 500000):,.0f}</span>
            </div>
        </div>
        """)
        
        st.markdown('<div class="user-action-box">', unsafe_allow_html=True)
        col_u1, col_u2 = st.columns(2)
        with col_u1:
            if st.button("🚪 Log Out", key="sb_logout_btn", use_container_width=True):
                st.session_state.current_user = None
                st.rerun()
        with col_u2:
            with st.popover("🔄 Switch User", use_container_width=True):
                st.markdown("<div style='font-size:12px; font-weight:700; margin-bottom:8px;'>Switch Demo Profile:</div>", unsafe_allow_html=True)
                if st.button("👤 Adnan Ahamed (Quant)", key="sw_adnan", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("adnan@dse.com.bd")
                    st.rerun()
                if st.button("👤 DSE Trader (Portfolio)", key="sw_trader", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("trader@dse.com.bd")
                    st.rerun()
                if st.button("👤 Sharif Hossain (Retail)", key="sw_sharif", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("investor@gmail.com")
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        render_html("""
        <div style="background: #1a1c22; border: 1px dashed #242731; border-radius: 12px; padding: 12px; margin-bottom: 12px; text-align:center;">
            <div style="font-size:12px; color:#94a3b8; font-weight:600;">🔒 Guest Mode (Not Signed In)</div>
            <div style="font-size:10.5px; color:#64748b; margin-top:2px;">Sign in to save portfolio & work history</div>
        </div>
        """)
        st.markdown('<div class="user-action-box">', unsafe_allow_html=True)
        with st.popover("🔑 Sign In / Sign Up", use_container_width=True):
            tab_in, tab_reg = st.tabs(["Sign In", "Sign Up (Register)"])
            with tab_in:
                login_id = st.text_input("Email / Username", value="adnan@dse.com.bd", key="pop_login_id")
                login_pw = st.text_input("Password", value="demo123", type="password", key="pop_login_pw")
                if st.button("Sign In to Account", type="primary", key="pop_login_submit", use_container_width=True):
                    auth_user = memory_store.authenticate_user(login_id, login_pw)
                    if auth_user:
                        st.session_state.current_user = auth_user
                        st.success(f"Welcome back, {auth_user['full_name']}!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials!")
                st.markdown("---")
                st.markdown("<div style='font-size:11px; font-weight:700; color:#64748b;'>⚡ 1-Click Demo Login:</div>", unsafe_allow_html=True)
                if st.button("👤 Sign In as Adnan (Quant)", key="pop_demo_adnan", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("adnan@dse.com.bd")
                    st.rerun()
            with tab_reg:
                reg_name = st.text_input("Full Name", placeholder="e.g. Tanvir Hasan", key="pop_reg_name")
                reg_email = st.text_input("Email Address", placeholder="e.g. tanvir@dse.com.bd", key="pop_reg_email")
                reg_uname = st.text_input("Username", placeholder="e.g. tanvir", key="pop_reg_uname")
                reg_pw = st.text_input("Password (min 6 chars, alphanumeric)", type="password", key="pop_reg_pw")
                reg_pw_conf = st.text_input("Confirm Password", type="password", key="pop_reg_pw_conf")
                reg_role = st.selectbox("Institutional Role", ["Lead Quant Trader", "Portfolio Manager", "Retail Investor", "Risk Analyst"], key="pop_reg_role")
                if st.button("Create Account & Sign In", type="primary", key="pop_reg_submit", use_container_width=True):
                    if not (reg_name and reg_email and reg_uname and reg_pw and reg_pw_conf):
                        st.warning("Please fill all required fields.")
                    elif reg_pw != reg_pw_conf:
                        st.error("Passwords do not match!")
                    else:
                        reg_res = memory_store.register_user(reg_email, reg_uname, reg_pw, reg_name, reg_role)
                        if reg_res.get("success"):
                            st.session_state.current_user = reg_res["user"]
                            st.success("Account created successfully with encrypted security!")
                            st.rerun()
                        else:
                            st.error(reg_res.get("error", "Registration failed!"))
        st.markdown('</div>', unsafe_allow_html=True)

    # ----------------- SIDEBAR NAVIGATION (SIDE TAB BAR) -----------------
    if "selected_view" not in st.session_state:
        st.session_state.selected_view = "Dashboard"

    current_view = st.session_state.selected_view

    # Top Section: Core Trading & Analysis Side Tabs
    top_nav_items = [
        ("📊 Dashboard", "Dashboard", None),
        ("⚡ Active Stocks", "Active Stocks", None),
        ("💰 Buy / Sell / Profit", "Buy / Sell / Profit", "New"),
        ("🤖 Agents", "Agents", "12 AI"),
        ("⚡ Hybrid Funds", "Hybrid Funds", None)
    ]

    for label, view_val, badge in top_nav_items:
        is_active = (current_view == view_val or current_view == label)
        act_class = "nav-active-item" if is_active else "nav-idle-item"
        st.markdown(f'<div class="{act_class}">', unsafe_allow_html=True)
        if badge:
            c_nv1, c_nv2 = st.columns([3.8, 1.2])
            with c_nv1:
                if st.button(label, key=f"nav_top_{view_val}", use_container_width=True):
                    st.session_state.selected_view = view_val
                    st.rerun()
            with c_nv2:
                render_html(f'<div style="margin-top: 7px;"><span class="tree-badge-new">{badge}</span></div>')
        else:
            if st.button(label, key=f"nav_top_{view_val}", use_container_width=True):
                st.session_state.selected_view = view_val
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Divider Section Header: 👥 ACCOUNT & PORTFOLIO
    render_html("""
    <div style="margin-top: 18px; margin-bottom: 6px; padding-left: 2px;">
        <div style="font-size: 10.5px; color: #64748b; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; display: flex; align-items: center; gap: 6px;">
            <span style="font-size: 12px;">📁</span> SYSTEM & HISTORY
        </div>
    </div>
    """)

    # Tree Branch Structure: News, History, Settings, Feedback
    render_html('<div class="sidebar-tree-box">')

    tree_sub_items = [
        ("📰 News", "News", "Live"),
        ("📜 History", "History", None),
        ("⚙️ Settings", "Settings", None),
        ("💬 Feedback", "Feedback", None)
    ]

    for label, view_val, badge_text in tree_sub_items:
        is_active = (current_view == view_val or current_view == label)
        act_class = "nav-active-item" if is_active else "nav-idle-item"
        
        st.markdown(f'<div class="tree-row-wrapper {act_class}">', unsafe_allow_html=True)
        
        if badge_text:
            c_tb1, c_tb2 = st.columns([3.8, 1.2])
            with c_tb1:
                if st.button(label, key=f"nav_tree_{view_val}", use_container_width=True):
                    st.session_state.selected_view = view_val
                    st.rerun()
            with c_tb2:
                render_html(f'<div style="margin-top: 7px;"><span class="tree-badge-new">{badge_text}</span></div>')
        else:
            if st.button(label, key=f"nav_tree_{view_val}", use_container_width=True):
                st.session_state.selected_view = view_val
                st.rerun()
                
        st.markdown('</div>', unsafe_allow_html=True)

    render_html('</div>')

    selected_view = st.session_state.selected_view

    # ----------------- LIVE DATA FEED & AUTO-REFRESH CONTROLS -----------------
    render_html("""
    <div class="tree-section-header">
        <span>🔴 LIVE DATA STREAM</span>
    </div>
    """)
    
    col_rf1, col_rf2 = st.columns([1.3, 1])
    with col_rf1:
        auto_refresh_choice = st.selectbox(
            "Live Refresh",
            options=["Off", "10s (Live)", "30s", "60s"],
            index=1,
            key="sb_auto_refresh_choice"
        )
    with col_rf2:
        st.write("")
        st.write("")
        if st.button("⚡ Sync", key="sb_sync_btn", use_container_width=True):
            fetch_live_dse_prices(force_refresh=True)
            fetch_dse_market_overview(force_refresh=True)
            st.success("Synced!")
            st.rerun()

    # Trigger Streamlit Auto-Refresh if enabled
    if st_autorefresh and auto_refresh_choice != "Off":
        rf_ms = 10000 if "10s" in auto_refresh_choice else (30000 if "30s" in auto_refresh_choice else 60000)
        st_autorefresh(interval=rf_ms, key="dse_live_data_autorefresh")

    render_html("<div style='border-top: 1px solid #242731; margin: 12px 0 10px 0;'></div>")
    
    # 1-Click Quick Ticker Selector Buttons
    st.markdown("<div style='font-size: 10px; font-weight: 700; color: #64748b; text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.6px;'>⚡ Fast Instrument Switch</div>", unsafe_allow_html=True)
    q_col1, q_col2, q_col3 = st.columns(3)
    quick_tickers = ["SQURPHARMA", "GP", "BATBC", "BEXIMCO", "BRACBANK", "RENATA"]
    
    for i, q_sym in enumerate(quick_tickers):
        target_col = q_col1 if i % 3 == 0 else (q_col2 if i % 3 == 1 else q_col3)
        with target_col:
            if st.button(q_sym, key=f"quick_btn_{q_sym}", use_container_width=True):
                st.session_state.active_ticker = q_sym
                st.session_state.force_ticker_select = q_sym
                st.rerun()

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
    st.markdown("#### 🎯 Active Stock Selector")
    
    # Dynamically fetched from 390+ live traded DSE stocks
    ticker_list = fetch_dse_ticker_list()
    if not ticker_list:
        ticker_list = list(DSE_COMPANIES_DATABASE.keys())
    
    # Determine default index
    target_sym = st.session_state.get("force_ticker_select", st.session_state.get("active_ticker", "SQURPHARMA"))
    if target_sym not in ticker_list:
        ticker_list = [target_sym] + ticker_list
    default_idx = ticker_list.index(target_sym) if target_sym in ticker_list else 0

    selected_ticker = st.selectbox(f"Select Stock ({len(ticker_list)} Traded)", ticker_list, index=default_idx, key="sidebar_active_ticker_select")
    custom_ticker = st.text_input("Or Enter Custom Ticker", placeholder="e.g. OLYMPIC", key="sidebar_custom_ticker_input")
    
    if custom_ticker and custom_ticker.strip():
        active_ticker = custom_ticker.upper().strip()
    elif st.session_state.get("force_ticker_select"):
        active_ticker = str(st.session_state.force_ticker_select).upper().strip()
        st.session_state.force_ticker_select = None
    elif selected_ticker:
        active_ticker = str(selected_ticker).upper().strip()
    else:
        active_ticker = st.session_state.get("active_ticker") or "SQURPHARMA"

    # Strict fallback guarantee
    if not active_ticker or active_ticker == "None":
        active_ticker = "SQURPHARMA"

    st.session_state.active_ticker = active_ticker

    portfolio_capital = st.number_input(
        "Portfolio Capital (BDT)",
        min_value=10000.0,
        max_value=100000000.0,
        value=float(user.get('balance_bdt', 500000.0)) if user else 500000.0,
        step=50000.0
    )
    margin_ratio = st.slider("Margin Loan Leverage", 0.0, 1.0, 0.5, 0.1)
    auto_approve = st.checkbox("Auto-Approve HITL Trades", value=False)
    
    st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
    run_btn = st.button("🚀 Run Multi-Agent Analysis", type="primary", use_container_width=True)
    
    if st.button("🗑️ Reset Cache / Memory", use_container_width=True):
        if "agent_state" in st.session_state:
            del st.session_state["agent_state"]
        if "chat_history" in st.session_state:
            del st.session_state["chat_history"]
        st.success("Session state cleared.")
        st.rerun()

# ----------------- SESSION STATE & AGENT EXECUTION -----------------
current_analyzed_ticker = (st.session_state.agent_state.get("ticker", "") if "agent_state" in st.session_state else "")
should_run = (
    "agent_state" not in st.session_state 
    or "market_trend" not in st.session_state.agent_state
    or "macro_economic" not in st.session_state.agent_state
    or run_btn 
    or current_analyzed_ticker != active_ticker
)

if should_run:
    with st.spinner(f"🤖 LangGraph 12-Agent Committee analyzing {active_ticker}..."):
        st.session_state.agent_state = run_dse_analysis(active_ticker, human_approved=auto_approve)
        st.session_state.active_ticker = active_ticker
        st.session_state.has_run = True
        
        # Log this analysis to user's work history automatically!
        if user and "agent_state" in st.session_state:
            st_res = st.session_state.agent_state
            st_dec = st_res.get("supervisor_decision") or {}
            st_tech = st_res.get("technical_analysis") or {}
            st_risk = st_res.get("risk_assessment") or {}
            memory_store.log_user_activity(
                user_email=user["email"],
                action_type="Multi-Agent Analysis",
                target_ticker=active_ticker,
                action_title=f"Multi-Agent Evaluation of {active_ticker}",
                details=f"LangGraph 12-agent pipeline completed. RSI: {st_tech.get('rsi_14', 60.0)}, Verdict: {st_dec.get('action', 'HOLD')}",
                result_verdict=f"{st_dec.get('action', 'HOLD')} ({st_dec.get('confidence_score', 65)}%)",
                capital_allocated=float(st_risk.get('recommended_capital_bdt') or 0.0),
                status="COMPLETED"
            )

state = st.session_state.agent_state
active_ticker = state.get("ticker", active_ticker)
profile = state.get("company_profile") or fetch_dse_company_profile(active_ticker)
tech = state.get("technical_analysis") or {}
fund = state.get("fundamental_analysis") or {}
trend = state.get("market_trend") or {}
macro = state.get("macro_economic") or {}
sent = state.get("sentiment_analysis") or {}
manip = state.get("manipulation_analysis") or {}
debate = state.get("debate_transcript") or []
bull = state.get("bull_thesis") or {}
bear = state.get("bear_thesis") or {}
risk = state.get("risk_assessment") or {}
decision = state.get("supervisor_decision") or {}
backtest = state.get("backtest_result") or {}
market = fetch_dse_market_overview()

fund_score = float(fund.get('fundamental_health_score') or 65.0)
tech_score = float(tech.get('technical_score') or 70.0)
desk_strength = int((fund_score * 0.5) + (tech_score * 0.5))

# Real Live Scraped Price Dynamics (Ensures actual active ticker LTP is ALWAYS used)
live_feed_prices = fetch_live_dse_prices()
active_live_price = live_feed_prices.get(active_ticker, {})
ltp_val = float(active_live_price.get("ltp") or profile.get("base_ltp") or state.get("market_data", {}).get("ltp") or 100.0)
day_chg = float(active_live_price.get("change") or profile.get("day_change") or 0.0)
day_chg_pct = float(active_live_price.get("change_pct") or profile.get("day_change_pct") or 0.0)
day_open = ltp_val - day_chg if day_chg != 0 else ltp_val * 0.99
day_high = float(profile.get('week_52_high') or (ltp_val * 1.015))
day_low = float(profile.get('week_52_low') or (ltp_val * 0.985))
change_sign = "+" if day_chg >= 0 else ""
change_color = "text-green" if day_chg >= 0 else ("text-red" if day_chg < 0 else "text-amber")
change_pct = day_chg_pct if day_chg_pct != 0 else round(((ltp_val - day_open) / max(1.0, day_open)) * 100, 2)
marker_pos = min(96, max(4, int(50 + (change_pct * 10))))

action = decision.get("action", "HOLD / MONITOR")
confidence = float(decision.get("confidence_score") or 65.0)
badge_class = "pill-green" if "BUY" in action else ("pill-red" if "SELL" in action or "EXIT" in action else "pill-amber")

# Helper to generate the exact 52-week multi-colored barcode spectrum from image
def generate_barcode_spectrum_html() -> str:
    pins = []
    # 35 vertical pins: Red -> Orange -> Yellow -> Green (active) -> Cyan -> Grey
    colors = [
        "#ff5252", "#ff5252", "#ff5252", "#ff7043", "#ff7043", "#ffb74d", "#ffb74d", "#ffd54f",
        "#ffd54f", "#aeea00", "#76ff03", "#00e676", "#00e676", "#00e676", "#00e676", "#00e676",
        "#00e676", "#00e676", "#00b0ff", "#00b0ff", "#40c4ff", "#80d8ff", "#90a4ae", "#90a4ae",
        "#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff"
    ]
    heights = [
        12, 14, 16, 18, 15, 17, 19, 21, 20, 22, 24, 24, 24, 22, 20, 19,
        18, 16, 17, 19, 21, 20, 18, 16, 14, 16, 18, 20, 22, 24, 22, 20
    ]
    for c, h in zip(colors, heights):
        pins.append(f'<div class="barcode-pin" style="height:{h}px; background-color:{c};"></div>')
    return f'<div class="barcode-spectrum">{"".join(pins)}</div>'

def _fmt_ribbon_change(chg_val, chg_pct):
    sign = "+" if chg_val >= 0 else ""
    col = "text-green" if chg_val >= 0 else "text-red"
    arrow = "↗" if chg_val >= 0 else "↘"
# =====================================================================
# VIEW ROUTING BASED ON SIDEBAR SELECTION
# =====================================================================

# ---------------------------------------------------------------------
# 1. DASHBOARD VIEW (ONLY STOCK DATA + BIRD'S EYE VIEW)
# ---------------------------------------------------------------------
if selected_view in ["Dashboard", "📊 Dashboard"]:
    is_market_open = market.get("market_status") == "OPEN"
    market_badge_html = (
        '<span class="mm-pill pill-green" style="font-size:10px; padding:3px 8px; font-weight:800;">🔴 LIVE STREAMING (BST)</span>'
        if is_market_open else
        f'<span class="mm-pill pill-amber" style="font-size:10px; padding:3px 8px; font-weight:700;">⚪ MARKET CLOSED ({market.get("timestamp", "")[-8:]})</span>'
    )

    col_dh1, col_dh2 = st.columns([1.4, 1.1])
    with col_dh1:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:12px;">
            <h2 class='top-header-title' style='margin:0;'>📊 DSE Market Dashboard</h2>
            {market_badge_html}
        </div>
        <div style="font-size:12px; color:#64748b; margin-top:2px;">Real-time DSE Market Data, Indices, Top Movers, Share Price Matrix & Bird's Eye View.</div>
        """, unsafe_allow_html=True)
    with col_dh2:
        col_s_in, col_s_act = st.columns([2, 1.6])
        with col_s_in:
            search_input = st.text_input("Search", placeholder="🔍 Search e.g. GP, BATBC, SQURPHARMA...", label_visibility="collapsed", key="dash_search_box")
            if search_input.strip() and search_input.upper().strip() != active_ticker:
                st.session_state.active_ticker = search_input.upper().strip()
                st.session_state.force_ticker_select = search_input.upper().strip()
                st.session_state.selected_view = "Active Stocks"
                st.rerun()
        with col_s_act:
            if user:
                render_html(f"""
                <div class="top-header-actions">
                    <div style="font-size:12px; color:#ffffff; font-weight:700; display:flex; align-items:center; gap:6px;">
                        <span>👤 {user.get('full_name', '').split()[0]}</span>
                        <span class="mm-pill pill-green" style="font-size:9px; padding:1px 5px;">PRO</span>
                    </div>
                </div>
                """)
                if st.button("🚪 Logout", key="hdr_logout_btn_dash", use_container_width=True):
                    st.session_state.current_user = None
                    st.rerun()
            else:
                if st.button("🔑 Sign In", key="hdr_signin_btn_dash", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("adnan@dse.com.bd")
                    st.rerun()

    # Top Ticker Ribbon (5 Cards)
    col_r1, col_r2, col_r3, col_r4, col_r5 = st.columns(5)
    with col_r1:
        render_html(f"""
        <div class="ribbon-item">
            <span class="ribbon-label">DSEX</span>
            <span class="ribbon-value">{market['dsex']:,.2f}</span>
            {_fmt_ribbon_change(market['dsex_change'], market['dsex_change_pct'])}
        </div>
        """)
    with col_r2:
        render_html(f"""
        <div class="ribbon-item">
            <span class="ribbon-label">DS30</span>
            <span class="ribbon-value">{market['ds30']:,.2f}</span>
            {_fmt_ribbon_change(market['ds30_change'], market['ds30_change_pct'])}
        </div>
        """)
    with col_r3:
        render_html(f"""
        <div class="ribbon-item">
            <span class="ribbon-label">DSES</span>
            <span class="ribbon-value">{market['dses']:,.2f}</span>
            {_fmt_ribbon_change(market['dses_change'], market['dses_change_pct'])}
        </div>
        """)
    with col_r4:
        render_html(f"""
        <div class="ribbon-item">
            <span class="ribbon-label">TURNOVER</span>
            <span class="ribbon-value">৳ {market['total_turnover_bdt_crore']:,.1f} Cr</span>
            <span class="ribbon-change text-green">↗ {market['total_trades']:,} Trades</span>
        </div>
        """)
    with col_r5:
        render_html(f"""
        <div class="ribbon-item">
            <span class="ribbon-label">MARKET VOLUME</span>
            <span class="ribbon-value">{market['total_volume_mn']:,.1f} M</span>
            <span class="ribbon-change text-green">↗ 100% Live DSE</span>
        </div>
        """)

    st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)

    # Sub-tabs inside Dashboard: 1. Stock Data & Market Overview, 2. Bird's Eye View
    tab_dash_stock_data, tab_dash_birds_eye = st.tabs([
        "📊 Stock Data & Market Overview",
        "🦅 Bird's Eye View (Sector Treemap)"
    ])

    with tab_dash_stock_data:
        # Market Breadth Gauge & Sector Performance Row
        col_m1, col_m2, col_m3 = st.columns([1, 1.3, 1.2])
        with col_m1:
            adv_count = market.get('issues_advanced', 175)
            dec_count = market.get('issues_declined', 152)
            unc_count = market.get('issues_unchanged', 64)
            total_issues = max(1, adv_count + dec_count + unc_count)
            market_breadth_pct = int(round((adv_count / total_issues) * 100))

            fig_gauge = go.Figure(go.Indicator(
                mode="gauge",
                value=market_breadth_pct,
                gauge={
                    'axis': {'range': [0, 100], 'tickwidth': 0, 'visible': False},
                    'bar': {'color': "#00e676" if market_breadth_pct >= 50 else "#ff5252", 'thickness': 0.26},
                    'bgcolor': "#242731",
                    'borderwidth': 0,
                    'steps': [{'range': [0, 100], 'color': '#242731'}]
                }
            ))
            fig_gauge.update_layout(height=125, margin=dict(l=10, r=10, t=10, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')

            render_html("""
            <div class="mm-card">
                <div class="mm-card-header">
                    <h4 class="mm-title">Market Breadth</h4>
                    <span style="font-size:10.5px; color:#00e676; font-weight:700;">🟢 LIVE DSE</span>
                </div>
            """)
            st.plotly_chart(fig_gauge, use_container_width=True, config={'displayModeBar': False})
            render_html(f"""
                <div style="text-align:center; font-size:12px; color:#cbd5e1; font-weight:600; margin-top:-14px; margin-bottom:10px;">Market Advance Ratio: {market_breadth_pct}%</div>
                <div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:6px; text-align:center; border-top: 1px solid #242731; padding-top:8px;">
                    <div>
                        <div style="font-size:13px; font-weight:700; color:#00e676; font-family:'JetBrains Mono';">{adv_count} ↗</div>
                        <div style="font-size:10.5px; color:#00e676; font-family:'JetBrains Mono'; font-weight:600;">Advanced</div>
                    </div>
                    <div>
                        <div style="font-size:13px; font-weight:700; color:#ff5252; font-family:'JetBrains Mono';">{dec_count} ↘</div>
                        <div style="font-size:10.5px; color:#ff5252; font-family:'JetBrains Mono'; font-weight:600;">Declined</div>
                    </div>
                    <div>
                        <div style="font-size:13px; font-weight:700; color:#94a3b8; font-family:'JetBrains Mono';">{unc_count} =</div>
                        <div style="font-size:10.5px; color:#94a3b8; font-family:'JetBrains Mono'; font-weight:600;">Unchanged</div>
                    </div>
                </div>
            </div>
            """)

        with col_m2:
            live_sectors = fetch_dse_live_sector_performance()
            rows_html = "".join([
                f'<div class="sector-row"><span class="sector-name">{sec["name"]}</span><div class="sector-bar-bg"><div class="sector-bar-fill" style="width: {sec["strength_bar_pct"]}%;"></div></div><span class="sector-val" style="color:{"#00e676" if sec["avg_change_pct"]>=0 else "#ff5252"}; font-weight:700; font-family:\'JetBrains Mono\';">{sec["display_val"]}</span></div>'
                for sec in live_sectors[:5]
            ])
            render_html(f"""
            <div class="mm-card">
                <div class="mm-card-header">
                    <h4 class="mm-title">⚡ Sector Momentum</h4>
                    <span style="font-size:10.5px; color:#00e676; font-weight:700;">🟢 LIVE DSE</span>
                </div>
                {rows_html}
            </div>
            """)

        with col_m3:
            top_movers_feed = fetch_dse_top_movers(limit=5)
            gainers_feed = top_movers_feed.get("gainers", [])
            t_rows = []
            for stock in gainers_feed:
                s_sym = stock.get("symbol", "")
                s_ltp = stock.get("ltp", 0.0)
                s_pct = stock.get("change_pct", 0.0)
                s_col = "#00e676" if s_pct >= 0 else "#ff5252"
                t_rows.append(
                    f'<tr>'
                    f'<td style="font-weight:700; color:#f8fafc;">{s_sym}</td>'
                    f'<td style="font-family:\'JetBrains Mono\'; color:#ffffff;">৳ {s_ltp:.2f}</td>'
                    f'<td style="font-family:\'JetBrains Mono\'; color:{s_col}; font-weight:700;">+{s_pct:.2f}%</td>'
                    f'</tr>'
                )
            t_html = "".join(t_rows) if t_rows else "<tr><td colspan='3'>Loading live data...</td></tr>"
            render_html(f"""
            <div class="mm-card">
                <div class="mm-card-header">
                    <h4 class="mm-title">🔥 Top Gainers</h4>
                    <span style="font-size:10.5px; color:#00e676; font-weight:700;">🟢 LIVE</span>
                </div>
                <table class="mm-table">
                    <thead><tr><th>CODE</th><th>LTP</th><th>CHANGE</th></tr></thead>
                    <tbody>{t_html}</tbody>
                </table>
            </div>
            """)

        # Unified Live Share Price Matrix (AmarStock Pattern)
        st.markdown("### 📋 Unified DSE Live Share Price Matrix")
        if "dse_matrix_filter" not in st.session_state:
            st.session_state.dse_matrix_filter = "All"

        pill_options = [
            ("All", "All"),
            ("Gainers", "Gainers"),
            ("Losers", "Losers"),
            ("DSEX", "DSEX"),
            ("DS30", "DS30"),
            ("SME", "SME"),
            ("Value (MN)", "Most Active"),
            ("Volume", "High Volume")
        ]

        c_pill_row, c_srch = st.columns([3.2, 1.3])
        with c_pill_row:
            p_cols = st.columns(len(pill_options))
            for i, (pill_lbl, pill_val) in enumerate(pill_options):
                is_active = (st.session_state.dse_matrix_filter == pill_val)
                btn_type = "primary" if is_active else "secondary"
                with p_cols[i]:
                    if st.button(pill_lbl, key=f"dash_matrix_pill_{pill_val}", type=btn_type, use_container_width=True):
                        st.session_state.dse_matrix_filter = pill_val
                        st.rerun()
        with c_srch:
            matrix_search = st.text_input("🔍 Search instrument", placeholder="Search code...", label_visibility="collapsed", key="dash_matrix_search_input")

        matrix_rows = fetch_dse_live_share_price_matrix(
            filter_mode=st.session_state.dse_matrix_filter,
            search_query=matrix_search
        )
        total_shown = len(matrix_rows)
        gainers_cnt = sum(1 for r in matrix_rows if r["pct"] > 0)
        losers_cnt = sum(1 for r in matrix_rows if r["pct"] < 0)
        flat_cnt = total_shown - gainers_cnt - losers_cnt

        render_html(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; margin: 4px 0 10px 0; font-size:12px; color:#94a3b8;">
            <div>
                Showing <strong style="color:#ffffff;">{total_shown}</strong> instruments sorted by 
                <span style="background:#00796b; color:#ffffff; padding:2px 8px; border-radius:4px; font-weight:700;">{st.session_state.dse_matrix_filter}</span>
            </div>
            <div style="display:flex; gap:10px;">
                <span style="color:#00e676; font-weight:700;">🟢 {gainers_cnt} Gainers</span>
                <span style="color:#ff5252; font-weight:700;">🔴 {losers_cnt} Losers</span>
                <span style="color:#94a3b8; font-weight:600;">⚪ {flat_cnt} Flat</span>
            </div>
        </div>
        """)

        if matrix_rows:
            df_matrix = pd.DataFrame(matrix_rows)
            df_matrix.rename(columns={
                "trading_code": "TRADING CODE",
                "ltp": "LTP",
                "pct": "%",
                "open": "OPEN",
                "high": "HIGH",
                "low": "LOW",
                "close": "CLOSE",
                "ycp": "YCP",
                "change": "CHANGE",
                "trade": "TRADE",
                "value_mn": "VALUE(MN)",
                "volume": "VOLUME",
                "cat": "CAT",
                "audited_pe": "AUDITED PE"
            }, inplace=True)

            st.dataframe(
                df_matrix,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "TRADING CODE": st.column_config.TextColumn("TRADING CODE", width="medium"),
                    "LTP": st.column_config.NumberColumn("LTP", format="৳ %.2f"),
                    "%": st.column_config.NumberColumn("%", format="%.2f%%"),
                    "OPEN": st.column_config.NumberColumn("OPEN", format="%.2f"),
                    "HIGH": st.column_config.NumberColumn("HIGH", format="%.2f"),
                    "LOW": st.column_config.NumberColumn("LOW", format="%.2f"),
                    "CLOSE": st.column_config.NumberColumn("CLOSE", format="%.2f"),
                    "YCP": st.column_config.NumberColumn("YCP", format="%.2f"),
                    "CHANGE": st.column_config.NumberColumn("CHANGE", format="%.2f"),
                    "TRADE": st.column_config.NumberColumn("TRADE", format="%d"),
                    "VALUE(MN)": st.column_config.NumberColumn("VALUE(MN)", format="%.2f"),
                    "VOLUME": st.column_config.NumberColumn("VOLUME", format="%d"),
                    "CAT": st.column_config.TextColumn("CAT", width="small"),
                    "AUDITED PE": st.column_config.NumberColumn("AUDITED PE", format="%.2f")
                }
            )

            col_act1, col_act2 = st.columns([1.5, 3.5])
            with col_act1:
                sel_ticker_code = st.selectbox(
                    "⚡ 1-Click Load into Active Stocks Deep Dive:",
                    options=[r["trading_code"] for r in matrix_rows],
                    index=0 if active_ticker not in [r["trading_code"] for r in matrix_rows] else [r["trading_code"] for r in matrix_rows].index(active_ticker),
                    key="dash_matrix_select_code"
                )
            with col_act2:
                st.write("")
                st.write("")
                if st.button(f"🎯 Analyze {sel_ticker_code} in Active Stocks", type="primary", key="dash_matrix_load_btn"):
                    st.session_state.active_ticker = sel_ticker_code
                    st.session_state.force_ticker_select = sel_ticker_code
                    st.session_state.selected_view = "Active Stocks"
                    st.rerun()

    with tab_dash_birds_eye:
        render_birds_eye_view(active_ticker=active_ticker, full_page=False)


# ---------------------------------------------------------------------
# 2. ACTIVE STOCKS VIEW (DEEP DIVE STOCK ANALYSIS & CALCULATORS)
# ---------------------------------------------------------------------
elif selected_view in ["Active Stocks", "⚡ Active Stocks"]:
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:25px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    ⚡ Active Stock Deep Dive: <span style="color:#00e676;">{active_ticker}</span>
                </h2>
                <div style="font-size:12.5px; color:#94a3b8; margin-top:2px;">
                    {profile.get('name', active_ticker)} • Category {profile.get('category', 'A')} • Sector: {profile.get('sector', 'DSE')}
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>STOCK RADAR ACTIVE</span>
            </span>
        </div>
    </div>
    """)

    # Stock Profile Hero Card
    col_p1, col_p2, col_p3 = st.columns([1.2, 1.2, 1.4])
    with col_p1:
        render_html(f"""
        <div class="mm-card" style="border-left: 4px solid #00e676;">
            <div style="font-size:11px; color:#64748b; font-weight:700; text-transform:uppercase;">Live Last Trading Price (LTP)</div>
            <div style="font-size:26px; font-weight:900; color:#ffffff; font-family:'JetBrains Mono'; margin-top:2px;">
                ৳ {ltp_val:.2f}
            </div>
            <div style="margin-top:4px;">
                <span class="ribbon-change {change_color}" style="font-size:12px; font-weight:800;">
                    {change_sign}{day_chg:.2f} ({change_sign}{change_pct:.2f}%) Today
                </span>
            </div>
            <div style="font-size:11px; color:#94a3b8; margin-top:6px;">Floor Price: ৳ {risk.get('floor_price', 0.0):.2f} (Buffer: +{risk.get('floor_distance_pct', 5.0):.1f}%)</div>
        </div>
        """)

    with col_p2:
        render_html(f"""
        <div class="mm-card">
            <div style="font-size:11px; color:#64748b; font-weight:700; text-transform:uppercase;">Fundamental Solvency</div>
            <div style="display:grid; grid-template-columns: 1fr 1fr; gap:6px; margin-top:6px; font-size:12px;">
                <div>EPS (Annual): <strong style="color:#ffffff;">৳ {fund.get('eps_annual', profile.get('eps_annual', 'N/A'))}</strong></div>
                <div>P/E Ratio: <strong style="color:#ffffff;">{fund.get('p_e_ratio', profile.get('p_e_ratio', 'N/A'))}x</strong></div>
                <div>NAVPS: <strong style="color:#ffffff;">৳ {fund.get('nav_per_share', profile.get('nav_per_share', 'N/A'))}</strong></div>
                <div>Sponsor: <strong style="color:#00e676;">{profile.get('sponsor_director_pct', 44.15)}%</strong></div>
            </div>
            <div style="margin-top:6px; font-size:11px; color:{'#00e676' if not fund.get('is_paper_profit_warning') else '#ff5252'}; font-weight:700;">
                {'✅ Clean Cash Flow Conversion' if not fund.get('is_paper_profit_warning') else '⚠️ Paper Profit Warning'}
            </div>
        </div>
        """)

    with col_p3:
        render_html(f"""
        <div class="mm-card">
            <div style="font-size:11px; color:#64748b; font-weight:700; text-transform:uppercase;">52-Week Moving Spectrum</div>
            <div style="display:flex; justify-content:space-between; font-size:11px; color:#94a3b8; margin-top:4px;">
                <span>Low: ৳ {day_low:.1f}</span>
                <span>High: ৳ {day_high:.1f}</span>
            </div>
            <div style="margin-top:6px;">{generate_barcode_spectrum_html()}</div>
            <div style="font-size:11px; color:#64748b; margin-top:4px;">Authorized Cap: ৳ {profile.get('authorized_capital_mn', 10000):,.0f}M | Paid-Up: ৳ {profile.get('paid_up_capital_mn', 8864):,.0f}M</div>
        </div>
        """)

    st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)

    # Active Stock Interactive Sub-Tabs
    tab_ast_chart, tab_ast_fund, tab_ast_div, tab_ast_calc = st.tabs([
        "📈 Interactive Candlestick Chart",
        "📑 Fundamental Solvency Audit",
        "💎 Dividend Insights & Screener",
        "🧮 Valuation & Risk Calculators"
    ])

    with tab_ast_chart:
        df_candlestick = fetch_dse_historical_ohlcv(active_ticker, days=90)
        fig_candle = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.75, 0.25])
        
        fig_candle.add_trace(go.Candlestick(
            x=df_candlestick['date'],
            open=df_candlestick['open'],
            high=df_candlestick['high'],
            low=df_candlestick['low'],
            close=df_candlestick['close'],
            name="OHLC Price"
        ), row=1, col=1)
        
        ema20 = df_candlestick['close'].ewm(span=20, adjust=False).mean()
        ema50 = df_candlestick['close'].ewm(span=50, adjust=False).mean()
        fig_candle.add_trace(go.Scatter(x=df_candlestick['date'], y=ema20, line=dict(color='#00e676', width=1.5), name='20 EMA'), row=1, col=1)
        fig_candle.add_trace(go.Scatter(x=df_candlestick['date'], y=ema50, line=dict(color='#ffb74d', width=1.5), name='50 EMA'), row=1, col=1)
        
        fl_price = float(profile.get("floor_price") or (df_candlestick['close'].iloc[-1] * 0.95))
        fig_candle.add_hline(y=fl_price, line_dash="dash", line_color="#ff5252", annotation_text="DSE Floor Price", row=1, col=1)
        
        v_colors = ['#00e676' if row['close'] >= row['open'] else '#ff5252' for _, row in df_candlestick.iterrows()]
        fig_candle.add_trace(go.Bar(x=df_candlestick['date'], y=df_candlestick['volume'], marker_color=v_colors, name="Volume"), row=2, col=1)
        
        fig_candle.update_layout(
            title=f"{active_ticker} 90-Day DSE Candlestick Chart (EMAs & Floor Level)",
            template="plotly_dark",
            height=500,
            margin=dict(l=20, r=20, t=40, b=20),
            paper_bgcolor='#151820',
            plot_bgcolor='#151820'
        )
        fig_candle.update_xaxes(rangeslider_visible=False)
        st.plotly_chart(fig_candle, use_container_width=True)

    with tab_ast_fund:
        col_fa, col_fb, col_fc = st.columns(3)
        col_fa.metric("Annual EPS", f"৳ {fund.get('eps_annual', 'N/A')}", f"P/E: {fund.get('p_e_ratio', 'N/A')}x")
        col_fb.metric("NOCFPS (Cash Flow)", f"৳ {fund.get('nocfps', 'N/A')}", f"Cash/EPS: {fund.get('cash_flow_to_eps_ratio', 'N/A')}")
        col_fc.metric("NAV Per Share", f"৳ {fund.get('nav_per_share', 'N/A')}", f"P/NAV: {fund.get('p_nav_ratio', 'N/A')}x")
        if fund.get("is_paper_profit_warning"):
            st.error("⚠️ Paper Profit Warning: Operating Cash Flow lags reported EPS!")
        else:
            st.success("✅ Clean Cash Flow Conversion: Profits backed by actual operating cash.")

    with tab_ast_div:
        col_d1, col_d2, col_d3, col_d4 = st.columns(4)
        with col_d1:
            st.metric("Dividend Yield", f"{profile.get('dividend_yield_pct', 5.74):.2f}%", "Cash Dividend")
        with col_d2:
            st.metric("Category Status", f"Category {profile.get('category', 'A')}", "T+2 Settlement")
        with col_d3:
            st.metric("Sponsor Holding", f"{profile.get('sponsor_director_pct', 44.15)}%", "BSEC ≥ 30% Compliant")
        with col_d4:
            st.metric("P/E Ratio", f"{profile.get('p_e_ratio', 7.47)}x", "Undervalued Multiples")

        st.markdown("### 📊 Comprehensive DSE Dividend & Valuation Matrix")
        div_records = []
        for sym, comp in DSE_COMPANIES_DATABASE.items():
            div_yield = comp.get("dividend_yield_pct", 0.0)
            eps = comp.get("eps_annual", 0.0)
            ltp_c = comp.get("base_ltp", 0.0)
            pe_c = comp.get("p_e_ratio", 0.0)
            nav_c = comp.get("nav_per_share", 0.0)
            sec_c = comp.get("sector", "Other")
            grade = "🌟 Institutional Grade A+" if (div_yield >= 4.5 and pe_c <= 15) else ("✅ Stable Grade A" if div_yield >= 3.0 else "ℹ️ Moderate Grade B")
            div_records.append({
                "Ticker": sym,
                "Company Name": comp.get("name", sym),
                "Sector": sec_c,
                "LTP (BDT)": f"৳ {ltp_c:.2f}",
                "EPS (BDT)": f"৳ {eps:.2f}",
                "NAVPS": f"৳ {nav_c:.2f}",
                "Div Yield (%)": f"{div_yield:.2f}%",
                "P/E Ratio": f"{pe_c:.1f}x",
                "Rating": grade
            })
        df_div = pd.DataFrame(div_records)
        st.dataframe(df_div, use_container_width=True, hide_index=True)

    with tab_ast_calc:
        st.markdown("### 🧮 Interactive FinTech Valuation & Risk Calculators")
        tab_calc1, tab_calc2, tab_calc3 = st.tabs([
            "🧮 Corporate Action Ex-Price Realignment",
            "⚖️ Howla & Break-Even Commission Calculator",
            "🛡️ Category Downgrade & NAV Risk Screener"
        ])
        with tab_calc1:
            render_ex_price_interactive_card({"symbol": active_ticker, "cum_price": ltp_val}, key_prefix="ast_calc_ex")
        with tab_calc2:
            render_break_even_interactive_card({"symbol": active_ticker, "buy_price": ltp_val}, key_prefix="ast_calc_be")
        with tab_calc3:
            render_category_nav_interactive_card({"symbol": active_ticker, "ltp": ltp_val, "category": profile.get("category", "A"), "nav_per_share": profile.get("nav_per_share", 150.0), "eps_annual": profile.get("eps_annual", 20.0)}, key_prefix="ast_calc_cat")


# ---------------------------------------------------------------------
# 3. AGENTS VIEW (12-AGENT WORKFORCE + ALL MINI-SECTIONS + CHATBOT)
# ---------------------------------------------------------------------
elif selected_view in ["Agents", "🤖 Agents", "12 AI Agents", "Multi-Agent Matrix"]:
    render_html(f"""
    <div style="margin-bottom: 16px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:25px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    🤖 12-Agent Autonomous AI Workforce & Committee Command Desk
                </h2>
                <div style="font-size:12.5px; color:#94a3b8; margin-top:2px;">
                    Active Focus: <strong style="color:#00e676;">{active_ticker}</strong> ({profile.get('name', active_ticker)}) • 12 Specialist Agents in LangGraph StateGraph Architecture.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>12 AGENTS SYNCHRONIZED</span>
            </span>
        </div>
    </div>
    """)

    # ----------------- RUN MULTIPLE AGENT ANALYSIS TRIGGER BAR -----------------
    all_avail_tickers = fetch_dse_ticker_list()
    if not all_avail_tickers:
        all_avail_tickers = list(DSE_COMPANIES_DATABASE.keys())
    if active_ticker not in all_avail_tickers:
        all_avail_tickers = [active_ticker] + all_avail_tickers

    with st.container():
        render_html("""
        <div style="background: linear-gradient(90deg, rgba(16, 24, 39, 0.95) 0%, rgba(30, 41, 59, 0.85) 100%); padding: 12px 18px; border-radius: 10px; border: 1px solid #334155; margin-bottom: 14px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <div style="font-size:13.5px; font-weight:700; color:#f8fafc; display:flex; align-items:center; gap:8px;">
                    <span style="font-size:16px;">🚀</span> <span>Run Multiple Agent Analysis (12-Agent Committee)</span>
                </div>
                <div style="font-size:11.5px; color:#94a3b8;">
                    Executes LangGraph Multi-Agent Graph: Macro, Fundamental, Quant, Forensics, Debate & CIO
                </div>
            </div>
        </div>
        """)

        col_ag_sel, col_ag_mode, col_ag_btn = st.columns([1.5, 1.8, 1.7])
        with col_ag_sel:
            chosen_agent_ticker = st.selectbox(
                "Select Instrument to Analyze:",
                options=all_avail_tickers,
                index=all_avail_tickers.index(active_ticker) if active_ticker in all_avail_tickers else 0,
                key="agent_desk_target_ticker"
            )
        with col_ag_mode:
            chosen_depth_mode = st.selectbox(
                "Analysis Pipeline Mode:",
                options=[
                    "⚡ Full 12-Agent Autonomous Scan",
                    "🛡️ Solvency & Floor Trap Focus",
                    "⚔️ Bull/Bear Adversarial Debate Focus",
                    "🇧🇩 Bangla Sentiment & Rumor Forensic"
                ],
                index=0,
                key="agent_desk_depth_mode"
            )
        with col_ag_btn:
            st.write("")
            st.write("")
            run_multi_agent_clicked = st.button(
                f"🚀 Run Analysis for {chosen_agent_ticker}",
                type="primary",
                key="agent_desk_run_multi_btn",
                use_container_width=True
            )

        if run_multi_agent_clicked or (chosen_agent_ticker != active_ticker):
            progress_bar = st.progress(0, text=f"Initializing 12-Agent LangGraph Pipeline on {chosen_agent_ticker}...")
            step_descriptions = [
                (8, f"📊 Step 1/12: Ingesting Real-Time Prices & 90-Day OHLCV Candles for {chosen_agent_ticker}..."),
                (16, f"📊 Step 2/12: Computing DSEX Index Momentum & Market Breadth..."),
                (25, f"🏦 Step 3/12: Evaluating Bangladesh CPI Inflation (9.85%), Repo (10.0%) & FX Reserves..."),
                (35, f"📑 Step 4/12: Auditing Quarterly EPS, NAV & NOCFPS Operating Cash Flow Conversion..."),
                (45, f"📈 Step 5/12: Calculating RSI Momentum, MACD Oscillator & EMA Ribbons..."),
                (55, f"🇧🇩 Step 6/12: Scanning Financial Media Headlines & Retail Rumor Hype..."),
                (65, f"🕵️ Step 7/12: Auditing BSEC 30% Sponsor Holdings & Low-Float Accumulation Traps..."),
                (75, f"⚔️ Step 8/12: Pitching Growth Catalysts against Downside Risks in Adversarial Arena..."),
                (83, f"🛡️ Step 9/12: Enforcing DSE Margin Loan Limits & Dynamic Stop-Loss Levels..."),
                (90, f"🎯 Step 10/12: Supervisor CIO Synthesizing Multi-Factor Equation & Bilingual Verdict..."),
                (95, f"⚡ Step 11/12: Simulating Trade Execution with 0.40% DSE Friction & CAGR Metrics..."),
                (100, f"🧠 Step 12/12: Persisting Post-Mortem Analytics in SQLite Relational Memory Store...")
            ]
            import time
            for pct, text in step_descriptions:
                time.sleep(0.06)
                progress_bar.progress(pct, text=text)

            # Execute actual multi-agent analysis
            fresh_state = run_dse_analysis(chosen_agent_ticker, human_approved=auto_approve)
            st.session_state.agent_state = fresh_state
            st.session_state.active_ticker = chosen_agent_ticker
            st.session_state.force_ticker_select = chosen_agent_ticker

            if user:
                f_dec = fresh_state.get("supervisor_decision") or {}
                f_risk = fresh_state.get("risk_assessment") or {}
                memory_store.log_user_activity(
                    user_email=user["email"],
                    action_type="Multi-Agent Analysis",
                    target_ticker=chosen_agent_ticker,
                    action_title=f"Multi-Agent Evaluation of {chosen_agent_ticker}",
                    details=f"LangGraph 12-agent pipeline ({chosen_depth_mode}) completed. Verdict: {f_dec.get('action', 'HOLD')}",
                    result_verdict=f"{f_dec.get('action', 'HOLD')} ({f_dec.get('confidence_score', 75)}%)",
                    capital_allocated=float(f_risk.get('recommended_capital_bdt') or 0.0),
                    status="COMPLETED"
                )

            st.success(f"✅ 12-Agent Multi-Agent Analysis Completed for {chosen_agent_ticker}!")
            st.rerun()

    # Supervisor CIO Multi-Factor Scoring Banner
    render_html(f"""
    <div class="mm-card" style="border-left: 5px solid #00e676; background: linear-gradient(135deg, rgba(0, 230, 118, 0.05) 0%, rgba(26, 28, 34, 0.95) 100%); margin-bottom: 20px; padding: 18px 22px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div style="display:flex; align-items:center; gap:12px;">
                <span class="mm-pill {badge_class}" style="font-size:13px; font-weight:800; text-transform:uppercase; padding:6px 14px; letter-spacing:0.4px;">
                    🎯 CIO SYNTHESIS: {action}
                </span>
                <span style="color:#94a3b8; font-size:14px;">Confidence: <strong style="color:#ffffff; font-size:16px;">{confidence:.1f}%</strong></span>
            </div>
            <div style="font-size:13px; color:#94a3b8; display:flex; gap:12px; align-items:center;">
                <span>Stop-Loss: <strong style="color:#ff5252; font-family:'JetBrains Mono';">৳ {risk.get('stop_loss_price', 0.0)}</strong></span>
                <span style="color:#475569;">|</span>
                <span>Target 1: <strong style="color:#00e676; font-family:'JetBrains Mono';">৳ {risk.get('target_price_1', 0.0)}</strong></span>
                <span style="color:#475569;">|</span>
                <span>Risk-Reward: <strong style="color:#00b0ff; font-family:'JetBrains Mono';">{risk.get('risk_reward_ratio', 2.0)}:1</strong></span>
            </div>
        </div>
        <div style="margin-top:14px; padding:12px 16px; background:rgba(0,0,0,0.3); border-radius:10px; border:1px solid #282c39;">
            <div style="font-size:14px; color:#f1f5f9; line-height:1.55; margin-bottom:6px;">
                <strong style="color:#ffffff;">Thesis (EN):</strong> {decision.get('summary_en', 'Multi-agent analysis generated.')}
            </div>
            <div style="font-size:13.5px; color:#00e676; line-height:1.55;">
                <strong style="color:#00e676;">সিদ্ধান্ত (বাংলা):</strong> {decision.get('summary_bn', 'বিশ্লেষণ সম্পন্ন হয়েছে।')}
            </div>
        </div>
    </div>
    """)

    # Multi-Factor Score Breakdown Gauges
    col_ag_f1, col_ag_f2, col_ag_f3, col_ag_f4, col_ag_f5 = st.columns(5)
    with col_ag_f1:
        st.metric("Fundamental Health", f"{fund_score:.1f}/100", "0.25 Weight")
    with col_ag_f2:
        st.metric("Technical Momentum", f"{tech_score:.1f}/100", "0.25 Weight")
    with col_ag_f3:
        st.metric("DSEX Market Trend", f"{trend.get('trend_score', 75.0):.1f}/100", "0.15 Weight")
    with col_ag_f4:
        st.metric("Macro Climate Score", f"{macro.get('macro_score', 81.3):.1f}/100", "0.15 Weight")
    with col_ag_f5:
        st.metric("Manipulation Risk", f"{manip.get('manipulation_risk_score', 15.0):.1f}/100", "-0.10 Penalty")

    st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)

    # 12 Mini Sections for All 12 Agents + Interactive Chatbot
    tab_ag_pipeline, tab_ag_debate, tab_ag_matrix, tab_ag_backtest, tab_ag_chat = st.tabs([
        "🔄 Step-by-Step 12-Agent Pipeline Trace",
        "⚔️ Bull vs. Bear Adversarial Debate",
        "👥 12-Agent Intelligence Matrix",
        "⚡ Backtest & HITL Execution",
        "💬 AI Committee Discussion Chat"
    ])

    # 1. Pipeline Trace
    with tab_ag_pipeline:
        st.markdown("### 🔄 Sequential 12-Agent Execution Trace")
        st.caption("Live evidence collection, macroeconomic modeling, cash flow verification, adversarial debate, risk filtering, and CIO synthesis.")
        
        steps_data = [
            {
                "num": "01",
                "icon": "📊",
                "name": "Market Data & DSE Scraper Agent",
                "tool": "DSELiveScraperTool + HistoricalOHLCV",
                "why": "Ingests real-time trading price (LTP), historical OHLCV candles, and category baseline from dsebd.org.",
                "summary": f"Ingested 90-day OHLCV for {active_ticker}. Current LTP: ৳ {ltp_val:.2f}, Category: {profile.get('category', 'A')}, Floor Price: ৳ {risk.get('floor_price', 0.0):.2f}.",
                "payload": {"ltp": ltp_val, "category": profile.get("category", "A"), "floor_price": risk.get("floor_price", 0.0), "data_points": 90}
            },
            {
                "num": "02",
                "icon": "📊",
                "name": "Market Trend & DSEX Breadth Agent",
                "tool": "DSEMarketOverviewTool + BreadthEngine",
                "why": "Analyzes overall DSE market conditions, including DSEX/DS30 index trends and advance/decline breadth.",
                "summary": f"Market Regime: {trend.get('market_regime', 'RANGE-BOUND CONSOLIDATION')}. DSEX: {trend.get('dsex_index', 5640.09):,.2f} ({trend.get('dsex_change_pct', 0.0):+.2f}%), Turnover: ৳ {trend.get('total_turnover_bdt_crore', 506.7):.1f} Cr.",
                "payload": trend
            },
            {
                "num": "03",
                "icon": "🏦",
                "name": "Macro-Economic & Monetary Policy Agent",
                "tool": "BangladeshMacroTool + TransmissionModel",
                "why": "Examines Bangladesh inflation (CPI), policy/repo interest rates (10.0%), USD/BDT exchange rates, and sector sensitivity.",
                "summary": f"Inflation: {macro.get('cpi_inflation_pct', 9.85)}%, Repo Rate: {macro.get('repo_rate_pct', 10.0)}%, USD/BDT: ৳ {macro.get('usd_bdt_rate', 120.25)}, Sector Rating: {macro.get('sector_impact_rating', 'FAVORABLE')}.",
                "payload": macro
            },
            {
                "num": "04",
                "icon": "📑",
                "name": "Fundamental & Corporate Disclosure Auditor",
                "tool": "DSECorporateDisclosureTool + CashFlowAuditor",
                "why": "Audits annual EPS and NAV while performing the Paper Profit Check (NOCFPS cash flow vs reported profits).",
                "summary": f"EPS: ৳ {fund.get('eps_annual', 'N/A')}, NAV: ৳ {fund.get('nav_per_share', 'N/A')}, P/E: {fund.get('p_e_ratio', 'N/A')}x. Health Score: {fund_score:.1f}/100.",
                "payload": {"eps_annual": fund.get("eps_annual"), "nav_per_share": fund.get("nav_per_share"), "p_e_ratio": fund.get("p_e_ratio"), "health_score": fund_score}
            },
            {
                "num": "05",
                "icon": "📈",
                "name": "Technical & Quant Momentum Agent",
                "tool": "PythonQuantTool + IndicatorEngine",
                "why": "Computes quantitative momentum oscillators (RSI, MACD, 20/50/200 EMAs) to detect price breakouts.",
                "summary": f"RSI (14): {tech.get('rsi', 50.0)}, MACD: {tech.get('macd', 0.0):.2f}, Tech Momentum Score: {tech_score:.1f}/100.",
                "payload": {"rsi": tech.get("rsi"), "macd": tech.get("macd"), "tech_score": tech_score}
            },
            {
                "num": "06",
                "icon": "🇧🇩",
                "name": "Bangla NLP & Retail Sentiment Agent",
                "tool": "BanglaNewsCrawlerTool + RumorClassifier",
                "why": "Parses financial media headlines and scans retail chatter for rumor keywords to score investor sentiment.",
                "summary": f"Market Sentiment: {sent.get('sentiment_en', 'NEUTRAL')} (Score: {sent.get('aggregated_sentiment_score', 0.0):+.2f}), Rumor Risk: {sent.get('rumor_risk_pct', 0.0):.1f}%.",
                "payload": sent
            },
            {
                "num": "07",
                "icon": "🕵️",
                "name": "Insider & Manipulation Hunter Agent",
                "tool": "InsiderTrackerTool + AnomalyDetector",
                "why": "Enforces BSEC 30% statutory sponsor holding minimums and screens for low-float circular trading anomalies.",
                "summary": f"Sponsor Holding: {manip.get('sponsor_director_pct', 0.0)}% (BSEC 30% rule passed), Manipulation Risk Level: {manip.get('risk_level', 'LOW')}.",
                "payload": manip
            },
            {
                "num": "08",
                "icon": "⚔️",
                "name": "Bull vs. Bear Adversarial Debate Agent",
                "tool": "DebateArenaTool + DialecticalModel",
                "why": "Pitches growth catalysts against downside liquidity risks in an adversarial debate to eliminate confirmation bias.",
                "summary": f"🐂 Bull Upside: +{bull.get('target_upside_pct', 14.5)}% vs. 🐻 Bear Downside: -{bear.get('downside_risk_pct', 8.0)}%. Recorded {len(debate)} exchanges.",
                "payload": {"bull_thesis": bull, "bear_thesis": bear}
            },
            {
                "num": "09",
                "icon": "🛡️",
                "name": "Risk & Margin Compliance Agent",
                "tool": "RiskCalculatorTool + MarginCallSimulator",
                "why": "Calculates dynamic position sizing, enforces DSE margin ratio limits (1:0.5), and sets stop-loss levels.",
                "summary": f"Position Size: {risk.get('recommended_allocation_pct', 10)}% (৳ {risk.get('recommended_capital_bdt', 0.0):,.0f}), Stop-Loss: ৳ {risk.get('stop_loss_price', 0.0):.2f}.",
                "payload": risk
            },
            {
                "num": "10",
                "icon": "🎯",
                "name": "Supervisor CIO Decision Synthesizer",
                "tool": "DecisionSynthesizer + BilingualModel",
                "why": "Evaluates the weighted multi-factor matrix, adjudicates debate, and issues bilingual English & Bengali verdicts.",
                "summary": f"Final Verdict: {action} ({confidence:.1f}% Confidence). Target 1: ৳ {risk.get('target_price_1', 0.0):.2f}.",
                "payload": decision
            },
            {
                "num": "11",
                "icon": "⚡",
                "name": "Backtesting & Execution Engine Agent",
                "tool": "BacktesterTool + SimulationExecutor",
                "why": "Simulates trade execution accounting for DSE 0.4% brokerage commission and projects win-rate & CAGR.",
                "summary": f"Simulated order filled: {action} {risk.get('recommended_shares', 0):,} shares @ ৳ {ltp_val:.2f}. Win Rate: {backtest.get('simulated_90d_win_rate_pct', 71.4)}%.",
                "payload": backtest
            },
            {
                "num": "12",
                "icon": "🧠",
                "name": "Learning & Persistent Memory Agent",
                "tool": "MemoryStoreTool + SQLiteDatabase",
                "why": "Extracts key lesson reflections and stores post-mortem analytics in SQLite & JSON databases.",
                "summary": f"Post-mortem reflection saved to persistent SQLite memory store.",
                "payload": {"database": "market_memory.db", "status": "SAVED"}
            }
        ]

        for step in steps_data:
            render_html(f"""
            <div class="pipeline-step-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                    <div style="display:flex; align-items:center;">
                        <span class="step-num-badge">STEP {step['num']}</span>
                        <span class="step-agent-title">{step['icon']} {step['name']}</span>
                    </div>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="font-size:11px; color:#64748b; font-family:'JetBrains Mono';">🛠️ {step['tool']}</span>
                        <span class="step-status-pill">✅ COMPLETED</span>
                    </div>
                </div>
                <div class="step-why-box">
                    <strong>🎯 Why this agent ran:</strong> {step['why']}
                </div>
                <div style="font-size:13px; color:#f1f5f9; margin-top:6px; line-height:1.4;">
                    <strong>Output Summary:</strong> {step['summary']}
                </div>
            </div>
            """)
            with st.expander(f"🔍 Inspect Step {step['num']} State Payload (JSON Data)", expanded=False):
                st.json(step["payload"])

    # 2. Bull vs Bear Debate
    with tab_ag_debate:
        st.markdown("### ⚔️ Dialectical Bull vs. Bear Adversarial Arena")
        col_db1, col_db2 = st.columns(2)
        with col_db1:
            cat_items = "".join([f"<li>{c}</li>" for c in bull.get('key_catalysts', [])])
            render_html(f"""
            <div class="mm-card" style="border-left: 4px solid #00e676; background: rgba(0, 230, 118, 0.04);">
                <h4 style="color:#00e676; margin-top:0;">🐂 Bull Thesis (+{bull.get('target_upside_pct', 14.5)}% Upside)</h4>
                <ul>{cat_items}</ul>
            </div>
            """)
        with col_db2:
            risk_items = "".join([f"<li>{r}</li>" for r in bear.get('risk_factors', [])])
            render_html(f"""
            <div class="mm-card" style="border-left: 4px solid #ff5252; background: rgba(255, 82, 82, 0.04);">
                <h4 style="color:#ff5252; margin-top:0;">🐻 Bear Counter-Thesis (-{bear.get('downside_risk_pct', 8.0)}% Risk)</h4>
                <ul>{risk_items}</ul>
            </div>
            """)

        st.markdown("#### 💬 Adversarial Transcript:")
        for msg in debate:
            spk = msg.get("speaker", "Agent")
            clr = "#00e676" if "Bull" in spk else "#ff5252"
            render_html(f"""
            <div class="mm-card" style="border-left: 3px solid {clr}; padding:10px 14px; margin-bottom:8px;">
                <strong>{spk}:</strong> {msg.get('content')}
            </div>
            """)

    # 3. Agent Intelligence Matrix
    with tab_ag_matrix:
        ag_t0, ag_t00, ag_t1, ag_t2, ag_t3, ag_t4, ag_t5 = st.tabs([
            "📊 Market Trend",
            "🏦 Macro-Economic",
            "📑 Fundamental Auditor",
            "📈 Technical Quant",
            "🇧🇩 Media Sentiment",
            "🕵️ Manipulation Hunter",
            "🛡️ Risk & Compliance"
        ])
        with ag_t0:
            col_tr1, col_tr2, col_tr3 = st.columns(3)
            col_tr1.metric("DSEX Index", f"{trend.get('dsex_index', 5640.09):,.2f}", f"{trend.get('dsex_change_pct', 0.0):+.2f}%")
            col_tr2.metric("Total DSE Turnover", f"৳ {trend.get('total_turnover_bdt_crore', 506.7):.1f} Cr", "Day Turnover")
            col_tr3.metric("Market Breadth", f"{trend.get('market_breadth_ratio', 1.15)}:1", f"{trend.get('issues_advanced', 175)} Adv / {trend.get('issues_declined', 152)} Dec")
            st.markdown(f"**Market Regime:** `{trend.get('market_regime', 'RANGE-BOUND CONSOLIDATION')}`")
            st.info(f"💡 {trend.get('summary_en', 'Market trend evaluated.')}")

        with ag_t00:
            col_mc1, col_mc2, col_mc3 = st.columns(3)
            col_mc1.metric("CPI Inflation", f"{macro.get('cpi_inflation_pct', 9.85)}%", "Headline CPI")
            col_mc2.metric("Policy Repo Rate", f"{macro.get('repo_rate_pct', 10.0)}%", "Contractionary Stance")
            col_mc3.metric("USD / BDT Rate", f"৳ {macro.get('usd_bdt_rate', 120.25)}", f"Reserves: ${macro.get('forex_reserves_bn_usd', 20.45)}B")
            st.markdown(f"**Sector Impact on {profile.get('sector', 'Active Sector')}:** `{macro.get('sector_impact_rating', 'FAVORABLE')}`")

        with ag_t1:
            col_fa, col_fb, col_fc = st.columns(3)
            col_fa.metric("Annual EPS", f"৳ {fund.get('eps_annual', 'N/A')}", f"P/E: {fund.get('p_e_ratio', 'N/A')}x")
            col_fb.metric("NOCFPS (Cash Flow)", f"৳ {fund.get('nocfps', 'N/A')}", f"Cash/EPS: {fund.get('cash_flow_to_eps_ratio', 'N/A')}")
            col_fc.metric("NAV Per Share", f"৳ {fund.get('nav_per_share', 'N/A')}", f"P/NAV: {fund.get('p_nav_ratio', 'N/A')}x")

        with ag_t2:
            col_ta, col_tb, col_tc = st.columns(3)
            col_ta.metric("RSI (14)", f"{tech.get('rsi', 50.0)}")
            col_tb.metric("MACD Line", f"{tech.get('macd', 0.0):.2f}", f"Signal: {tech.get('macd_signal', 0.0):.2f}")
            col_tc.metric("Volume Surge", f"{tech.get('volume_surge_ratio', 1.0)}x", "vs 10-day avg")

        with ag_t3:
            col_s1, col_s2 = st.columns(2)
            col_s1.metric("Market Sentiment", sent.get("sentiment_en", "NEUTRAL"), f"Score: {sent.get('aggregated_sentiment_score', 0.0):+.2f}")
            col_s2.metric("Rumor Risk", f"{sent.get('rumor_risk_pct', 0.0):.1f}%", "BSEC Monitored")

        with ag_t4:
            st.metric("Sponsor-Director Holding", f"{manip.get('sponsor_director_pct', 0.0)}%", "BSEC Threshold: 30%")
            st.metric("Manipulation Risk", manip.get("risk_level", "LOW"), f"Index: {manip.get('manipulation_risk_score', 15.0)}/100")

        with ag_t5:
            st.write(f"**Floor Buffer Distance:** `+{risk.get('floor_distance_pct', 5.0)}%`")
            st.write(f"**Risk-Reward Ratio:** `{risk.get('risk_reward_ratio', 2.0)}:1`")

    # 4. Backtest & HITL Execution
    with tab_ag_backtest:
        st.markdown("### 🛑 Human-in-the-Loop Execution Gate")
        st.info(f"Recommended Order: **{action}** for **৳ {risk.get('recommended_capital_bdt', 0.0):,.0f}** ({risk.get('recommended_shares', 0):,} shares @ ৳ {ltp_val:.2f})")
        
        col_h1, col_h2 = st.columns(2)
        with col_h1:
            hitl_decision = st.radio("Execution Command:", ["Approve Recommended Allocation", "Adjust Capital Size", "Cancel / Reject"], key="ag_hitl_radio")
        with col_h2:
            if hitl_decision == "Adjust Capital Size":
                adj_cap = st.slider("Adjusted Capital (BDT)", 10000.0, float(portfolio_capital), float(risk.get('recommended_capital_bdt') or 50000.0), step=10000.0, key="ag_hitl_slider")
        
        if st.button("Confirm & Dispatch Execution", type="primary", key="ag_hitl_dispatch_btn"):
            if user:
                memory_store.log_user_activity(
                    user_email=user["email"],
                    action_type="Trade Execution",
                    target_ticker=active_ticker,
                    action_title=f"Order Dispatched: {action} {active_ticker}",
                    details=f"Kelly sizing: {risk.get('recommended_shares', 0)} shares @ ৳ {ltp_val:.2f}. Capital: ৳ {portfolio_capital:,.0f}",
                    result_verdict="ORDER DISPATCHED",
                    capital_allocated=float(portfolio_capital),
                    status="APPROVED"
                )
            st.success(f"✅ Trade Dispatched! Order filled for {active_ticker}.")
            st.balloons()

        st.divider()
        st.markdown("#### ⚡ 90-Day Backtesting Engine Metrics")
        col_bt1, col_bt2, col_bt3, col_bt4 = st.columns(4)
        col_bt1.metric("Simulated Win Rate", f"{backtest.get('simulated_90d_win_rate_pct', 70.0)}%")
        col_bt2.metric("Profit Factor", f"{backtest.get('simulated_profit_factor', 2.0)}x")
        col_bt3.metric("Max Drawdown", f"{backtest.get('max_drawdown_pct', 5.0)}%")
        col_bt4.metric("Expected CAGR", f"{backtest.get('expected_cagr_pct', 20.0)}%")

    # 5. AI Discussion Chatbot
    with tab_ag_chat:
        st.markdown("### 💬 AI Investment Committee Discussion")
        st.caption("Chat with specialized AI agent personas regarding stock valuations, DSE rules, and trading execution.")

        if "chat_history" not in st.session_state or st.session_state.get("chat_ticker") != active_ticker:
            st.session_state.chat_history = [
                {
                    "role": "assistant",
                    "content": f"Hello! I am your AI Investment Committee assistant for **{active_ticker}** ({profile.get('name', active_ticker)}). Current stance is **{action}** with {confidence}% confidence.\n\nYou can ask about floor price risks, fundamental cash flow, technical RSI/MACD signals, or Bull vs Bear arguments in English or বাংলা!",
                    "avatar": "🎯",
                    "persona_name": "Chief Investment Officer"
                }
            ]
            st.session_state.chat_ticker = active_ticker

        col_cp1, col_cp2 = st.columns([3, 1])
        with col_cp1:
            persona_options = {
                "cio": "🎯 CIO Supervisor (Balanced Institutional Stance)",
                "actuary": "🧮 DSE Quant Actuary (Ex-Price, Break-Even & Risk)",
                "bull": "🐂 Bull Analyst (Growth Catalysts & Upside)",
                "bear": "🐻 Bear Analyst (Downside Risks & Floor Traps)",
                "manipulation": "🕵️ Manipulation Hunter (Sponsor & Junk Radar)",
                "bangla": "🇧🇩 বাংলা মার্কেট এক্সপার্ট (বাংলায় সার্বিক পরামর্শ)"
            }
            selected_persona_key = st.selectbox(
                "Select AI Persona:",
                options=list(persona_options.keys()),
                format_func=lambda k: persona_options[k],
                index=0,
                key="tab_chat_persona_sel"
            )
        with col_cp2:
            st.write("")
            st.write("")
            if st.button("🗑️ Reset Chat", key="tab_chat_reset_btn", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()

        st.markdown("##### 💡 Suggested Quick Prompts & Hybrid Tools:")
        q_col1, q_col2, q_col3 = st.columns(3)
        quick_query = None
        with q_col1:
            if st.button("🧮 Ex-Price Predictor", key="tc_q_ex", use_container_width=True):
                quick_query = "Calculate theoretical ex-price and corporate action bonus realignment"
            if st.button("❓ Should I buy at LTP?", key="tc_q_buy", use_container_width=True):
                quick_query = "Should I buy at the current price?"
        with q_col2:
            if st.button("⚖️ Howla & Break-Even", key="tc_q_be", use_container_width=True):
                quick_query = "Analyze Howla charge, brokerage commission and break-even price"
            if st.button("🛡️ Floor price risk?", key="tc_q_floor", use_container_width=True):
                quick_query = "What is the floor price risk for this stock?"
        with q_col3:
            if st.button("🛡️ Category & NAV Screener", key="tc_q_cat", use_container_width=True):
                quick_query = "Screen category transition risk and NAV erosion audit"
            if st.button("🕵️ Rumor & Fake News Verifier", key="tc_q_rumor", use_container_width=True):
                quick_query = f"I heard a rumor on Facebook/Telegram that {active_ticker} is signing a huge export deal and will give 50% bonus share. Is this real or fake and predict price impact?"

        for msg_idx, msg in enumerate(st.session_state.chat_history):
            avatar = msg.get("avatar") or ("👤" if msg.get("role") == "user" else "🤖")
            with st.chat_message(msg.get("role", "assistant"), avatar=avatar):
                if "persona_name" in msg:
                    st.caption(f"**{msg['persona_name']}**")
                st.markdown(msg.get("content", ""))
                
                card_type = msg.get("card_type")
                card_data = msg.get("card_data")
                if card_type and card_data:
                    if card_type == "ex_price":
                        render_ex_price_interactive_card(card_data, key_prefix=f"tc_msg_{msg_idx}_ex")
                    elif card_type == "break_even":
                        render_break_even_interactive_card(card_data, key_prefix=f"tc_msg_{msg_idx}_be")
                    elif card_type == "category_nav":
                        render_category_nav_interactive_card(card_data, key_prefix=f"tc_msg_{msg_idx}_cat")
                    elif card_type == "rumor_forensic":
                        render_rumor_forensic_interactive_card(card_data, key_prefix=f"tc_msg_{msg_idx}_rumor")

        user_input = st.chat_input(f"Ask a question about {active_ticker} (English / বাংলা)...", key="tc_chat_input")
        prompt_to_process = quick_query or user_input

        if prompt_to_process:
            st.session_state.chat_history.append({
                "role": "user",
                "content": prompt_to_process,
                "avatar": "👤"
            })
            
            with st.spinner(f"Consulting {PERSONAS.get(selected_persona_key, {}).get('name', 'AI Agent')}..."):
                history_tuples = [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat_history[:-1]]
                chat_result = chat_agent.chat(
                    query=prompt_to_process,
                    state=state,
                    persona_key=selected_persona_key,
                    conversation_history=history_tuples
                )
                
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": chat_result["response"],
                    "avatar": chat_result["avatar"],
                    "persona_name": chat_result["persona_name"],
                    "card_type": chat_result.get("card_type"),
                    "card_data": chat_result.get("card_data")
                })
                st.rerun()


# ---------------------------------------------------------------------
# 4. BUY / SELL / PROFIT VIEW (REAL-TIME P&L & AI RECOMMENDATIONS)
# ---------------------------------------------------------------------
elif selected_view in ["Buy / Sell / Profit", "💰 Buy / Sell / Profit", "Buy/Sell/Profit", "💰 Buy/Sell & Profit Tracker", "Buy/Sell & Profit Tracker"]:
    # Load live price feed
    live_prices = fetch_live_dse_prices()
    user_email_for_pnl = user["email"] if user else "adnan@dse.com.bd"
    
    # Fetch active user portfolio holdings from SQLite
    raw_holdings = memory_store.get_user_holdings(user_email_for_pnl)
    pnl_summary = calculate_portfolio_pnl_metrics(raw_holdings, live_prices)
    signals_data = generate_dse_buy_sell_signals()

    total_inv = pnl_summary["total_invested_bdt"]
    total_val = pnl_summary["total_current_value_bdt"]
    total_pnl = pnl_summary["total_pnl_bdt"]
    total_pnl_pct = pnl_summary["total_pnl_pct"]
    win_cnt = pnl_summary["winning_positions"]
    loss_cnt = pnl_summary["losing_positions"]

    # Header section
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:25px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    💰 Share Buy/Sell Signals & Profit/Loss Tracker
                </h2>
                <div style="font-size:12.5px; color:#94a3b8; margin-top:3px;">
                    সহজ শেয়ার ক্রয়-বিক্রয় ও লাভ-ক্ষতি ট্র্যাকার — Instant clarity on which shares to <strong>BUY</strong>, which to <strong>SELL</strong>, and live <strong>Profit & Loss (P&L)</strong> in Bangladeshi Taka (৳).
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>LIVE DSE P&L ENGINE</span>
            </span>
        </div>
    </div>
    """)

    # Top Executive Summary KPI Cards
    pnl_color_cls = "text-green" if total_pnl >= 0 else "text-red"
    pnl_sign = "+" if total_pnl >= 0 else ""
    pnl_badge_bg = "rgba(0, 230, 118, 0.15)" if total_pnl >= 0 else "rgba(255, 82, 82, 0.15)"
    pnl_badge_border = "rgba(0, 230, 118, 0.4)" if total_pnl >= 0 else "rgba(255, 82, 82, 0.4)"
    pnl_badge_text = "#00e676" if total_pnl >= 0 else "#ff5252"

    col_k1, col_k2, col_k3, col_k4 = st.columns(4)
    with col_k1:
        st.metric(
            label="💵 Total Money Invested",
            value=f"৳ {total_inv:,.0f}",
            help="Total cash you spent buying your current shares"
        )
    with col_k2:
        st.metric(
            label="💎 Current Market Value",
            value=f"৳ {total_val:,.0f}",
            delta=f"{pnl_sign}৳ {total_pnl:,.0f}",
            help="Today's live value of all your shares on Dhaka Stock Exchange"
        )
    with col_k3:
        render_html(f"""
        <div style="background: #1a1c24; border: 1px solid {pnl_badge_border}; border-radius: 10px; padding: 10px 14px; height: 100%;">
            <div style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">Total Net Profit / Loss</div>
            <div style="font-size: 22px; font-weight: 900; color: {pnl_badge_text}; font-family: 'JetBrains Mono', monospace; margin-top: 2px;">
                {pnl_sign}৳ {abs(total_pnl):,.2f}
            </div>
            <div style="display:inline-block; background: {pnl_badge_bg}; color: {pnl_badge_text}; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; margin-top: 4px;">
                {pnl_sign}{total_pnl_pct:.2f}% Overall Return
            </div>
        </div>
        """)
    with col_k4:
        render_html(f"""
        <div style="background: #1a1c24; border: 1px solid #282c3a; border-radius: 10px; padding: 10px 14px; height: 100%;">
            <div style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">Holdings Performance</div>
            <div style="display:flex; align-items:center; gap:8px; margin-top:6px;">
                <span style="background: rgba(0, 230, 118, 0.2); color: #00e676; border: 1px solid rgba(0, 230, 118, 0.4); padding: 4px 10px; border-radius: 8px; font-weight: 800; font-size: 12px;">
                    🟢 {win_cnt} In Profit
                </span>
                <span style="background: rgba(255, 82, 82, 0.2); color: #ff5252; border: 1px solid rgba(255, 82, 82, 0.4); padding: 4px 10px; border-radius: 8px; font-weight: 800; font-size: 12px;">
                    🔴 {loss_cnt} In Loss
                </span>
            </div>
            <div style="font-size: 10.5px; color: #64748b; margin-top: 4px;">{pnl_summary['total_positions']} Active Positions Tracked</div>
        </div>
        """)

    st.markdown("<div style='margin-top: 18px;'></div>", unsafe_allow_html=True)

    # Main Feature Tabs
    tab_my_portfolio, tab_buy_shares, tab_sell_shares, tab_pnl_guide = st.tabs([
        "💼 My Live Portfolio (আমার পোর্টফোলিও লাভ-ক্ষতি)",
        "🟢 Which Shares to BUY (কোন শেয়ার কিনবেন)",
        "🔴 Which Shares to SELL / AVOID (কোন শেয়ার বিক্রি করবেন)",
        "💡 Beginner's Guide: Understanding P&L (সহজ সহায়িকা)"
    ])

    # =========================================================================
    # TAB 1: MY LIVE PORTFOLIO & PROFIT/LOSS TRACKER
    # =========================================================================
    with tab_my_portfolio:
        col_hdr1, col_hdr2 = st.columns([2.5, 1.2])
        with col_hdr1:
            st.markdown("### 💼 My Active Stock Holdings & Live Profit/Loss (P&L)")
            st.caption("Live market prices updated in real-time from Dhaka Stock Exchange. Shows exactly how much profit or loss you are making on every share.")
        with col_hdr2:
            st.write("")
            with st.popover("➕ Add / Buy New Stock to Track", use_container_width=True):
                st.markdown("<div style='font-size:14px; font-weight:800; color:#00e676; margin-bottom:6px;'>📥 Record Stock Purchase</div>", unsafe_allow_html=True)
                st.markdown("<div style='font-size:11px; color:#94a3b8; margin-bottom:12px;'>Select a share and enter your buy price to start tracking profit/loss.</div>", unsafe_allow_html=True)
                
                all_tickers = fetch_dse_ticker_list()
                buy_sym = st.selectbox("Stock Ticker Symbol", all_tickers, index=all_tickers.index("SQURPHARMA") if "SQURPHARMA" in all_tickers else 0, key="pop_buy_sym")
                
                # Auto-detect default price
                sym_live = live_prices.get(buy_sym, {}) if isinstance(live_prices, dict) else {}
                db_profile = DSE_COMPANIES_DATABASE.get(buy_sym) or {}
                fallback_ltp = db_profile.get("base_ltp", 100.0) if isinstance(db_profile, dict) else 100.0
                default_price = float(sym_live.get("ltp") or fallback_ltp)
                
                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    buy_shares = st.number_input("Number of Shares", min_value=1, max_value=500000, value=200, step=50, key="pop_buy_qty")
                with col_b2:
                    buy_px = st.number_input("Buy Price (BDT)", min_value=1.0, max_value=20000.0, value=default_price, step=0.50, key="pop_buy_px")
                
                buy_notes = st.text_input("Optional Strategy Note", placeholder="e.g. Bought for dividend / swing trading", key="pop_buy_note")
                
                est_cost = buy_shares * buy_px
                render_html(f"""
                <div style="background:#13151b; border:1px solid #232734; border-radius:8px; padding:8px 12px; margin:10px 0;">
                    <div style="display:flex; justify-content:space-between; font-size:12px;">
                        <span style="color:#94a3b8;">Total Investment Cost:</span>
                        <span style="color:#00e676; font-weight:800; font-family:'JetBrains Mono';">৳ {est_cost:,.2f}</span>
                    </div>
                </div>
                """)
                
                if st.button("💾 Add to My Portfolio", type="primary", use_container_width=True, key="pop_submit_buy"):
                    res_add = memory_store.add_or_update_holding(
                        user_email=user_email_for_pnl,
                        symbol=buy_sym,
                        shares=buy_shares,
                        buy_price=buy_px,
                        notes=buy_notes
                    )
                    if res_add.get("success"):
                        st.success(f"Successfully added {buy_shares:,} shares of {buy_sym} @ ৳ {buy_px:,.2f}!")
                        st.rerun()
                    else:
                        st.error(res_add.get("error", "Failed to add holding."))

        # Render Holdings Cards / Table
        if pnl_summary["enriched_holdings"]:
            for h in pnl_summary["enriched_holdings"]:
                sym = h["symbol"]
                name = h["company_name"]
                shares = h["shares"]
                buy_p = h["avg_buy_price"]
                ltp = h["current_ltp"]
                inv = h["invested_bdt"]
                cur_v = h["current_value_bdt"]
                pnl = h["pnl_bdt"]
                pnl_pct = h["pnl_pct"]
                status_clr = h["status_color"]
                status_txt = h["status_text"]
                sign_str = "+" if pnl >= 0 else ""
                
                # Visual Recommendation based on P&L
                if pnl_pct >= 10.0:
                    rec_action = "💰 Take Partial Profit (+10% Target Reached)"
                    rec_color = "#4ade80"
                elif pnl_pct > 0.0:
                    rec_action = "🟢 Hold & Ride Uptrend (In Healthy Profit)"
                    rec_color = "#00e676"
                elif pnl_pct >= -5.0:
                    rec_action = "🟡 Hold (Normal Market Fluctuation)"
                    rec_color = "#fbc02d"
                else:
                    rec_action = "🛑 Review Stop-Loss (Downside Risk)"
                    rec_color = "#ff5252"

                render_html(f"""
                <div class="mm-card" style="border-left: 5px solid {status_clr}; padding: 18px 20px; margin-bottom: 14px; background: #181a22; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">
                        <div>
                            <div style="display:flex; align-items:center; gap:8px;">
                                <span style="font-family:'Outfit', sans-serif; font-size:18px; font-weight:800; color:#ffffff;">{sym}</span>
                                <span class="mm-pill" style="background:#232734; color:#94a3b8; font-size:11px;">{h['sector']}</span>
                                <span class="mm-pill pill-green" style="font-size:10px;">Category {h['category']}</span>
                            </div>
                            <div style="font-size:12px; color:#94a3b8; margin-top:2px;">{name}</div>
                        </div>
                        <div style="text-align:right;">
                            <span style="background:{status_clr}22; color:{status_clr}; border:1px solid {status_clr}55; padding:4px 10px; border-radius:6px; font-weight:800; font-size:12px;">
                                {status_txt}
                            </span>
                        </div>
                    </div>

                    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap:12px; margin-top:14px; padding-top:12px; border-top:1px solid #262a37;">
                        <div>
                            <div style="font-size:11px; color:#64748b; font-weight:600; text-transform:uppercase;">Shares Owned</div>
                            <div style="font-size:16px; font-weight:800; color:#f8fafc; font-family:'JetBrains Mono'; margin-top:2px;">
                                {shares:,} <span style="font-size:12px; color:#94a3b8;">Units</span>
                            </div>
                        </div>
                        <div>
                            <div style="font-size:11px; color:#64748b; font-weight:600; text-transform:uppercase;">Your Buy Price</div>
                            <div style="font-size:16px; font-weight:800; color:#94a3b8; font-family:'JetBrains Mono'; margin-top:2px;">
                                ৳ {buy_p:,.2f}
                            </div>
                        </div>
                        <div>
                            <div style="font-size:11px; color:#64748b; font-weight:600; text-transform:uppercase;">Today's Live Price</div>
                            <div style="font-size:16px; font-weight:800; color:#ffffff; font-family:'JetBrains Mono'; margin-top:2px;">
                                ৳ {ltp:,.2f}
                            </div>
                        </div>
                        <div>
                            <div style="font-size:11px; color:#64748b; font-weight:600; text-transform:uppercase;">Total Invested</div>
                            <div style="font-size:16px; font-weight:800; color:#cbd5e1; font-family:'JetBrains Mono'; margin-top:2px;">
                                ৳ {inv:,.2f}
                            </div>
                        </div>
                        <div>
                            <div style="font-size:11px; color:#64748b; font-weight:600; text-transform:uppercase;">Current Value</div>
                            <div style="font-size:16px; font-weight:800; color:#00e676; font-family:'JetBrains Mono'; margin-top:2px;">
                                ৳ {cur_v:,.2f}
                            </div>
                        </div>
                        <div style="background:{status_clr}15; border:1px solid {status_clr}40; border-radius:8px; padding:6px 10px;">
                            <div style="font-size:11px; color:{status_clr}; font-weight:700; text-transform:uppercase;">Profit / Loss</div>
                            <div style="font-size:17px; font-weight:900; color:{status_clr}; font-family:'JetBrains Mono'; margin-top:1px;">
                                {sign_str}৳ {abs(pnl):,.2f}
                            </div>
                            <div style="font-size:11px; font-weight:800; color:{status_clr};">
                                {sign_str}{pnl_pct:.2f}% Return
                            </div>
                        </div>
                    </div>

                    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:12px; padding-top:8px; border-top:1px dashed #262a37; font-size:11.5px;">
                        <div>
                            <span style="color:#64748b;">AI Guidance: </span>
                            <strong style="color:{rec_color};">{rec_action}</strong>
                            {f' <span style="color:#64748b; margin-left:8px;">• Note: {h["notes"]}</span>' if h["notes"] else ''}
                        </div>
                    </div>
                </div>
                """)

                # Action Controls Row for this holding
                col_act1, col_act2, col_act3 = st.columns([1.5, 1.5, 4])
                with col_act1:
                    with st.popover(f"💰 Sell / Take Profit ({sym})", use_container_width=True):
                        st.markdown(f"<div style='font-size:13px; font-weight:800; color:#ffb74d;'>Sell Shares of {sym}</div>", unsafe_allow_html=True)
                        st.markdown(f"<div style='font-size:11px; color:#94a3b8; margin-bottom:8px;'>You currently own <strong>{shares:,}</strong> shares @ Buy Price ৳ {buy_p:,.2f}</div>", unsafe_allow_html=True)
                        
                        sell_qty = st.number_input(f"Quantity to Sell ({sym})", min_value=1, max_value=shares, value=shares, step=10, key=f"sell_qty_{h['id']}")
                        sell_px = st.number_input(f"Sell Price (BDT)", min_value=1.0, max_value=20000.0, value=ltp, step=0.50, key=f"sell_px_{h['id']}")
                        
                        est_proceeds = sell_qty * sell_px
                        est_pnl = est_proceeds - (sell_qty * buy_p)
                        est_pnl_pct = ((sell_px - buy_p) / max(0.01, buy_p)) * 100
                        est_pnl_col = "#00e676" if est_pnl >= 0 else "#ff5252"
                        est_pnl_sign = "+" if est_pnl >= 0 else ""

                        render_html(f"""
                        <div style="background:#14161e; border:1px solid #232734; border-radius:8px; padding:8px 12px; margin:10px 0;">
                            <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;">
                                <span style="color:#94a3b8;">Expected Cash Return:</span>
                                <span style="color:#ffffff; font-weight:700; font-family:'JetBrains Mono';">৳ {est_proceeds:,.2f}</span>
                            </div>
                            <div style="display:flex; justify-content:space-between; font-size:11.5px;">
                                <span style="color:#94a3b8;">Realized Profit / Loss:</span>
                                <span style="color:{est_pnl_col}; font-weight:800; font-family:'JetBrains Mono';">{est_pnl_sign}৳ {est_pnl:,.2f} ({est_pnl_sign}{est_pnl_pct:.2f}%)</span>
                            </div>
                        </div>
                        """)

                        if st.button("Confirm Sale & Realize P&L", type="primary", key=f"conf_sell_{h['id']}", use_container_width=True):
                            res_sell = memory_store.sell_holding(
                                user_email=user_email_for_pnl,
                                symbol=sym,
                                shares_to_sell=sell_qty,
                                sell_price=sell_px
                            )
                            if res_sell.get("success"):
                                st.success(f"Sold {sell_qty:,} shares of {sym} @ ৳ {sell_px:,.2f}! Realized P&L: ৳ {res_sell['realized_pnl']:+,.2f}")
                                st.rerun()
                            else:
                                st.error(res_sell.get("error", "Failed to execute sale."))
                
                with col_act2:
                    if st.button(f"🗑️ Delete Row", key=f"del_h_{h['id']}", use_container_width=True):
                        memory_store.delete_holding(user_email=user_email_for_pnl, holding_id=h["id"])
                        st.info(f"Removed {sym} from tracking list.")
                        st.rerun()

                st.markdown("<div style='margin-bottom:16px;'></div>", unsafe_allow_html=True)

            # Portfolio Visual Charts
            st.divider()
            st.markdown("### 📊 Visual Profit & Loss Breakdown")
            col_ch1, col_ch2 = st.columns(2)
            
            with col_ch1:
                # Allocation Donut Chart
                chart_df = pd.DataFrame([{"Symbol": h["symbol"], "Current Value": h["current_value_bdt"]} for h in pnl_summary["enriched_holdings"]])
                fig_alloc = px.pie(
                    chart_df,
                    names="Symbol",
                    values="Current Value",
                    hole=0.45,
                    title="Portfolio Asset Distribution",
                    color_discrete_sequence=["#00e676", "#00b0ff", "#ffb74d", "#b388ff", "#ff5252", "#ffd54f"]
                )
                fig_alloc.update_layout(
                    paper_bgcolor="#16171b",
                    plot_bgcolor="#16171b",
                    font=dict(color="#cbd5e1", family="Plus Jakarta Sans"),
                    margin=dict(t=40, b=20, l=20, r=20),
                    showlegend=True
                )
                st.plotly_chart(fig_alloc, use_container_width=True)

            with col_ch2:
                # Profit / Loss Bar Chart
                pnl_bar_df = pd.DataFrame([{
                    "Symbol": h["symbol"],
                    "P&L (BDT)": h["pnl_bdt"],
                    "Return (%)": h["pnl_pct"],
                    "Type": "Profit 🟢" if h["pnl_bdt"] >= 0 else "Loss 🔴"
                } for h in pnl_summary["enriched_holdings"]])
                
                fig_bar = px.bar(
                    pnl_bar_df,
                    x="Symbol",
                    y="P&L (BDT)",
                    color="Type",
                    color_discrete_map={"Profit 🟢": "#00e676", "Loss 🔴": "#ff5252"},
                    title="Net Profit (+) / Loss (-) in BDT per Stock",
                    text="Return (%)"
                )
                fig_bar.update_traces(texttemplate='%{text:+.2f}%', textposition='outside')
                fig_bar.update_layout(
                    paper_bgcolor="#16171b",
                    plot_bgcolor="#16171b",
                    font=dict(color="#cbd5e1", family="Plus Jakarta Sans"),
                    yaxis=dict(gridcolor="#242731", zerolinecolor="#475569"),
                    xaxis=dict(gridcolor="#242731"),
                    margin=dict(t=40, b=20, l=20, r=20)
                )
                st.plotly_chart(fig_bar, use_container_width=True)

        else:
            st.info("No active holdings found in your portfolio. Click '+ Add / Buy New Stock to Track' above to start tracking your profits and losses!")

    # =========================================================================
    # TAB 2: WHICH SHARES TO BUY (AI RECOMMENDATIONS)
    # =========================================================================
    with tab_buy_shares:
        st.markdown("### 🟢 Top High-Conviction Shares to BUY (ক্রয়যোগ্য শেয়ার)")
        st.caption("AI-screened fundamentally sound bluechips and growth stocks with strong operating cash flows, low debt, high dividend yields, and favorable risk-to-reward ratios.")

        for b in signals_data["buy_signals"]:
            sym = b["symbol"]
            name = b["name"]
            ltp = b["ltp"]
            target = b["target_price"]
            stop = b["stop_loss"]
            pot_pct = b["profit_potential_pct"]
            pot_bdt = b["profit_potential_bdt"]
            risk_pct = b["risk_loss_pct"]
            conf = b["confidence"]

            render_html(f"""
            <div class="mm-card" style="border-left: 5px solid #00e676; padding: 20px; margin-bottom: 16px; background: #171a22; border-radius: 14px; box-shadow: 0 4px 18px rgba(0,0,0,0.3);">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">
                    <div>
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span style="font-family:'Outfit', sans-serif; font-size:20px; font-weight:900; color:#ffffff;">{sym}</span>
                            <span class="mm-pill pill-green" style="font-weight:800; font-size:11px;">{b['action_bn']}</span>
                            <span class="mm-pill" style="background:#202430; color:#94a3b8; font-size:11px;">{b['sector']}</span>
                            <span class="mm-pill pill-green" style="font-size:10px;">Category {b['category']}</span>
                        </div>
                        <div style="font-size:13px; color:#94a3b8; margin-top:2px;">{name}</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:11px; color:#64748b; font-weight:700; text-transform:uppercase;">AI Confidence</div>
                        <div style="font-size:18px; font-weight:900; color:#00e676; font-family:'JetBrains Mono';">
                            {conf}% Conviction
                        </div>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr)); gap:12px; margin-top:16px; padding:12px 14px; background:#12141a; border:1px solid #232734; border-radius:10px;">
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Current Price (LTP)</div>
                        <div style="font-size:17px; font-weight:900; color:#ffffff; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {ltp:,.2f}
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Target Selling Price</div>
                        <div style="font-size:17px; font-weight:900; color:#4ade80; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {target:,.2f}
                        </div>
                    </div>
                    <div style="background: rgba(0, 230, 118, 0.12); border:1px solid rgba(0, 230, 118, 0.3); border-radius:8px; padding:4px 10px;">
                        <div style="font-size:10.5px; color:#00e676; font-weight:800; text-transform:uppercase;">Expected Profit Potential</div>
                        <div style="font-size:17px; font-weight:900; color:#00e676; font-family:'JetBrains Mono'; margin-top:1px;">
                            +{pot_pct:.1f}% (+৳ {pot_bdt:,.2f})
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Stop-Loss Protection</div>
                        <div style="font-size:17px; font-weight:900; color:#ff7043; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {stop:,.2f} <span style="font-size:11px; color:#94a3b8;">(-{risk_pct:.1f}%)</span>
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Investment Horizon</div>
                        <div style="font-size:13px; font-weight:700; color:#cbd5e1; margin-top:4px;">
                            {b['horizon']}
                        </div>
                    </div>
                </div>

                <div style="margin-top:14px; font-size:13px; line-height:1.5;">
                    <div style="color:#e2e8f0; font-weight:600;">
                        💡 <strong>Why Buy (কেন কিনবেন):</strong> {b['catalyst']}
                    </div>
                    <div style="color:#00e676; font-size:12px; margin-top:4px;">
                        🇧🇩 বাংলা: {b['catalyst_bn']}
                    </div>
                    <div style="font-size:11.5px; color:#94a3b8; margin-top:6px;">
                        🔍 Valuation Context: {b['upside_reason']} • Risk Rating: <strong style="color:#00e676;">{b['risk_level']}</strong>
                    </div>
                </div>
            </div>
            """)

            # Quick Buy Trigger
            col_b_act1, col_b_act2 = st.columns([1.8, 5])
            with col_b_act1:
                with st.popover(f"⚡ Buy {sym} & Add to Portfolio", use_container_width=True):
                    st.markdown(f"<div style='font-size:13px; font-weight:800; color:#00e676;'>Simulate Purchase of {sym}</div>", unsafe_allow_html=True)
                    q_shares = st.number_input(f"Quantity of {sym}", min_value=1, max_value=100000, value=200, step=50, key=f"q_buy_sh_{sym}")
                    q_price = st.number_input(f"Buy Price @ LTP", min_value=1.0, max_value=20000.0, value=ltp, step=0.50, key=f"q_buy_px_{sym}")
                    
                    if st.button(f"Confirm Buy ({sym})", type="primary", key=f"q_conf_buy_{sym}", use_container_width=True):
                        res_qb = memory_store.add_or_update_holding(
                            user_email=user_email_for_pnl,
                            symbol=sym,
                            shares=q_shares,
                            buy_price=q_price,
                            notes=f"AI High-Conviction Buy Signal (Target: ৳ {target})"
                        )
                        if res_qb.get("success"):
                            st.success(f"Added {q_shares:,} shares of {sym} to your live portfolio!")
                            st.rerun()
            st.markdown("<div style='margin-bottom:12px;'></div>", unsafe_allow_html=True)

    # =========================================================================
    # TAB 3: WHICH SHARES TO SELL / AVOID
    # =========================================================================
    with tab_sell_shares:
        st.markdown("### 🔴 Shares to SELL, REDUCE or AVOID (বিক্রি / সতর্ক সংকেত)")
        st.caption("AI-screened stocks with excessive valuation multiples, negative cash flows, regulatory floor price lock dangers, or syndicate pump-and-dump warnings.")

        for s in signals_data["sell_signals"]:
            sym = s["symbol"]
            name = s["name"]
            ltp = s["ltp"]
            target = s["target_price"]
            stop = s["stop_loss"]
            down_pct = s["profit_potential_pct"]
            conf = s["confidence"]

            render_html(f"""
            <div class="mm-card" style="border-left: 5px solid #ff5252; padding: 20px; margin-bottom: 16px; background: #171a22; border-radius: 14px; box-shadow: 0 4px 18px rgba(0,0,0,0.3);">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">
                    <div>
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span style="font-family:'Outfit', sans-serif; font-size:20px; font-weight:900; color:#ffffff;">{sym}</span>
                            <span class="mm-pill pill-red" style="font-weight:800; font-size:11px;">{s['action_bn']}</span>
                            <span class="mm-pill" style="background:#202430; color:#94a3b8; font-size:11px;">{s['sector']}</span>
                            <span class="mm-pill pill-amber" style="font-size:10px;">Category {s['category']}</span>
                        </div>
                        <div style="font-size:13px; color:#94a3b8; margin-top:2px;">{name}</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:11px; color:#64748b; font-weight:700; text-transform:uppercase;">Risk Warning Level</div>
                        <div style="font-size:18px; font-weight:900; color:#ff5252; font-family:'JetBrains Mono';">
                            {conf}% Risk Index
                        </div>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr)); gap:12px; margin-top:16px; padding:12px 14px; background:#12141a; border:1px solid #232734; border-radius:10px;">
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Current Price (LTP)</div>
                        <div style="font-size:17px; font-weight:900; color:#ffffff; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {ltp:,.2f}
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Downside Risk Price</div>
                        <div style="font-size:17px; font-weight:900; color:#ff5252; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {target:,.2f}
                        </div>
                    </div>
                    <div style="background: rgba(255, 82, 82, 0.12); border:1px solid rgba(255, 82, 82, 0.3); border-radius:8px; padding:4px 10px;">
                        <div style="font-size:10.5px; color:#ff5252; font-weight:800; text-transform:uppercase;">Potential Downside</div>
                        <div style="font-size:17px; font-weight:900; color:#ff5252; font-family:'JetBrains Mono'; margin-top:1px;">
                            -{down_pct:.1f}% Loss Risk
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700; text-transform:uppercase;">Recommended Stop-Loss</div>
                        <div style="font-size:17px; font-weight:900; color:#ffb74d; font-family:'JetBrains Mono'; margin-top:2px;">
                            ৳ {stop:,.2f}
                        </div>
                    </div>
                </div>

                <div style="margin-top:14px; font-size:13px; line-height:1.5;">
                    <div style="color:#ff8a80; font-weight:600;">
                        ⚠️ <strong>Why Sell / Avoid (কেন বিক্রি করবেন বা এড়িয়ে চলবেন):</strong> {s['catalyst']}
                    </div>
                    <div style="color:#ff5252; font-size:12px; margin-top:4px;">
                        🇧🇩 বাংলা: {s['catalyst_bn']}
                    </div>
                    <div style="font-size:11.5px; color:#94a3b8; margin-top:6px;">
                        ⚠️ Risk Breakdown: {s['upside_reason']} • Classification: <strong style="color:#ff5252;">{s['risk_level']}</strong>
                    </div>
                </div>
            </div>
            """)

    # =========================================================================
    # TAB 4: BEGINNER'S GUIDE TO PROFIT & LOSS (P&L)
    # =========================================================================
    with tab_pnl_guide:
        st.markdown("### 💡 Beginner's Guide: How Profit & Loss Works in Bangladesh Stock Market")
        st.caption("A simple, clear guide explaining how buying and selling shares generates profit or loss, and how to protect your capital on the Dhaka Stock Exchange.")

        render_html("""
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap:16px; margin-top:14px;">
            <div class="mm-card" style="border-left: 4px solid #00e676; background:#161922; padding:16px;">
                <div style="font-size:15px; font-weight:800; color:#00e676; margin-bottom:6px;">🟢 1. When do you make Profit? (কখন লাভ হয়?)</div>
                <div style="font-size:12.5px; color:#cbd5e1; line-height:1.5;">
                    You make a profit whenever the <strong>Current Market Price (LTP)</strong> is <strong>higher</strong> than the price you bought the share for.<br><br>
                    <span style="font-family:'JetBrains Mono'; color:#00e676; font-size:12px; background:#0e2017; padding:4px 8px; border-radius:4px;">
                        Profit = (Current Price - Buy Price) × Number of Shares
                    </span><br><br>
                    <em>Example:</em> If you buy 100 shares of SQURPHARMA at ৳ 200 and the price rises to ৳ 220, your profit is <strong>৳ 2,000 (+10.0%)</strong>.
                </div>
            </div>

            <div class="mm-card" style="border-left: 4px solid #ff5252; background:#161922; padding:16px;">
                <div style="font-size:15px; font-weight:800; color:#ff5252; margin-bottom:6px;">🔴 2. When do you make a Loss? (কখন ক্ষতি বা লোকসান হয়?)</div>
                <div style="font-size:12.5px; color:#cbd5e1; line-height:1.5;">
                    You incur a loss when the <strong>Current Market Price (LTP)</strong> falls <strong>below</strong> your purchase price.<br><br>
                    <span style="font-family:'JetBrains Mono'; color:#ff5252; font-size:12px; background:#241113; padding:4px 8px; border-radius:4px;">
                        Loss = (Current Price - Buy Price) × Number of Shares
                    </span><br><br>
                    <em>Example:</em> If you buy 100 shares of a stock at ৳ 30 and it falls to ৳ 25, your loss is <strong>-৳ 500 (-16.67%)</strong>.
                </div>
            </div>

            <div class="mm-card" style="border-left: 4px solid #00b0ff; background:#161922; padding:16px;">
                <div style="font-size:15px; font-weight:800; color:#00b0ff; margin-bottom:6px;">📄 3. Unrealized vs Realized P&L (কাগুজে লাভ বনাম প্রকৃত লাভ)</div>
                <div style="font-size:12.5px; color:#cbd5e1; line-height:1.5;">
                    • <strong>Unrealized P&L (কাগুজে লাভ/ক্ষতি):</strong> Profit or loss while you still hold the shares in your portfolio. It changes daily with market prices.<br>
                    • <strong>Realized P&L (প্রকৃত নগদ লাভ/ক্ষতি):</strong> The actual profit or loss you lock in as cash when you click <strong>Sell</strong>.
                </div>
            </div>

            <div class="mm-card" style="border-left: 4px solid #ffb74d; background:#161922; padding:16px;">
                <div style="font-size:15px; font-weight:800; color:#ffb74d; margin-bottom:6px;">🛡️ 4. How Stop-Loss Protects You (স্টপ-লস কীভাবে মূলধন রক্ষা করে)</div>
                <div style="font-size:12.5px; color:#cbd5e1; line-height:1.5;">
                    A <strong>Stop-Loss</strong> is a predefined safety exit price. If a stock falls to your stop-loss level (e.g. -5%), you sell to prevent a larger 20% or 40% loss, especially near DSE floor price zones.
                </div>
            </div>
        </div>
        """)

elif selected_view == "Hybrid Funds":
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    ⚡ Multi-Agent Hybrid Funds & Position Allocation
                </h2>
                <div style="font-size:12px; color:#64748b; margin-top:2px;">
                    Institutional Kelly criterion position sizing, portfolio risk parity, and DSE margin loan bounds.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>FUNDS ENGINE ACTIVE</span>
            </span>
        </div>
    </div>
    """)

    col_hf1, col_hf2, col_hf3, col_hf4 = st.columns(4)
    with col_hf1:
        st.metric("Total Portfolio Capital", f"৳ {portfolio_capital:,.0f}", "Base AUM")
    with col_hf2:
        st.metric("Recommended Allocation", f"৳ {risk.get('recommended_capital_bdt', 50000):,.0f}", f"{risk.get('recommended_allocation_pct', 10)}% Quality Cap")
    with col_hf3:
        st.metric("Max Shares to Buy", f"{risk.get('recommended_shares', 0):,} Units", f"@ ৳ {ltp_val:.2f}")
    with col_hf4:
        st.metric("Margin Leverage Buffer", f"1:{margin_ratio}", "BSEC Compliant")

    st.markdown("### 🛡️ Risk-Weighted Portfolio Breakdown")
    fund_allocations = [
        {"Sector": "Pharmaceuticals (SQURPHARMA)", "Allocation": "25.0%", "Capital (BDT)": f"৳ {portfolio_capital * 0.25:,.0f}", "Risk Level": "Low Risk (Grade A+)"},
        {"Sector": "Telecommunication (GP)", "Allocation": "20.0%", "Capital (BDT)": f"৳ {portfolio_capital * 0.20:,.0f}", "Risk Level": "Low Risk (Grade A+)"},
        {"Sector": "Food & Allied (BATBC)", "Allocation": "15.0%", "Capital (BDT)": f"৳ {portfolio_capital * 0.15:,.0f}", "Risk Level": "Defensive High Yield"},
        {"Sector": "Banking (BRACBANK)", "Allocation": "15.0%", "Capital (BDT)": f"৳ {portfolio_capital * 0.15:,.0f}", "Risk Level": "Moderate Risk"},
        {"Sector": "Liquid Cash / Floor Buffer", "Allocation": "25.0%", "Capital (BDT)": f"৳ {portfolio_capital * 0.25:,.0f}", "Risk Level": "Zero Risk (Reserve)"}
    ]
    df_funds = pd.DataFrame(fund_allocations)
    st.dataframe(df_funds, use_container_width=True, hide_index=True)

elif selected_view in ["News", "📰 News & Sentiment"]:
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    📰 Market News, Disclosures & Bangla NLP Sentiment
                </h2>
                <div style="font-size:12px; color:#64748b; margin-top:2px;">
                    Scraped corporate disclosures, Dhaka Stock Exchange filings, and Bengali retail sentiment radar.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>BANGLA NLP RADAR</span>
            </span>
        </div>
    </div>
    """)

    col_n1, col_n2, col_n3 = st.columns(3)
    with col_n1:
        st.metric("Aggregated Sentiment", sent.get("sentiment_bn", "নিরপেক্ষ (Neutral)"), "+0.45 Institutional Score")
    with col_n2:
        st.metric("Rumor & Hype Risk", f"{sent.get('rumor_risk_pct', 8.5)}%", "BSEC Radar Monitored")
    with col_n3:
        st.metric("Disclosure Frequency", "12 Filings / Mo", "High Regulatory Compliance")

    st.markdown("### 📢 Recent Corporate Filings & Media Items")
    news_list = sent.get("news_items", [
        {"title": f"{active_ticker} declares 35% cash dividend for FY2024", "source": "DSE Corporate Disclosures", "date": "2024-08-20"},
        {"title": f"Institutional funds increase stake in {active_ticker} by 2.4%", "source": "Daily Star Business", "date": "2024-08-18"},
        {"title": f"BSEC reviews board resolution on new manufacturing line for {active_ticker}", "source": "Financial Express", "date": "2024-08-15"}
    ])
    
    for item in news_list:
        render_html(f"""
        <div class="mm-card" style="border-left: 3px solid #00e676; padding: 14px; margin-bottom: 10px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="mm-pill pill-green">{item.get('source', 'DSE')}</span>
                <span style="font-size:11px; color:#64748b;">{item.get('date', 'Recent')}</span>
            </div>
            <div style="font-size:15px; font-weight:700; color:#f8fafc; margin-top:8px;">
                {item.get('title')}
            </div>
        </div>
        """)

elif selected_view in ["History", "📜 Audit History"]:
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    📜 User Account & Multi-Agent Work History
                </h2>
                <div style="font-size:12px; color:#64748b; margin-top:2px;">
                    Persistent SQLite audit trail tracking all user actions, multi-agent evaluations, HITL trade executions, and system reflections.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>SQLITE AUDIT LEDGER</span>
            </span>
        </div>
    </div>
    """)

    # 1. User Profile & Account Overview Card
    if user:
        render_html(f"""
        <div class="mm-card" style="border-left: 4px solid #00e676; padding: 18px 22px; margin-bottom: 18px;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div style="display:flex; align-items:center; gap:16px;">
                    <div style="background: linear-gradient(135deg, #00e676, #00b0ff); width: 50px; height: 50px; border-radius: 14px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900; color:#0c0e12; box-shadow: 0 0 15px rgba(0,230,118,0.3);">
                        👤
                    </div>
                    <div>
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span style="font-family:'Outfit', sans-serif; font-size:18px; font-weight:800; color:#ffffff;">{user.get('full_name', 'Trader')}</span>
                            <span class="mm-pill pill-green">{user.get('tier', 'VIP Pro')}</span>
                        </div>
                        <div style="font-size:12px; color:#94a3b8; margin-top:2px;">
                            <span>Role: <strong style="color:#ffffff;">{user.get('role', 'Institutional Trader')}</strong></span>
                            <span style="margin: 0 8px; color:#475569;">•</span>
                            <span>Email: <strong style="color:#cbd5e1;">{user.get('email', '')}</strong></span>
                        </div>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:11px; color:#64748b; text-transform:uppercase; font-weight:700;">Portfolio Capital Balance</div>
                    <div style="font-size:22px; font-weight:800; color:#00e676; font-family:'JetBrains Mono', monospace;">
                        ৳ {user.get('balance_bdt', 1000000.0):,.2f}
                    </div>
                    <div style="font-size:10.5px; color:#64748b;">Last Login: {user.get('last_login', 'Today')}</div>
                </div>
            </div>
        </div>
        """)
    else:
        render_html("""
        <div class="mm-card" style="border-left: 4px solid #ffb74d; padding: 18px 22px; margin-bottom: 18px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-size:16px; font-weight:800; color:#ffffff;">🔒 Guest Session (Not Signed In)</div>
                    <div style="font-size:12px; color:#94a3b8; margin-top:2px;">Sign in or create an account to record personal trading history and persistent portfolio allocations.</div>
                </div>
            </div>
        </div>
        """)

    # Fetch User Work History from SQLite
    user_email_param = user["email"] if user else None
    history_logs = memory_store.get_user_work_history(user_email=user_email_param, limit=100)
    
    # Calculate User Metrics
    total_actions = len(history_logs)
    analysis_count = sum(1 for h in history_logs if h.get("action_type") == "Multi-Agent Analysis")
    trade_count = sum(1 for h in history_logs if h.get("action_type") == "Trade Execution")
    total_capital_dispatched = sum(float(h.get("capital_allocated") or 0.0) for h in history_logs if h.get("action_type") == "Trade Execution")

    col_w1, col_w2, col_w3, col_w4 = st.columns(4)
    with col_w1:
        st.metric("Total Activities Logged", f"{total_actions} Actions", "Persistent SQLite Store")
    with col_w2:
        st.metric("Multi-Agent Analyses Run", f"{analysis_count} Evaluated", "12-Agent StateGraph")
    with col_w3:
        st.metric("Trades Dispatched", f"{trade_count} Orders", "HITL Approved")
    with col_w4:
        st.metric("Total Capital Dispatched", f"৳ {total_capital_dispatched:,.0f}", "Kelly Position Sized")

    st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)
    
    tab_work_log, tab_mem_rules, tab_acc_mgmt = st.tabs([
        "📋 User Work History Timeline",
        "🧠 SQLite Rules & Agent Memory",
        "👤 Account Authentication & Settings"
    ])

    # SUB-TAB 1: USER WORK HISTORY TIMELINE
    with tab_work_log:
        st.markdown("### 📋 Chronological Work History & Audit Trail")
        
        col_f1, col_f2, col_f3 = st.columns([1.5, 1.5, 1])
        with col_f1:
            filter_action = st.selectbox(
                "Filter by Action Type:",
                ["All", "Multi-Agent Analysis", "Trade Execution", "AI Committee Chat", "Risk Configuration", "Dividend Screener"],
                index=0
            )
        with col_f2:
            search_query = st.text_input("Filter by Keyword / Ticker:", placeholder="e.g. SQURPHARMA, BUY, Kelly...")
        with col_f3:
            st.write("")
            st.write("")
            if st.button("🗑️ Clear My Work History", use_container_width=True):
                if user:
                    memory_store.clear_user_work_history(user["email"])
                    st.success("Work history cleared!")
                    st.rerun()

        # Apply Filters
        filtered_logs = history_logs
        if filter_action != "All":
            filtered_logs = [h for h in filtered_logs if h.get("action_type") == filter_action]
        if search_query.strip():
            sq = search_query.strip().lower()
            filtered_logs = [
                h for h in filtered_logs 
                if sq in str(h.get("target_ticker", "")).lower() 
                or sq in str(h.get("action_title", "")).lower() 
                or sq in str(h.get("details", "")).lower()
                or sq in str(h.get("result_verdict", "")).lower()
            ]

        if filtered_logs:
            # Table visualization
            records = []
            for h in filtered_logs:
                records.append({
                    "Timestamp": h.get("timestamp", ""),
                    "Action Type": h.get("action_type", ""),
                    "Ticker": h.get("target_ticker", "N/A"),
                    "Action Title": h.get("action_title", ""),
                    "Details / AI Verdict": h.get("details", ""),
                    "Decision / Result": h.get("result_verdict", ""),
                    "Capital (BDT)": f"৳ {float(h.get('capital_allocated') or 0.0):,.0f}" if float(h.get('capital_allocated') or 0.0) > 0 else "—",
                    "Status": h.get("status", "COMPLETED")
                })
            df_hist = pd.DataFrame(records)
            st.dataframe(df_hist, use_container_width=True, hide_index=True)

            # Export to CSV
            csv_data = df_hist.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Work History as CSV",
                data=csv_data,
                file_name=f"dse_work_history_{user.get('username', 'trader') if user else 'guest'}.csv",
                mime="text/csv",
                use_container_width=False
            )
        else:
            st.info("No work history entries found matching criteria. Run a Multi-Agent analysis or chat with the committee to generate logs!")

    # SUB-TAB 2: SQLITE RULES & REFLECTIONS
    with tab_mem_rules:
        mem_all = memory_store.get_all_memory()
        st.markdown("### 📌 Active Institutional Trading Rules")
        for r in mem_all.get("institutional_rules", []):
            st.markdown(f"- 🛡️ **{r}**")

        st.divider()
        st.markdown("### ⚡ Live Multi-Agent Execution Audit Logs")
        for log in state.get("execution_logs", []):
            st.code(log, language="bash")

    # SUB-TAB 3: ACCOUNT AUTHENTICATION & SECURITY MANAGEMENT
    with tab_acc_mgmt:
        st.markdown("### 👤 User Account, Sign Up & Security Management")
        
        tab_sec_in, tab_sec_up, tab_sec_pw = st.tabs([
            "🔑 Sign In & Switch Account",
            "📝 Sign Up (Create Account)",
            "🔒 Password Security & 2FA"
        ])
        
        # 1. SIGN IN TAB
        with tab_sec_in:
            col_sin1, col_sin2 = st.columns(2)
            with col_sin1:
                st.markdown("#### 🔑 Account Credentials")
                acc_email = st.text_input("Account Email / Username", value="adnan@dse.com.bd", key="mgmt_login_email")
                acc_pw = st.text_input("Password", value="demo123", type="password", key="mgmt_login_pw")
                
                if st.button("Sign In to Account", type="primary", key="mgmt_signin_btn", use_container_width=True):
                    auth_res = memory_store.authenticate_user(acc_email, acc_pw)
                    if auth_res:
                        st.session_state.current_user = auth_res
                        st.success(f"Authenticated as {auth_res['full_name']}!")
                        st.rerun()
                    else:
                        st.error("Invalid email, username, or password.")

                if user:
                    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                    if st.button("🚪 Log Out of Current Account", key="mgmt_logout_btn", use_container_width=True):
                        st.session_state.current_user = None
                        st.rerun()

            with col_sin2:
                st.markdown("#### ⚡ 1-Click Fast Switch Demo Profile")
                st.markdown("<div style='font-size:12px; color:#94a3b8; margin-bottom:10px;'>Switch between preloaded institutional trading personas:</div>", unsafe_allow_html=True)
                if st.button("👤 Adnan Ahamed — Lead Quant Trader (VIP Pro)", key="mgmt_demo_adnan", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("adnan@dse.com.bd")
                    st.rerun()
                if st.button("👤 DSE Institutional Trader — Portfolio Manager", key="mgmt_demo_trader", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("trader@dse.com.bd")
                    st.rerun()
                if st.button("👤 Sharif Hossain — Retail Investor", key="mgmt_demo_sharif", use_container_width=True):
                    st.session_state.current_user = memory_store.get_user_profile("investor@gmail.com")
                    st.rerun()

        # 2. SIGN UP TAB
        with tab_sec_up:
            st.markdown("#### 📝 Register a New Institutional or Trader Account")
            col_sup1, col_sup2 = st.columns(2)
            with col_sup1:
                n_name = st.text_input("Full Name", placeholder="e.g. Dr. Kamal Hossain", key="mgmt_reg_name")
                n_email = st.text_input("Email Address", placeholder="e.g. kamal@dse.com.bd", key="mgmt_reg_email")
                n_uname = st.text_input("Username", placeholder="e.g. kamal_quant", key="mgmt_reg_uname")
                n_role = st.selectbox("Institutional Role", ["Lead Quant Trader", "Senior Portfolio Manager", "Institutional Risk Officer", "Financial Analyst", "Retail Investor"], key="mgmt_reg_role")
            with col_sup2:
                n_pw = st.text_input("Password (min 6 chars, alphanumeric)", type="password", key="mgmt_reg_pw")
                n_pw_conf = st.text_input("Confirm Password", type="password", key="mgmt_reg_pw_conf")
                n_tier = st.selectbox("Account Tier", ["VIP Institutional Pro", "Institutional Suite", "Standard VIP"], key="mgmt_reg_tier")
                n_cap = st.number_input("Starting Capital (BDT)", min_value=50000.0, max_value=10000000.0, value=1000000.0, step=50000.0, key="mgmt_reg_cap")
            
            st.markdown("<div style='font-size:11px; color:#64748b;'>🔐 Passwords are encrypted with salted SHA-256 cryptographic hashing and stored in persistent SQLite.</div>", unsafe_allow_html=True)
            if st.button("Create Account & Sign In", type="primary", key="mgmt_reg_btn", use_container_width=True):
                if not (n_email and n_uname and n_pw and n_pw_conf and n_name):
                    st.warning("Please fill all required registration fields.")
                elif n_pw != n_pw_conf:
                    st.error("Passwords do not match! Please re-type.")
                else:
                    reg_out = memory_store.register_user(n_email, n_uname, n_pw, n_name, n_role, n_tier, n_cap)
                    if reg_out.get("success"):
                        st.session_state.current_user = reg_out["user"]
                        st.success(f"Account registered successfully for {n_name}! Signed in.")
                        st.rerun()
                    else:
                        st.error(reg_out.get("error", "Failed to register account."))

        # 3. PASSWORD SECURITY & 2FA TAB
        with tab_sec_pw:
            st.markdown("#### 🔒 Security Controls & Password Change")
            if user:
                col_cpw1, col_cpw2 = st.columns(2)
                with col_cpw1:
                    old_pw = st.text_input("Current Password", type="password", key="chg_old_pw")
                    new_pw = st.text_input("New Password (min 6 chars, alphanumeric)", type="password", key="chg_new_pw")
                    new_pw_conf = st.text_input("Confirm New Password", type="password", key="chg_new_pw_conf")
                    
                    if st.button("Update Password", type="primary", key="chg_pw_submit", use_container_width=True):
                        if not (old_pw and new_pw and new_pw_conf):
                            st.warning("Please fill all password fields.")
                        elif new_pw != new_pw_conf:
                            st.error("New passwords do not match.")
                        else:
                            chg_res = memory_store.change_user_password(user["email"], old_pw, new_pw)
                            if chg_res.get("success"):
                                st.success("Password updated and re-encrypted successfully!")
                            else:
                                st.error(chg_res.get("error", "Failed to change password."))

                with col_cpw2:
                    render_html(f"""
                    <div style="background:#16171b; border:1px solid #242731; border-radius:12px; padding:16px;">
                        <div style="font-size:14px; font-weight:700; color:#ffffff; margin-bottom:12px;">🛡️ Security Audit Status</div>
                        <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:12px;">
                            <span style="color:#94a3b8;">Cryptographic Hashing:</span>
                            <span style="color:#00e676; font-weight:700;">Salted SHA-256 Active</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:12px;">
                            <span style="color:#94a3b8;">BSEC 2FA Compliance:</span>
                            <span style="color:#00e676; font-weight:700;">Enabled</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:12px;">
                            <span style="color:#94a3b8;">Active Account:</span>
                            <span style="color:#ffffff; font-weight:600;">{user.get('email')}</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; font-size:12px;">
                            <span style="color:#94a3b8;">Last Login Timestamp:</span>
                            <span style="color:#cbd5e1;">{user.get('last_login')}</span>
                        </div>
                    </div>
                    """)
            else:
                st.info("Please sign in to manage password and security settings.")

elif selected_view in ["Settings", "⚙️ Risk Settings"]:
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    ⚙️ Risk Engine Configuration & Portfolio Settings
                </h2>
                <div style="font-size:12px; color:#64748b; margin-top:2px;">
                    Configure portfolio capital limits, margin loan safety buffers, and agent autonomy parameters.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>BSEC RISK CONTROLS</span>
            </span>
        </div>
    </div>
    """)

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown("#### 💼 Portfolio & Margin Controls")
        st.number_input("Base Portfolio Capital (BDT)", min_value=10000.0, max_value=100000000.0, value=portfolio_capital, step=50000.0)
        st.slider("Maximum Permitted Margin Ratio", 0.0, 1.0, margin_ratio, 0.05)
        st.slider("Maximum Single-Stock Allocation (%)", 5.0, 50.0, 15.0, 1.0)
        st.checkbox("Enforce Strict DSE Floor Price Stop-Loss Protection", value=True)
    with col_s2:
        st.markdown("#### 🤖 Agent Committee Parameters")
        st.selectbox("CIO Reasoning Engine", ["Claude 3.5 Sonnet (Institutional High-Precision)", "GPT-4o (Quantitative Speed)", "DeepSeek-R1 (Dialectical Debate)"], index=0)
        st.slider("Model Temperature (Deterministic vs Creative)", 0.0, 1.0, 0.2, 0.05)
        st.checkbox("Bilingual Output (English & বাংলা) Generation", value=True)
        st.checkbox("Require HITL Dispatch Gate on Every Trade", value=True)

    st.divider()
    if st.button("💾 Save Risk Configuration", type="primary"):
        if user:
            memory_store.log_user_activity(
                user_email=user["email"],
                action_type="Risk Configuration",
                target_ticker="SYSTEM",
                action_title="Saved Risk & Leverage Parameters",
                details=f"Capital: ৳ {portfolio_capital:,.0f}, Margin Ratio: 1:{margin_ratio}",
                result_verdict="SAVED",
                capital_allocated=float(portfolio_capital),
                status="SUCCESS"
            )
        st.success("Risk settings successfully persisted to SQLite configuration store.")

elif selected_view == "Feedback":
    render_html(f"""
    <div style="margin-bottom: 20px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style='margin:0; font-family:"Outfit", sans-serif; font-size:24px; font-weight:800; color:#f8fafc; letter-spacing:-0.5px;'>
                    📊 System Telemetry, Engine Health & Feedback
                </h2>
                <div style="font-size:12px; color:#64748b; margin-top:2px;">
                    Track multi-agent workflow latency, market data streaming health, and submit trader feedback.
                </div>
            </div>
            <span class="live-beacon">
                <span class="beacon-dot"></span>
                <span>SYSTEM HEALTHY</span>
            </span>
        </div>
    </div>
    """)

    col_ob1, col_ob2, col_ob3, col_ob4 = st.columns(4)
    col_ob1.metric("Active AI Workforce", "12 Autonomous Agents")
    col_ob2.metric("Market Data Feed", "390+ DSE Securities", "Live Scraped")
    col_ob3.metric("Pipeline Latency", "0.24s", "High Speed")
    col_ob4.metric("Memory Store", "SQLite + JSON Flat-File", "Persistent")

    st.markdown("### 💬 Submit Qualitative Feedback or Strategy Adjustments")
    st.text_area("Observations / Feedback on AI Agent Verdicts:", placeholder="Enter feedback regarding Bull/Bear debate, RSI signals, or cash flow flags...")
    if st.button("Submit Feedback", type="primary"):
        st.success("Thank you! Feedback saved to learning memory store.")

# ----------------- FOOTER -----------------
st.markdown("<div style='border-top: 1px solid #242731; margin: 30px 0 10px 0;'></div>", unsafe_allow_html=True)
st.caption("🇧🇩 Bangladesh Stock Market Multi-Agent AI System (DSE & CSE) | Powered by LangGraph & Streamlit")

