"""
Authentication and security utilities for the API.
"""

import os
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

load_dotenv()

# Security configurations
SECRET_KEY = os.getenv("API_SECRET_KEY", secrets.token_urlsafe(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# API Key configuration
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# JWT Bearer configuration
security_bearer = HTTPBearer(auto_error=False)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory storage for demo (use database in production)
VALID_API_KEYS: Dict[str, Dict] = {}
RATE_LIMIT_STORAGE: Dict[str, list] = {}


class AuthenticationError(Exception):
    """Custom exception for authentication errors."""
    pass


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time
    
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token to verify
    
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def generate_api_key() -> str:
    """
    Generate a new API key.
    
    Returns:
        New API key string
    """
    return f"fmra_{secrets.token_urlsafe(32)}"


def register_api_key(api_key: str, user_id: str, tier: str = "free") -> None:
    """
    Register a new API key.
    
    Args:
        api_key: The API key to register
        user_id: User ID associated with the key
        tier: API tier (free, basic, premium)
    """
    VALID_API_KEYS[api_key] = {
        "user_id": user_id,
        "tier": tier,
        "created_at": datetime.utcnow(),
        "active": True
    }


def verify_api_key(api_key: Optional[str]) -> Dict:
    """
    Verify an API key.
    
    Args:
        api_key: API key to verify
    
    Returns:
        API key metadata
    
    Raises:
        HTTPException: If API key is invalid or missing
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required. Include X-API-Key header."
        )
    
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    key_data = VALID_API_KEYS[api_key]
    
    if not key_data.get("active", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key has been deactivated"
        )
    
    return key_data


async def get_api_key(api_key: Optional[str] = Security(api_key_header)) -> Dict:
    """
    FastAPI dependency to verify API key from header.
    
    Args:
        api_key: API key from request header
    
    Returns:
        API key metadata
    """
    return verify_api_key(api_key)


async def get_bearer_token(credentials: Optional[HTTPAuthorizationCredentials] = Security(security_bearer)) -> Dict:
    """
    FastAPI dependency to verify JWT bearer token.
    
    Args:
        credentials: Bearer token credentials
    
    Returns:
        Token payload
    
    Raises:
        HTTPException: If token is invalid or missing
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token is required"
        )
    
    token_data = verify_token(credentials.credentials)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    return token_data


# Rate limiting
class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 3600):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum requests allowed per window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
    
    def is_allowed(self, identifier: str) -> bool:
        """
        Check if a request is allowed.
        
        Args:
            identifier: User identifier (API key, user ID, etc.)
        
        Returns:
            True if request is allowed, False otherwise
        """
        now = datetime.utcnow()
        
        if identifier not in RATE_LIMIT_STORAGE:
            RATE_LIMIT_STORAGE[identifier] = []
        
        # Clean old requests outside the window
        cutoff = now - timedelta(seconds=self.window_seconds)
        RATE_LIMIT_STORAGE[identifier] = [
            req_time for req_time in RATE_LIMIT_STORAGE[identifier]
            if req_time > cutoff
        ]
        
        # Check if limit exceeded
        if len(RATE_LIMIT_STORAGE[identifier]) >= self.max_requests:
            return False
        
        # Add current request
        RATE_LIMIT_STORAGE[identifier].append(now)
        return True
    
    def get_remaining(self, identifier: str) -> int:
        """
        Get remaining requests for an identifier.
        
        Args:
            identifier: User identifier
        
        Returns:
            Number of remaining requests
        """
        if identifier not in RATE_LIMIT_STORAGE:
            return self.max_requests
        
        return max(0, self.max_requests - len(RATE_LIMIT_STORAGE[identifier]))


# Rate limiter instances for different tiers
RATE_LIMITERS = {
    "free": RateLimiter(max_requests=10, window_seconds=3600),  # 10 requests/hour
    "basic": RateLimiter(max_requests=100, window_seconds=3600),  # 100 requests/hour
    "premium": RateLimiter(max_requests=1000, window_seconds=3600),  # 1000 requests/hour
}


async def check_rate_limit(api_key_data: Dict = Security(get_api_key)) -> Dict:
    """
    FastAPI dependency to check rate limits.
    
    Args:
        api_key_data: API key metadata from authentication
    
    Returns:
        API key data if rate limit not exceeded
    
    Raises:
        HTTPException: If rate limit exceeded
    """
    tier = api_key_data.get("tier", "free")
    user_id = api_key_data.get("user_id")
    
    rate_limiter = RATE_LIMITERS.get(tier, RATE_LIMITERS["free"])
    
    if not rate_limiter.is_allowed(user_id):
        remaining = rate_limiter.get_remaining(user_id)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. {remaining} requests remaining in current window.",
            headers={"X-RateLimit-Remaining": str(remaining)}
        )
    
    return api_key_data


# Initialize demo API keys for testing
def init_demo_keys():
    """Initialize demo API keys for testing."""
    demo_keys = {
        "demo_free": ("user_free_001", "free"),
        "demo_basic": ("user_basic_001", "basic"),
        "demo_premium": ("user_premium_001", "premium"),
    }
    
    for key_name, (user_id, tier) in demo_keys.items():
        api_key = generate_api_key()
        register_api_key(api_key, user_id, tier)
        print(f"Demo API Key ({tier}): {api_key}")
