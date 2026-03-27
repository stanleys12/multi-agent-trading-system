import json
import pandas as pd
from agents.base import BaseAgent
from utils.logger import get_logger

logger = get_logger("risk_manager_agent")

class RiskManager(BaseAgent):
    def evaluate_risk(self, ticker: str, strategist_proposal: str, portfolio_value: float, current_price: float) -> dict:
        logger.info(f"Risk Manager evaluating position sizing for {ticker}...")
        
        system_prompt = (
            "You are a strict Quantitative Risk Manager. You receive a trading proposal from the Strategist, "
            "the current portfolio value (USD), and the asset's current price. "
            "Determine the maximum position size as a percentage of the portfolio (between 0.0 and 1.0), "
            "where typical sizes are 0.01 to 0.05, and a recommended stop-loss percentage (e.g., 0.02 for 2%). "
            "Output your decision STRICTLY in valid JSON format: "
            '{"position_size_pct": 0.05, "stop_loss_pct": 0.02, "reasoning": "string"}'
        )
        user_prompt = (
            f"Ticker: {ticker}\n"
            f"Strategist Proposal: {strategist_proposal}\n"
            f"Portfolio Value: ${portfolio_value}\n"
            f"Current Price: ${current_price}"
        )
        
        response = self.generate_response(system_prompt, user_prompt)
        logger.info(f"Risk evaluation complete for {ticker}.")
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.error("Failed to parse Risk Manager response.")
            return {"position_size_pct": 0.0, "stop_loss_pct": 0.0, "reasoning": "Error parsing JSON."}
