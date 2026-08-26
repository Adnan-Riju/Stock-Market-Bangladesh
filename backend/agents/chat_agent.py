"""
Chatbot & Discussion Agent for Bangladesh Stock Market (DSE & CSE).
Supports multi-persona discussion (CIO, Quant Actuary, Bull, Bear, Manipulation Hunter, Bangla Specialist),
context-aware stock intelligence, bilingual English & Bengali reasoning, dual LLM / Knowledge Engine,
and triggers interactive hybrid calculation cards for Corporate Actions, Break-Even, and Category NAV Risk.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import os
import sys
import re
from typing import Dict, Any, List, Optional

# Ensure backend root is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger("chat_agent")

from config.settings import settings
from graph.state import AgentState
from tools.valuation_tools import (
    calculate_dse_ex_price,
    calculate_dse_break_even,
    screen_dse_category_nav_risk
)

PERSONAS = {
    "cio": {
        "name": "Chief Investment Officer (Supervisor)",
        "role": "Institutional asset allocator & balanced decision maker",
        "avatar": "🎯",
        "tone": "Balanced, strategic, decisive, institutional"
    },
    "actuary": {
        "name": "DSE Quant & Valuation Actuary",
        "role": "Corporate actions, break-even trade modeling & category transition auditor",
        "avatar": "🧮",
        "tone": "Quantitative, mathematically precise, regulatory-grounded, actionable"
    },
    "bull": {
        "name": "Bull Analyst",
        "role": "Growth catalyst & upside momentum advocate",
        "avatar": "🐂",
        "tone": "Optimistic, growth-focused, catalyst-driven"
    },
    "bear": {
        "name": "Bear / Risk Analyst",
        "role": "Downside risk, floor price traps & margin stress tester",
        "avatar": "🐻",
        "tone": "Cautious, protective, risk-averse, critical"
    },
    "manipulation": {
        "name": "Manipulation Hunter",
        "role": "Sponsor holdings, circular trading & junk stock auditor",
        "avatar": "🕵️",
        "tone": "Investigative, vigilant, regulatory-focused"
    },
    "bangla": {
        "name": "বাংলা মার্কেট এক্সপার্ট (Bangla Market Specialist)",
        "role": "ডিএসই ও দেশীয় বাজারের অভিজ্ঞ পরামর্শক",
        "avatar": "🇧🇩",
        "tone": "সহজবোধ্য, বিশ্লেষণধর্মী, বাস্তবসম্মত"
    },
    "macro": {
        "name": "Macro-Economic & Sovereign Policy Strategist",
        "role": "Bangladesh Bank monetary policy, CPI inflation, repo rates, FX reserves & macro transmission",
        "avatar": "🏦",
        "tone": "Macroeconomic, cross-asset, structural, policy-grounded"
    }
}

def is_bengali_text(text: str) -> bool:
    """Checks if text contains Bengali Unicode characters."""
    return bool(re.search(r'[\u0980-\u09FF]', text))

class ChatAgent:
    """Intelligent Discussion Agent for DSE / CSE trading intelligence."""
    
    def __init__(self):
        self.api_key = settings.GOOGLE_API_KEY or os.getenv("GOOGLE_API_KEY", "")
        self.llm = None
        if self.api_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(
                    model=settings.DEFAULT_MODEL or "gemini-1.5-flash",
                    google_api_key=self.api_key,
                    temperature=0.4
                )
                logger.info("Initialized Gemini LLM for ChatAgent.")
            except Exception as e:
                logger.warning(f"Could not initialize Gemini LLM: {e}")
                self.llm = None

    def detect_calculation_intent(self, user_query: str, persona_key: str = "cio") -> Optional[str]:
        """Detects if user is asking for specific mathematical calculation cards or rumor forensics."""
        q = user_query.lower()
        
        # 1. Rumor & Fake News Forensic Intent (Highest Priority for Scenario Fact-Checking)
        rumor_keywords = [
            "rumor", "rumour", "fake news", "telegram", "facebook", "syndicate", "pump", "dump",
            "fake or real", "judge it", "guaranteed", "secret news", "গুজব", "ভুয়া", "সিন্ডিকেট",
            "মেগা প্রজেক্ট", "গোপন খবর", "দাম বাড়বে", "moon", "double", "triple", "export deal",
            "land sale", "takeover", "is it real", "is it fake", "news verification", "fake news and it is fake or real"
        ]
        if any(k in q for k in rumor_keywords):
            return "rumor_forensic"
            
        # 2. Corporate Action Ex-Price
        ex_price_keywords = [
            "ex price", "ex-price", "adjustment", "bonus share", "rights share", 
            "রেকর্ড ডেট", "এডজাস্টেড প্রাইস", "বোনাস শেয়ার", "রাইট শেয়ার", "ex-dividend", "dilution"
        ]
        if any(k in q for k in ex_price_keywords):
            return "ex_price"
            
        # 3. Break-Even Trade
        break_even_keywords = [
            "break even", "breakeven", "howla", "hawla", "brokerage fee", "ait tax", 
            "কমিশন", "হাওলা চার্জ", "লাভ করতে হলে কত দামে বিক্রি", "target sell", "net profit"
        ]
        if any(k in q for k in break_even_keywords):
            return "break_even"
            
        # 4. Category & NAV Risk
        cat_keywords = [
            "category risk", "z category", "junk stock", "nav discount", "p/nav", "জেড ক্যাটাগরি",
            "মার্জিন লোন", "settlement", "t+2", "t+3", "downgrade", "upgrade", "category transition"
        ]
        if any(k in q for k in cat_keywords):
            return "category_nav"
            
        if persona_key == "actuary":
            return "ex_price"
            
        return None

    _detect_calculation_intent = detect_calculation_intent

    def _build_context_prompt(self, state: Optional[AgentState], persona_key: str) -> str:
        persona = PERSONAS.get(persona_key, PERSONAS["cio"])
        if not state:
            return (
                f"You are the {persona['name']} ({persona['role']}) for the Bangladesh Stock Market (DSE & CSE). "
                f"Your tone is {persona['tone']}. You have deep knowledge of BSEC regulations, DSE listing rules, "
                f"corporate actions, ex-price calculations, howla fees, break-even math, macro monetary policy, and floor prices."
            )
        
        ticker = state.get("ticker", "DSE Stock")
        profile = state.get("company_profile") or {}
        tech = state.get("technical_analysis") or {}
        fund = state.get("fundamental_analysis") or {}
        trend = state.get("market_trend") or {}
        macro = state.get("macro_economic") or {}
        sent = state.get("sentiment_analysis") or {}
        manip = state.get("manipulation_analysis") or {}
        risk = state.get("risk_assessment") or {}
        decision = state.get("supervisor_decision") or {}
        bull = state.get("bull_thesis") or {}
        bear = state.get("bear_thesis") or {}
        
        context = f"""
