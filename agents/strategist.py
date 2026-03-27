import pandas as pd
from agents.base import BaseAgent
from utils.logger import get_logger

logger = get_logger("strategist_agent")

class Strategist(BaseAgent):
    def propose_strategy(self, ticker: str, analyst_insights: str, indicators: dict) -> str:
        logger.info(f"Strategist proposing action for {ticker}...")
        
        indicators_str = "\n".join([f"{k}: {v}" for k, v in indicators.items()])
        
        system_prompt = (
            "You are a quantitative trading strategist. You receive market analysis and technical indicators. "
            "Based on these, recommend a directional trading stance (BUY, SELL, or HOLD) and cite specific reasons based on the inputs."
            " Keep your response concise, under 3 sentences."
        )
        user_prompt = (
            f"Ticker: {ticker}\n"
            f"Analyst Insights: {analyst_insights}\n"
            f"Technical Indicators:\n{indicators_str}\n"
            "What is your recommendation?"
        )
        
        proposal = self.generate_response(system_prompt, user_prompt)
        logger.info(f"Strategy proposal complete for {ticker}.")
        return proposal
