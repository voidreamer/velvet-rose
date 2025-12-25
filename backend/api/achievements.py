"""
Achievements API endpoints
Handles achievement definitions and user unlocks
"""

from fastapi import APIRouter, Depends
from typing import List, Optional
from pydantic import BaseModel
from services.supabase import get_supabase_client
from services.auth import get_current_user

router = APIRouter()


# -------------------- Pydantic Models --------------------

class AchievementResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None
    xp_reward: int = 10
    rarity: str = "common"


class UserAchievementResponse(BaseModel):
    achievement: AchievementResponse
    unlocked_at: str


# -------------------- Endpoints --------------------

@router.get("/", response_model=List[AchievementResponse])
async def list_achievements():
    """Get all available achievements."""
    supabase = get_supabase_client()
    
    result = supabase.table("achievements").select("*").execute()
    
    return result.data


@router.get("/user/{user_id}", response_model=List[UserAchievementResponse])
async def get_user_achievements(user_id: str):
    """Get achievements unlocked by a user."""
    supabase = get_supabase_client()
    
    result = (
        supabase.table("user_achievements")
        .select("*, achievements(*)")
        .eq("user_id", user_id)
        .execute()
    )
    
    achievements = []
    for row in result.data:
        achievements.append({
            "achievement": row["achievements"],
            "unlocked_at": row["unlocked_at"],
        })
    
    return achievements


@router.post("/check")
async def check_achievements(
    user: dict = Depends(get_current_user),
):
    """Check and unlock any new achievements based on user's progress."""
    supabase = get_supabase_client()
    
    # Get user's current achievements
    current_result = (
        supabase.table("user_achievements")
        .select("achievement_id")
        .eq("user_id", user["id"])
        .execute()
    )
    current_ids = [a["achievement_id"] for a in current_result.data]
    
    # Get all achievements
    all_achievements = supabase.table("achievements").select("*").execute()
    
    # Get user progress stats
    progress_result = (
        supabase.table("user_progress")
        .select("*")
        .eq("user_id", user["id"])
        .execute()
    )
    
    # Calculate stats
    total_stories_completed = sum(1 for p in progress_result.data if p.get("completed"))
    total_choices = sum(len(p.get("choices_made", [])) for p in progress_result.data)
    total_lore = sum(len(p.get("unlocked_lore", [])) for p in progress_result.data)
    total_items = sum(len(p.get("inventory", [])) for p in progress_result.data)
    
    # Check each achievement
    newly_unlocked = []
    total_xp_gained = 0
    
    for achievement in all_achievements.data:
        if achievement["id"] in current_ids:
            continue
        
        # Check conditions based on achievement name/type
        # This is a simplified version - real implementation would have proper conditions
        should_unlock = False
        
        name = achievement["name"].lower()
        
        if "first story" in name and total_stories_completed >= 1:
            should_unlock = True
        elif "collector" in name and total_items >= 10:
            should_unlock = True
        elif "scholar" in name and total_lore >= 10:
            should_unlock = True
        elif "decision maker" in name and total_choices >= 50:
            should_unlock = True
        elif "completionist" in name and total_stories_completed >= 5:
            should_unlock = True
        
        if should_unlock:
            # Unlock achievement
            supabase.table("user_achievements").insert({
                "user_id": user["id"],
                "achievement_id": achievement["id"],
            }).execute()
            
            newly_unlocked.append(achievement)
            total_xp_gained += achievement.get("xp_reward", 10)
    
    # Add XP to user profile
    if total_xp_gained > 0:
        profile_result = (
            supabase.table("profiles")
            .select("total_xp")
            .eq("id", user["id"])
            .single()
            .execute()
        )
        
        current_xp = profile_result.data.get("total_xp", 0)
        
        supabase.table("profiles").update({
            "total_xp": current_xp + total_xp_gained,
        }).eq("id", user["id"]).execute()
    
    return {
        "newly_unlocked": newly_unlocked,
        "total_xp_gained": total_xp_gained,
    }
