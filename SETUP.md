# Setup Instructions

## Installation

### 1. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Upgrade pip
```bash
pip install --upgrade pip
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Upgrade yfinance (Important!)
Yahoo Finance frequently updates their anti-bot measures. Always use the latest version:
```bash
pip install --upgrade yfinance
```

## Configuration

### 1. API Keys
Copy the `.env` file and add your API keys:

- **Google API Key** (Required): Get from https://makersuite.google.com/app/apikey
- **News API Key** (Optional): Get from https://newsapi.org/
- **Pinecone API Key** (Optional): Get from https://www.pinecone.io/
- **Alpha Vantage API Key** (Optional): Get from https://www.alphavantage.co/

### 2. Test Configuration
```bash
python3 -m financial_agent.config
```

## Testing Tools

### Test News Fetcher
```bash
python3 -m financial_agent.tools.news_fetcher "Tesla"
```

### Test Stock Data Fetcher
```bash
python3 -m financial_agent.tools.stock_data_fetcher TSLA
```

## Troubleshooting

### Yahoo Finance Blocking Issues
If you encounter `HTTPError` or `404` errors from Yahoo Finance:

1. **Update yfinance immediately:**
   ```bash
   pip install --upgrade yfinance
   ```

2. **Check yfinance version:**
   ```bash
   pip show yfinance
   ```
   Make sure you have version 0.2.40 or later.

3. **Clear cache:**
   ```bash
   rm -rf ~/.cache/py-yfinance/
   ```

### Rate Limiting
If you hit rate limits:
- Add delays between requests
- Use caching to avoid repeated calls
- Consider using Alpha Vantage as a fallback

### SSL Certificate Errors
If you encounter SSL errors:
```bash
pip install --upgrade certifi
```

## Running the Agent

```bash
python3 main.py
```

## Project Structure

```
financial_agent/
├── agents/          # Agent implementations
├── tools/           # Data fetching tools
│   ├── news_fetcher.py
│   └── stock_data_fetcher.py
├── data/            # Data storage
├── api/             # API integrations
└── config.py        # Configuration management
```

## Anti-Blocking Features

The stock data fetcher includes:
- Browser-like User-Agent headers
- Custom request sessions
- Automatic retry logic with exponential backoff
- Multiple fallback data fields

These features help avoid Yahoo Finance's anti-bot measures.
