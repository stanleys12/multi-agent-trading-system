from dataclasses import dataclass, field
from typing import Dict, List, Any
from datetime import datetime
from enum import Enum

class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"

class Action(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

@dataclass
class Trade:
    ticker: str
    action: Action
    quantity: float
    price: float
    timestamp: datetime
    order_type: OrderType = OrderType.MARKET
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Position:
    ticker: str
    quantity: float
    average_entry_price: float
    current_price: float = 0.0

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price

    @property
    def unrealized_pnl(self) -> float:
        if self.quantity == 0:
            return 0.0
        # Only long positions for now
        return (self.current_price - self.average_entry_price) * self.quantity

@dataclass
class SystemState:
    date: datetime
    cash: float
    portfolio_value: float
    positions: Dict[str, Position] = field(default_factory=dict)
    historical_trades: List[Trade] = field(default_factory=list)
    agent_insights: Dict[str, Any] = field(default_factory=dict)
