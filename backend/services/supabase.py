"""
Supabase client configuration
"""

import os
from functools import lru_cache
from supabase import create_client, Client


@lru_cache()
def get_supabase_client() -> Client:
    """Get a cached Supabase client instance."""
    url = os.environ.get("SUPABASE_URL") or os.environ.get("DATABASE_URL", "").split("@")[1].split(":")[0] if "@" in os.environ.get("DATABASE_URL", "") else ""
    key = os.environ.get("SUPABASE_SERVICE_KEY") or os.environ.get("SUPABASE_JWT_SECRET", "")
    
    if not url or not key:
        raise ValueError("Missing Supabase configuration. Set SUPABASE_URL and SUPABASE_SERVICE_KEY environment variables.")
    
    return create_client(url, key)


def get_supabase_admin_client() -> Client:
    """Get Supabase client with service role key for admin operations."""
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    
    if not url or not key:
        raise ValueError("Missing Supabase admin configuration.")
    
    return create_client(url, key)
