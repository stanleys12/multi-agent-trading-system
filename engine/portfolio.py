from utils.structures import SystemState, Trade, Action, Position
from utils.logger import get_logger

logger = get_logger("portfolio_manager")

class PortfolioManager:
    def __init__(self, initial_cash: float = 100000.0):
        self.state = SystemState(
            date=None,
            cash=initial_cash,
            portfolio_value=initial_cash
        )
        self.initial_cash = initial_cash
        
    def update_price(self, ticker: str, current_price: float):
        """Update current price of an open position to recalculate portfolio value."""
        if ticker in self.state.positions:
            self.state.positions[ticker].current_price = current_price
            
        self._recalculate_value()
        
    def _recalculate_value(self):
        positions_value = sum(p.market_value for p in self.state.positions.values())
        self.state.portfolio_value = self.state.cash + positions_value

    def get_max_drawdown(self) -> float:
        # Simple drawdown calculation relative to initial cash for now.
        # A true backtester tracks the high-water mark via metrics.py
        drawdown = (self.state.portfolio_value - self.initial_cash) / self.initial_cash
        return drawdown

    def execute_trade(self, trade: Trade):
        """
        Executes a trade subject to portfolio constraints.
        If the trade quantity is 0, we use the Risk Manager's position sizing logic to compute it.
        """
        ticker = trade.ticker
        action = trade.action
        price = trade.price
        
        # Determine quantity if missing
        if trade.quantity <= 0 and action in [Action.BUY, Action.SELL]:
            # Expecting risk_constraints metadata
            constraints = trade.metadata.get("risk_constraints", {})
            target_pct = constraints.get("position_size_pct", 0.0)
            
            if action == Action.BUY:
                target_value = self.state.portfolio_value * target_pct
                trade.quantity = target_value / price if price > 0 else 0
            elif action == Action.SELL and ticker in self.state.positions:
                trade.quantity = self.state.positions[ticker].quantity # Sell ALL by default on a sell signal
                
        if trade.quantity <= 0 or action == Action.HOLD:
            logger.info(f"HOLD/No action for {ticker}.")
            return
            
        # Execute BUY
        if action == Action.BUY:
            cost = trade.quantity * price
            if cost > self.state.cash:
                logger.warning(f"Insufficient funds to buy {trade.quantity} of {ticker}. Cost: {cost}, Cash: {self.state.cash}")
                # Adjust to max possible cash
                trade.quantity = self.state.cash / price
                cost = self.state.cash
                
            if trade.quantity > 0:
                self.state.cash -= cost
                pos = self.state.positions.get(ticker, Position(ticker, 0.0, 0.0, price))
                
                # Update weighted average entry price
                total_value_before = pos.quantity * pos.average_entry_price
                pos.average_entry_price = (total_value_before + cost) / (pos.quantity + trade.quantity)
                pos.quantity += trade.quantity
                pos.current_price = price
                self.state.positions[ticker] = pos
                self.state.historical_trades.append(trade)
                logger.info(f"EXECUTED BUY: {trade.quantity:.4f} {ticker} @ ${price:.2f}")

        # Execute SELL
        elif action == Action.SELL:
            if ticker in self.state.positions:
                pos = self.state.positions[ticker]
                sell_qty = min(trade.quantity, pos.quantity)
                revenue = sell_qty * price
                self.state.cash += revenue
                pos.quantity -= sell_qty
                pos.current_price = price
                
                if pos.quantity <= 1e-6: # Closed
                    del self.state.positions[ticker]
                    
                self.state.historical_trades.append(trade)
                logger.info(f"EXECUTED SELL: {sell_qty:.4f} {ticker} @ ${price:.2f}")
                
        self._recalculate_value()
