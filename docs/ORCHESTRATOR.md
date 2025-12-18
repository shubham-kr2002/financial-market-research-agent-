# Agent Orchestrator Documentation

## Overview

The Financial Research Agent Orchestrator is a sophisticated AI-powered system that coordinates multiple financial research tools using LangChain and Google Gemini. It implements intelligent task decomposition, multi-tool coordination, and conversational memory.

## Architecture

### Core Components

```
FinancialResearchAgent
├── LLM (Google Gemini 1.5 Pro)
├── Memory (ConversationBufferMemory)
├── Tools
│   ├── fetch_financial_news
│   ├── fetch_stock_data
│   ├── fetch_historical_data
│   ├── fetch_financial_metrics
│   └── search_knowledge_base (optional)
└── Agent Executor (ReAct Pattern)
```

## Features

### 1. **Intelligent Tool Coordination**
The agent uses the ReAct (Reasoning + Acting) pattern to:
- Analyze user queries
- Select appropriate tools
- Execute actions in sequence
- Synthesize results from multiple sources

### 2. **Task Decomposition**
Complex queries are automatically broken down into manageable sub-tasks:
```python
agent.decompose_task("Should I invest in Tesla?")
# Returns:
# 1. Fetch current Tesla stock data and metrics
# 2. Get recent Tesla news and announcements
# 3. Analyze financial fundamentals
# 4. Compare historical performance
# 5. Provide investment recommendation
```

### 3. **Conversational Memory**
The agent maintains context across interactions:
- Remembers previous questions
- References past analysis
- Builds on earlier discussions
- Can be cleared with `agent.clear_memory()`

### 4. **Error Handling & Recovery**
Robust error handling at multiple levels:
- Tool execution failures
- API rate limits
- Invalid inputs
- Parsing errors
- Automatic retries where appropriate

### 5. **Multi-Depth Research**
Three research depths available:
- **Quick**: Price + News (2 queries)
- **Standard**: Price + News + Fundamentals + Trends (4 queries)
- **Deep**: Comprehensive analysis (6+ queries)

## Usage

### Basic Initialization

```python
from financial_agent.agents import FinancialResearchAgent

# Initialize agent
agent = FinancialResearchAgent(
    model_name="gemini-1.5-pro",  # Optional, defaults to config
    temperature=0.7,               # Optional, defaults to config
    max_iterations=10,             # Optional, defaults to config
    enable_knowledge_base=True,    # Optional, enable RAG
    verbose=True                   # Optional, show reasoning steps
)
```

### Simple Query

```python
# Ask a question
result = agent.query("What is Apple's current stock price?")

print(result["output"])        # Agent's answer
print(result["success"])       # Whether query succeeded
print(result["intermediate_steps"])  # Tool calls made
```

### Comprehensive Research

```python
# Conduct multi-faceted research
research = agent.research(
    topic="TSLA",
    depth="standard"  # "quick", "standard", or "deep"
)

print(research["summary"])     # Executive summary
print(research["queries"])     # All sub-queries and results
```

### Task Decomposition

```python
# Break down complex questions
sub_tasks = agent.decompose_task(
    "Analyze Microsoft's competitive position in cloud computing"
)

for i, task in enumerate(sub_tasks, 1):
    print(f"{i}. {task}")
```

### Memory Management

```python
# Get conversation history
history = agent.get_conversation_history()

# Clear memory for fresh start
agent.clear_memory()
```

## Available Tools

### 1. fetch_financial_news
Fetches recent financial news articles.

**Input**: Company name or ticker (e.g., "Tesla", "AAPL")
**Output**: Recent news with titles, sources, summaries

**Example**:
```python
agent.query("What's the latest news about NVIDIA?")
```

### 2. fetch_stock_data
Fetches current stock information and key metrics.

**Input**: Stock ticker (e.g., "AAPL", "TSLA")
**Output**: Current price, market cap, P/E ratio, etc.

