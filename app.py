import streamlit as st
import pandas as pd
import datetime
import sys
import os

# Ensure the root package is accessible
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.ingestion import fetch_historical_data
from engine.backtester import Backtester
from engine.metrics import calculate_metrics

st.set_page_config(page_title="Multi-Agent Quant System", layout="wide", page_icon="🤖")

st.title("🤖 Multi-Agent AI Trading Simulator")
st.markdown("""
Welcome to the AI Quant System. This application evaluates quantitative strategies 
using a multi-agent AI architecture (Analyst, Strategist, Risk Manager, Executive Trader).
""")

st.sidebar.header("🕹️ Simulation Settings")
ticker = st.sidebar.text_input("Asset Ticker", "AAPL")
start_date = st.sidebar.date_input("Start Date", datetime.date(2023, 1, 1))
end_date = st.sidebar.date_input("End Date", datetime.date(2023, 12, 31))
initial_cash = st.sidebar.number_input("Initial Capital ($)", 10000, 1000000, 100000, step=10000)

use_agents = st.sidebar.checkbox("Use AI Agents Execution", value=False, help="Enable LLM reasoning (requires valid OPENAI_API_KEY environment variable)")

# Optionally set an API key directly from UI for ease of use
api_key = st.sidebar.text_input("OpenAI API Key (if Agents enabled)", type="password")
if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

if st.sidebar.button("▶ Run Backtest", type="primary"):
    if use_agents and not os.getenv("OPENAI_API_KEY"):
        st.sidebar.error("Please provide an OpenAI API Key to use Agents.")
    else:
        with st.spinner(f"Fetching market data for {ticker}..."):
            df = fetch_historical_data(ticker, start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
            
        if df.empty:
            st.error(f"Failed to retrieve data for {ticker}. Check ticker spelling or date range.")
        else:
            st.success("Historical data successfully loaded.")
            
            with st.spinner("Engine initializing... Running quantitative models and LLM Agents..."):
                bt = Backtester(df, ticker, initial_cash=initial_cash, use_agents=use_agents)
                equity_curve = bt.run()
                
            st.markdown("---")
            st.subheader("📈 Performance Overview")
            metrics = calculate_metrics(equity_curve, initial_cash)
            
            # Key performance metrics
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Return", f"{metrics.get('Total Return', 0)*100:.2f}%")
            col2.metric("Sharpe Ratio", f"{metrics.get('Sharpe Ratio', 0):.2f}")
            col3.metric("Max Drawdown", f"{metrics.get('Max Drawdown', 0)*100:.2f}%")
            col4.metric("Win Rate", f"{metrics.get('Win Rate', 0)*100:.2f}%")
            
            st.subheader("💵 Equity Curve")
            st.line_chart(equity_curve)
            
            st.subheader("📓 Trade Ledger")
            trades = bt.portfolio.state.historical_trades
            if trades:
                trade_data = []
                for t in trades:
                    date_val = t.timestamp.date() if isinstance(t.timestamp, datetime.datetime) else t.timestamp
                    trade_data.append({
                        "Date": date_val,
                        "Action": t.action.value,
                        "Quantity": f"{t.quantity:.4f}",
                        "Price": f"${t.price:.2f}",
                        "Value": f"${(t.quantity * t.price):.2f}",
                        "Reasoning": t.metadata.get("trader_reasoning", "Built-in quantitative baseline")
                    })
                    
                st.dataframe(pd.DataFrame(trade_data), use_container_width=True)
            else:
                st.info("No trades were executed during the simulation period.")
