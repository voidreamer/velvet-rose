"""
Authentication service
Handles JWT verification for Supabase tokens
"""

import os
from typing import Optional
from fastapi import HTTPException, Header
from jose import jwt, JWTError


def get_current_user(authorization: Optional[str] = Header(None)) -> dict:
    """
    Verify Supabase JWT token and return user info.
    
    The token is passed in the Authorization header as "Bearer <token>".
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        secret = os.environ.get("SUPABASE_JWT_SECRET", "")
        
        if not secret:
            raise HTTPException(status_code=500, detail="JWT secret not configured")
        
        # Decode the JWT
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience="authenticated",
        )
        
        user_id = payload.get("sub")
        email = payload.get("email")
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        
        return {
            "id": user_id,
            "email": email,
            "role": payload.get("role", "authenticated"),
            "metadata": payload.get("user_metadata", {}),
        }
        
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")


def get_optional_user(authorization: Optional[str] = Header(None)) -> Optional[dict]:
    """
    Try to get user from token, but don't fail if not present.
    Useful for endpoints that work differently for authenticated vs anonymous users.
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    try:
        return get_current_user(authorization)
    except HTTPException:
        return None
