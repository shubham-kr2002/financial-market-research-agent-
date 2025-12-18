"""
Pydantic models for API request and response validation.
"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


class QueryType(str, Enum):
    """Types of queries supported by the agent."""
    GENERAL = "general"
    COMPANY_ANALYSIS = "company_analysis"
    MARKET_RESEARCH = "market_research"
    STOCK_COMPARISON = "stock_comparison"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    TECHNICAL_ANALYSIS = "technical_analysis"


class ReportType(str, Enum):
    """Types of reports that can be generated."""
    COMPREHENSIVE = "comprehensive"
    QUICK = "quick"
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"


class ResearchDepth(str, Enum):
    """Depth of research analysis."""
    BASIC = "basic"
    STANDARD = "standard"
    DEEP = "deep"


# Request Models
class GeneralQueryRequest(BaseModel):
    """Request model for general financial queries."""
    query: str = Field(..., min_length=3, max_length=1000, description="The research question")
    include_history: bool = Field(default=False, description="Include conversation history")
    
    @validator('query')
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What are the top tech stocks to watch in 2025?",
                "include_history": False
            }
        }


class CompanyAnalysisRequest(BaseModel):
    """Request model for company-specific analysis."""
    ticker: str = Field(..., min_length=1, max_length=10, description="Stock ticker symbol")
    analysis_type: QueryType = Field(default=QueryType.COMPANY_ANALYSIS, description="Type of analysis")
    depth: ResearchDepth = Field(default=ResearchDepth.STANDARD, description="Analysis depth")
    include_competitors: bool = Field(default=True, description="Include competitor analysis")
    
    @validator('ticker')
    def validate_ticker(cls, v):
        return v.strip().upper()

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "analysis_type": "company_analysis",
                "depth": "standard",
                "include_competitors": True
            }
        }


class ReportGenerationRequest(BaseModel):
    """Request model for generating financial reports."""
    ticker: str = Field(..., min_length=1, max_length=10, description="Stock ticker symbol")
    report_type: ReportType = Field(default=ReportType.COMPREHENSIVE, description="Type of report")
    sections: Optional[List[str]] = Field(default=None, description="Specific sections to include")
    format: Literal["markdown", "html", "json"] = Field(default="markdown", description="Output format")
    save_to_file: bool = Field(default=True, description="Save report to file")
    
    @validator('ticker')
    def validate_ticker(cls, v):
        return v.strip().upper()

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "report_type": "comprehensive",
                "format": "markdown",
                "save_to_file": True
            }
        }


class MarketResearchRequest(BaseModel):
    """Request model for market research queries."""
    topic: str = Field(..., min_length=3, max_length=500, description="Research topic")
    depth: ResearchDepth = Field(default=ResearchDepth.STANDARD, description="Research depth")
    tickers: Optional[List[str]] = Field(default=None, max_items=10, description="Related stock tickers")
    
    @validator('topic')
    def validate_topic(cls, v):
        if not v.strip():
            raise ValueError("Topic cannot be empty")
        return v.strip()
    
    @validator('tickers')
    def validate_tickers(cls, v):
        if v:
            return [t.strip().upper() for t in v]
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Impact of AI on cloud computing stocks",
                "depth": "deep",
                "tickers": ["MSFT", "GOOGL", "AMZN"]
            }
        }


class StockComparisonRequest(BaseModel):
    """Request model for comparing multiple stocks."""
    tickers: List[str] = Field(..., min_items=2, max_items=5, description="Stock tickers to compare")
    metrics: Optional[List[str]] = Field(default=None, description="Specific metrics to compare")
    include_analysis: bool = Field(default=True, description="Include qualitative analysis")
    
    @validator('tickers')
    def validate_tickers(cls, v):
        return [t.strip().upper() for t in v]

    class Config:
        json_schema_extra = {
            "example": {
                "tickers": ["AAPL", "MSFT", "GOOGL"],
                "include_analysis": True
            }
        }


class TaskDecompositionRequest(BaseModel):
    """Request model for breaking down complex queries."""
    complex_query: str = Field(..., min_length=10, max_length=1000, description="Complex research question")
    
    @validator('complex_query')
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "complex_query": "Analyze Tesla's competitive position in the EV market and predict its stock performance for the next quarter"
            }
        }


# Response Models
class AgentResponse(BaseModel):
    """Base response model for agent queries."""
    success: bool = Field(..., description="Whether the request was successful")
    query: str = Field(..., description="Original query")
    response: str = Field(..., description="Agent's response")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    execution_time: Optional[float] = Field(None, description="Execution time in seconds")
    sources_used: Optional[List[str]] = Field(default=None, description="Data sources utilized")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "query": "What is Apple's current stock price?",
                "response": "Apple (AAPL) is currently trading at $195.50...",
                "timestamp": "2025-12-19T10:30:00Z",
                "execution_time": 2.34,
                "sources_used": ["Yahoo Finance", "News API"]
            }
        }


class ReportResponse(BaseModel):
    """Response model for report generation."""
    success: bool = Field(..., description="Whether report generation was successful")
    ticker: str = Field(..., description="Stock ticker")
    report_type: str = Field(..., description="Type of report generated")
    format: str = Field(..., description="Report format")
    content: Optional[str] = Field(None, description="Report content (if not saved to file)")
    file_path: Optional[str] = Field(None, description="Path to saved report file")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Generation timestamp")
    execution_time: Optional[float] = Field(None, description="Execution time in seconds")
    sections_included: Optional[List[str]] = Field(default=None, description="Report sections included")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "ticker": "AAPL",
                "report_type": "comprehensive",
                "format": "markdown",
                "file_path": "reports/AAPL_report_20251219.md",
                "timestamp": "2025-12-19T10:30:00Z",
                "execution_time": 15.67,
                "sections_included": ["executive_summary", "financial_analysis", "recommendations"]
            }
        }


class TaskDecompositionResponse(BaseModel):
    """Response model for task decomposition."""
    success: bool = Field(..., description="Whether decomposition was successful")
    original_query: str = Field(..., description="Original complex query")
    sub_tasks: List[str] = Field(..., description="Decomposed sub-tasks")
    estimated_complexity: str = Field(..., description="Estimated complexity level")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "original_query": "Analyze Tesla's position in EV market",
                "sub_tasks": [
                    "Fetch Tesla's current stock data and financial metrics",
                    "Research EV market trends and competition",
                    "Analyze Tesla's competitive advantages"
                ],
                "estimated_complexity": "high",
                "timestamp": "2025-12-19T10:30:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Response model for errors."""
    success: bool = Field(default=False, description="Always False for errors")
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "ValidationError",
                "message": "Invalid ticker symbol provided",
                "details": {"ticker": "Invalid format"},
                "timestamp": "2025-12-19T10:30:00Z"
            }
        }


class HealthCheckResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    dependencies: Dict[str, bool] = Field(..., description="Dependency status")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2025-12-19T10:30:00Z",
                "dependencies": {
                    "agent": True,
                    "report_generator": True,
                    "knowledge_base": True
                }
            }
        }


class ConversationHistoryResponse(BaseModel):
    """Response model for conversation history."""
    success: bool = Field(..., description="Whether retrieval was successful")
    messages: List[Dict[str, str]] = Field(..., description="Conversation messages")
    total_messages: int = Field(..., description="Total number of messages")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "messages": [
                    {"role": "user", "content": "What's Tesla's stock price?"},
                    {"role": "assistant", "content": "Tesla is trading at $245.67..."}
                ],
                "total_messages": 2,
                "timestamp": "2025-12-19T10:30:00Z"
            }
        }