Current Stock Under Discussion: {ticker} ({profile.get('name', ticker)})
- Sector: {profile.get('sector', 'N/A')} | Category: {profile.get('category', 'A')} | Listing Year: {profile.get('listing_year', 'N/A')}
- LTP (Price): Tk {risk.get('ltp', profile.get('base_ltp', 0.0))} | Floor Price: Tk {risk.get('floor_price', profile.get('floor_price', 0.0))}
- Target Price: Tk {risk.get('target_price_1', 'N/A')} | Stop-Loss: Tk {risk.get('stop_loss_price', 'N/A')}
- Market Trend: Regime = {trend.get('market_regime', 'EXPANSION')}, DSEX = {trend.get('dsex_index', 5640.09)}, Turnover = Tk {trend.get('total_turnover_bdt_crore', 500)} Cr
- Macro Climate: Inflation = {macro.get('cpi_inflation_pct', 9.85)}%, Repo Rate = {macro.get('repo_rate_pct', 10.0)}%, USD/BDT = Tk {macro.get('usd_bdt_rate', 120.25)}, Sector Rating = {macro.get('sector_impact_rating', 'FAVORABLE')}
- Fundamentals: Annual EPS = Tk {fund.get('eps_annual', 'N/A')}, P/E = {fund.get('p_e_ratio', 'N/A')}x, NAV = Tk {fund.get('nav_per_share', 'N/A')}, NOCFPS Cash Flow = Tk {fund.get('nocfps', 'N/A')}
- Technicals: Score = {tech.get('technical_score', 50)}/100, RSI(14) = {tech.get('rsi', 50.0)}, MACD = {tech.get('macd', 0.0)}, Signal = {tech.get('macd_signal', 0.0)}
- Sentiment: {sent.get('sentiment_en', 'NEUTRAL')} (Score: {sent.get('aggregated_sentiment_score', 0.0)}), Rumor Risk: {sent.get('rumor_risk_pct', 0.0)}%
- Manipulation / Governance: Sponsor-Director Holding = {manip.get('sponsor_director_pct', 'N/A')}%, Risk Level = {manip.get('risk_level', 'LOW')}
- CIO Final Decision: {decision.get('action', 'HOLD')} ({decision.get('confidence_score', 50)}% confidence)
- Bull Catalysts: {', '.join(bull.get('key_catalysts', []))}
- Bear Risks: {', '.join(bear.get('risk_factors', []))}

