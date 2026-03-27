import json
from datetime import datetime
from agents.base import BaseAgent
from utils.logger import get_logger
from utils.structures import Action, Trade, OrderType

logger = get_logger("trader_agent")

class TraderAgent(BaseAgent):
    def decide(self, ticker: str, current_price: float, analyst_insights: str, strategist_proposal: str, risk_constraints: dict) -> Trade:
        logger.info(f"Trader finalizing decision for {ticker}...")
        
        system_prompt = (
            "You are the Lead Executive Trader. You have the final say. Review the Analyst's insights, "
            "the Strategist's proposal, and the Risk Manager's constraints. Decide the final action: BUY, SELL, or HOLD. "
            "If the Risk Manager allocated 0%, or if the Strategist and Analyst are conflicting, you MUST output HOLD. "
            "Output your decision STRICTLY in valid JSON format: "
            '{"action": "BUY" | "SELL" | "HOLD", "confidence": 0-100, "reasoning": "string"}'
        )
        user_prompt = (
            f"Ticker: {ticker}\n"
            f"Analyst Insights: {analyst_insights}\n"
            f"Strategist Proposal: {strategist_proposal}\n"
            f"Risk Constraints: {json.dumps(risk_constraints)}"
        )
        
        response = self.generate_response(system_prompt, user_prompt)
        logger.info(f"Trader decision complete for {ticker}.")
        
        try:
            decision = json.loads(response)
            action_str = decision.get("action", "HOLD").upper()
            action = Action[action_str] if action_str in ["BUY", "SELL", "HOLD"] else Action.HOLD
        except Exception as e:
            logger.error(f"Trader output parse error: {e}")
            action = Action.HOLD
            decision = {"reasoning": "Parse Error"}
            
        quantity = 0.0 # Placeholder, Engine/Portfolio module updates quantity using the risk constraints
        
        return Trade(
            ticker=ticker,
            action=action,
            quantity=quantity,
            price=current_price,
            timestamp=datetime.now(),
            order_type=OrderType.MARKET,
            metadata={
                "risk_constraints": risk_constraints,
                "trader_reasoning": decision.get("reasoning", "")
            }
        )
