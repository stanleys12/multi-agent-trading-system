import pandas as pd
from typing import Dict
from engine.portfolio import PortfolioManager
from agents.analyst import MarketAnalyst
from agents.strategist import Strategist
from agents.risk_manager import RiskManager
from agents.trader import TraderAgent
from strategies.base import evaluate_momentum_strategy
from utils.logger import get_logger

logger = get_logger("backtester")

class Backtester:
    def __init__(self, data: pd.DataFrame, ticker: str, initial_cash: float = 100000.0, use_agents: bool = True):
        self.data = data
        self.ticker = ticker
        self.portfolio = PortfolioManager(initial_cash=initial_cash)
        self.use_agents = use_agents
        
        if self.use_agents:
            self.analyst = MarketAnalyst()
            self.strategist = Strategist()
            self.risk_manager = RiskManager()
            self.trader = TraderAgent()
            
        self.equity_curve = {} # date -> portfolio_value

    def run(self, window_size: int = 50):
        logger.info(f"Starting backtest for {self.ticker} over {len(self.data)} periods. Agents={'ON' if self.use_agents else 'OFF'}")
        
        for i in range(window_size, len(self.data)):
            current_date = self.data.index[i]
            window_data = self.data.iloc[i-window_size:i+1] # Historical window up to current day
            current_price = float(window_data['close'].iloc[-1])
            
            # 1. Update Portfolio Prices
            self.portfolio.update_price(self.ticker, current_price)
            
            # 2. Strategy Engine (Technical Indicators baseline generates initial signal)
            strategy_signal = evaluate_momentum_strategy(window_data)
            
            # Optimization: Only invoke costly LLMs if our base quantitative strategy emits a signal
            if strategy_signal['action'].value != "HOLD":
                if self.use_agents:
                    logger.info(f"=== Date: {current_date.date()} | Price: ${current_price:.2f} ===")
                    # 3. Analyst
                    insights = self.analyst.analyze(self.ticker, window_data)
                    
                    # 4. Strategist
                    indicators = {"signal": strategy_signal['action'].value, "reason": strategy_signal['reason']}
                    proposal = self.strategist.propose_strategy(self.ticker, insights, indicators)
                    
                    # 5. Risk Manager
                    risk_constraints = self.risk_manager.evaluate_risk(
                        self.ticker, proposal, self.portfolio.state.portfolio_value, current_price
                    )
                    
                    # 6. Trader
                    trade = self.trader.decide(
                        self.ticker, current_price, insights, proposal, risk_constraints
                    )
                    
                    # 7. Execution
                    self.portfolio.execute_trade(trade)
                else:
                    # Fallback to simple rules without agents
                    from utils.structures import Trade, OrderType
                    from datetime import datetime
                    
                    # Basic risk sizing: 10%
                    trade = Trade(
                        ticker=self.ticker,
                        action=strategy_signal['action'],
                        quantity=0, # Portfolio uses size_pct
                        price=current_price,
                        timestamp=datetime(current_date.year, current_date.month, current_date.day),
                        order_type=OrderType.MARKET,
                        metadata={"risk_constraints": {"position_size_pct": 0.1}}
                    )
                    self.portfolio.execute_trade(trade)
                    
            self.equity_curve[current_date] = self.portfolio.state.portfolio_value
            
        logger.info("Backtest complete.")
        return pd.Series(self.equity_curve)
