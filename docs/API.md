# Financial Market Research Agent API Documentation

## Overview

The Financial Market Research Agent API provides AI-powered financial market research and analysis capabilities through a RESTful interface. Built with FastAPI, it offers high performance, automatic API documentation, and comprehensive security features.

## Features

- 🔍 **General Research Queries** - Ask any financial market question
- 📊 **Company Analysis** - Deep dive into specific companies and stocks
- 📈 **Market Research** - Analyze market trends and sectors
- 🔄 **Stock Comparison** - Compare multiple stocks side-by-side
- 📝 **Report Generation** - Generate comprehensive financial reports
- 🧠 **Task Decomposition** - Break down complex queries into actionable steps
- 🔐 **Authentication** - API key-based authentication
- ⚡ **Rate Limiting** - Tiered rate limits (Free, Basic, Premium)
- 📚 **Auto Documentation** - Interactive Swagger UI and ReDoc

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Running the API

```bash
# Start the server
python -m financial_agent.api.app

# Or use uvicorn directly
uvicorn financial_agent.api.app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Get an API Key

```bash
# Generate a demo API key
curl -X POST "http://localhost:8000/auth/generate-key?user_id=test_user&tier=free"
```

Response:
```json
{
  "success": true,
  "api_key": "fmra_xxxxxxxxxxxxxxxxxxxxx",
  "user_id": "test_user",
  "tier": "free",
  "message": "Store this API key securely. It won't be shown again."
}
```

## Authentication

All endpoints (except `/health` and auth endpoints) require authentication via API key.

### API Key Header

Include your API key in the request header:

```
X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx
```

### Example Request

```bash
curl -X POST "http://localhost:8000/query/general" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the top tech stocks to watch in 2025?",
    "include_history": false
  }'
```

## Rate Limits

Different tiers have different rate limits:

| Tier | Requests/Hour | Use Case |
|------|---------------|----------|
| **Free** | 10 | Testing and development |
| **Basic** | 100 | Personal projects |
| **Premium** | 1000 | Production applications |

Rate limit information is included in response headers:
- `X-RateLimit-Remaining`: Remaining requests in current window

## API Endpoints

### System Endpoints

#### Health Check
```http
GET /health
```

No authentication required. Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-12-19T10:30:00Z",
  "dependencies": {
    "agent": true,
    "report_generator": true,
    "knowledge_base": true
  }
}
```

### Authentication Endpoints

#### Generate API Key
```http
POST /auth/generate-key?user_id={user_id}&tier={tier}
```

**Parameters:**
- `user_id` (required): User identifier
- `tier` (optional): API tier (free, basic, premium) - default: free

### Query Endpoints

#### 1. General Research Query

```http
POST /query/general
```

Ask any financial market research question.

**Request Body:**
```json
{
  "query": "What are the top tech stocks to watch in 2025?",
  "include_history": false
}
```

**Response:**
```json
{
  "success": true,
  "query": "What are the top tech stocks to watch in 2025?",
  "response": "Based on current market trends and analysis...",
  "timestamp": "2025-12-19T10:30:00Z",
  "execution_time": 2.34,
  "sources_used": ["Yahoo Finance", "News API", "Knowledge Base"]
}
```

#### 2. Company Analysis

```http
POST /query/company
```

Perform detailed analysis of a specific company.

**Request Body:**
```json
{
  "ticker": "AAPL",
  "analysis_type": "company_analysis",
  "depth": "standard",
  "include_competitors": true
}
```

**Parameters:**
- `ticker`: Stock ticker symbol (required)
- `analysis_type`: Type of analysis (default: company_analysis)
- `depth`: Analysis depth - basic, standard, deep (default: standard)
- `include_competitors`: Include competitor comparison (default: true)

#### 3. Market Research

```http
POST /query/market-research
```

Conduct market research on specific topics or sectors.

**Request Body:**
```json
{
  "topic": "Impact of AI on cloud computing stocks",
  "depth": "deep",
  "tickers": ["MSFT", "GOOGL", "AMZN"]
}
```

#### 4. Stock Comparison

```http
POST /query/compare
```

Compare multiple stocks side-by-side.

**Request Body:**
```json
{
  "tickers": ["AAPL", "MSFT", "GOOGL"],
  "metrics": ["P/E ratio", "revenue growth", "market cap"],
  "include_analysis": true
}
```

#### 5. Task Decomposition

```http
POST /query/decompose
```

Break down complex queries into manageable sub-tasks.

**Request Body:**
```json
{
  "complex_query": "Analyze Tesla's competitive position in the EV market and predict its stock performance for the next quarter"
}
```

**Response:**
```json
{
  "success": true,
  "original_query": "Analyze Tesla's competitive position...",
  "sub_tasks": [
    "Fetch Tesla's current stock data and financial metrics",
    "Research EV market trends and competition",
    "Analyze Tesla's competitive advantages",
    "Review recent news and analyst ratings",
    "Generate stock performance predictions"
  ],
  "estimated_complexity": "high",
  "timestamp": "2025-12-19T10:30:00Z"
}
```

