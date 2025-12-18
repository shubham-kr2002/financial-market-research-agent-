"""
Tools module for financial market research.
Contains utility functions and tools for data collection and analysis.
"""

from financial_agent.tools.news_fetcher import (
    fetch_financial_news,
    fetch_top_business_news,
    format_articles_for_display,
    format_articles_for_llm,
    NewsArticle,
    NewsAPIError
)

from financial_agent.tools.stock_data_fetcher import (
    fetch_stock_data,
    fetch_historical_data,
    fetch_financial_metrics,
    calculate_price_change,
    format_stock_data_for_display,
    format_stock_data_for_llm,
    StockData,
    YahooFinanceError
)

__all__ = [
    # News fetcher
    "fetch_financial_news",
    "fetch_top_business_news",
    "format_articles_for_display",
    "format_articles_for_llm",
    "NewsArticle",
    "NewsAPIError",
    
    # Stock data fetcher
    "fetch_stock_data",
    "fetch_historical_data",
    "fetch_financial_metrics",
    "calculate_price_change",
    "format_stock_data_for_display",
    "format_stock_data_for_llm",
    "StockData",
    "YahooFinanceError"
]
