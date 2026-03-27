import pandas as pd
from agents.base import BaseAgent
from utils.logger import get_logger

logger = get_logger("analyst_agent")

class MarketAnalyst(BaseAgent):
    def analyze(self, ticker: str, data: pd.DataFrame, news: str = "") -> str:
        logger.info(f"Market Analyst analyzing {ticker}...")
        
        if data.empty:
            return "No data available."
            
        # Summarize recent data for the LLM
        recent_data = data.tail(5).to_string()
        
        system_prompt = (
            "You are a professional quantitative market analyst. Your job is to analyze "
            "recent OHLCV data and any provided news, and output a concise summary of the "
            "market trend (bullish, bearish, or sideways) and sentiment. Keep it under 3 sentences."
        )
        user_prompt = f"Ticker: {ticker}\nRecent 5-day OHLCV Data:\n{recent_data}\nNews: {news}"
        
        analysis = self.generate_response(system_prompt, user_prompt)
        logger.info(f"Analysis complete for {ticker}.")
        return analysis
