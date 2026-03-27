import pandas as pd
from strategies.indicators import calculate_sma, calculate_rsi
from utils.structures import Action

def evaluate_momentum_strategy(data: pd.DataFrame) -> dict:
    """
    Very simple SMA cross momentum strategy.
    """
    if len(data) < 50:
        return {"action": Action.HOLD, "reason": "Not enough data"}
        
    close = data['close']
    sma_20 = calculate_sma(close, 20).iloc[-1]
    sma_50 = calculate_sma(close, 50).iloc[-1]
    current = close.iloc[-1]
    
    if sma_20 > sma_50 and current > sma_20:
        return {"action": Action.BUY, "reason": "Bullish SMA cross crossover"}
    elif sma_20 < sma_50 and current < sma_20:
        return {"action": Action.SELL, "reason": "Bearish SMA cross crossover"}
    return {"action": Action.HOLD, "reason": "No clear momentum signal"}

def evaluate_mean_reversion(data: pd.DataFrame) -> dict:
    """
    RSI-based mean reversion.
    """
    if len(data) < 15:
        return {"action": Action.HOLD, "reason": "Not enough data"}
    
    rsi = calculate_rsi(data['close'], 14).iloc[-1]
    if rsi < 30:
        return {"action": Action.BUY, "reason": f"Oversold, RSI {rsi:.2f}"}
    elif rsi > 70:
        return {"action": Action.SELL, "reason": f"Overbought, RSI {rsi:.2f}"}
    return {"action": Action.HOLD, "reason": f"Neutral RSI {rsi:.2f}"}