**Example**:
```python
agent.query("What's Microsoft's current stock price and market cap?")
```

### 3. fetch_historical_data
Fetches historical price data for technical analysis.

**Input**: `TICKER,PERIOD` (e.g., "AAPL,3mo")
**Periods**: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
**Output**: OHLCV data (Open, High, Low, Close, Volume)

**Example**:
```python
agent.query("Show me Apple's stock performance over the last 6 months")
```

### 4. fetch_financial_metrics
Fetches detailed financial fundamentals.

**Input**: Stock ticker (e.g., "GOOGL")
**Output**: Profitability, valuation, growth, financial health metrics

**Example**:
```python
agent.query("What are Amazon's profit margins and ROE?")
```

### 5. search_knowledge_base (Optional)
Searches stored financial documents using RAG.

**Input**: Search query or question
**Output**: Relevant excerpts from knowledge base

**Example**:
```python
agent.query("What does our research say about EV market growth?")
```

## Configuration

### Environment Variables

```bash
# Required
GOOGLE_API_KEY=your_google_api_key_here

# Agent Configuration (Optional)
GEMINI_MODEL=gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2000
AGENT_MAX_ITERATIONS=10
AGENT_VERBOSE=false
AGENT_TIMEOUT=300

# Tool APIs (Optional)
NEWS_API_KEY=your_news_api_key
PINECONE_API_KEY=your_pinecone_key
```

### Programmatic Configuration

```python
agent = FinancialResearchAgent(
    model_name="gemini-1.5-pro",
    temperature=0.5,              # Lower = more focused
    max_iterations=15,            # More iterations = deeper reasoning
    enable_knowledge_base=False,  # Disable if quota issues
    verbose=True                  # Show agent's thought process
)
```

## Advanced Usage

### Custom Research Workflow

```python
# Multi-step analysis
tickers = ["AAPL", "MSFT", "GOOGL"]

for ticker in tickers:
    print(f"\nAnalyzing {ticker}...")
    
    # Get current data
    agent.query(f"What are the key metrics for {ticker}?")
    
    # Get news sentiment
    agent.query(f"What's the recent news sentiment for {ticker}?")
    
    # Compare
    agent.query(f"Compare {ticker} to its sector average")
```

### Error Handling

```python
try:
    result = agent.query("Analyze INVALID_TICKER")
    
    if not result["success"]:
        print(f"Query failed: {result.get('error')}")
        # Handle gracefully
        
except Exception as e:
    print(f"Unexpected error: {e}")
```

### Batch Processing

```python
questions = [
    "What's Tesla's P/E ratio?",
    "Recent NVDA news?",
    "Microsoft vs Google cloud revenue"
]

results = []
for q in questions:
    result = agent.query(q)
    results.append(result)
    
# Agent remembers context from previous questions
```

## Interactive Mode

Run the orchestrator in interactive mode:

```bash
# Using main.py
python main.py

# Using orchestrator directly
python -m financial_agent.agents.orchestrator

# With a specific query
python -m financial_agent.agents.orchestrator "What's the market outlook for tech stocks?"
```

### Interactive Commands

- `research <TICKER>` - Comprehensive analysis
- `clear` - Clear conversation history
- `history` - Show conversation log
- `exit` or `quit` - Exit program

## Performance Considerations

### API Rate Limits

- **Google Gemini Free Tier**: 60 requests/minute
- **NewsAPI Free Tier**: 100 requests/day
- **Yahoo Finance**: Generally unlimited

**Recommendation**: Add delays between bulk queries or upgrade to paid tiers.

### Memory Management

Conversation memory grows with interactions. For long sessions:
```python
# Clear periodically
if len(agent.get_conversation_history()) > 20:
    agent.clear_memory()
```

### Token Usage

Complex queries consume more tokens. Monitor usage:
- Each tool call: ~500-2000 tokens
- Agent reasoning: ~200-500 tokens
- Response generation: ~300-1000 tokens

## Examples

### Example 1: Investment Analysis

