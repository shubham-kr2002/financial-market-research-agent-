"""
FastAPI application for Financial Market Research Agent.
Provides REST API endpoints for querying financial data and generating reports.
"""

import os
import time
import asyncio
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, Security, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi

from financial_agent.agents.orchestrator import FinancialResearchAgent
from financial_agent.reports.report_generator import ReportGenerator, ReportSection
from financial_agent.api.models import (
    GeneralQueryRequest, CompanyAnalysisRequest, ReportGenerationRequest,
    MarketResearchRequest, StockComparisonRequest, TaskDecompositionRequest,
    AgentResponse, ReportResponse, TaskDecompositionResponse, ErrorResponse,
    HealthCheckResponse, ConversationHistoryResponse, QueryType, ResearchDepth
)
from financial_agent.api.security import (
    get_api_key, check_rate_limit, init_demo_keys, generate_api_key,
    register_api_key, create_access_token
)

# Global instances
agent: Optional[FinancialResearchAgent] = None
report_generator: Optional[ReportGenerator] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global agent, report_generator
    
    # Startup
    print("🚀 Initializing Financial Market Research Agent API...")
    
    try:
        agent = FinancialResearchAgent()
        report_generator = ReportGenerator()
        
        # Initialize demo API keys
        if os.getenv("ENABLE_DEMO_KEYS", "true").lower() == "true":
            init_demo_keys()
        
        print("✅ Agent initialized successfully")
        print("✅ Report generator initialized successfully")
        print("📡 API is ready to accept requests")
        
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🔄 Shutting down API...")
    agent = None
    report_generator = None
    print("✅ Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Financial Market Research Agent API",
    description="""
    AI-powered financial market research assistant with comprehensive analysis capabilities.
    
    ## Features
    
    * 🔍 **General Research Queries** - Ask any financial market question
    * 📊 **Company Analysis** - Deep dive into specific companies and stocks
    * 📈 **Market Research** - Analyze market trends and sectors
    * 🔄 **Stock Comparison** - Compare multiple stocks side-by-side
    * 📝 **Report Generation** - Generate comprehensive financial reports
    * 🧠 **Task Decomposition** - Break down complex queries into actionable steps
    
    ## Authentication
    
    All endpoints require API key authentication via `X-API-Key` header.
    
    ## Rate Limits
    
    - **Free Tier**: 10 requests/hour
    - **Basic Tier**: 100 requests/hour
    - **Premium Tier**: 1000 requests/hour
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom OpenAPI schema
def custom_openapi():
    """Customize OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Financial Market Research Agent API",
        version="1.0.0",
        description="AI-powered financial research and analysis API",
        routes=app.routes,
    )
    
    # Add security schemes
    openapi_schema["components"]["securitySchemes"] = {
        "APIKey": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key"
        }
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Middleware for request timing
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add execution time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.__class__.__name__,
            message=exc.detail,
            details={"status_code": exc.status_code}
        ).model_dump()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error=exc.__class__.__name__,
            message="An internal server error occurred",
            details={"error": str(exc)}
        ).model_dump()
    )


# Health check endpoint (no auth required)
@app.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["System"],
    summary="Health Check",
    description="Check the health status of the API and its dependencies"
)
async def health_check():
    """Check API health and dependency status."""
    dependencies = {
        "agent": agent is not None,
        "report_generator": report_generator is not None,
        "knowledge_base": True  # Add actual check if needed
    }
    
    all_healthy = all(dependencies.values())
    
    return HealthCheckResponse(
        status="healthy" if all_healthy else "degraded",
        version="1.0.0",
        dependencies=dependencies
    )


# Authentication endpoints
@app.post(
    "/auth/generate-key",
    tags=["Authentication"],
    summary="Generate API Key",
    description="Generate a new API key (demo endpoint - implement proper registration in production)"
)
async def generate_new_api_key(user_id: str, tier: str = "free"):
    """Generate a new API key."""
    if tier not in ["free", "basic", "premium"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid tier. Must be 'free', 'basic', or 'premium'"
        )
    
    api_key = generate_api_key()
    register_api_key(api_key, user_id, tier)
    
    return {
        "success": True,
        "api_key": api_key,
        "user_id": user_id,
        "tier": tier,
        "message": "Store this API key securely. It won't be shown again."
    }


