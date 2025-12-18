# Financial Market Research Agent

An advanced AI-powered agent for comprehensive financial market research and analysis. Built with LangChain and Google Gemini, featuring intelligent tool coordination, task decomposition, and conversational memory.

## 🌟 Key Features

- 🤖 **Intelligent Agent Orchestration** - ReAct pattern for complex reasoning
- 📊 **Multi-Source Data Integration** - Yahoo Finance, NewsAPI, Alpha Vantage
- 📈 **Comprehensive Analysis** - Technical, fundamental, and sentiment analysis
- 📰 **Real-Time News Aggregation** - Latest financial news and market updates
- 📄 **Professional Report Generator** - AI-synthesized research reports (NEW!)
- 🧠 **RAG Knowledge Base** - Vector database for document retrieval
- 💬 **Conversational Memory** - Context-aware multi-turn interactions
- 🔄 **Task Decomposition** - Breaks complex queries into actionable steps
- ⚡ **Error Recovery** - Robust handling of API failures and edge cases

## Project Structure

```
Financial Market Research Agent/
├── financial_agent/
│   ├── agents/              # Agent orchestrator and implementations
│   │   ├── orchestrator.py  # Main agent coordinator
│   │   └── __init__.py
│   ├── tools/               # Financial data tools
│   │   ├── news_fetcher.py  # NewsAPI integration
│   │   └── stock_data_fetcher.py  # Yahoo Finance integration
│   ├── reports/             # Report generation (NEW!)
│   │   ├── report_generator.py    # Professional report generator
│   │   └── __init__.py
│   ├── data/                # Data management and RAG
│   │   ├── knowledge_base.py      # Vector database RAG system
│   │   └── document_loader.py     # Document processing
│   ├── api/                 # API utilities
│   └── config.py            # Configuration management
├── docs/                    # Documentation
│   ├── ORCHESTRATOR.md      # Agent orchestrator guide (NEW!)
│   ├── SETUP.md             # Setup instructions
│   └── MIGRATION_GUIDE.md   # OpenAI to Gemini migration
├── main.py                  # Interactive entry point
├── test_orchestrator.py     # Orchestrator test suite (NEW!)
├── requirements.txt         # Python dependencies
└── .env                     # API keys (not in repo)
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the project root:

```bash
# Required
GOOGLE_API_KEY=your_google_api_key_here

# Optional but recommended
NEWS_API_KEY=your_news_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here

# Agent Configuration (optional)
GEMINI_MODEL=gemini-1.5-pro
AGENT_MAX_ITERATIONS=10
AGENT_VERBOSE=false
```

**Get API Keys:**
- [Google AI Studio](https://makersuite.google.com/app/apikey) - Required for Gemini
- [NewsAPI](https://newsapi.org/) - For financial news
- [Pinecone](https://www.pinecone.io/) - For cloud vector database (optional)

### 3. Run the Agent

```bash
# Interactive mode
python main.py

# Or run orchestrator directly
python -m financial_agent.agents.orchestrator

# With a specific query
python -m financial_agent.agents.orchestrator "What's Apple's current stock price?"
```

## 💡 Usage Examples

### Basic Query

```python
from financial_agent.agents import FinancialResearchAgent

# Initialize agent
agent = FinancialResearchAgent()

# Ask a question
result = agent.query("What is Tesla's P/E ratio and latest news?")
print(result["output"])
```

### Comprehensive Research

```python
# Deep dive into a stock
research = agent.research("NVDA", depth="deep")
print(research["summary"])
```

### Interactive Commands

```bash
You: What's Microsoft's current stock price?
Agent: [Fetches data and provides detailed analysis]

You: research TSLA
Agent: [Conducts comprehensive Tesla analysis]

You: report AAPL
Agent: [Generates professional report and saves to reports/]

You: clear
Agent: ✓ Conversation memory cleared
```

## 🛠️ Available Tools

The agent orchestrator coordinates these tools:

| Tool | Description | Example Query |
|------|-------------|---------------|
| **fetch_financial_news** | Recent news articles | "Latest NVIDIA news" |
| **fetch_stock_data** | Current price & metrics | "Apple stock price" |
| **fetch_historical_data** | Historical OHLCV data | "TSLA performance last 6 months" |
| **fetch_financial_metrics** | Fundamentals & ratios | "Microsoft profit margins" |
| **search_knowledge_base** | RAG document search | "EV market research" |
| **generate_report** | Professional reports (NEW!) | "report AAPL" |

## 📄 Report Generation

Generate professional research reports with a single command:

```bash
# Interactive mode
You: report TSLA