```python
agent = FinancialResearchAgent()

# Ask comprehensive question
result = agent.query("""
Should I invest in Apple stock right now? 
Consider current valuation, recent news, and market conditions.
""")

print(result["output"])
```

### Example 2: Comparative Analysis

```python
# Compare multiple companies
comparison = agent.query("""
Compare Amazon and Microsoft on:
1. Current stock valuation
2. Recent news sentiment
3. Growth prospects
Which is a better investment for long-term growth?
""")
```

### Example 3: Deep Research

```python
# Comprehensive sector research
research = agent.research("NVDA", depth="deep")

print(research["summary"])
# Includes: Current metrics, news, fundamentals, 
#           historical analysis, competitive position,
#           and investment recommendation
```

### Example 4: Real-time Monitoring

```python
import time

# Monitor stock throughout day
ticker = "TSLA"

while True:
    result = agent.query(f"Quick update on {ticker} price and sentiment")
    print(f"[{datetime.now()}] {result['output']}")
    
    time.sleep(3600)  # Check hourly
```

## Troubleshooting

### Issue: Agent not finding tools

**Solution**: Check tool initialization
```python
print(f"Tools: {[tool.name for tool in agent.tools]}")
```

### Issue: Timeout on complex queries

**Solution**: Increase max_iterations
```python
agent = FinancialResearchAgent(max_iterations=15)
```

### Issue: Memory leak on long sessions

**Solution**: Clear memory periodically
```python
agent.clear_memory()
```

### Issue: API quota exceeded

**Solution**: 
1. Disable knowledge base: `enable_knowledge_base=False`
2. Add rate limiting
3. Upgrade to paid API tiers

## Best Practices

1. **Start Simple**: Test with basic queries before complex research
2. **Use Specific Tickers**: Agent works best with exact ticker symbols
3. **Clear Memory**: Reset between unrelated research sessions
4. **Handle Errors**: Always check `result["success"]`
5. **Monitor API Usage**: Track calls to avoid quota limits
6. **Provide Context**: More context = better results
7. **Iterative Refinement**: Ask follow-up questions to drill down

## Integration

### Integrate with Web App

```python
from flask import Flask, request, jsonify

app = Flask(__name__)
agent = FinancialResearchAgent()

@app.route('/query', methods=['POST'])
def query():
    question = request.json.get('question')
    result = agent.query(question)
    return jsonify(result)
```

### Integrate with Slack Bot

```python
from slack_bolt import App

app = App(token=os.environ["SLACK_BOT_TOKEN"])
agent = FinancialResearchAgent()

@app.message("research")
def handle_research(message, say):
    query = message['text'].replace('research', '').strip()
    result = agent.query(query)
    say(result['output'])
```

## API Reference

### FinancialResearchAgent

**Constructor Parameters**:
- `model_name` (str): Gemini model name
- `temperature` (float): Randomness (0.0-1.0)
- `max_iterations` (int): Max reasoning steps
- `enable_knowledge_base` (bool): Enable RAG tool
- `verbose` (bool): Show agent reasoning

**Methods**:
- `query(question: str) -> Dict`: Execute single query
- `research(topic: str, depth: str) -> Dict`: Comprehensive research
- `decompose_task(complex_query: str) -> List[str]`: Break down query
- `clear_memory()`: Reset conversation history
- `get_conversation_history() -> List[Dict]`: Get chat history

## Future Enhancements

- [ ] Add sentiment analysis tool
- [ ] Integrate technical indicators
- [ ] Add portfolio optimization
- [ ] Support custom tool creation
- [ ] Add streaming responses
- [ ] Implement caching layer
- [ ] Add visualization generation
- [ ] Support multiple languages

## Support

For issues or questions:
1. Check configuration: `python -m financial_agent.config`
2. Run tests: `python test_orchestrator.py`
3. Enable verbose mode for debugging
4. Review logs and error messages

## License

Part of the Financial Market Research Agent project.