# Query endpoints
@app.post(
    "/query/general",
    response_model=AgentResponse,
    tags=["Queries"],
    summary="General Research Query",
    description="Ask any financial market research question"
)
async def general_query(
    request: GeneralQueryRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Handle general financial research queries."""
    start_time = time.time()
    
    try:
        response = agent.query(request.query)
        
        execution_time = time.time() - start_time
        
        return AgentResponse(
            success=True,
            query=request.query,
            response=response,
            execution_time=execution_time,
            sources_used=["Yahoo Finance", "News API", "Knowledge Base"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query processing failed: {str(e)}"
        )


@app.post(
    "/query/company",
    response_model=AgentResponse,
    tags=["Queries"],
    summary="Company Analysis",
    description="Analyze a specific company or stock"
)
async def company_analysis(
    request: CompanyAnalysisRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Perform company-specific analysis."""
    start_time = time.time()
    
    try:
        # Build detailed query based on parameters
        query = f"Provide a {request.depth.value} analysis of {request.ticker}"
        
        if request.include_competitors:
            query += " including competitor comparison"
        
        response = agent.research(
            topic=query,
            depth=request.depth.value
        )
        
        execution_time = time.time() - start_time
        
        return AgentResponse(
            success=True,
            query=query,
            response=response,
            execution_time=execution_time,
            sources_used=["Yahoo Finance", "Financial Metrics", "News API"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Company analysis failed: {str(e)}"
        )


@app.post(
    "/query/market-research",
    response_model=AgentResponse,
    tags=["Queries"],
    summary="Market Research",
    description="Conduct market research on specific topics or sectors"
)
async def market_research(
    request: MarketResearchRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Conduct market research."""
    start_time = time.time()
    
    try:
        query = request.topic
        if request.tickers:
            query += f" focusing on {', '.join(request.tickers)}"
        
        response = agent.research(
            topic=query,
            depth=request.depth.value
        )
        
        execution_time = time.time() - start_time
        
        return AgentResponse(
            success=True,
            query=query,
            response=response,
            execution_time=execution_time,
            sources_used=["Yahoo Finance", "News API", "Knowledge Base"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Market research failed: {str(e)}"
        )


@app.post(
    "/query/compare",
    response_model=AgentResponse,
    tags=["Queries"],
    summary="Stock Comparison",
    description="Compare multiple stocks side-by-side"
)
async def stock_comparison(
    request: StockComparisonRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Compare multiple stocks."""
    start_time = time.time()
    
    try:
        tickers_str = ", ".join(request.tickers)
        query = f"Compare the following stocks: {tickers_str}"
        
        if request.metrics:
            query += f" focusing on metrics: {', '.join(request.metrics)}"
        
        response = agent.research(topic=query, depth="standard")
        
        execution_time = time.time() - start_time
        
        return AgentResponse(
            success=True,
            query=query,
            response=response,
            execution_time=execution_time,
            sources_used=["Yahoo Finance", "Financial Metrics"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Stock comparison failed: {str(e)}"
        )


@app.post(
    "/query/decompose",
    response_model=TaskDecompositionResponse,
    tags=["Queries"],
    summary="Task Decomposition",
    description="Break down complex queries into manageable sub-tasks"
)
async def decompose_task(
    request: TaskDecompositionRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Decompose complex queries into sub-tasks."""
    try:
        sub_tasks = agent.decompose_task(request.complex_query)
        
        # Estimate complexity based on number of sub-tasks
        complexity = "low" if len(sub_tasks) <= 2 else "medium" if len(sub_tasks) <= 4 else "high"
        
        return TaskDecompositionResponse(
            success=True,
            original_query=request.complex_query,
            sub_tasks=sub_tasks,
            estimated_complexity=complexity
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Task decomposition failed: {str(e)}"
        )


# Report generation endpoints
@app.post(
    "/reports/generate",
    response_model=ReportResponse,
    tags=["Reports"],
    summary="Generate Financial Report",
    description="Generate a comprehensive financial report for a stock"
)
async def generate_report(
    request: ReportGenerationRequest,
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Generate financial report."""
    start_time = time.time()
    
    try:
        # Generate report using orchestrator
        file_path = agent.generate_report(
            ticker=request.ticker,
            report_type=request.report_type.value,
            save_path=f"reports/{request.ticker}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        
        execution_time = time.time() - start_time
        
        # Read content if not saving to file
        content = None
        if not request.save_to_file and file_path:
            try:
                with open(file_path + ".md", "r") as f:
                    content = f.read()
            except:
                pass
        
        return ReportResponse(
            success=True,
            ticker=request.ticker,
            report_type=request.report_type.value,
            format=request.format,
            content=content,
            file_path=file_path if request.save_to_file else None,
            execution_time=execution_time,
            sections_included=request.sections or ["all"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}"
        )


# Conversation management
@app.get(
    "/conversation/history",
    response_model=ConversationHistoryResponse,
    tags=["Conversation"],
    summary="Get Conversation History",
    description="Retrieve conversation history from the agent"
)
async def get_conversation_history(
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Get conversation history."""
    try:
        history = agent.get_conversation_history()
        
        # Parse history into messages
        messages = []
        if history:
            # Split by turns (simple parsing)
            parts = history.split("\n")
            for part in parts:
                if part.strip():
                    if part.startswith("Human:"):
                        messages.append({"role": "user", "content": part.replace("Human:", "").strip()})
                    elif part.startswith("AI:"):
                        messages.append({"role": "assistant", "content": part.replace("AI:", "").strip()})
        
        return ConversationHistoryResponse(
            success=True,
            messages=messages,
            total_messages=len(messages)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve history: {str(e)}"
        )


@app.delete(
    "/conversation/clear",
    tags=["Conversation"],
    summary="Clear Conversation History",
    description="Clear the agent's conversation memory"
)
async def clear_conversation(
    api_key_data: Dict = Depends(check_rate_limit)
):
    """Clear conversation history."""
    try:
        agent.clear_memory()
        return {
            "success": True,
            "message": "Conversation history cleared successfully"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear history: {str(e)}"
        )


# Root endpoint
@app.get("/", tags=["System"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Financial Market Research Agent API",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "financial_agent.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
