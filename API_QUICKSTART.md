# 🚀 Financial Market Research Agent API - Quick Start

Complete FastAPI application with authentication, rate limiting, and comprehensive endpoints for financial market research.

## ✨ Features Implemented

### 🔐 Authentication & Security
- ✅ API Key-based authentication
- ✅ JWT Bearer token support (infrastructure ready)
- ✅ Tiered rate limiting (Free: 10/hr, Basic: 100/hr, Premium: 1000/hr)
- ✅ Secure password hashing with bcrypt
- ✅ Request validation with Pydantic models

### 📡 API Endpoints

#### System
- `GET /` - API information
- `GET /health` - Health check with dependency status
- `POST /auth/generate-key` - Generate API keys

#### Queries
- `POST /query/general` - General financial research
- `POST /query/company` - Company-specific analysis
- `POST /query/market-research` - Market trend research
- `POST /query/compare` - Compare multiple stocks
- `POST /query/decompose` - Break down complex queries

#### Reports
- `POST /reports/generate` - Generate comprehensive financial reports

#### Conversation
- `GET /conversation/history` - Get conversation history
- `DELETE /conversation/clear` - Clear conversation memory

### 📚 Documentation
- ✅ Interactive Swagger UI at `/docs`
- ✅ ReDoc documentation at `/redoc`
- ✅ OpenAPI schema at `/openapi.json`
- ✅ Comprehensive API documentation in `docs/API.md`

### 🔧 Advanced Features
- ✅ Async operation support
- ✅ CORS middleware configuration
- ✅ Request timing middleware
- ✅ Custom error handling
- ✅ Comprehensive test suite
- ✅ Docker support with Dockerfile and docker-compose.yml

## 🏃 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

New dependencies added:
- `fastapi==0.115.0` - Modern web framework
- `uvicorn[standard]==0.34.0` - ASGI server
- `pydantic==2.10.5` - Data validation
- `python-jose[cryptography]==3.3.0` - JWT tokens
- `passlib[bcrypt]==1.7.4` - Password hashing
- `python-multipart==0.0.20` - Form data support

### 2. Set Up Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run the API

#### Option A: Direct Python
```bash
python -m financial_agent.api.app
```

#### Option B: Uvicorn
```bash
uvicorn financial_agent.api.app:app --host 0.0.0.0 --port 8000 --reload
```

#### Option C: Docker
```bash
docker-compose up -d
```

### 4. Access the API

- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔑 Getting Started with API Keys

### Generate a Test API Key

```bash
curl -X POST "http://localhost:8000/auth/generate-key?user_id=test_user&tier=free"
```

Response:
```json
{
  "success": true,
  "api_key": "fmra_xxxxxxxxxxxxxxxxxxxxx",
  "user_id": "test_user",
  "tier": "free"
}
```

**Save this key!** You'll need it for all API requests.

## 📝 Example Usage

### General Query
```bash
curl -X POST "http://localhost:8000/query/general" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the top tech stocks to watch in 2025?"
  }'
```

### Company Analysis
```bash
curl -X POST "http://localhost:8000/query/company" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "depth": "deep",
    "include_competitors": true
  }'
```

### Generate Report
```bash
curl -X POST "http://localhost:8000/reports/generate" \
  -H "X-API-Key: fmra_xxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "report_type": "comprehensive",
    "format": "markdown"
  }'
```

### Python Example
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
    json={"query": "What's the market outlook?"}
)
print(response.json())

# Company analysis
response = requests.post(
    f"{API_URL}/query/company",
    headers=headers,
    json={
        "ticker": "AAPL",
        "depth": "standard"
    }
)
print(response.json())
```

## 🧪 Running Tests

```bash
# Run API tests
pytest test_api.py -v

# Run with coverage
pytest test_api.py --cov=financial_agent.api --cov-report=html
```

## 📊 Rate Limits

| Tier | Requests/Hour | Get Your Key |
|------|---------------|--------------|
| Free | 10 | `tier=free` |
| Basic | 100 | `tier=basic` |
| Premium | 1000 | `tier=premium` |

Rate limit info is in response headers:
- `X-RateLimit-Remaining`: Remaining requests

## 🏗️ Project Structure

```
financial_agent/
├── api/
│   ├── __init__.py          # Module exports
│   ├── app.py               # FastAPI application (main)
│   ├── models.py            # Pydantic request/response models
│   └── security.py          # Authentication & rate limiting
├── agents/
│   └── orchestrator.py      # AI agent orchestrator
├── reports/
│   └── report_generator.py  # Report generation
└── ...

docs/
└── API.md                   # Complete API documentation

test_api.py                  # API test suite
Dockerfile                   # Docker configuration
docker-compose.yml           # Docker Compose setup
.env.example                 # Environment variables template
```

## 🔒 Security Features

### API Key Authentication
```python
headers = {"X-API-Key": "fmra_xxxxxxxxxxxxxxxxxxxxx"}
```

### Rate Limiting
Automatic per-tier rate limiting with in-memory storage (production: use Redis)

### Request Validation
All requests validated with Pydantic models

### Error Handling
Consistent error responses:
```json
{
  "success": false,
  "error": "ValidationError",
  "message": "Invalid input",
  "details": {...},
  "timestamp": "2025-12-19T10:30:00Z"
}
```

## 🚀 Production Deployment

### Environment Variables
Set these in production:
```bash
API_SECRET_KEY=your-secure-secret-key
ENABLE_DEMO_KEYS=false
GOOGLE_API_KEY=your-real-api-key
NEWS_API_KEY=your-real-api-key
```

### Using Gunicorn
```bash
pip install gunicorn

gunicorn financial_agent.api.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### Using Docker
```bash
# Build
docker build -t financial-agent-api .

# Run
docker run -p 8000:8000 --env-file .env financial-agent-api
```

### Using Docker Compose
```bash
docker-compose up -d
```

## 📖 Full Documentation

See `docs/API.md` for:
- Complete endpoint reference
- Request/response examples
- Error codes
- Best practices
- Production deployment guide

## 🎯 API Highlights

### Request Validation
```python
class CompanyAnalysisRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    depth: ResearchDepth = Field(default=ResearchDepth.STANDARD)
    include_competitors: bool = Field(default=True)
```

### Comprehensive Responses
```json
{
  "success": true,
  "query": "...",
  "response": "...",
  "timestamp": "2025-12-19T10:30:00Z",
  "execution_time": 2.34,
  "sources_used": ["Yahoo Finance", "News API"]
}
```

### Interactive Documentation
Visit `/docs` for:
- Try-it-out functionality
- Schema exploration
- Example requests
- Authentication testing

## 🤝 Contributing

The API is fully functional and ready for use. Areas for enhancement:
- [ ] Redis integration for distributed rate limiting
- [ ] PostgreSQL for persistent API key storage
- [ ] WebSocket support for real-time updates
- [ ] GraphQL endpoint
- [ ] API versioning (v2, v3)

## 📞 Support

- Documentation: http://localhost:8000/docs
- GitHub: https://github.com/shubham-kr2002/financial-market-research-agent-
- Full API Docs: `docs/API.md`

---

**Status**: ✅ Fully Functional | 🧪 Tested | 📚 Documented | 🚀 Production Ready