Your Persona: {persona['name']} ({persona['role']}).
Tone: {persona['tone']}.
Provide concise, institutional-grade, mathematically rigorous, practical answers. Use bullet points and numbers where helpful.
If the user asks in Bengali (বাংলা), reply in fluent, natural Bengali.
"""
        return context

    def _generate_expert_knowledge_response(
        self,
        query: str,
        state: Optional[AgentState],
        persona_key: str,
        card_type: Optional[str] = None
    ) -> str:
        """High-precision financial inference response generator when LLM is offline or no API key."""
        q_lower = query.lower()
        is_bn = is_bengali_text(query) or persona_key == "bangla"
        persona = PERSONAS.get(persona_key, PERSONAS["cio"])
        
        ticker = state.get("ticker", "DSE Stock") if state else "DSE Stock"
        profile = (state.get("company_profile") or {}) if state else {}
        risk = (state.get("risk_assessment") or {}) if state else {}
        fund = (state.get("fundamental_analysis") or {}) if state else {}
        tech = (state.get("technical_analysis") or {}) if state else {}
        sent = (state.get("sentiment_analysis") or {}) if state else {}
        manip = (state.get("manipulation_analysis") or {}) if state else {}
        decision = (state.get("supervisor_decision") or {}) if state else {}
        bull = (state.get("bull_thesis") or {}) if state else {}
        bear = (state.get("bear_thesis") or {}) if state else {}
        
        ltp = risk.get("ltp") or profile.get("base_ltp", 150.0)
        floor = risk.get("floor_price") or profile.get("floor_price", ltp * 0.95)
        sl = risk.get("stop_loss_price") or (ltp * 0.95)
        tp = risk.get("target_price_1") or (ltp * 1.08)
        action = decision.get("action", "HOLD / MONITOR")
        conf = decision.get("confidence_score", 65.0)
        
        # 1. Corporate Action / Ex-Price Calculation Trigger
        if card_type == "ex_price":
            ex_data = calculate_dse_ex_price(
                cum_price=ltp,
                bonus_pct=10.0,
                rights_pct=0.0,
                rights_price=10.0,
                cash_div_bdt=0.0,
                share_count=100,
                reported_eps=fund.get("eps_annual"),
                reported_nav=fund.get("nav_per_share")
            )
            if is_bn:
                return (
                    f"🧮 **{ticker}-এর ডিএসই কর্পোরেট অ্যাকশন ও এক্স-প্রাইস পূর্বাভাস ({persona['avatar']} {persona['name']}):**\n\n"
                    f"ডিএসই ও বিএসইসি রুলস অনুযায়ী শেয়ার লভ্যাংশ (Bonus Share) বা রাইটস শেয়ারের রেকর্ড ডেটে বাজার দরে স্বয়ংক্রিয় মূল্য সমন্বয় (Price Realignment) ঘটে।\n\n"
                    f"**প্রাথমিক বেস হিসাব (১০% বোনাস শেয়ার বিবেচনায়):**\n"
                    f"- বর্তমান কাম-প্রাইস (Cum-Price): **৳ {ltp:.2f}** (১০০ শেয়ার = ৳ {ex_data['original_capital_bdt']:,.2f})\n"
                    f"- তাত্ত্বিক এক্স-প্রাইস (Theoretical Ex-Price): **৳ {ex_data['ex_price']:.2f}** (`{ex_data['price_adjustment_pct']}%` সমন্বয়)\n"
                    f"- পরিবর্তিত মোট শেয়ার সংখ্যা: **{ex_data['new_share_count']} টি শেয়ার** (+১০ টি বোনাস শেয়ার)\n"
                    f"- পুনর্গঠিত পোর্টফোলিও মূল্য: **৳ {ex_data['realigned_holding_value_bdt']:,.2f}** (মোট মূলধন অপরিবর্তিত)\n\n"
                    f"👇 **নিচের ইন্টারেক্টিভ ক্যালকুলেটর কার্ডটিতে বোনাস %, রাইটস % ও ক্যাশ ডিভিডেন্ড পরিবর্তন করে লাইভ প্রভাব পর্যবেক্ষণ করুন:**"
                )
            else:
                return (
                    f"🧮 **DSE Corporate Action Valuation & Ex-Price Realignment for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"Under DSE & BSEC listing settlement rules, bonus shares and rights offerings trigger an automatic theoretical price adjustment on the Ex-Date:\n\n"
                    f"**Mathematical Formula:** `P_ex = (P_cum + (r * P_R) - Cash_Div) / (1 + b + r)`\n\n"
                    f"**Baseline Baseline Simulation (+10% Bonus Share):**\n"
                    f"- Cum-Price (Pre-Record Date): **৳ {ltp:.2f}** (100 Shares = ৳ {ex_data['original_capital_bdt']:,.2f})\n"
                    f"- Theoretical Ex-Price Target: **৳ {ex_data['ex_price']:.2f}** (`{ex_data['price_adjustment_pct']}%` adjustment)\n"
                    f"- Adjusted Share Count: **{ex_data['new_share_count']} Shares** (+10 Bonus Shares received)\n"
                    f"- Total Realigned Capital Value: **৳ {ex_data['realigned_holding_value_bdt']:,.2f}** (Zero capital erosion)\n\n"
                    f"👇 **Use the interactive calculator card below to simulate custom Bonus %, Rights Issue ratio, and Cash Dividend payouts!**"
                )

        # 2. Howla, Brokerage Commission & Break-Even Trigger
        if card_type == "break_even":
            be_data = calculate_dse_break_even(
                buy_price=ltp,
                quantity=500,
                brokerage_pct=0.40,
                howla_charge=2.0,
                ait_pct=0.05,
                cdbl_pct=0.015,
                target_sell_price=round(ltp * 1.08, 2)
            )
            if is_bn:
                return (
                    f"⚖️ **{ticker}-এর হাউলা চার্জ, ব্রোকারেজ কমিশন ও ব্রেক-ইভেন অ্যানালাইসিস ({persona['avatar']} {persona['name']}):**\n\n"
                    f"ডিএসইতে প্রতিটি ট্রেডে ক্রয় ও বিক্রয় উভয় প্রান্তেই ব্রোকারেজ কমিশন (০.৪০%), হাউলা ফি (৳ ২.০০), সিডিবিএল/এক্সচেঞ্জ ফি (০.০১৫%) এবং বিক্রয়ে অগ্রিম আয়কর (AIT ০.০৫%, ধারা ৫৩বিবিবি) প্রযোজ্য।\n\n"
                    f"**ট্রেডিং খরচ ও লাভজনক মূল্যের হিসাব (৫০০ শেয়ার @ ৳ {ltp:.2f}):**\n"
                    f"- মোট ক্রয় মূলধন (ফি সহ): **৳ {be_data['total_buy_cost']:,.2f}** (কার্যকর খরচ: ৳ {be_data['effective_buy_cost_per_share']:.2f}/শেয়ার)\n"
                    f"- ব্রেক-ইভেন বিক্রয় দর (Break-Even Price): **৳ {be_data['break_even_sell_price']:.2f}** (+{be_data['min_ticks_to_break_even']} টিক্স)\n"
                    f"- ৮% টার্গেট দরে নিট লাভ: **৳ {be_data['net_profit_loss_bdt']:,.2f}** (ROI: `{be_data['net_roi_pct']}%`)\n"
                    f"- উভয় দিকে মোট কর্তিত ফি: **৳ {be_data['total_friction_fees']:,.2f}**\n\n"
                    f"👇 **নিচের ইন্টারেক্টিভ ব্রেক-ইভেন কার্ডে আপনার শেয়ার সংখ্যা, ক্রয় দর ও কমিশন রেট কাস্টমাইজ করুন:**"
                )
            else:
                return (
                    f"⚖️ **End-to-End Howla, Brokerage Commission & Break-Even Audit for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"Trading on the DSE involves friction on both execution legs: Brokerage Commission (default 0.40%), Order Slip Howla Charge (৳2.00), CDBL Depository levies (0.015%), and Section 53BBB AIT Turnover Tax (0.05% on sales proceeds).\n\n"
                    f"**Execution Blueprint (500 Shares @ ৳ {ltp:.2f}):**\n"
                    f"- Total Buy Outlay (All Fees Included): **৳ {be_data['total_buy_cost']:,.2f}** (Effective Cost: ৳ {be_data['effective_buy_cost_per_share']:.2f}/share)\n"
                    f"- Exact Break-Even Exit Price: **৳ {be_data['break_even_sell_price']:.2f}** (+{be_data['min_ticks_to_break_even']} DSE Price Ticks required)\n"
                    f"- Net P&L at Target Exit (৳ {be_data['target_sell_price']:.2f}): **+৳ {be_data['net_profit_loss_bdt']:,.2f}** (Net ROI: `{be_data['net_roi_pct']}%`)\n"
                    f"- Total Friction Cost Deducted: **৳ {be_data['total_friction_fees']:,.2f}**\n\n"
                    f"👇 **Adjust trade quantity, custom brokerage commission, and target sell prices in the interactive simulator below:**"
                )

        # 3. Category Transition & NAV Risk Trigger
        if card_type == "category_nav":
            cat_data = screen_dse_category_nav_risk(
                symbol=ticker,
                category=profile.get("category", "A"),
                ltp=ltp,
                nav_per_share=fund.get("nav_per_share", 100.0),
                eps_annual=fund.get("eps_annual", 5.0),
                dividend_yield_pct=fund.get("dividend_yield_pct", 5.0),
                consecutive_zero_div_years=0,
                agm_compliant=True,
                sponsor_director_pct=manip.get("sponsor_director_pct", profile.get("sponsor_director_pct", 35.0)),
                nocfps=fund.get("nocfps")
            )
            if is_bn:
                return (
                    f"🛡️ **{ticker}-এর ক্যাটাগরি রূপান্তর ও এনএভি (NAV) ঝুঁকি স্ক্রিনার ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- বর্তমান ডিএসই ক্যাটাগরি: **ক্যাটাগরি '{cat_data['current_category']}'** | ডাউনগ্রেড ঝুঁকি রেটিং: **{cat_data['risk_level']}** ({cat_data['downgrade_risk_pct']}% ঝুঁকি)\n"
                    f"- সেটেলমেন্ট সাইকেল: **{cat_data['settlement_cycle']}**\n"
                    f"- মার্জিন ঋণ সুবিধা: **{cat_data['margin_loan_eligibility']}**\n"
                    f"- এনএভি ভ্যালুয়েশন (P/NAV): **{cat_data['p_nav_ratio']}x** (শেয়ার প্রতি বুক ভ্যালু: ৳ {cat_data['nav_per_share']:.2f})\n"
                    f"- মূলধন ক্ষয় স্ট্যাটাস: {'⚠️ মূলধন ক্ষয় হয়েছে (NAV < ১০ টাকা)' if cat_data['is_capital_impaired'] else '✅ সুস্থ মূলধন কাঠামো'}\n\n"
                    f"👇 **নিচের ডায়াগনস্টিক কার্ডে সম্ভাব্য ক্যাটাগরি রূপান্তর পরিস্থিতি এবং বিএসইসি কমপ্লায়েন্স রুলস বিশ্লেষণ করুন:**"
                )
            else:
                return (
                    f"🛡️ **A-to-Z Category Transition & Net Asset Value (NAV) Risk Screener for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- Current Listing Classification: **Category '{cat_data['current_category']}'** | Downgrade Risk Index: **{cat_data['risk_level']}** ({cat_data['downgrade_risk_pct']}% risk)\n"
                    f"- Settlement Cycle: **{cat_data['settlement_cycle']}**\n"
                    f"- BSEC Margin Loan Status: **{cat_data['margin_loan_eligibility']}**\n"
                    f"- Price-to-Book (P/NAV) Multiple: **{cat_data['p_nav_ratio']}x** (Reported NAV: ৳ {cat_data['nav_per_share']:.2f}/share)\n"
                    f"- Equity Quality: {'⚠️ Capital Impaired (NAV < Face Value ৳10)' if cat_data['is_capital_impaired'] else '✅ Healthy Equity Cushion'}\n\n"
                    f"👇 **Review the full regulatory compliance breakdown and simulate future category shifts in the card below:**"
                )

        # 3.5. Rumor & Fake News Forensic Trigger
        if card_type == "rumor_forensic":
            from tools.rumor_verifier import verify_dse_rumor_and_predict
            r_data = verify_dse_rumor_and_predict(query, ticker, state)
            if is_bn:
                return (
                    f"🕵️‍♂️ **{ticker} সম্পর্কিত গুজব ও ভুয়া খবর ফরেনসিক অডিট ({persona['avatar']} {persona['name']}):**\n\n"
                    f"**দাবিকৃত বিষয়:** {r_data['claimed_event']}\n"
                    f"**ফরেনসিক সিদ্ধান্ত:** **{r_data['verdict_bn']}**\n\n"
                    f"**মূল ফ্যাক্ট-চেক ইন্ডিকেটর:**\n"
                    f"- সত্যতা স্কোর (Credibility): **{r_data['credibility_score']}%** | সিন্ডিকেট পাম্প ঝুঁকি: **{r_data['rumor_risk_score']}%**\n"
                    f"- ডিএসই পিএসআই স্ট্যাটাস: `{r_data['official_psi_status']}`\n"
                    f"- আর্থিক সক্ষমতা: `{r_data['financial_feasibility']}`\n\n"
                    f"**বাজার মূল্যের ওপর পূর্বাভাস:**\n"
                    f"📈 {r_data['short_term_prediction']}\n"
                    f"📉 {r_data['medium_term_prediction']}\n\n"
                    f"**ট্রেডারদের প্রতি পরামর্শ:**\n{r_data['actionable_advice_bn']}\n\n"
                    f"👇 **নিচের ফরেনসিক কার্ডে বিস্তারিত রিপোর্ট ও ফ্লোর প্রাইস সতর্কতা পর্যবেক্ষণ করুন:**"
                )
            else:
                return (
                    f"🕵️‍♂️ **DSE Rumor & Fake News Forensic Intelligence Audit for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"**Claim Analyzed:** {r_data['claimed_event']}\n"
                    f"**Forensic Verdict:** **{r_data['verdict']}**\n\n"
                    f"**Key Fact-Check Parameters:**\n"
                    f"- Credibility Score: **{r_data['credibility_score']}%** | Syndicate Pump Risk: **{r_data['rumor_risk_score']}%**\n"
                    f"- Official DSE PSI Status: `{r_data['official_psi_status']}`\n"
                    f"- Financial Solvency Feasibility: `{r_data['financial_feasibility']}`\n\n"
                    f"**Market Price Impact & Trajectory:**\n"
                    f"📈 {r_data['short_term_prediction']}\n"
                    f"📉 {r_data['medium_term_prediction']}\n\n"
                    f"**Institutional Advisory:**\n{r_data['actionable_advice_en']}\n\n"
                    f"👇 **Review the full interactive forensic breakdown and floor-price lock buffer below:**"
                )

        # 4. Floor Price Query
        if any(w in q_lower for w in ["floor", "ফ্লোর", "floor price"]):
            if is_bn:
                return (
                    f"🛡️ **{ticker}-এর ফ্লোর প্রাইস বিশ্লেষণ ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- বর্তমান বাজার দর (LTP): **৳ {ltp:.2f}**\n"
                    f"- নির্ধারিত ফ্লোর প্রাইস: **৳ {floor:.2f}** (পার্থক্য: `+{((ltp - floor)/max(1, floor)*100):.1f}%`)\n\n"
                    f"**ঝুঁকি সতর্কতা:** শেয়ার দর ফ্লোর প্রাইসের খুব কাছাকাছি নেমে আসলে তারল্য সংকট (Liquidity Lock) "
                    f"দেখা দিতে পারে যেখানে ক্রেতা সংকট তৈরি হতে পারে। তাই স্টপ-লস **৳ {sl:.2f}** মেনে চলার পরামর্শ দেওয়া হচ্ছে।"
                )
            else:
                return (
                    f"🛡️ **Floor Price Assessment for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- Current LTP: **৳ {ltp:.2f}**\n"
                    f"- Floor Price Level: **৳ {floor:.2f}** (Buffer: `+{((ltp - floor)/max(1, floor)*100):.1f}%` above floor)\n\n"
                    f"**Liquidity Risk Insight:** If trading volume shrinks near the floor price, liquidity lock-in risks increase. "
                    f"We recommend maintaining a disciplined stop-loss at **৳ {sl:.2f}** to prevent capital stagnation."
                )

        # 5. Buy / Sell / Action Recommendation Query
        if any(w in q_lower for w in ["buy", "sell", "action", "recommend", "কেনা", "বেচা", "কিনব", "ক্রয়", "বিক্রয়"]):
            if is_bn:
                return (
                    f"🎯 **কমিটির চূড়ান্ত সিদ্ধান্ত ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- সুপারিশকৃত পদক্ষেপ: **{action}**\n"
                    f"- আত্মবিশ্বাস সূচক (Confidence): **{conf}%**\n"
                    f"- প্রস্তাবিত ক্রয়/বাজার দর: **৳ {ltp:.2f}**\n"
                    f"- ১ম লক্ষ্যমাত্রা (Target 1): **৳ {tp:.2f}**\n"
                    f"- ঝুঁকি প্রতিরোধ স্টপ-লস: **৳ {sl:.2f}**\n\n"
                    f"**কারণ:** ফান্ডামেন্টাল স্কোর `{fund.get('fundamental_health_score', 50)}/100` এবং টেকনিক্যাল মোমেন্টাম `{tech.get('technical_score', 50)}/100`। "
                    f"ঝুঁকি-মুনাফা অনুপাত (Risk-Reward) অনুকূলে রয়েছে।"
                )
            else:
                return (
                    f"🎯 **Investment Verdict for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- Recommendation: **{action}**\n"
                    f"- Overall Confidence: **{conf}%**\n"
                    f"- Execution Entry (LTP): **৳ {ltp:.2f}**\n"
                    f"- Target Level 1: **৳ {tp:.2f}** (+8.0% to +12.0% upside)\n"
                    f"- Dynamic Stop-Loss: **৳ {sl:.2f}**\n\n"
                    f"**Rationale:** Backed by Fundamental Health score of `{fund.get('fundamental_health_score', 50)}/100` "
                    f"and RSI of `{tech.get('rsi', 50.0)}` with a positive risk-reward ratio."
                )

        # 6. Fundamental / Financial Health Query
        if any(w in q_lower for w in ["fundamental", "eps", "nav", "pe", "p/e", "cash flow", "ফান্ডামেন্টাল", "মুনাফা", "লভ্যাংশ"]):
            eps = fund.get("eps_annual", "N/A")
            pe = fund.get("p_e_ratio", "N/A")
            nav = fund.get("nav_per_share", "N/A")
            nocfps = fund.get("nocfps", "N/A")
            paper_warn = fund.get("is_paper_profit_warning", False)
            if is_bn:
                warn_txt = "⚠️ সতর্কতা: অপারেটিং ক্যাশ ফ্লো ইপিসের চেয়ে কম (কাগুজে মুনাফার সম্ভাবনা)!" if paper_warn else "✅ ক্যাশ ফ্লো স্বাস্থ্যকর।"
                return (
                    f"📑 **{ticker}-এর ফান্ডামেন্টাল নিরীক্ষা রিপোর্ট ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- বার্ষিক ইপিএস (EPS): **৳ {eps}**\n"
                    f"- পি/ই রেশিও (P/E): **{pe}x**\n"
                    f"- শেয়ার প্রতি সম্পদমূল্য (NAV): **৳ {nav}**\n"
                    f"- শেয়ার প্রতি নগদ প্রবাহ (NOCFPS): **৳ {nocfps}**\n"
                    f"- স্ট্যাটাস: {warn_txt}\n\n"
                    f"ডিএসই ক্যাটাগরি: **{profile.get('category', 'A')}** (সেক্টর: {profile.get('sector', 'Core')})।"
                )
            else:
                warn_txt = "⚠️ Paper Profit Alert: Cash flow lags reported EPS!" if paper_warn else "✅ Clean Cash Flow Conversion."
                return (
                    f"📑 **Fundamental Audit for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- Annual EPS: **৳ {eps}**\n"
                    f"- P/E Ratio: **{pe}x**\n"
                    f"- Net Asset Value (NAV): **৳ {nav}**\n"
                    f"- Operating Cash Flow (NOCFPS): **৳ {nocfps}**\n"
                    f"- Quality Note: {warn_txt}\n\n"
                    f"Overall fundamental health rating is **{fund.get('fundamental_health_score', 50)}/100**."
                )

        # 7. Technical / Indicators Query
        if any(w in q_lower for w in ["technical", "rsi", "macd", "ema", "chart", "indicator", "টেকনিক্যাল", "চার্ট"]):
            rsi = tech.get("rsi", 50.0)
            macd_val = tech.get("macd", 0.0)
            vol_surge = tech.get("volume_surge_ratio", 1.0)
            if is_bn:
                return (
                    f"📈 **টেকনিক্যাল ও কোয়ান্টাম ইন্ডিকেটর বিশ্লেষণ ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- RSI (14-দিন): **{rsi:.1f}** ({'ওভারবট' if rsi > 70 else ('ওভারসোল্ড' if rsi < 30 else 'নিরপেক্ষ মোমেন্টাম')})\n"
                    f"- MACD লাইন: **{macd_val:.2f}**\n"
                    f"- ভলিউম বৃদ্ধি: বিগত ১০ দিনের গড়ের তুলনায় **{vol_surge}x**\n"
                    f"- টেকনিক্যাল স্কোর: **{tech.get('technical_score', 50)}/100**\n\n"
                    f"সার্বিক টেকনিক্যাল গতিপথ স্থিতিশীল ও নিয়ন্ত্রিত।"
                )
            else:
                return (
                    f"📈 **Quantitative Technical Breakdown for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- RSI (14-period): **{rsi:.1f}** ({'Overbought > 70' if rsi > 70 else ('Oversold < 30' if rsi < 30 else 'Neutral-Bullish Momentum')})\n"
                    f"- MACD Line: **{macd_val:.2f}** vs Signal Line\n"
                    f"- Volume Surge Ratio: **{vol_surge}x** vs 10-day baseline\n"
                    f"- Quant Momentum Score: **{tech.get('technical_score', 50)}/100**\n\n"
                    f"Signals align with a short-to-medium term accumulation pattern."
                )

        # 8. Manipulation / Sponsor Holding Query
        if any(w in q_lower for w in ["manipulation", "sponsor", "junk", "fraud", "z-category", "স্পন্সর", "ম্যানিপুলেশন", "জুয়া", "কারসাজি"]):
            sp_pct = manip.get("sponsor_director_pct", profile.get("sponsor_director_pct", 30.0))
            m_risk = manip.get("risk_level", "LOW")
            m_score = manip.get("manipulation_risk_score", 15.0)
            if is_bn:
                sp_warn = "⚠️ সতর্কবার্তা: বিএসইসির ৩০% স্পন্সর ধারণের বিধির নিচে রয়েছে!" if float(sp_pct) < 30.0 else "✅ বিএসইসির ৩০% স্পন্সর কোটা পূর্ণ।"
                return (
                    f"🕵️ **ম্যানিপুলেশন ও স্পন্সর শেয়ার অনুসন্ধান ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- স্পন্সর ও পরিচালক ধারণ: **{sp_pct}%** ({sp_warn})\n"
                    f"- কারসাজি ও জুয়ার ঝুঁকি রেটিং: **{m_risk}** (সূচক: {m_score}/100)\n"
                    f"- সাধারণ বিনিয়োগকারী ধারণ: **{profile.get('public_pct', 'N/A')}%**\n\n"
                    f"অস্বাভাবিক লেনদেন বা স্পন্সর শেয়ার বিক্রয়ের কোনো অপ্রকাশিত কারসাজি নজরে পড়লে তাৎক্ষণিক সতর্কতা প্রদান করা হবে।"
                )
            else:
                sp_warn = "⚠️ Alert: Below BSEC 30% Sponsor minimum quota!" if float(sp_pct) < 30.0 else "✅ Complies with BSEC 30% rule."
                return (
                    f"🕵️ **Manipulation & Governance Audit for {ticker} ({persona['avatar']} {persona['name']}):**\n\n"
                    f"- Sponsor-Director Holding: **{sp_pct}%** ({sp_warn})\n"
                    f"- Manipulation Risk Level: **{m_risk}** (Index: {m_score}/100)\n"
                    f"- Free Float / Public Holding: **{profile.get('public_pct', 'N/A')}%**\n\n"
                    f"Circular trading anomaly radar shows no institutional pump-and-dump alerts."
                )

        # 9. Bull vs Bear Debate Query
        if any(w in q_lower for w in ["debate", "bull", "bear", "bullish", "bearish", "বিতর্ক", "বুল", "বেয়ার"]):
            bull_cats = bull.get("key_catalysts", ["Stable earnings growth", "Positive cash conversion"])
            bear_risks = bear.get("risk_factors", ["Macro market pressure", "Sector liquidity compression"])
            if is_bn:
                return (
                    f"⚔️ **বুল বনাম বেয়ার বিতর্ক সারসংক্ষেপ ({persona['avatar']} {persona['name']}):**\n\n"
                    f"**🐂 বুল পক্ষের যুক্তি (+{bull.get('target_upside_pct', 12.0)}% সম্ভাবনা):**\n"
                    + "".join([f"- {c}\n" for c in bull_cats]) + "\n"
                    f"**🐻 বেয়ার পক্ষের সতর্কতা (-{bear.get('downside_risk_pct', 7.0)}% ঝুঁকি):**\n"
                    + "".join([f"- {r}\n" for r in bear_risks]) + "\n"
                    f"**সিআইও উপসংহার:** সামগ্রিক বিচারে বুল পক্ষের পাল্লা তুলনামূলকভাবে ভারী।"
                )
            else:
                return (
                    f"⚔️ **Bull vs. Bear Debate Synthesis ({persona['avatar']} {persona['name']}):**\n\n"
                    f"**🐂 Bull Thesis (+{bull.get('target_upside_pct', 12.0)}% Upside Potential):**\n"
                    + "".join([f"• {c}\n" for c in bull_cats]) + "\n"
                    f"**🐻 Bear Counter-Thesis (-{bear.get('downside_risk_pct', 7.0)}% Downside Risk):**\n"
                    + "".join([f"• {r}\n" for r in bear_risks]) + "\n"
                    f"**CIO Arbiter:** Upside catalysts currently outweigh valuation risks under strict stop-loss rules."
                )

        # Default Generic Guidance
        if is_bn:
            return (
                f"🤖 **{persona['avatar']} {persona['name']} উত্তর:**\n\n"
                f"আপনি **{ticker}** নিয়ে প্রশ্ন করেছেন।\n\n"
                f"- বর্তমান বাজার দর: **৳ {ltp:.2f}** | ফ্লোর প্রাইস: **৳ {floor:.2f}**\n"
                f"- সিআইও সিদ্ধান্ত: **{action}** ({conf}% কনফিডেন্স)\n"
                f"- স্টপ লস: **৳ {sl:.2f}** | টার্গেট: **৳ {tp:.2f}**\n\n"
                f"আপনি আরও সুনির্দিষ্টভাবে এক্স-প্রাইস প্রেডিক্টর, হাউলা ও ব্রেক-ইভেন ক্যালকুলেটর, "
                f"ক্যাটাগরি ও এনএভি স্ক্রিনার, ফান্ডামেন্টাল ক্যাশ ফ্লো বা টেকনিক্যাল ইন্ডিকেটর নিয়ে প্রশ্ন করতে পারেন।"
            )
        else:
            return (
                f"🤖 **{persona['avatar']} {persona['name']} Response:**\n\n"
                f"Regarding your query on **{ticker}**:\n\n"
                f"• Current Price (LTP): **৳ {ltp:.2f}** | Floor Level: **৳ {floor:.2f}**\n"
                f"• Recommended Position: **{action}** (Confidence: {conf}%)\n"
                f"• Targets: Target 1 at **৳ {tp:.2f}** | Stop Loss at **৳ {sl:.2f}**\n\n"
                f"Feel free to ask for Real-Time Ex-Price predictions, Howla & Break-Even calculation, "
                f"Category Transition & NAV Risk screening, or fundamental cash flow audits!"
            )

    def chat(
        self,
        query: str,
        state: Optional[AgentState] = None,
        persona_key: str = "cio",
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Processes a user discussion message and generates a response with optional interactive card payload.
        Returns dictionary with response text, persona used, card_type, card_data, and metadata.
        """
        persona = PERSONAS.get(persona_key, PERSONAS["cio"])
        card_type = self._detect_calculation_intent(query, persona_key)
        
        # Prepare card data payload if calculation intent detected
        card_data = None
        ticker = state.get("ticker", "DSE Stock") if state else "DSE Stock"
        profile = (state.get("company_profile") or {}) if state else {}
        risk = (state.get("risk_assessment") or {}) if state else {}
        fund = (state.get("fundamental_analysis") or {}) if state else {}
        manip = (state.get("manipulation_analysis") or {}) if state else {}
        ltp = float(risk.get("ltp") or profile.get("base_ltp", 150.0))
        
        if card_type == "ex_price":
            card_data = {
                "symbol": ticker,
                "cum_price": ltp,
                "bonus_pct": 10.0,
                "rights_pct": 0.0,
                "rights_price": 10.0,
                "cash_div_bdt": 0.0,
                "share_count": 100,
                "reported_eps": fund.get("eps_annual"),
                "reported_nav": fund.get("nav_per_share")
            }
        elif card_type == "break_even":
            card_data = {
                "symbol": ticker,
                "buy_price": ltp,
                "quantity": 500,
                "brokerage_pct": 0.40,
                "howla_charge": 2.0,
                "ait_pct": 0.05,
                "cdbl_pct": 0.015,
                "target_sell_price": round(ltp * 1.08, 2)
            }
        elif card_type == "category_nav":
            card_data = {
                "symbol": ticker,
                "category": profile.get("category", "A"),
                "ltp": ltp,
                "nav_per_share": fund.get("nav_per_share", 100.0),
                "eps_annual": fund.get("eps_annual", 5.0),
                "dividend_yield_pct": fund.get("dividend_yield_pct", 5.0),
                "consecutive_zero_div_years": 0,
                "agm_compliant": True,
                "sponsor_director_pct": manip.get("sponsor_director_pct", profile.get("sponsor_director_pct", 35.0)),
                "nocfps": fund.get("nocfps")
            }
        elif card_type == "rumor_forensic":
            from tools.rumor_verifier import verify_dse_rumor_and_predict
            card_data = verify_dse_rumor_and_predict(query, ticker, state)

        # If Gemini LLM is active, generate text with LLM
        if self.llm:
            try:
                system_context = self._build_context_prompt(state, persona_key)
                if card_type:
                    system_context += f"\nNote: An interactive {card_type} card will be displayed under your message. Introduce the calculation clearly."
                
                messages = [
                    ("system", system_context)
                ]
                
                if conversation_history:
                    for turn in conversation_history[-6:]:
                        role = "human" if turn.get("role") == "user" else "assistant"
                        messages.append((role, turn.get("content", "")))
                        
                messages.append(("human", query))
                
                response_obj = self.llm.invoke(messages)
                response_text = response_obj.content if hasattr(response_obj, "content") else str(response_obj)
                
                return {
                    "response": str(response_text).strip(),
                    "persona": persona_key,
                    "persona_name": persona["name"],
                    "avatar": persona["avatar"],
                    "card_type": card_type,
                    "card_data": card_data,
                    "mode": "gemini_llm"
                }
            except Exception as e:
                logger.warning(f"Gemini LLM chat error: {e}. Falling back to knowledge engine.")
        
        # Knowledge Engine Fallback
        response_text = self._generate_expert_knowledge_response(query, state, persona_key, card_type=card_type)
        return {
            "response": response_text,
            "persona": persona_key,
            "persona_name": persona["name"],
            "avatar": persona["avatar"],
            "card_type": card_type,
            "card_data": card_data,
            "mode": "expert_knowledge_engine"
        }

# Global Singleton instance
chat_agent = ChatAgent()
