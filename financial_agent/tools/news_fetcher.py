"""
News Fetcher Tool for Financial Market Research Agent.
Fetches financial news articles using NewsAPI.
"""

import time
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from newsapi import NewsApiClient
from newsapi.newsapi_exception import NewsAPIException

from financial_agent.config import Config


class NewsArticle:
    """
    Data class representing a news article.
    """
    
    def __init__(
        self,
        title: str,
        description: Optional[str],
        source: str,
        published_at: str,
        url: str,
        author: Optional[str] = None,
        content: Optional[str] = None
    ):
        self.title = title
        self.description = description
        self.source = source
        self.published_at = published_at
        self.url = url
        self.author = author
        self.content = content
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert article to dictionary format."""
        return {
            "title": self.title,
            "description": self.description,
            "source": self.source,
            "published_at": self.published_at,
            "url": self.url,
            "author": self.author,
            "content": self.content
        }
    
    def __repr__(self) -> str:
        return f"NewsArticle(title='{self.title[:50]}...', source='{self.source}')"


class NewsAPIError(Exception):
    """Custom exception for NewsAPI errors."""
    pass


def fetch_financial_news(
    query: str,
    max_results: int = None,
    days_back: int = 7,
    language: str = "en",
    sort_by: str = "relevancy",
    max_retries: int = 3,
    retry_delay: int = 2
) -> List[NewsArticle]:
    """
    Fetch financial news articles related to a company or stock ticker.
    
    Args:
        query: Company name or stock ticker (e.g., "Apple", "AAPL", "Tesla Inc")
        max_results: Maximum number of articles to return (default from config)
        days_back: Number of days to look back for news (default: 7)
        language: Language code for articles (default: "en")
        sort_by: Sort order - "relevancy", "popularity", or "publishedAt"
        max_retries: Maximum number of retry attempts (default: 3)
        retry_delay: Delay in seconds between retries (default: 2)
    
    Returns:
        List[NewsArticle]: List of news articles
    
    Raises:
        NewsAPIError: If the API request fails after all retries
        ValueError: If API key is not configured
    """
    # Validate API key
    if not Config.NEWS_API_KEY:
        raise ValueError(
            "NEWS_API_KEY is not configured. "
            "Please set it in your .env file."
        )
    
    # Use config default if max_results not specified
    if max_results is None:
        max_results = Config.NEWS_MAX_RESULTS
    
    # Calculate date range
    to_date = datetime.now()
    from_date = to_date - timedelta(days=days_back)
    
    # Initialize NewsAPI client
    newsapi = NewsApiClient(api_key=Config.NEWS_API_KEY)
    
    # Retry logic
    last_error = None
    for attempt in range(max_retries):
        try:
            # Fetch articles using everything endpoint for more comprehensive search
            response = newsapi.get_everything(
                q=query,
                from_param=from_date.strftime("%Y-%m-%d"),
                to=to_date.strftime("%Y-%m-%d"),
                language=language,
                sort_by=sort_by,
                page_size=min(max_results, 100)  # API limit is 100
            )
            
            # Check if request was successful
            if response.get("status") != "ok":
                raise NewsAPIError(
                    f"API returned status: {response.get('status')}"
                )
            
            # Parse articles
            articles = _parse_articles(response.get("articles", []))
            
            return articles[:max_results]  # Ensure we don't exceed max_results
            
        except NewsAPIException as e:
            last_error = e
            error_msg = str(e)
            
            # Handle specific error codes
            if "apiKeyInvalid" in error_msg:
                raise NewsAPIError(
                    "Invalid NewsAPI key. Please check your configuration."
                ) from e
            elif "rateLimited" in error_msg:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (attempt + 1)
                    print(f"Rate limited. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise NewsAPIError(
                        "Rate limit exceeded. Please try again later."
                    ) from e
            elif "apiKeyMissing" in error_msg:
                raise NewsAPIError(
                    "NewsAPI key is missing. Please configure it in .env file."
                ) from e
            else:
                # Generic error - retry
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (attempt + 1)
                    print(f"Request failed: {error_msg}. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue
                    
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)
                print(f"Unexpected error: {str(e)}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
    
    # If we've exhausted all retries
    raise NewsAPIError(
        f"Failed to fetch news after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    ) from last_error


def _parse_articles(raw_articles: List[Dict]) -> List[NewsArticle]:
    """
    Parse raw article data from NewsAPI into NewsArticle objects.
    
    Args:
        raw_articles: List of article dictionaries from NewsAPI
    
    Returns:
        List[NewsArticle]: Parsed article objects
    """
    articles = []
    
    for article in raw_articles:
        try:
            # Extract source name
            source = article.get("source", {}).get("name", "Unknown")
            
            # Create NewsArticle object
            news_article = NewsArticle(
                title=article.get("title", "No title"),
                description=article.get("description"),
                source=source,
                published_at=article.get("publishedAt", ""),
                url=article.get("url", ""),
                author=article.get("author"),
                content=article.get("content")
            )
            
            articles.append(news_article)
            
        except Exception as e:
            # Skip articles that fail to parse
            print(f"Warning: Failed to parse article: {str(e)}")
            continue
    
    return articles


def fetch_top_business_news(
    country: str = None,
    max_results: int = None,
    category: str = None,
    max_retries: int = 3
) -> List[NewsArticle]:
    """
    Fetch top business/financial news headlines.
    
    Args:
        country: Country code (default from config)
        max_results: Maximum number of articles (default from config)
        category: News category (default from config)
        max_retries: Maximum retry attempts
    
    Returns:
        List[NewsArticle]: List of top news articles
    
    Raises:
        NewsAPIError: If the API request fails
        ValueError: If API key is not configured
    """
    if not Config.NEWS_API_KEY:
        raise ValueError(
            "NEWS_API_KEY is not configured. "
            "Please set it in your .env file."
        )
    
    # Use config defaults
    country = country or Config.NEWS_API_COUNTRY
    max_results = max_results or Config.NEWS_MAX_RESULTS
    category = category or Config.NEWS_API_CATEGORY
    
    newsapi = NewsApiClient(api_key=Config.NEWS_API_KEY)
    
    last_error = None
    for attempt in range(max_retries):
        try:
            response = newsapi.get_top_headlines(
                country=country,
                category=category,
                page_size=min(max_results, 100)
            )
            
            if response.get("status") != "ok":
                raise NewsAPIError(
                    f"API returned status: {response.get('status')}"
                )
            
            articles = _parse_articles(response.get("articles", []))
            return articles[:max_results]
            
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
    
    raise NewsAPIError(
        f"Failed to fetch top headlines after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    ) from last_error


def format_articles_for_display(articles: List[NewsArticle]) -> str:
    """
    Format articles for human-readable display.
    
    Args:
        articles: List of NewsArticle objects
    
    Returns:
        str: Formatted string representation of articles
    """
    if not articles:
        return "No articles found."
    
    output = []
    output.append(f"\nFound {len(articles)} article(s):\n")
    output.append("=" * 80)
    
    for i, article in enumerate(articles, 1):
        output.append(f"\n[{i}] {article.title}")
        output.append(f"    Source: {article.source}")
        output.append(f"    Date: {article.published_at}")
        
        if article.description:
            # Truncate long descriptions
            desc = article.description[:200]
            if len(article.description) > 200:
                desc += "..."
            output.append(f"    Description: {desc}")
        
        output.append(f"    URL: {article.url}")
        output.append("-" * 80)
    
    return "\n".join(output)


def format_articles_for_llm(articles: List[NewsArticle]) -> str:
    """
    Format articles for LLM consumption (compact, structured format).
    
    Args:
        articles: List of NewsArticle objects
    
    Returns:
        str: Formatted string optimized for LLM analysis
    """
    if not articles:
        return "No relevant news articles found."
    
    output = []
    output.append(f"Recent News Articles ({len(articles)} found):\n")
    
    for i, article in enumerate(articles, 1):
        output.append(f"{i}. Title: {article.title}")
        output.append(f"   Source: {article.source} | Date: {article.published_at}")
        
        if article.description:
            output.append(f"   Summary: {article.description}")
        
        output.append("")  # Empty line between articles
    
    return "\n".join(output)


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    # Test the news fetcher
    print("Testing News Fetcher Tool")
    print("=" * 80)
    
    try:
        # Test with a company name
        query = sys.argv[1] if len(sys.argv) > 1 else "Apple"
        print(f"\nFetching news for: {query}")
        
        articles = fetch_financial_news(
            query=query,
            max_results=5,
            days_back=7
        )
        
        print(format_articles_for_display(articles))
        
        print("\n" + "=" * 80)
        print("LLM Format:")
        print("=" * 80)
        print(format_articles_for_llm(articles))
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("Please set NEWS_API_KEY in your .env file.")
    except NewsAPIError as e:
        print(f"\n❌ NewsAPI Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
