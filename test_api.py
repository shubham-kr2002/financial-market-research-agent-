"""
Test suite for the Financial Market Research Agent API.
"""

import pytest
from fastapi.testclient import TestClient
from financial_agent.api.app import app
from financial_agent.api.security import register_api_key, generate_api_key

# Create test client
client = TestClient(app)

# Test API key
TEST_API_KEY = None


@pytest.fixture(scope="module", autouse=True)
def setup_test_api_key():
    """Set up a test API key before running tests."""
    global TEST_API_KEY
    TEST_API_KEY = generate_api_key()
    register_api_key(TEST_API_KEY, "test_user", "premium")
    print(f"\n✓ Test API Key: {TEST_API_KEY}")
    yield
    print("\n✓ Tests completed")


def get_headers():
    """Get headers with test API key."""
    return {"X-API-Key": TEST_API_KEY}


class TestSystemEndpoints:
    """Test system endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Financial Market Research Agent API"
        assert data["version"] == "1.0.0"
        assert "documentation" in data
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "version" in data
        assert "dependencies" in data
        assert isinstance(data["dependencies"], dict)


class TestAuthentication:
    """Test authentication endpoints."""
    
    def test_generate_api_key(self):
        """Test API key generation."""
        response = client.post(
            "/auth/generate-key",
            params={"user_id": "new_user", "tier": "free"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "api_key" in data
        assert data["api_key"].startswith("fmra_")
        assert data["tier"] == "free"
    
    def test_generate_api_key_invalid_tier(self):
        """Test API key generation with invalid tier."""
        response = client.post(
            "/auth/generate-key",
            params={"user_id": "new_user", "tier": "invalid"}
        )
        assert response.status_code == 400
    
    def test_missing_api_key(self):
        """Test request without API key."""
        response = client.post(
            "/query/general",
            json={"query": "Test query"}
        )
        assert response.status_code == 401
    
    def test_invalid_api_key(self):
        """Test request with invalid API key."""
        response = client.post(
            "/query/general",
            headers={"X-API-Key": "invalid_key"},
            json={"query": "Test query"}
        )
        assert response.status_code == 401


class TestQueryEndpoints:
    """Test query endpoints."""
    
    def test_general_query(self):
        """Test general query endpoint."""
        response = client.post(
            "/query/general",
            headers=get_headers(),
            json={
                "query": "What is the current market outlook?",
                "include_history": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "query" in data
        assert "response" in data
        assert "execution_time" in data
    
    def test_general_query_validation(self):
        """Test general query with invalid input."""
        response = client.post(
            "/query/general",
            headers=get_headers(),
            json={"query": ""}  # Empty query
        )
        assert response.status_code == 422  # Validation error
    
    def test_company_analysis(self):
        """Test company analysis endpoint."""
        response = client.post(
            "/query/company",
            headers=get_headers(),
            json={
                "ticker": "AAPL",
                "analysis_type": "company_analysis",
                "depth": "standard",
                "include_competitors": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "AAPL" in data["query"].upper()
    
    def test_market_research(self):
        """Test market research endpoint."""
        response = client.post(
            "/query/market-research",
            headers=get_headers(),
            json={
                "topic": "AI impact on tech stocks",
                "depth": "standard",
                "tickers": ["MSFT", "GOOGL"]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "topic" in data["query"].lower() or "AI" in data["query"]
    
    def test_stock_comparison(self):
        """Test stock comparison endpoint."""
        response = client.post(
            "/query/compare",
            headers=get_headers(),
            json={
                "tickers": ["AAPL", "MSFT"],
                "include_analysis": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "AAPL" in data["query"] or "MSFT" in data["query"]
    
    def test_task_decomposition(self):
        """Test task decomposition endpoint."""
        response = client.post(
            "/query/decompose",
            headers=get_headers(),
            json={
                "complex_query": "Analyze Tesla's position in the EV market and predict stock performance"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "sub_tasks" in data
        assert isinstance(data["sub_tasks"], list)
        assert len(data["sub_tasks"]) > 0
        assert "estimated_complexity" in data


class TestReportEndpoints:
    """Test report generation endpoints."""
    
    def test_generate_report(self):
        """Test report generation endpoint."""
        response = client.post(
            "/reports/generate",
            headers=get_headers(),
            json={
                "ticker": "AAPL",
                "report_type": "comprehensive",
                "format": "markdown",
                "save_to_file": True
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["ticker"] == "AAPL"
        assert data["report_type"] == "comprehensive"
        assert "execution_time" in data
    
    def test_generate_report_invalid_ticker(self):
        """Test report generation with invalid ticker."""
        response = client.post(
            "/reports/generate",
            headers=get_headers(),
            json={
                "ticker": "",  # Empty ticker
                "report_type": "comprehensive"
            }
        )
        assert response.status_code == 422  # Validation error


class TestConversationEndpoints:
    """Test conversation management endpoints."""
    
    def test_get_conversation_history(self):
        """Test getting conversation history."""
        response = client.get(
            "/conversation/history",
            headers=get_headers()
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "messages" in data
        assert isinstance(data["messages"], list)
        assert "total_messages" in data
    
    def test_clear_conversation(self):
        """Test clearing conversation history."""
        response = client.delete(
            "/conversation/clear",
            headers=get_headers()
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "message" in data


class TestRateLimiting:
    """Test rate limiting functionality."""
    
    def test_rate_limit_not_exceeded(self):
        """Test that requests within rate limit succeed."""
        # Premium tier has 1000 requests/hour, so this should pass
        response = client.post(
            "/query/general",
            headers=get_headers(),
            json={"query": "Test rate limit"}
        )
        assert response.status_code == 200
    
    def test_rate_limit_headers(self):
        """Test that rate limit info is in headers."""
        response = client.post(
            "/query/general",
            headers=get_headers(),
            json={"query": "Test headers"}
        )
        # Check for process time header
        assert "x-process-time" in response.headers


class TestRequestValidation:
    """Test request validation."""
    
    def test_invalid_json(self):
        """Test request with invalid JSON."""
        response = client.post(
            "/query/general",
            headers={**get_headers(), "Content-Type": "application/json"},
            data="invalid json"
        )
        assert response.status_code == 422
    
    def test_missing_required_field(self):
        """Test request with missing required field."""
        response = client.post(
            "/query/company",
            headers=get_headers(),
            json={}  # Missing ticker
        )
        assert response.status_code == 422
    
    def test_invalid_enum_value(self):
        """Test request with invalid enum value."""
        response = client.post(
            "/query/company",
            headers=get_headers(),
            json={
                "ticker": "AAPL",
                "depth": "invalid_depth"  # Invalid enum value
            }
        )
        assert response.status_code == 422


class TestErrorHandling:
    """Test error handling."""
    
    def test_404_not_found(self):
        """Test 404 for non-existent endpoint."""
        response = client.get("/nonexistent")
        assert response.status_code == 404
    
    def test_method_not_allowed(self):
        """Test 405 for wrong HTTP method."""
        response = client.get("/query/general")  # Should be POST
        assert response.status_code == 405


def test_openapi_schema():
    """Test that OpenAPI schema is generated correctly."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "openapi" in schema
    assert "info" in schema
    assert "paths" in schema
    assert schema["info"]["title"] == "Financial Market Research Agent API"


def test_docs_available():
    """Test that documentation endpoints are accessible."""
    # Swagger UI
    response = client.get("/docs")
    assert response.status_code == 200
    
    # ReDoc
    response = client.get("/redoc")
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
