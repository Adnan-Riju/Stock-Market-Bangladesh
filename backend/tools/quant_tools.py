"""
Quantitative and Technical Analysis Tools for Bangladesh Stock Market (DSE).
Computes RSI, MACD, Moving Averages, Bollinger Bands, ATR, Support/Resistance,
Sharpe Ratio, Max Drawdown, and DSE-specific Circuit Breaker bounds.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """Calculates Relative Strength Index (RSI)."""
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / (loss + 1e-9)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50.0)

def calculate_macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
    """Calculates MACD Line, Signal Line, and Histogram."""
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd": macd_line,
        "signal": signal_line,
        "histogram": histogram
    }

def calculate_bollinger_bands(series: pd.Series, period: int = 20, num_std: float = 2.0) -> Dict[str, pd.Series]:
    """Calculates Bollinger Bands (Upper, Middle, Lower)."""
    sma = series.rolling(window=period).mean()
    std = series.rolling(window=period).std()
    upper = sma + (std * num_std)
    lower = sma - (std * num_std)
    return {
        "middle": sma,
        "upper": upper,
        "lower": lower
    }

def calculate_dse_circuit_breakers(ltp: float) -> Dict[str, float]:
    """
    Calculates DSE Standard Circuit Breaker price limits (+/- bands).
    DSE Circuit Breaker tiers:
    - <= 200: 10%
    - 201 to 500: 8.75%
    - 501 to 1000: 7.50%
    - 1001 to 2000: 6.25%
    - 2001 to 5000: 5.00%
    - > 5000: 3.75%
    """
    if ltp <= 200:
        pct = 0.10
    elif ltp <= 500:
        pct = 0.0875
    elif ltp <= 1000:
        pct = 0.0750
    elif ltp <= 2000:
        pct = 0.0625
    elif ltp <= 5000:
        pct = 0.0500
    else:
        pct = 0.0375
        
    upper_limit = round(ltp * (1 + pct), 2)
    lower_limit = round(ltp * (1 - pct), 2)
    return {
        "limit_percent": round(pct * 100, 2),
        "upper_limit": upper_limit,
        "lower_limit": lower_limit
    }

def calculate_support_resistance(df: pd.DataFrame) -> Dict[str, float]:
    """Calculates Key Support and Resistance levels from recent price action."""
    recent_high = float(df['high'].tail(30).max())
    recent_low = float(df['low'].tail(30).min())
    pivot = float((df['high'].iloc[-1] + df['low'].iloc[-1] + df['close'].iloc[-1]) / 3)
    
    r1 = (2 * pivot) - float(df['low'].iloc[-1])
    s1 = (2 * pivot) - float(df['high'].iloc[-1])
    r2 = pivot + (recent_high - recent_low)
    s2 = pivot - (recent_high - recent_low)
    
    return {
        "pivot": round(pivot, 2),
        "support_1": round(s1, 2),
        "support_2": round(s2, 2),
        "resistance_1": round(r1, 2),
        "resistance_2": round(r2, 2),
        "period_high_30d": round(recent_high, 2),
        "period_low_30d": round(recent_low, 2)
    }

def analyze_technical_indicators(df: pd.DataFrame) -> Dict[str, Any]:
    """Performs full technical indicator suite on OHLCV dataframe."""
    df = df.copy()
    close = df['close']
    
    # Calculate indicators
    df['rsi'] = calculate_rsi(close)
    macd_dict = calculate_macd(close)
    df['macd'] = macd_dict['macd']
    df['macd_signal'] = macd_dict['signal']
    df['macd_hist'] = macd_dict['histogram']
    
    bb_dict = calculate_bollinger_bands(close)
    df['bb_upper'] = bb_dict['upper']
    df['bb_middle'] = bb_dict['middle']
    df['bb_lower'] = bb_dict['lower']
    
    df['ema_20'] = close.ewm(span=20, adjust=False).mean()
    df['ema_50'] = close.ewm(span=50, adjust=False).mean()
    df['ema_200'] = close.ewm(span=200, adjust=False).mean()
    
    # Latest values
    last_row = df.iloc[-1]
    
    ltp = float(last_row['close'])
    rsi_val = float(last_row['rsi'])
    macd_val = float(last_row['macd'])
    macd_sig = float(last_row['macd_signal'])
    ema_20 = float(last_row['ema_20'])
    ema_50 = float(last_row['ema_50'])
    ema_200 = float(last_row['ema_200'])
    
    # Trend Analysis
    bullish_signals = 0
    bearish_signals = 0
    signal_details = []
    
    # RSI Condition
    if rsi_val > 70:
        bearish_signals += 1
        signal_details.append(f"RSI is Overbought ({rsi_val:.1f} > 70)")
    elif rsi_val < 30:
        bullish_signals += 1
        signal_details.append(f"RSI is Oversold / Potential Reversal ({rsi_val:.1f} < 30)")
    elif rsi_val > 50:
        bullish_signals += 1
        signal_details.append(f"RSI in Bullish Momentum Zone ({rsi_val:.1f})")
    else:
        bearish_signals += 1
        signal_details.append(f"RSI in Bearish Zone ({rsi_val:.1f})")
        
    # MACD Condition
    if macd_val > macd_sig:
        bullish_signals += 1
        signal_details.append("MACD Line above Signal (Bullish Crossover)")
    else:
        bearish_signals += 1
        signal_details.append("MACD Line below Signal (Bearish Momentum)")
        
    # EMA Condition
    if ltp > ema_50:
        bullish_signals += 1
        signal_details.append(f"Price ({ltp}) trading above 50-day EMA ({ema_50:.1f})")
    else:
        bearish_signals += 1
        signal_details.append(f"Price ({ltp}) trading below 50-day EMA ({ema_50:.1f})")
        
    if ema_50 > ema_200:
        bullish_signals += 1
        signal_details.append("Golden Cross Structure (50 EMA > 200 EMA)")
    else:
        bearish_signals += 1
        signal_details.append("Death Cross Structure (50 EMA < 200 EMA)")
        
    # Volume Check
    avg_vol_10 = df['volume'].tail(10).mean()
    last_vol = df['volume'].iloc[-1]
    volume_surge_ratio = last_vol / (avg_vol_10 + 1e-9)
    if volume_surge_ratio > 1.5:
        signal_details.append(f"High Volume Surge ({volume_surge_ratio:.1f}x 10-day average)")
        
    # Circuit Breakers & Support/Resistance
    cb = calculate_dse_circuit_breakers(ltp)
    sr = calculate_support_resistance(df)
    
    total_signals = bullish_signals + bearish_signals
    confidence_score = round((bullish_signals / total_signals) * 100 if total_signals > 0 else 50.0, 1)
    
    signal_label = "STRONG BUY" if confidence_score >= 80 else (
        "BUY" if confidence_score >= 60 else (
            "NEUTRAL / HOLD" if confidence_score >= 40 else (
                "SELL" if confidence_score >= 20 else "STRONG SELL"
            )
        )
    )
    
    return {
        "ltp": ltp,
        "rsi": round(rsi_val, 2),
        "macd": round(macd_val, 2),
        "macd_signal": round(macd_sig, 2),
        "macd_hist": round(float(last_row['macd_hist']), 2),
        "ema_20": round(ema_20, 2),
        "ema_50": round(ema_50, 2),
        "ema_200": round(ema_200, 2),
        "bb_upper": round(float(last_row['bb_upper']), 2),
        "bb_lower": round(float(last_row['bb_lower']), 2),
        "volume_surge_ratio": round(volume_surge_ratio, 2),
        "circuit_breaker": cb,
        "support_resistance": sr,
        "technical_score": confidence_score,
        "recommendation": signal_label,
        "signals": signal_details
    }
