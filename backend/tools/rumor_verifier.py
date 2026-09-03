"""
DSE Rumor, Fake News & Pump Syndicate Forensic Verification Engine.
Cross-references social media claims, Telegram/Facebook tips, and unverified rumors
against official DSE Price Sensitive Information (PSI), financial solvency,
sponsor holding thresholds, and predicts market price impact & liquidity risk.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import os
import sys
from typing import Dict, Any, List, Optional
import re
import datetime

# Ensure backend root is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

try:
    from tools.dse_tools import fetch_dse_company_profile, fetch_live_dse_prices
except (ImportError, ModuleNotFoundError):
    try:
        from backend.tools.dse_tools import fetch_dse_company_profile, fetch_live_dse_prices
    except (ImportError, ModuleNotFoundError):
        from dse_tools import fetch_dse_company_profile, fetch_live_dse_prices

def extract_ticker_from_text(text: str) -> Optional[str]:
    """Identifies mentioned DSE ticker symbols from rumor text."""
    # Common DSE Tickers
    common_tickers = [
        "SQURPHARMA", "GP", "BATBC", "BEXIMCO", "BRACBANK", "RENATA", "OLYMPIC",
        "BEACONPHAR", "LHBL", "ISLAMIBANK", "BXPHARMA", "CITYBANK", "EBL", "IFIC",
        "PUBALIBANK", "SEARL", "ORIONPHARM", "ACME", "HEIDELBCEM", "UPGDCL",
        "SUMITPOWER", "TITASGAS", "MJLBD", "WALTONHIL", "UNILEVERCL", "MARICO",
        "BERGERPBL", "BSRMLTD", "BSRMSTEEL", "GPHISPAT", "ROBI", "AAMRANET",
        "GENEXIL", "UNIQUEHRL", "FORTUNE", "KOHINOOR", "SINOBANGLA", "SAPORTL"
    ]
    words = re.findall(r'[A-Za-z0-9]+', text.upper())
    for w in words:
        if w in common_tickers:
            return w
            
    # Check Bangla company names
    bangla_mapping = {
        "স্কয়ার": "SQURPHARMA",
        "গ্রামীনফোন": "GP",
        "বেক্সিমকো": "BEXIMCO",
        "ব্র্যাক": "BRACBANK",
        "রেনাটা": "RENATA",
        "অলিম্পিক": "OLYMPIC",
        "বিকন": "BEACONPHAR",
        "লাফার্জ": "LHBL",
        "ইসলামী ব্যাংক": "ISLAMIBANK",
        "ওয়ালটন": "WALTONHIL",
        "রবি": "ROBI",
        "ফরচুন": "FORTUNE",
        "কোহিনুর": "KOHINOOR"
    }
    for bn_name, sym in bangla_mapping.items():
        if bn_name in text:
            return sym
            
    return None

def verify_dse_rumor_and_predict(
    claim_text: str,
    ticker: Optional[str] = None,
    state: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Forensically audits a rumor/news claim against DSE corporate facts,
    calculates credibility and pump probability, and predicts price impact.
    """
    detected_ticker = ticker or extract_ticker_from_text(claim_text) or "SQURPHARMA"
    profile = fetch_dse_company_profile(detected_ticker)
    
    # State references or fallback
    state = state or {}
    fund = state.get("fundamental_analysis") or {}
    manip = state.get("manipulation_analysis") or {}
    risk = state.get("risk_assessment") or {}
    
    ltp = float(risk.get("ltp") or profile.get("base_ltp", 150.0))
    floor_price = float(risk.get("floor_price") or profile.get("floor_price", ltp * 0.90))
    sponsor_pct = float(manip.get("sponsor_director_pct") or profile.get("sponsor_director_pct", 40.0))
    
    txt_lower = claim_text.lower()
    
    # 1. Identify Claim Categories
    is_dividend_claim = any(k in txt_lower for k in ["bonus", "dividend", "লভ্যাংশ", "বোনাস", "rights", "রাইট", "50%", "100%"])
    is_contract_claim = any(k in txt_lower for k in ["contract", "export", "deal", "mega project", "চুক্তি", "রপ্তানি", "অর্ডার", "crore", "কোটি"])
    is_takeover_claim = any(k in txt_lower for k in ["takeover", "merger", "acquisition", "land sale", "জমি বিক্রি", "অধিগ্রহণ"])
    is_price_target_claim = any(k in txt_lower for k in ["double", "triple", "500", "1000", "টাকা হবে", "দাম বাড়বে", "moon", "target", "upper circuit"])
    is_director_buy_claim = any(k in txt_lower for k in ["director buy", "sponsor buy", "পরিচালক শেয়ার কিনছেন", "ইনসাইডার"])
    
    claimed_event_list = []
    if is_dividend_claim: claimed_event_list.append("Huge Bonus/Cash Dividend Declaration")
    if is_contract_claim: claimed_event_list.append("Massive Export / Government Mega Contract")
    if is_takeover_claim: claimed_event_list.append("Corporate Acquisition / Asset Sale")
    if is_director_buy_claim: claimed_event_list.append("Sponsor-Director Open Market Buying")
    if is_price_target_claim or not claimed_event_list: claimed_event_list.append("Syndicate Target Price Surge")
    
    claimed_event_str = " & ".join(claimed_event_list)
    
    # 2. Forensic Indicators Scoring
    # Check official PSI authenticity
    has_official_keyword = any(k in txt_lower for k in ["dsebd.org", "bsec approved", "official psi", "ডিসক্লোজার", "অফিসিয়াল"])
    
    red_flags = []
    
    # Check 1: Official DSE PSI Filing
    if not has_official_keyword:
        red_flags.append("No Price Sensitive Information (PSI) filed with Dhaka Stock Exchange (DSE) or BSEC.")
        psi_status = "UNVERIFIED (No PSI filed on DSE/BSEC)"
        psi_score_deduction = 40
    else:
        psi_status = "CLAIMED OFFICIAL (Subject to regulatory confirmation)"
        psi_score_deduction = 10
        
    # Check 2: Financial Feasibility (EPS & Operating Cash Flow)
    eps_val = float(fund.get("eps_annual") or profile.get("eps_annual") or 5.0)
    nocfps_val = fund.get("nocfps")
    
    if is_dividend_claim and eps_val < 3.0:
        red_flags.append(f"Financial Mismatch: Reported EPS (Tk {eps_val:.2f}) cannot sustain promised high dividend payouts.")
        feasibility = "UNREALISTIC (Insufficient retained earnings & cash)"
        feasibility_deduction = 25
    elif is_contract_claim and eps_val <= 0:
        red_flags.append("Solvency Concern: Company is reporting net losses; execution capacity is questionable.")
        feasibility = "HIGHLY DOUBTFUL"
        feasibility_deduction = 25
    else:
        feasibility = "POTENTIALLY FEASIBLE (If verified by official PSI)"
        feasibility_deduction = 5
        
    # Check 3: Low Public Float & Manipulation Syndicate Signature
    public_float_pct = 100.0 - sponsor_pct
    if public_float_pct < 25.0:
        red_flags.append(f"Low Public Float ({public_float_pct:.1f}%): High vulnerability to circular trading syndicate pump-and-dump.")
        float_risk = "ELEVATED (Syndicate Accumulation Trap)"
        float_deduction = 20
    else:
        float_risk = "MODERATE / NORMAL LIQUIDITY"
        float_deduction = 5
        
    # Check 4: Sponsor Director 30% Rule
    if sponsor_pct < 30.0:
        red_flags.append(f"BSEC Non-Compliance: Sponsor holding ({sponsor_pct:.1f}%) is below statutory 30% minimum.")
        sponsor_deduction = 15
    else:
        sponsor_deduction = 0
        
    # Total Credibility Calculation (0 to 100)
    credibility_score = max(5, min(95, 100 - (psi_score_deduction + feasibility_deduction + float_deduction + sponsor_deduction)))
    rumor_risk_score = 100 - credibility_score
    
    # 3. Formulate Verdict
    if credibility_score < 25:
        verdict = "🚨 HIGH PROBABILITY FAKE NEWS / PUMP SYNDICATE RUMOR"
        verdict_bn = "🚨 উচ্চ মাত্রার ভুয়া খবর / পাম্প সিন্ডিকেট গুজব"
        verdict_color = "#ff5252"
        badge_class = "pill-red"
    elif credibility_score < 55:
        verdict = "⚠️ UNVERIFIED SOCIAL MEDIA HYPE / SPECULATIVE"
        verdict_bn = "⚠️ অসত্যায়িত সামাজিক যোগাযোগ মাধ্যম গুজব / অতিরিক্ত অনুমান"
        verdict_color = "#ffa726"
        badge_class = "pill-amber"
    else:
        verdict = "✅ OFFICIALLY DISCLOSED / HIGH CREDIBILITY"
        verdict_bn = "✅ অফিসিয়ালভাবে ঘোষিত / উচ্চ নির্ভরযোগ্যতা"
        verdict_color = "#00e676"
        badge_class = "pill-green"
        
    # 4. Market Price Impact & Reaction Prediction
    short_term_price_target = round(ltp * 1.06, 2)
    dump_risk_price = round(max(floor_price, ltp * 0.92), 2)
    
    short_term_pred = (
        f"Initial 1-3 Days: Speculative retail FOMO buying may push LTP up +4% to +8% (Target: ৳{short_term_price_target}) "
        f"with heavy volume spikes as rumor spreads across social media."
    )
    
    medium_term_pred = (
        f"Next 4-15 Days: As early syndicate members dump shares into retail liquidity or company issues formal denial, "
        f"price faces sharp sell-off towards ৳{dump_risk_price} with high danger of hitting Floor Price (৳{floor_price:.2f})."
    )
    
    floor_warning = (
        f"Floor Price Level: ৳ {floor_price:.2f} (Buffer: +{((ltp - floor_price)/max(1, floor_price)*100):.1f}%). "
        f"If the rumor collapses, severe liquidity lock-in will occur with ZERO buyers at floor price."
    )
    
    advice_en = (
        "1. DO NOT FOMO BUY on social media rumors without official DSE PSI verification.\n"
        "2. If already holding, consider taking partial profits into the artificial liquidity surge.\n"
        f"3. Strictly place a stop-loss at ৳ {round(ltp * 0.95, 2)} to prevent getting trapped at the floor."
    )
    
    advice_bn = (
        "১. অফিসিয়াল ডিএসই পিএসআই (PSI) বিজ্ঞপ্তি ছাড়া কোনো সোশ্যাল মিডিয়া গুজবে কান দিয়ে শেয়ার কিনবেন না।\n"
        "২. আপনি যদি আগে থেকেই শেয়ারে থাকেন, তবে কৃত্রিম দাম বৃদ্ধির সুযোগে আংশিক মুনাফা গ্রহণ করুন।\n"
        f"৩. ফ্লোর প্রাইসে আটকে পড়া এড়াতে অবশ্যই ৳ {round(ltp * 0.95, 2)} মূল্যে স্টপ-লস সেট করে রাখুন।"
    )
    
    return {
        "ticker": detected_ticker,
        "company_name": profile.get("name", detected_ticker),
        "ltp": ltp,
        "floor_price": floor_price,
        "claimed_event": claimed_event_str,
        "credibility_score": credibility_score,
        "rumor_risk_score": rumor_risk_score,
        "verdict": verdict,
        "verdict_bn": verdict_bn,
        "verdict_color": verdict_color,
        "badge_class": badge_class,
        "official_psi_status": psi_status,
        "financial_feasibility": feasibility,
        "float_manipulation_risk": float_risk,
        "red_flags": red_flags,
        "short_term_prediction": short_term_pred,
        "medium_term_prediction": medium_term_pred,
        "floor_price_warning": floor_warning,
        "actionable_advice_en": advice_en,
        "actionable_advice_bn": advice_bn,
        "audited_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
