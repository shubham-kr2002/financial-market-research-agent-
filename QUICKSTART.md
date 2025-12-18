# Quick Start Guide - Financial Research Agent

## 🚀 Get Started in 5 Minutes

### Step 1: Setup (2 minutes)

```bash
# Clone/navigate to project
cd "Financial Market Research Agent"

# Activate virtual environment
source venv/bin/activate

# Install dependencies (if needed)
pip install langchain langchain-google-genai
```

### Step 2: Configure API Key (1 minute)

Edit `.env` file:
```bash
GOOGLE_API_KEY=your_api_key_here
```

Get your free API key: https://makersuite.google.com/app/apikey

### Step 3: Run the Agent (2 minutes)

```bash
python main.py
```

## 💡 Try These Examples

### Example 1: Stock Price
```
You: What is Apple's current stock price?

Agent: [Fetches data from Yahoo Finance]
Apple Inc. (AAPL) is currently trading at $XXX.XX...
```

### Example 2: Company Research
```
You: research TSLA

Agent: [Conducts comprehensive analysis]
- Current price and metrics
- Latest news
- Financial fundamentals
- Recent trends
[Provides detailed summary]
```

### Example 3: Investment Question
```
You: Should I invest in Microsoft stock?

Agent: [Uses multiple tools]
- Fetches MSFT stock data
- Gathers recent news
- Analyzes financial metrics
- Provides recommendation with reasoning
```

## 🎯 Key Commands

| Command | Description | Example |
|---------|-------------|---------|
| `research <TICKER>` | Full analysis | `research NVDA` |
| `clear` | Reset conversation | `clear` |
| `exit` or `quit` | Close program | `exit` |

## 🛠️ Common Use Cases

### 1. Quick Price Check
```python
from financial_agent.agents import FinancialResearchAgent

agent = FinancialResearchAgent()
result = agent.query("AAPL stock price")
print(result["output"])
```

### 2. News Summary
```python
result = agent.query("Latest Tesla news")
```

### 3. Financial Analysis
```python
result = agent.query("What are Microsoft's profit margins?")
```

### 4. Comprehensive Research
```python
research = agent.research("GOOGL", depth="standard")
print(research["summary"])
```

### 5. Historical Trends
```python
result = agent.query("Show NVDA stock performance over last 6 months")
```

## ⚠️ Troubleshooting

### API Quota Error
**Error**: "429 You exceeded your current quota"

**Solution**:
1. Wait 60 seconds between queries (free tier: 10 req/min)
2. Check usage: https://ai.dev/usage
3. Upgrade to paid tier for production

### Import Error
**Error**: "ModuleNotFoundError: No module named 'langchain'"

**Solution**:
```bash
pip install langchain langchain-google-genai chromadb
```

### Configuration Error
**Error**: "GOOGLE_API_KEY is required"

**Solution**:
1. Create `.env` file in project root
2. Add: `GOOGLE_API_KEY=your_key_here`
3. Get key: https://makersuite.google.com/app/apikey

## 📖 Learn More

- **Full Documentation**: `docs/ORCHESTRATOR.md`
- **Implementation Summary**: `ORCHESTRATOR_SUMMARY.md`
- **Setup Guide**: `docs/SETUP.md`
- **Test Suite**: `python test_orchestrator.py`

## 🎓 Interactive Tutorial

1. **Start the agent**:
   ```bash
   python main.py
   ```

2. **Try simple query**:
   ```
   You: What is the current price of Tesla stock?
   ```

3. **Ask follow-up** (agent remembers context):
   ```
   You: What about its P/E ratio?
   ```

4. **Deep research**:
   ```
   You: research AAPL
   ```

5. **Clear memory** (for new topic):
   ```
   You: clear
   ```

## 🔥 Pro Tips

1. **Be Specific**: Use ticker symbols (AAPL, TSLA, MSFT) for best results
2. **Ask Follow-ups**: Agent remembers context across conversation
3. **Use Research Mode**: `research TICKER` for comprehensive analysis
4. **Clear Memory**: Use `clear` between unrelated topics
5. **Check Quotas**: Monitor API usage at https://ai.dev/usage

## 📊 What Can You Ask?

### Stock Information
- "What's Apple's stock price?"
- "Show me Microsoft's market cap"
- "What's Tesla's P/E ratio?"

### Financial Analysis
- "What are Amazon's profit margins?"
- "Analyze Google's financial health"
- "Compare Netflix to Disney"

### News & Trends
- "Latest NVIDIA news"
- "What's the sentiment on Tesla?"
- "Recent developments for Apple"

### Historical Data
- "Show Apple's performance last 3 months"
- "Tesla stock trends this year"
- "Microsoft's 6-month price history"

### Investment Questions
- "Should I invest in Apple?"
- "Is Tesla stock overvalued?"
- "Best tech stock for long-term growth?"

## 🎯 Next Steps

1. ✅ Run `python main.py`
2. ✅ Try the examples above
3. ✅ Explore different queries
4. ✅ Read full documentation
5. ✅ Build your own workflows

## 🆘 Need Help?

1. **Configuration**: `python -m financial_agent.config`
2. **Test Tools**: `python test_orchestrator.py`
3. **Check Logs**: Enable verbose mode in `.env`:
   ```
   AGENT_VERBOSE=true
   ```

## 🚀 Ready to Go!

You now have a fully functional AI-powered financial research assistant. Start asking questions and let the agent coordinate the tools to provide comprehensive answers!

```bash
python main.py
```

Happy researching! 📈💼
