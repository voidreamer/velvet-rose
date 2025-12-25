"""
Leaderboard API endpoints
Handles rankings and league system
"""

from fastapi import APIRouter, Depends
from typing import List, Optional
from pydantic import BaseModel
from services.supabase import get_supabase_client
from services.auth import get_current_user

router = APIRouter()


# -------------------- Pydantic Models --------------------

class LeagueResponse(BaseModel):
    id: str
    name: str
    min_xp: int
    max_xp: int
    icon_url: Optional[str] = None


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    total_xp: int
    league: Optional[LeagueResponse] = None


class UserRankResponse(BaseModel):
    rank: int
    total_xp: int
    league: Optional[LeagueResponse] = None
    users_above: int
    users_below: int


# -------------------- Endpoints --------------------

@router.get("/", response_model=List[LeaderboardEntry])
async def get_leaderboard(
    limit: int = 50,
    offset: int = 0,
):
    """Get top users by XP."""
    supabase = get_supabase_client()
    
    # Get top users
    result = (
        supabase.table("profiles")
        .select("id, username, display_name, avatar_url, total_xp")
        .order("total_xp", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )
    
    # Get leagues
    leagues_result = supabase.table("leagues").select("*").execute()
    leagues = leagues_result.data
    
    # Build leaderboard with ranks and leagues
    leaderboard = []
    for i, user in enumerate(result.data):
        xp = user.get("total_xp", 0)
        
        # Find league
        user_league = None
        for league in leagues:
            if league["min_xp"] <= xp <= league["max_xp"]:
                user_league = league
                break
        
        leaderboard.append({
            "rank": offset + i + 1,
            "user_id": user["id"],
            "username": user["username"],
            "display_name": user["display_name"],
            "avatar_url": user["avatar_url"],
            "total_xp": xp,
            "league": user_league,
        })
    
    return leaderboard


@router.get("/leagues", response_model=List[LeagueResponse])
async def get_leagues():
    """Get all leagues."""
    supabase = get_supabase_client()
    
    result = (
        supabase.table("leagues")
        .select("*")
        .order("min_xp")
        .execute()
    )
    
    return result.data


@router.get("/league/{league_id}", response_model=List[LeaderboardEntry])
async def get_league_leaderboard(
    league_id: str,
    limit: int = 50,
):
    """Get users in a specific league."""
    supabase = get_supabase_client()
    
    # Get league
    league_result = (
        supabase.table("leagues")
        .select("*")
        .eq("id", league_id)
        .single()
        .execute()
    )
    
    if not league_result.data:
        return []
    
    league = league_result.data
    
    # Get users in XP range
    result = (
        supabase.table("profiles")
        .select("id, username, display_name, avatar_url, total_xp")
        .gte("total_xp", league["min_xp"])
        .lte("total_xp", league["max_xp"])
        .order("total_xp", desc=True)
        .limit(limit)
        .execute()
    )
    
    leaderboard = []
    for i, user in enumerate(result.data):
        leaderboard.append({
            "rank": i + 1,
            "user_id": user["id"],
            "username": user["username"],
            "display_name": user["display_name"],
            "avatar_url": user["avatar_url"],
            "total_xp": user.get("total_xp", 0),
            "league": league,
        })
    
    return leaderboard


@router.get("/me", response_model=UserRankResponse)
async def get_my_rank(
    user: dict = Depends(get_current_user),
):
    """Get current user's rank and league."""
    supabase = get_supabase_client()
    
    # Get user's XP
    profile_result = (
        supabase.table("profiles")
        .select("total_xp")
        .eq("id", user["id"])
        .single()
        .execute()
    )
    
    user_xp = profile_result.data.get("total_xp", 0) if profile_result.data else 0
    
    # Count users with more XP
    above_result = (
        supabase.table("profiles")
        .select("id", count="exact")
        .gt("total_xp", user_xp)
        .execute()
    )
    
    users_above = above_result.count or 0
    rank = users_above + 1
    
    # Count users with less XP
    below_result = (
        supabase.table("profiles")
        .select("id", count="exact")
        .lt("total_xp", user_xp)
        .execute()
    )
    
    users_below = below_result.count or 0
    
    # Find league
    leagues_result = supabase.table("leagues").select("*").execute()
    user_league = None
    for league in leagues_result.data:
        if league["min_xp"] <= user_xp <= league["max_xp"]:
            user_league = league
            break
    
    return {
        "rank": rank,
        "total_xp": user_xp,
        "league": user_league,
        "users_above": users_above,
        "users_below": users_below,
    }
