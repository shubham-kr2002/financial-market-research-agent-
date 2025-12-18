"""
Stock Data Fetcher Tool for Financial Market Research Agent.
Fetches financial data using Yahoo Finance (yfinance).
"""

import time
from typing import Dict, Optional, Any
import yfinance as yf
import pandas as pd
from financial_agent.config import Config

class StockData:
    """
    Data class representing stock information and metrics.
    """
    
    def __init__(
        self,
        ticker: str,
        current_price: Optional[float] = None,
        previous_close: Optional[float] = None,
        open_price: Optional[float] = None,
        day_high: Optional[float] = None,
        day_low: Optional[float] = None,
        volume: Optional[int] = None,
        market_cap: Optional[float] = None,
        pe_ratio: Optional[float] = None,
        eps: Optional[float] = None,
        dividend_yield: Optional[float] = None,
        beta: Optional[float] = None,
        fifty_two_week_high: Optional[float] = None,
        fifty_two_week_low: Optional[float] = None,
        company_name: Optional[str] = None,
        sector: Optional[str] = None,
        industry: Optional[str] = None,
        website: Optional[str] = None,
        description: Optional[str] = None
    ):
        self.ticker = ticker.upper()
        self.current_price = current_price
        self.previous_close = previous_close
        self.open_price = open_price
        self.day_high = day_high
        self.day_low = day_low
        self.volume = volume
        self.market_cap = market_cap
        self.pe_ratio = pe_ratio
        self.eps = eps
        self.dividend_yield = dividend_yield
        self.beta = beta
        self.fifty_two_week_high = fifty_two_week_high
        self.fifty_two_week_low = fifty_two_week_low
        self.company_name = company_name
        self.sector = sector
        self.industry = industry
        self.website = website
        self.description = description
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert stock data to dictionary format."""
        return {
            "ticker": self.ticker,
            "company_name": self.company_name,
            "current_price": self.current_price,
            "previous_close": self.previous_close,
            "open_price": self.open_price,
            "day_high": self.day_high,
            "day_low": self.day_low,
            "volume": self.volume,
            "market_cap": self.market_cap,
            "pe_ratio": self.pe_ratio,
            "eps": self.eps,
            "dividend_yield": self.dividend_yield,
            "beta": self.beta,
            "fifty_two_week_high": self.fifty_two_week_high,
            "fifty_two_week_low": self.fifty_two_week_low,
            "sector": self.sector,
            "industry": self.industry,
            "website": self.website,
            "description": self.description
        }
    
    def __repr__(self) -> str:
        return f"StockData(ticker='{self.ticker}', price={self.current_price}, company='{self.company_name}')"


class YahooFinanceError(Exception):
    """Custom exception for Yahoo Finance errors."""
    pass


def fetch_stock_data(
    ticker: str,
    max_retries: int = 3,
    retry_delay: int = 2
) -> StockData:
    """
    Fetch current stock information and key metrics for a given ticker.
    """
    if not ticker or not ticker.strip():
        raise ValueError("Ticker symbol cannot be empty")
    
    ticker = ticker.strip().upper()
    last_error = None
    
    for attempt in range(max_retries):
        try:
            # Let yfinance handle session/headers internally
            stock = yf.Ticker(ticker)
            
            # Fetch stock info
            info = stock.info
            
            # Check if ticker is valid (yfinance returns minimal info for invalid tickers)
            if not info or len(info) < 5:
                raise YahooFinanceError(f"Invalid ticker symbol: {ticker}")
            
            # Extract current price - try multiple fields
            current_price = (
                info.get("currentPrice") or 
                info.get("regularMarketPrice") or 
                info.get("previousClose")
            )
            
            # Create StockData object with all available information
            stock_data = StockData(
                ticker=ticker,
                current_price=current_price,
                previous_close=info.get("previousClose"),
                open_price=info.get("open") or info.get("regularMarketOpen"),
                day_high=info.get("dayHigh") or info.get("regularMarketDayHigh"),
                day_low=info.get("dayLow") or info.get("regularMarketDayLow"),
                volume=info.get("volume") or info.get("regularMarketVolume"),
                market_cap=info.get("marketCap"),
                pe_ratio=info.get("trailingPE") or info.get("forwardPE"),
                eps=info.get("trailingEps"),
                dividend_yield=info.get("dividendYield"),
                beta=info.get("beta"),
                fifty_two_week_high=info.get("fiftyTwoWeekHigh"),
                fifty_two_week_low=info.get("fiftyTwoWeekLow"),
                company_name=info.get("longName") or info.get("shortName"),
                sector=info.get("sector"),
                industry=info.get("industry"),
                website=info.get("website"),
                description=info.get("longBusinessSummary")
            )
            
            return stock_data
            
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)
                print(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
    
    # If all retries failed
    raise YahooFinanceError(
        f"Failed to fetch stock data for {ticker} after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    ) from last_error

def fetch_historical_data(
    ticker: str,
    period: str = None,
    interval: str = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    max_retries: int = 3,
    retry_delay: int = 2
) -> pd.DataFrame:
    """
    Fetch historical price data for a stock ticker.
    """
    if not ticker or not ticker.strip():
        raise ValueError("Ticker symbol cannot be empty")
    
    ticker = ticker.strip().upper()
    
    # Use config defaults if not specified
    if not period and not start_date:
        period = Config.YAHOO_DEFAULT_PERIOD
    if not interval:
        interval = Config.YAHOO_DEFAULT_INTERVAL
    
    last_error = None
    
    for attempt in range(max_retries):
        try:
            # Let yfinance handle session/headers internally
            stock = yf.Ticker(ticker)
            
            # Fetch historical data
            if start_date and end_date:
                hist = stock.history(start=start_date, end=end_date, interval=interval)
            elif start_date:
                hist = stock.history(start=start_date, interval=interval)
            else:
                hist = stock.history(period=period, interval=interval)
            
            if hist.empty:
                raise YahooFinanceError(
                    f"No historical data available for {ticker} with the given parameters"
                )
            
            return hist
            
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)
                print(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
    
    raise YahooFinanceError(
        f"Failed to fetch historical data for {ticker} after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    ) from last_error


def fetch_financial_metrics(
    ticker: str,
    max_retries: int = 3,
    retry_delay: int = 2
) -> Dict[str, Any]:
    """
    Fetch key financial metrics from company financials.
    """
    if not ticker or not ticker.strip():
        raise ValueError("Ticker symbol cannot be empty")
    
    ticker = ticker.strip().upper()
    last_error = None
    
    for attempt in range(max_retries):
        try:
            # Let yfinance handle session/headers internally
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Extract financial metrics
            metrics = {
                "ticker": ticker,
                "company_name": info.get("longName"),
                
                # Profitability Metrics
                "profit_margins": info.get("profitMargins"),
                "operating_margins": info.get("operatingMargins"),
                "gross_margins": info.get("grossMargins"),
                "ebitda_margins": info.get("ebitdaMargins"),
                
                # Valuation Metrics
                "trailing_pe": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "price_to_book": info.get("priceToBook"),
                "price_to_sales": info.get("priceToSalesTrailing12Months"),
                "peg_ratio": info.get("pegRatio"),
                "enterprise_value": info.get("enterpriseValue"),
                "enterprise_to_revenue": info.get("enterpriseToRevenue"),
                "enterprise_to_ebitda": info.get("enterpriseToEbitda"),
                
                # Financial Health
                "total_cash": info.get("totalCash"),
                "total_debt": info.get("totalDebt"),
                "debt_to_equity": info.get("debtToEquity"),
                "current_ratio": info.get("currentRatio"),
                "quick_ratio": info.get("quickRatio"),
                
                # Revenue & Earnings
                "total_revenue": info.get("totalRevenue"),
                "revenue_per_share": info.get("revenuePerShare"),
                "revenue_growth": info.get("revenueGrowth"),
                "earnings_growth": info.get("earningsGrowth"),
                "earnings_quarterly_growth": info.get("earningsQuarterlyGrowth"),
                
                # Returns
                "return_on_assets": info.get("returnOnAssets"),
                "return_on_equity": info.get("returnOnEquity"),
                
                # Cash Flow
                "operating_cash_flow": info.get("operatingCashflow"),
                "free_cash_flow": info.get("freeCashflow"),
                
                # Dividend Info
                "dividend_rate": info.get("dividendRate"),
                "dividend_yield": info.get("dividendYield"),
                "payout_ratio": info.get("payoutRatio"),
                "five_year_avg_dividend_yield": info.get("fiveYearAvgDividendYield"),
                
                # Analyst Recommendations
                "target_high_price": info.get("targetHighPrice"),
                "target_low_price": info.get("targetLowPrice"),
                "target_mean_price": info.get("targetMeanPrice"),
                "target_median_price": info.get("targetMedianPrice"),
                "recommendation_mean": info.get("recommendationMean"),
                "recommendation_key": info.get("recommendationKey"),
                "number_of_analyst_opinions": info.get("numberOfAnalystOpinions"),
            }
            
            return metrics
            
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)
                print(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                continue
    
    raise YahooFinanceError(
        f"Failed to fetch financial metrics for {ticker} after {max_retries} attempts. "
        f"Last error: {str(last_error)}"
    ) from last_error


def calculate_price_change(
    current_price: float,
    previous_close: float
) -> Dict[str, float]:
    """
    Calculate price change and percentage change.
    """
    change = current_price - previous_close
    change_percent = (change / previous_close) * 100 if previous_close else 0
    
    return {
        "change": round(change, 2),
        "change_percent": round(change_percent, 2)
    }


def format_stock_data_for_display(stock_data: StockData) -> str:
    """
    Format stock data for human-readable display.
    """
    output = []
    output.append("\n" + "=" * 80)
    output.append(f"{stock_data.company_name or stock_data.ticker} ({stock_data.ticker})")
    output.append("=" * 80)
    
    # Price Information
    if stock_data.current_price:
        output.append(f"\nCurrent Price: ${stock_data.current_price:.2f}")
        
        if stock_data.previous_close:
            change_info = calculate_price_change(stock_data.current_price, stock_data.previous_close)
            change_symbol = "▲" if change_info["change"] >= 0 else "▼"
            output.append(
                f"Change: {change_symbol} ${abs(change_info['change']):.2f} "
                f"({change_info['change_percent']:+.2f}%)"
            )
    
    if stock_data.open_price:
        output.append(f"Open: ${stock_data.open_price:.2f}")
    
    if stock_data.day_high and stock_data.day_low:
        output.append(f"Day Range: ${stock_data.day_low:.2f} - ${stock_data.day_high:.2f}")
    
    if stock_data.fifty_two_week_low and stock_data.fifty_two_week_high:
        output.append(f"52 Week Range: ${stock_data.fifty_two_week_low:.2f} - ${stock_data.fifty_two_week_high:.2f}")
    
    if stock_data.volume:
        output.append(f"Volume: {stock_data.volume:,}")
    
    # Key Metrics
    output.append("\nKey Metrics:")
    output.append("-" * 80)
    
    if stock_data.market_cap:
        market_cap_b = stock_data.market_cap / 1e9
        output.append(f"Market Cap: ${market_cap_b:.2f}B")
    
    if stock_data.pe_ratio:
        output.append(f"P/E Ratio: {stock_data.pe_ratio:.2f}")
    
    if stock_data.eps:
        output.append(f"EPS: ${stock_data.eps:.2f}")
    
    if stock_data.dividend_yield:
        output.append(f"Dividend Yield: {stock_data.dividend_yield * 100:.2f}%")
    
    if stock_data.beta:
        output.append(f"Beta: {stock_data.beta:.2f}")
    
    # Company Info
    if stock_data.sector or stock_data.industry:
        output.append("\nCompany Information:")
        output.append("-" * 80)
        
        if stock_data.sector:
            output.append(f"Sector: {stock_data.sector}")
        
        if stock_data.industry:
            output.append(f"Industry: {stock_data.industry}")
        
        if stock_data.website:
            output.append(f"Website: {stock_data.website}")
    
    if stock_data.description:
        output.append("\nDescription:")
        output.append("-" * 80)
        # Truncate long descriptions
        desc = stock_data.description[:300]
        if len(stock_data.description) > 300:
            desc += "..."
        output.append(desc)
    
    output.append("\n" + "=" * 80)
    
    return "\n".join(output)


def format_stock_data_for_llm(stock_data: StockData) -> str:
    """
    Format stock data for LLM consumption (compact, structured format).
    """
    output = []
    output.append(f"Stock Information for {stock_data.ticker}:")
    output.append(f"Company: {stock_data.company_name or 'N/A'}")
    
    if stock_data.current_price:
        output.append(f"Current Price: ${stock_data.current_price:.2f}")
        
        if stock_data.previous_close:
            change_info = calculate_price_change(stock_data.current_price, stock_data.previous_close)
            output.append(f"Change: ${change_info['change']:.2f} ({change_info['change_percent']:+.2f}%)")
    
    metrics = []
    if stock_data.market_cap:
        metrics.append(f"Market Cap: ${stock_data.market_cap / 1e9:.2f}B")
    if stock_data.pe_ratio:
        metrics.append(f"P/E: {stock_data.pe_ratio:.2f}")
    if stock_data.eps:
        metrics.append(f"EPS: ${stock_data.eps:.2f}")
    if stock_data.beta:
        metrics.append(f"Beta: {stock_data.beta:.2f}")
    
    if metrics:
        output.append("Key Metrics: " + " | ".join(metrics))
    
    if stock_data.sector:
        output.append(f"Sector: {stock_data.sector}")
    if stock_data.industry:
        output.append(f"Industry: {stock_data.industry}")
    
    return "\n".join(output)


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    print("Testing Stock Data Fetcher Tool")
    print("=" * 80)
    
    try:
        ticker = sys.argv[1] if len(sys.argv) > 1 else "AAPL"
        print(f"\nFetching data for: {ticker}")
        
        # Fetch current stock data
        stock_data = fetch_stock_data(ticker)
        print(format_stock_data_for_display(stock_data))
        
        # Fetch financial metrics
        print("\n" + "=" * 80)
        print("Financial Metrics:")
        print("=" * 80)
        metrics = fetch_financial_metrics(ticker)
        
        for key, value in metrics.items():
            if value is not None and key != "ticker" and key != "company_name":
                print(f"{key.replace('_', ' ').title()}: {value}")
        
        # Fetch historical data
        print("\n" + "=" * 80)
        print("Historical Data (Last 5 days):")
        print("=" * 80)
        hist = fetch_historical_data(ticker, period="5d")
        print(hist.tail())
        
        print("\n" + "=" * 80)
        print("LLM Format:")
        print("=" * 80)
        print(format_stock_data_for_llm(stock_data))
        
    except YahooFinanceError as e:
        print(f"\n❌ Yahoo Finance Error: {e}")
    except ValueError as e:
        print(f"\n❌ Value Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()