### Report Generation Endpoints

#### Generate Financial Report

```http
POST /reports/generate
```

Generate a comprehensive financial report for a stock.

**Request Body:**
```json
{
  "ticker": "AAPL",
  "report_type": "comprehensive",
  "sections": null,
  "format": "markdown",
  "save_to_file": true
}
```

**Parameters:**
- `ticker`: Stock ticker symbol (required)
- `report_type`: comprehensive, quick, technical, fundamental (default: comprehensive)
- `sections`: Specific sections to include (optional, null = all sections)
- `format`: markdown, html, json (default: markdown)
- `save_to_file`: Save report to file (default: true)

**Response:**
```json
{
  "success": true,
  "ticker": "AAPL",
  "report_type": "comprehensive",
  "format": "markdown",
  "file_path": "reports/AAPL_report_20251219_103000.md",
  "timestamp": "2025-12-19T10:30:00Z",
  "execution_time": 15.67,
  "sections_included": [
    "executive_summary",
    "company_overview",
    "financial_analysis",
    "sentiment_analysis",
    "technical_analysis",
    "news_summary",
    "competitor_analysis",
    "risk_assessment",
    "investment_outlook",
    "recommendations"
  ]
}
```

### Conversation Management Endpoints

#### Get Conversation History

```http
GET /conversation/history
```

Retrieve conversation history from the agent.

**Response:**
```json
{
  "success": true,
  "messages": [
    {
      "role": "user",
      "content": "What's Tesla's stock price?"
    },
    {
      "role": "assistant",
      "content": "Tesla (TSLA) is currently trading at $245.67..."
    }
  ],
  "total_messages": 2,
  "timestamp": "2025-12-19T10:30:00Z"
}
```

#### Clear Conversation History

```http
DELETE /conversation/clear
```

Clear the agent's conversation memory.

## Error Handling

All errors follow a consistent format:

```json
{
  "success": false,
  "error": "ValidationError",
  "message": "Invalid ticker symbol provided",
  "details": {
    "ticker": "Invalid format"
  },
  "timestamp": "2025-12-19T10:30:00Z"
}
```

### Common HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid API key |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server-side error |

## Code Examples

### Python

```python
import requests

API_URL = "http://localhost:8000"
API_KEY = "fmra_xxxxxxxxxxxxxxxxxxxxx"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# General query
response = requests.post(
    f"{API_URL}/query/general",
    headers=headers,
    json={"query": "What are the top tech stocks?"}
)
print(response.json())

# Company analysis
response = requests.post(
    f"{API_URL}/query/company",
    headers=headers,
    json={"ticker": "AAPL", "depth": "deep"}
)
print(response.json())

# Generate report
response = requests.post(
    f"{API_URL}/reports/generate",
    headers=headers,
    json={"ticker": "AAPL", "report_type": "comprehensive"}
)
print(response.json())
```

### JavaScript (Node.js)

```javascript
const axios = require('axios');

const API_URL = 'http://localhost:8000';
const API_KEY = 'fmra_xxxxxxxxxxxxxxxxxxxxx';

const headers = {
  'X-API-Key': API_KEY,
  'Content-Type': 'application/json'
};

// General query
axios.post(`${API_URL}/query/general`, {
  query: 'What are the top tech stocks?'
}, { headers })
  .then(response => console.log(response.data))
  .catch(error => console.error(error));

// Company analysis
axios.post(`${API_URL}/query/company`, {
  ticker: 'AAPL',
  depth: 'deep'
}, { headers })
  .then(response => console.log(response.data))
  .catch(error => console.error(error));
```

### cURL

```bash
# General query
curl -X POST "http://localhost:8000/query/general" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the top tech stocks?"}'

# Company analysis
curl -X POST "http://localhost:8000/query/company" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "depth": "deep"}'

# Generate report
curl -X POST "http://localhost:8000/reports/generate" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL", "report_type": "comprehensive"}'
```

## Production Deployment

### Environment Variables

Create a `.env` file:

```bash
# API Configuration
API_SECRET_KEY=your-secret-key-here
ENABLE_DEMO_KEYS=false

# Google Gemini API
GOOGLE_API_KEY=your-google-api-key

# News API
NEWS_API_KEY=your-news-api-key

# Optional: Other APIs
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key
```

### Using Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "financial_agent.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t financial-agent-api .
docker run -p 8000:8000 --env-file .env financial-agent-api
```

### Using Gunicorn (Production)

```bash
pip install gunicorn

gunicorn financial_agent.api.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

## Best Practices

1. **Secure API Keys**: Never commit API keys to version control
2. **Rate Limiting**: Implement appropriate rate limits for your use case
3. **Error Handling**: Always check response status and handle errors gracefully
4. **Caching**: Consider caching frequently requested data
5. **Monitoring**: Set up logging and monitoring for production deployments
6. **CORS**: Configure CORS appropriately for your frontend domains

## Support

For issues, questions, or contributions:
- GitHub: https://github.com/shubham-kr2002/financial-market-research-agent-
- Documentation: http://localhost:8000/docs

## License

This project is licensed under the MIT License.
