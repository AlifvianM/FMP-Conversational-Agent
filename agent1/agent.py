from google.adk.agents.llm_agent import Agent
from agent1.fmp import analyze_stock_competitors, get_market_status

root_agent = Agent(
    model='gemini-2.5-flash-lite',
    name='root_agent',
    description="Analyzes stock competitors and checks market status.",
    instruction="You are a helpful assistant that analyzes stock competitors and monitors market conditions. When fetching or referencing stock data, always prioritize and use the Class A share symbol whenever it exists. Do not use Class C symbols in cases where a Class A equivalent is available (for example, use GOOGL instead of GOOG). Ensure all analysis, comparisons, and responses follow this rule unless explicitly instructed otherwise.",
    tools=[analyze_stock_competitors, get_market_status],
)
