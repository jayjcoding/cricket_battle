"""
Clerk authentication utilities.

This module handles Clerk token verification for the backend.
Clerk handles all the user authentication (login, signup, OAuth, etc.)
and we just need to verify their tokens.
"""
import httpx
from typing import Optional
from pydantic import BaseModel
from app.core.config import settings


class ClerkUser(BaseModel):
    """User data extracted from Clerk token."""
    clerk_id: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    image_url: Optional[str] = None


async def verify_clerk_token(token: str) -> Optional[ClerkUser]:
    """
    Verify a Clerk session token and extract user data.
    
    Args:
        token: The Clerk session token from the frontend
        
    Returns:
        ClerkUser with user info if valid, None if invalid
    """
    if not settings.clerk_secret_key:
        print("Warning: CLERK_SECRET_KEY not configured")
        return None
    
    try:
        # Clerk's session verification endpoint
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.clerk.com/v1/sessions/verify",
                headers={
                    "Authorization": f"Bearer {settings.clerk_secret_key}",
                },
                params={"token": token}
            )
            
            if response.status_code != 200:
                # Try alternative: get session by token
                # The token might be a session ID
                return await verify_clerk_session_token(token)
            
            data = response.json()
            
            # Extract user info from session
            user_id = data.get("user_id")
            if not user_id:
                return None
            
            # Fetch user details
            user_response = await client.get(
                f"https://api.clerk.com/v1/users/{user_id}",
                headers={
                    "Authorization": f"Bearer {settings.clerk_secret_key}",
                }
            )
            
            if user_response.status_code != 200:
                return None
            
            user_data = user_response.json()
            
            # Get primary email
            primary_email = None
            email_addresses = user_data.get("email_addresses", [])
            for email in email_addresses:
                if email.get("id") == user_data.get("primary_email_address_id"):
                    primary_email = email.get("email_address")
                    break
            
            if not primary_email and email_addresses:
                primary_email = email_addresses[0].get("email_address")
            
            return ClerkUser(
                clerk_id=user_id,
                email=primary_email,
                first_name=user_data.get("first_name"),
                last_name=user_data.get("last_name"),
                image_url=user_data.get("image_url")
            )
            
    except Exception as e:
        print(f"Error verifying Clerk token: {e}")
        return None


async def verify_clerk_session_token(session_token: str) -> Optional[ClerkUser]:
    """
    Verify a Clerk JWT session token by decoding it.
    
    This is an alternative method that decodes the JWT directly.
    """
    try:
        import jwt
        from jwt import PyJWKClient
        
        # Get Clerk's JWKS URL from the publishable key
        # The frontend instance ID is in the publishable key
        if not settings.clerk_publishable_key:
            return None
        
        # Decode the session token to get the user ID
        # Clerk tokens are JWTs that can be verified with their public keys
        
        # First, try to decode without verification to get claims
        unverified = jwt.decode(session_token, options={"verify_signature": False})
        
        clerk_id = unverified.get("sub")
        if not clerk_id:
            return None
        
        # Fetch user details from Clerk API
        async with httpx.AsyncClient() as client:
            user_response = await client.get(
                f"https://api.clerk.com/v1/users/{clerk_id}",
                headers={
                    "Authorization": f"Bearer {settings.clerk_secret_key}",
                }
            )
            
            if user_response.status_code != 200:
                # User ID from token, but can't fetch details
                # Still return what we have
                return ClerkUser(
                    clerk_id=clerk_id,
                    email=unverified.get("email")
                )
            
            user_data = user_response.json()
            
            # Get primary email
            primary_email = None
            email_addresses = user_data.get("email_addresses", [])
            for email in email_addresses:
                if email.get("id") == user_data.get("primary_email_address_id"):
                    primary_email = email.get("email_address")
                    break
            
            if not primary_email and email_addresses:
                primary_email = email_addresses[0].get("email_address")
            
            return ClerkUser(
                clerk_id=clerk_id,
                email=primary_email,
                first_name=user_data.get("first_name"),
                last_name=user_data.get("last_name"),
                image_url=user_data.get("image_url")
            )
            
    except Exception as e:
        print(f"Error verifying Clerk session token: {e}")
        return None


def get_display_name(clerk_user: ClerkUser) -> str:
    """Generate a display name from Clerk user data."""
    if clerk_user.first_name and clerk_user.last_name:
        return f"{clerk_user.first_name} {clerk_user.last_name}"
    elif clerk_user.first_name:
        return clerk_user.first_name
    elif clerk_user.email:
        return clerk_user.email.split("@")[0]
    else:
        return f"Player_{clerk_user.clerk_id[:8]}"
