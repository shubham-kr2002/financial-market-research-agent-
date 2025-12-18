"""
API module for financial market research.
FastAPI application with authentication, rate limiting, and comprehensive endpoints.
"""

from financial_agent.api.app import app
from financial_agent.api.models import (
    GeneralQueryRequest,
    CompanyAnalysisRequest,
    ReportGenerationRequest,
    MarketResearchRequest,
    StockComparisonRequest,
    AgentResponse,
    ReportResponse,
    ErrorResponse
)
from financial_agent.api.security import (
    get_api_key,
    check_rate_limit,
    generate_api_key,
    register_api_key
)

__all__ = [
    'app',
    'GeneralQueryRequest',
    'CompanyAnalysisRequest',
    'ReportGenerationRequest',
    'MarketResearchRequest',
    'StockComparisonRequest',
    'AgentResponse',
    'ReportResponse',
    'ErrorResponse',
    'get_api_key',
    'check_rate_limit',
    'generate_api_key',
    'register_api_key'
]
