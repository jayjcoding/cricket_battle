"""
Security utilities for authentication.

This module handles:
1. Password hashing (bcrypt) - Securely stores passwords
2. JWT token creation - Creates login tokens
3. JWT token verification - Validates tokens on protected routes
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from pydantic import BaseModel


# =============================================================================
# CONFIGURATION
# =============================================================================

# Secret key for signing JWT tokens
# In production, this should be a long random string stored in environment variables!
# You can generate one with: openssl rand -hex 32
SECRET_KEY = "your-super-secret-key-change-this-in-production-make-it-very-long-and-random"

# Algorithm used for JWT signing
# HS256 = HMAC with SHA-256 (symmetric - same key for signing and verifying)
ALGORITHM = "HS256"

# Token expiration time (in minutes)
# After this time, user needs to login again
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days


# =============================================================================
# PASSWORD HASHING (using bcrypt directly for better compatibility)
# =============================================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hash.
    
    How it works:
    1. Takes the plain password user entered
    2. Hashes it using the same salt from the stored hash
    3. Compares the result with the stored hash
    
    Args:
        plain_password: The password user typed (e.g., "cricket123")
        hashed_password: The hash stored in database (e.g., "$2b$12$...")
    
    Returns:
        True if password matches, False otherwise
    """
    # Encode strings to bytes (bcrypt works with bytes)
    password_bytes = plain_password.encode('utf-8')
    hash_bytes = hashed_password.encode('utf-8')
    
    # bcrypt.checkpw compares password against hash
    return bcrypt.checkpw(password_bytes, hash_bytes)


def get_password_hash(password: str) -> str:
    """
    Hash a password for storage.
    
    How it works:
    1. Generates a random "salt" (extra random data)
    2. Combines password + salt
    3. Runs through bcrypt algorithm multiple times (slow on purpose!)
    4. Returns the hash (includes the salt for later verification)
    
    Args:
        password: Plain text password to hash
    
    Returns:
        Bcrypt hash string (safe to store in database)
    
    Example:
        hash1 = get_password_hash("cricket123")  # "$2b$12$abc..."
        hash2 = get_password_hash("cricket123")  # "$2b$12$xyz..." (different!)
        # Same password = different hashes (because of random salt)
        # But verify_password("cricket123", hash1) == True
    """
    # Encode password to bytes
    password_bytes = password.encode('utf-8')
    
    # Generate salt and hash
    # gensalt(rounds=12) means 2^12 iterations (good balance of security/speed)
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    
    # Return as string (decode from bytes)
    return hashed.decode('utf-8')


# =============================================================================
# JWT TOKEN HANDLING
# =============================================================================

class TokenData(BaseModel):
    """Data extracted from a JWT token."""
    user_id: Optional[int] = None
    email: Optional[str] = None


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    How it works:
    1. Takes user data (like user_id, email)
    2. Adds expiration time
    3. Signs it with our SECRET_KEY
    4. Returns the encoded token string
    
    Args:
        data: Dictionary of claims to include in token
              Example: {"sub": "user@email.com", "user_id": 42}
        expires_delta: Optional custom expiration time
    
    Returns:
        Encoded JWT token string
    
    Example:
        token = create_access_token({"sub": "jay@gmail.com", "user_id": 1})
        # Returns: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    """
    # Copy data so we don't modify the original
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Add expiration to the token payload
    # "exp" is a standard JWT claim that libraries automatically check
    to_encode.update({"exp": expire})
    
    # Create the token!
    # jwt.encode() does: HEADER + PAYLOAD + sign(HEADER + PAYLOAD, SECRET_KEY)
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt


def verify_token(token: str) -> Optional[TokenData]:
    """
    Verify and decode a JWT token.
    
    How it works:
    1. Splits token into header, payload, signature
    2. Recreates signature using header + payload + SECRET_KEY
    3. Compares with provided signature
    4. If match, token is valid and we return the data
    
    Args:
        token: The JWT token string to verify
    
    Returns:
        TokenData with user info if valid, None if invalid
    """
    try:
        # Decode and verify the token
        # This also automatically checks if token is expired!
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Extract user info from payload
        # "sub" (subject) is the standard JWT claim for user identifier
        email: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        
        if email is None:
            return None
        
        return TokenData(user_id=user_id, email=email)
        
    except JWTError:
        # Token is invalid (bad signature, expired, malformed, etc.)
        return None
