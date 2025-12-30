# Tridorian Agent

This project implements an AI agent using the Google Agent Development Kit (ADK) and Google Gemini 2.5 Flash Lite. The agent specializes in stock competitor analysis using the Financial Modeling Prep (FMP) API.

## Setup Instructions

1.  **Create a Virtual Environment**:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys**:
    Create a `.env` file in the `agent1` directory (or export them as environment variables). You need keys for Google Gemini and FMP.
    
    `agent1/.env`:
    ```env
    GOOGLE_GENAI_USE_VERTEXAI=false
    GOOGLE_API_KEY=your_gemini_api_key_here
    FMP_API_KEY=your_fmp_api_key_here
    FMP_BASE=https://financialmodelingprep.com/stable
    ```

## How to Run

To run the agent with the standard ADK web interface:

```bash
adk web --port 8000 --reload --reload_agents
```

You can then interact with the agent through the web UI at `http://localhost:8000`.

## Test Scenarios
This is a test scenarios for the agent
* Scenario 1: `Hi there, can you please tell me about the company that provides youtube? I'm interested in its stock price and who its main competitors are.
Please tell me a bit about the top competitor too.`
![scenario1](/agent1/screenshot/image1.png)
* Scenario 2: `What about Tridorian?`
![scenario2](/agent1/screenshot/image1.2.png)
* Scenario 3: `I want to buy GOOGL today. Which US exchanges trade it, and
which are open now?`
![scenario3](/agent1/screenshot/image1.3.png)

This is a full docs of conversation
![full_scenario](/agent1/screenshot/image.png)

## Design Choices

### System Prompt Design
The agent uses **Gemini 2.0 Flash Lite** (`gemini-2.5-flash-lite`) which is optimized for speed and efficiency.
- **Conversational Handling**: The system prompt (`instruction` in `agent.py`) defines the persona as a "helpful assistant" to ground the conversation.
- **Ticker/Symbol Extraction**: These instructions explicitly require the use of **Class A stock symbols** (e.g., GOOGL instead of GOOG) to ensure consistency in analysis and to prevent `payment required` errors when making API calls. Large language models (LLMs) naturally extract stock symbols from user queries based on their training, but this restriction ensures that the model selects the specific stock class we need for consistent data retrieval.

### Compound Tool Structure
The `analyze_stock_competitors` function in `fmp.py` acts as a compound tool that aggregates data from multiple endpoints.
- **Parallel -> Sequential -> Parallel**:
    1.  **Parallel**: We uses `asyncio.gather` for the initial fetch of the target stock's real-time price and its list of peers. This reduces latency by overlapping these I/O-bound requests.
    2.  **Sequential Logic**: Once data arrives, we process the peers list to sort by market cap and select the top 3. This step is dependent on the completion of the previous fetch.
    3.  **Parallel**: We then dispatch 3 concurrent requests (one for each top peer's profile) using `asyncio.gather` again.
- **Why Gather?**: We chose `asyncio.gather` over `as_completed` or `wait` because we need *all* the data pieces to construct the final response. If one critical piece is missing (like the main price), we can't proceed effectively, so waiting for the group is the logical pattern.

## AI Tool Uses Log
Antigravity was used as the primary AI tool, selected for its capability to generate structured implementation notes, reports, and task breakdowns based on provided prompts. Before any code generation or modification occurs, the proposed actions are reviewed to ensure alignment with the intended design.

In this workflow, Antigravity functions as a quality-assurance component, supporting the validation of code cleanliness, maintaining a coherent folder structure, and improving overall debuggability. It also plays a key role in verifying:

1. Correct and efficient usage of asyncio
2. Proper implementation of aiohttp
3. Potential error conditions and future bug surfaces

![antigarvity](/agent1/screenshot/image_anti.png)
![antigarvity1](/agent1/screenshot/image_anti1.png)
![antigarvity2](/agent1/screenshot/image_anti2.png)
## Assumptions & Trade-offs

### Assumptions
- **API Availability**: We assume the FMP API is up and the `FMP_API_KEY` has sufficient quota.
- **Data Shape**: We assume the API returns lists for successful queries (e.g., `[{"symbol": "AAPL", ...}]`). The code now includes checks to handle empty lists safely, preventing `IndexError`.
- **Class A Preference**: We assume the user always prefers Class A shares for dual-class stocks.

### Handling Errors & Tool Failures
- **Empty Responses**: The code was recently refactored to check if API responses are non-empty before accessing indices (e.g., `if data: ...`). This prevents crashes when the API returns `[]` for a valid-looking request.
- **Connection Errors**: `aiohttp` will raise exceptions on connection issues. Currently, a failure in `analyze_stock_competitors` propagates up. In a more robust system, we might catch these and return a partial result or a friendly error message to the LLM so it can inform the user.

### Future Improvements
If I had another day, I would refactor the **Session Management**:
- **Current Trade-off**: Currently, a new `aiohttp.ClientSession` is created for *every* tool call. This is inefficient as it prevents connection pooling (reuse of TCP connections).
- **Refactor**: I would implement a lifecycle management system where a single shared `ClientSession` is created when the agent starts and passed down to the tools. This would significantly reduce latency for repeated requests.
