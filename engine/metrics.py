import numpy as np
import pandas as pd

def calculate_metrics(equity_curve: pd.Series, initial_capital: float) -> dict:
    if equity_curve.empty or len(equity_curve) < 2:
        return {}
        
    total_return = (equity_curve.iloc[-1] - initial_capital) / initial_capital
    
    # Daily returns
    returns = equity_curve.pct_change().dropna()
    
    # Sharpe Ratio (annualized, assuming 252 trading days)
    risk_free_rate = 0.02
    daily_rf = (1 + risk_free_rate) ** (1/252) - 1
    excess_returns = returns - daily_rf
    
    if returns.std() == 0:
        sharpe_ratio = 0.0
    else:
        sharpe_ratio = np.sqrt(252) * excess_returns.mean() / excess_returns.std()
        
    # Max Drawdown
    cumulative_max = equity_curve.cummax()
    drawdown = (equity_curve - cumulative_max) / cumulative_max
    max_drawdown = drawdown.min()
    
    # Win Rate (percentage of positive days)
    win_rate = (returns > 0).mean() if len(returns) > 0 else 0.0
    
    return {
        "Total Return": float(total_return),
        "Sharpe Ratio": float(sharpe_ratio),
        "Max Drawdown": float(max_drawdown),
        "Win Rate": float(win_rate)
    }
