"""
Configuration module for Financial Market Research Agent.
Handles API keys, settings, and environment variables.
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Configuration class for the Financial Market Research Agent.
    Loads API keys and settings from environment variables.
    """
    
    # Google Gemini Configuration
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    GEMINI_TEMPERATURE: float = float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
    GEMINI_MAX_TOKENS: int = int(os.getenv("GEMINI_MAX_TOKENS", "2000"))
    
    # News API Configuration
    NEWS_API_KEY: Optional[str] = os.getenv("NEWS_API_KEY")
    NEWS_API_COUNTRY: str = os.getenv("NEWS_API_COUNTRY", "us")
    NEWS_API_CATEGORY: str = os.getenv("NEWS_API_CATEGORY", "business")
    NEWS_MAX_RESULTS: int = int(os.getenv("NEWS_MAX_RESULTS", "10"))
    
    # Yahoo Finance Configuration
    YAHOO_FINANCE_ENABLED: bool = os.getenv("YAHOO_FINANCE_ENABLED", "true").lower() == "true"
    YAHOO_DEFAULT_PERIOD: str = os.getenv("YAHOO_DEFAULT_PERIOD", "1mo")
    YAHOO_DEFAULT_INTERVAL: str = os.getenv("YAHOO_DEFAULT_INTERVAL", "1d")
    
    # Pinecone Configuration
    PINECONE_API_KEY: Optional[str] = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT: Optional[str] = os.getenv("PINECONE_ENVIRONMENT")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "financial-research")
    PINECONE_DIMENSION: int = int(os.getenv("PINECONE_DIMENSION", "1536"))
    PINECONE_METRIC: str = os.getenv("PINECONE_METRIC", "cosine")
    
    # Alpha Vantage Configuration (Alternative financial data source)
    ALPHA_VANTAGE_API_KEY: Optional[str] = os.getenv("ALPHA_VANTAGE_API_KEY")
    
    # Agent Configuration
    AGENT_MAX_ITERATIONS: int = int(os.getenv("AGENT_MAX_ITERATIONS", "10"))
    AGENT_VERBOSE: bool = os.getenv("AGENT_VERBOSE", "false").lower() == "true"
    AGENT_TIMEOUT: int = int(os.getenv("AGENT_TIMEOUT", "300"))  # seconds
    
    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///financial_agent.db")
    
    # Cache Configuration
    CACHE_ENABLED: bool = os.getenv("CACHE_ENABLED", "true").lower() == "true"
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))  # seconds (1 hour)
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/financial_agent.log")


def validate_config() -> tuple[bool, list[str]]:
    """
    Validate that all required API keys and settings are present.
    
    Returns:
        tuple[bool, list[str]]: (is_valid, list_of_missing_keys)
    """
    required_keys = {
        "GOOGLE_API_KEY": Config.GOOGLE_API_KEY,
    }
    
    optional_keys = {
        "NEWS_API_KEY": Config.NEWS_API_KEY,
        "PINECONE_API_KEY": Config.PINECONE_API_KEY,
        "PINECONE_ENVIRONMENT": Config.PINECONE_ENVIRONMENT,
        "ALPHA_VANTAGE_API_KEY": Config.ALPHA_VANTAGE_API_KEY,
    }
    
    missing_required = []
    missing_optional = []
    
    # Check required keys
    for key_name, key_value in required_keys.items():
        if not key_value:
            missing_required.append(key_name)
    
    # Check optional keys
    for key_name, key_value in optional_keys.items():
        if not key_value:
            missing_optional.append(key_name)
    
    # Configuration is valid if all required keys are present
    is_valid = len(missing_required) == 0
    
    all_missing = missing_required + missing_optional
    
    return is_valid, all_missing


def get_config_summary() -> Dict[str, Any]:
    """
    Get a summary of the current configuration (without exposing API keys).
    
    Returns:
        Dict[str, Any]: Configuration summary
    """
    def mask_key(key: Optional[str]) -> str:
        """Mask API key for display."""
        if not key:
            return "Not set"
        return f"{key[:8]}...{key[-4:]}" if len(key) > 12 else "***"
    
    return {
        "Google Gemini": {
            "API Key": mask_key(Config.GOOGLE_API_KEY),
            "Model": Config.GEMINI_MODEL,
            "Temperature": Config.GEMINI_TEMPERATURE,
            "Max Tokens": Config.GEMINI_MAX_TOKENS,
        },
        "News API": {
            "API Key": mask_key(Config.NEWS_API_KEY),
            "Country": Config.NEWS_API_COUNTRY,
            "Category": Config.NEWS_API_CATEGORY,
            "Max Results": Config.NEWS_MAX_RESULTS,
        },
        "Yahoo Finance": {
            "Enabled": Config.YAHOO_FINANCE_ENABLED,
            "Default Period": Config.YAHOO_DEFAULT_PERIOD,
            "Default Interval": Config.YAHOO_DEFAULT_INTERVAL,
        },
        "Pinecone": {
            "API Key": mask_key(Config.PINECONE_API_KEY),
            "Environment": Config.PINECONE_ENVIRONMENT or "Not set",
            "Index Name": Config.PINECONE_INDEX_NAME,
            "Dimension": Config.PINECONE_DIMENSION,
            "Metric": Config.PINECONE_METRIC,
        },
        "Alpha Vantage": {
            "API Key": mask_key(Config.ALPHA_VANTAGE_API_KEY),
        },
        "Agent": {
            "Max Iterations": Config.AGENT_MAX_ITERATIONS,
            "Verbose": Config.AGENT_VERBOSE,
            "Timeout": f"{Config.AGENT_TIMEOUT}s",
        },
        "Database": {
            "URL": Config.DATABASE_URL,
        },
        "Cache": {
            "Enabled": Config.CACHE_ENABLED,
            "TTL": f"{Config.CACHE_TTL}s",
        },
        "Logging": {
            "Level": Config.LOG_LEVEL,
            "File": Config.LOG_FILE,
        }
    }


def print_config_status():
    """
    Print the configuration status to console.
    """
    is_valid, missing_keys = validate_config()
    
    print("\n" + "=" * 60)
    print("Financial Market Research Agent - Configuration Status")
    print("=" * 60)
    
    if is_valid:
        print("\n✓ All required API keys are configured!")
    else:
        print("\n✗ Configuration incomplete - missing required keys:")
        for key in missing_keys:
            if key == "GOOGLE_API_KEY":
                print(f"  - {key} (REQUIRED)")
    
    if missing_keys:
        print("\nOptional keys not configured:")
        for key in missing_keys:
            if key not in ["GOOGLE_API_KEY"]:
                print(f"  - {key} (optional)")
    
    print("\n" + "-" * 60)
    print("Configuration Summary:")
    print("-" * 60)
    
    summary = get_config_summary()
    for service, settings in summary.items():
        print(f"\n{service}:")
        for setting, value in settings.items():
            print(f"  {setting}: {value}")
    
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    # When run directly, print configuration status
    print_config_status()