# Programmatic usage
from financial_agent.agents import FinancialResearchAgent
agent = FinancialResearchAgent()
report = agent.generate_report("AAPL", report_type="comprehensive")
```

**Report Features:**
- 📊 10 comprehensive sections (Executive Summary, Financial Analysis, etc.)
- 📝 Multiple formats (Markdown, HTML, JSON)
- 🎯 4 report types (comprehensive, quick, technical, fundamental)
- 🤖 AI-synthesized insights using Google Gemini
- 💾 Auto-save to `reports/` directory

## 📖 Documentation

- **[Orchestrator Guide](docs/ORCHESTRATOR.md)** - Comprehensive agent documentation
- **[Report Generator Guide](docs/REPORT_GENERATOR.md)** - Report generation documentation (NEW!)
- **[Setup Guide](docs/SETUP.md)** - Detailed installation instructions
- **[Migration Guide](docs/MIGRATION_GUIDE.md)** - OpenAI to Gemini migration

## 🧪 Testing

```bash
# Run orchestrator tests
python test_orchestrator.py

# Test configuration
python -m financial_agent.config

# Test individual tools
python -m financial_agent.tools.news_fetcher
python -m financial_agent.tools.stock_data_fetcher
python -m financial_agent.data.knowledge_base
```

## 🏗️ Architecture

```
User Query
    ↓
FinancialResearchAgent (Orchestrator)
    ↓
LangChain ReAct Agent
    ├→ Task Decomposition
    ├→ Tool Selection
    ├→ Sequential Execution
    └→ Result Synthesis
    ↓
Tools (executed as needed)
    ├→ News Fetcher (NewsAPI)
    ├→ Stock Data (Yahoo Finance)
    ├→ Historical Data (Yahoo Finance)
    ├→ Financial Metrics (Yahoo Finance)
    └→ Knowledge Base (ChromaDB/Pinecone)
    ↓
Google Gemini 1.5 Pro (Reasoning & Generation)
    ↓
Comprehensive Answer
```

## 🔧 Configuration

### Environment Variables

```bash
# LLM Configuration
GOOGLE_API_KEY=your_key
GEMINI_MODEL=gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2000

# Agent Configuration
AGENT_MAX_ITERATIONS=10
AGENT_VERBOSE=false
AGENT_TIMEOUT=300

# Data Sources
NEWS_API_KEY=your_key
PINECONE_API_KEY=your_key
```

### Programmatic Configuration

```python
agent = FinancialResearchAgent(
    model_name="gemini-1.5-pro",
    temperature=0.7,
    max_iterations=10,
    enable_knowledge_base=True,
    verbose=True
)
```

## 🚨 Troubleshooting

**Issue: API Quota Exceeded**
- Wait for quota reset or upgrade to paid tier
- Check usage: https://ai.dev/usage

**Issue: Import Errors**
```bash
pip install langchain langchain-google-genai chromadb
```

**Issue: Agent Timeout**
```python
agent = FinancialResearchAgent(max_iterations=15)
```

**Issue: Memory Leak**
```python
agent.clear_memory()  # Clear periodically
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional data sources (Bloomberg, Reuters)
- Technical indicators (RSI, MACD, Bollinger Bands)
- Portfolio optimization tools
- Sentiment analysis enhancements
- Visualization generation

## 📊 Performance

- **Response Time**: 3-15 seconds per query (depends on complexity)
- **API Limits**: 
  - Google Gemini Free: 60 req/min
  - NewsAPI Free: 100 req/day
  - Yahoo Finance: Unlimited
- **Memory**: ~200MB base, +50MB per tool

## 🔐 Security

- Store API keys in `.env` (never commit)
- Use environment variables in production
- Implement rate limiting for production use
- Monitor API usage and costs

## 📝 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built with [LangChain](https://python.langchain.com/)
- Powered by [Google Gemini](https://ai.google.dev/)
- Data from [Yahoo Finance](https://finance.yahoo.com/) & [NewsAPI](https://newsapi.org/)
- Vector database by [ChromaDB](https://www.trychroma.com/) & [Pinecone](https://www.pinecone.io/)
