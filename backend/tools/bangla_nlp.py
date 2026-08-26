"""
Bangla Financial NLP & Sentiment Engine.
Analyzes Bengali & English financial news, circulars, and retail community discussions.
Detects market rumors, hype intensity, and assigns credibility ratings in English and Bangla.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
from typing import Dict, Any, List

# Comprehensive Financial Lexicon
BULLISH_KEYWORDS_BN = [
    "লভ্যাংশ বৃদ্ধি", "মুনাফা বৃদ্ধি", "শেয়ার প্রতি আয় বৃদ্ধি", "রপ্তানি বৃদ্ধি", 
    "উৎপাদন বৃদ্ধি", "নতুন কারখানা", "উন্নতি", "ক্রয়াদেশ", "বুলিশ", "ঊর্ধ্বমুখী",
    "চাহিদা বৃদ্ধি", "নতুন বিনিয়োগ", "সুখবর", "রেকর্ড মুনাফা", "নগদ লভ্যাংশ"
]

BEARISH_KEYWORDS_BN = [
    "পতন", "মুনাফা হ্রাস", "লোকসান", "উৎপাদন বন্ধ", "ঋণখেলাপি", "কারখানা বন্ধ",
    "তদন্ত কমিটি", "জরিমানা", "ফ্লোর প্রাইস সংকট", "বিয়ারিশ", "তলানিতে", "ঋণ সংকট",
    "ট্যাক্স ফাঁকি", "অডিট আপত্তি", "মন্দা", "বিক্রির চাপ"
]

RUMOR_KEYWORDS_BN = [
    "শোনা যাচ্ছে", "গুজব", "খেপ", "গেম হচ্ছে", "আইটেম", "টেনে তোলা হবে", 
    "ইনসাইডার তথ্য", "১০ গুণ হবে", "হোল্ড করুন", "৫০ টাকা যাবে", "লক ইন খুলবে"
]

SAMPLE_NEWS_FEED = {
    "SQURPHARMA": [
        {"title": "Square Pharma records historic surge in annual net profit and revenue", "source": "Bonik Barta", "date": "2026-08-20", "sentiment": "bullish"},
        {"title": "Square Pharma expands export reach to 45 countries with new USFDA line", "source": "The Financial Express", "date": "2026-08-19", "sentiment": "bullish"},
        {"title": "Raw material import LC costs stabilize for pharmaceutical sector", "source": "Prothom Alo", "date": "2026-08-15", "sentiment": "neutral"}
    ],
    "BEXIMCO": [
        {"title": "Beximco Group faces shipment delays and working capital liquidity headwinds", "source": "Bonik Barta", "date": "2026-08-18", "sentiment": "bearish"},
        {"title": "Social media channels flooded with unverified speculative rumors on Beximco", "source": "Share Biz", "date": "2026-08-17", "sentiment": "rumor"},
        {"title": "BSEC intensifies surveillance over trading patterns in conglomerate group shares", "source": "Daily Star", "date": "2026-08-14", "sentiment": "bearish"}
    ],
    "GP": [
        {"title": "Grameenphone expands 4G network infrastructure and declares interim dividend", "source": "Prothom Alo", "date": "2026-08-20", "sentiment": "bullish"},
        {"title": "Surging telecom data traffic and digital services boost Grameenphone margins", "source": "Bonik Barta", "date": "2026-08-18", "sentiment": "bullish"}
    ],
    "BATBC": [
        {"title": "British American Tobacco posts consistent dividend yield amidst tax duty revisions", "source": "The Financial Express", "date": "2026-08-20", "sentiment": "neutral"},
        {"title": "BATBC maintains strong operating cash flow and resilient dividend coverage", "source": "Bonik Barta", "date": "2026-08-18", "sentiment": "bullish"}
    ],
    "SIPLC": [
        {"title": "Sena Kalyan Insurance posts steady quarterly premium income and claims ratio", "source": "The Financial Express", "date": "2026-08-20", "sentiment": "bullish"},
        {"title": "Insurance sector regulator IDRA issues updated capital solvency guidelines", "source": "Bonik Barta", "date": "2026-08-17", "sentiment": "neutral"}
    ],
    "SAPORTL": [
        {"title": "Summit Alliance Port expands inland container depot volume and logistics capacity", "source": "The Financial Express", "date": "2026-08-20", "sentiment": "bullish"},
        {"title": "Port logistics and cargo turnaround times show marked quarterly improvement", "source": "Daily Star", "date": "2026-08-16", "sentiment": "neutral"}
    ],
    "FUWANGFOOD": [
        {"title": "BSEC intensifies surveillance on speculative syndicates in Fu-Wang Food shares", "source": "Prothom Alo", "date": "2026-08-21", "sentiment": "bearish"},
        {"title": "Analysts urge extreme caution over elevated social media hype on Fu-Wang Food", "source": "Share Biz", "date": "2026-08-20", "sentiment": "rumor"}
    ]
}

def analyze_bangla_sentiment(text: str) -> Dict[str, Any]:
    """Analyzes text and news for financial sentiment and rumor probability."""
    text_lower = text.lower()
    
    bull_count = sum(1 for kw in BULLISH_KEYWORDS_BN if kw in text_lower or kw in text)
    bear_count = sum(1 for kw in BEARISH_KEYWORDS_BN if kw in text_lower or kw in text)
    rumor_count = sum(1 for kw in RUMOR_KEYWORDS_BN if kw in text_lower or kw in text)
    
    # Also evaluate English terms
    bull_count += sum(1 for kw in ["surge", "profit", "growth", "record", "dividend", "expansion", "bullish", "strong", "steady"] if kw in text_lower)
    bear_count += sum(1 for kw in ["decline", "loss", "delay", "headwind", "bearish", "surveillance", "fine", "caution"] if kw in text_lower)
    rumor_count += sum(1 for kw in ["rumor", "hype", "unverified", "speculative", "insider"] if kw in text_lower)
    
    total = bull_count + bear_count + 1e-9
    score = (bull_count - bear_count) / total
    
    if score > 0.2:
        label_en = "BULLISH"
        label_bn = "ইতিবাচক / বুলিশ"
    elif score < -0.2:
        label_en = "BEARISH"
        label_bn = "নেতিবাচক / বিয়ারিশ"
    else:
        label_en = "NEUTRAL"
        label_bn = "নিরপেক্ষ"
        
    rumor_probability = min(100.0, rumor_count * 35.0)
    
    return {
        "score": round(score, 2),
        "sentiment_en": label_en,
        "sentiment_bn": label_bn,
        "bullish_signals": bull_count,
        "bearish_signals": bear_count,
        "rumor_probability": round(rumor_probability, 1),
        "is_high_rumor_risk": rumor_probability >= 60.0
    }

def fetch_bangla_news_intelligence(symbol: str) -> Dict[str, Any]:
    """Retrieves news headlines and conducts aggregated sentiment analysis in English and Bangla."""
    sym = symbol.upper().strip()
    news_items = SAMPLE_NEWS_FEED.get(sym, [
        {"title": f"{sym} reports stable operational revenue and consistent margins in latest quarterly filing", "source": "Bonik Barta", "date": "2026-08-20", "sentiment": "bullish"},
        {"title": f"{sym} schedules upcoming Board of Directors meeting for financial review and dividend agenda", "source": "The Financial Express", "date": "2026-08-18", "sentiment": "neutral"}
    ])
    
    all_titles = " ".join([item["title"] for item in news_items])
    analysis = analyze_bangla_sentiment(all_titles)
    
    return {
        "symbol": sym,
        "news_items": news_items,
        "aggregated_sentiment_score": analysis["score"],
        "sentiment_en": analysis["sentiment_en"],
        "sentiment_bn": analysis["sentiment_bn"],
        "rumor_risk_pct": analysis["rumor_probability"],
        "news_summary_en": f"Recent media intelligence for {sym}: Overall sentiment is {analysis['sentiment_en']} with a {analysis['rumor_probability']}% social hype risk rating.",
        "news_summary_bn": f"{sym} সম্পর্কিত সাম্প্রতিক খবরের বিশ্লেষণ: বাজার মনোভাব {analysis['sentiment_bn']}। গুজব ঝুঁকি {analysis['rumor_probability']}%।"
    }
