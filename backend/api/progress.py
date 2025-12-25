"""
Progress API endpoints
Handles user story progress, inventory, and choices
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from services.supabase import get_supabase_client
from services.auth import get_current_user

router = APIRouter()


# -------------------- Pydantic Models --------------------

class ProgressResponse(BaseModel):
    id: str
    user_id: str
    story_id: str
    current_node_id: Optional[str] = None
    inventory: List[str] = []
    unlocked_lore: List[str] = []
    choices_made: List[str] = []
    completed: bool = False


class AdvanceRequest(BaseModel):
    choice_id: str


class AdvanceResponse(BaseModel):
    node: dict
    choices: List[dict]
    granted_item: Optional[dict] = None
    unlocked_lore: Optional[dict] = None


# -------------------- Endpoints --------------------

@router.get("/{story_id}", response_model=ProgressResponse)
async def get_progress(
    story_id: str,
    user: dict = Depends(get_current_user),
):
    """Get user's progress in a story."""
    supabase = get_supabase_client()
    
    result = (
        supabase.table("user_progress")
        .select("*")
        .eq("user_id", user["id"])
        .eq("story_id", story_id)
        .single()
        .execute()
    )
    
    if not result.data:
        # No progress yet - create new progress
        new_progress = {
            "user_id": user["id"],
            "story_id": story_id,
            "inventory": [],
            "unlocked_lore": [],
            "choices_made": [],
        }
        
        create_result = (
            supabase.table("user_progress")
            .insert(new_progress)
            .execute()
        )
        
        return create_result.data[0]
    
    return result.data


@router.post("/{story_id}/advance", response_model=AdvanceResponse)
async def advance_story(
    story_id: str,
    request: AdvanceRequest,
    user: dict = Depends(get_current_user),
):
    """Make a choice and advance the story."""
    supabase = get_supabase_client()
    
    # Get the choice
    choice_result = (
        supabase.table("story_choices")
        .select("*")
        .eq("id", request.choice_id)
        .single()
        .execute()
    )
    
    if not choice_result.data:
        raise HTTPException(status_code=404, detail="Choice not found")
    
    choice = choice_result.data
    
    # Get current progress
    progress_result = (
        supabase.table("user_progress")
        .select("*")
        .eq("user_id", user["id"])
        .eq("story_id", story_id)
        .single()
        .execute()
    )
    
    if not progress_result.data:
        raise HTTPException(status_code=404, detail="Progress not found")
    
    progress = progress_result.data
    inventory = progress.get("inventory", [])
    unlocked_lore = progress.get("unlocked_lore", [])
    choices_made = progress.get("choices_made", [])
    
    # Check if choice requires an item
    if choice.get("required_item_id"):
        if choice["required_item_id"] not in inventory:
            raise HTTPException(status_code=400, detail="Missing required item")
    
    # Handle item grant
    granted_item = None
    if choice.get("grants_item_id"):
        item_result = (
            supabase.table("inventory_items")
            .select("*")
            .eq("id", choice["grants_item_id"])
            .single()
            .execute()
        )
        if item_result.data and choice["grants_item_id"] not in inventory:
            granted_item = item_result.data
            inventory.append(choice["grants_item_id"])
    
    # Get next node
    node_result = (
        supabase.table("story_nodes")
        .select("*")
        .eq("id", choice["to_node_id"])
        .single()
        .execute()
    )
    
    if not node_result.data:
        raise HTTPException(status_code=404, detail="Next node not found")
    
    next_node = node_result.data
    
    # Check for lore unlock
    new_lore = None
    lore_result = (
        supabase.table("lore_entries")
        .select("*")
        .eq("story_id", story_id)
        .execute()
    )
    
    for entry in lore_result.data or []:
        condition = entry.get("unlock_condition", {})
        if condition.get("node_id") == next_node["id"]:
            if entry["id"] not in unlocked_lore:
                new_lore = entry
                unlocked_lore.append(entry["id"])
    
    # Get choices for next node
    choices_result = (
        supabase.table("story_choices")
        .select("*")
        .eq("from_node_id", next_node["id"])
        .execute()
    )
    
    # Update progress
    choices_made.append(request.choice_id)
    is_completed = next_node.get("node_type") == "ending"
    
    supabase.table("user_progress").update({
        "current_node_id": next_node["id"],
        "inventory": inventory,
        "unlocked_lore": unlocked_lore,
        "choices_made": choices_made,
        "completed": is_completed,
        "last_played_at": "now()",
    }).eq("id", progress["id"]).execute()
    
    return {
        "node": next_node,
        "choices": choices_result.data,
        "granted_item": granted_item,
        "unlocked_lore": new_lore,
    }


@router.post("/{story_id}/restart")
async def restart_story(
    story_id: str,
    user: dict = Depends(get_current_user),
):
    """Reset progress and restart from the beginning."""
    supabase = get_supabase_client()
    
    # Get first node
    node_result = (
        supabase.table("story_nodes")
        .select("id")
        .eq("story_id", story_id)
        .eq("order_index", 0)
        .single()
        .execute()
    )
    
    first_node_id = node_result.data["id"] if node_result.data else None
    
    # Reset progress
    supabase.table("user_progress").update({
        "current_node_id": first_node_id,
        "inventory": [],
        "unlocked_lore": [],
        "choices_made": [],
        "completed": False,
        "last_played_at": "now()",
    }).eq("user_id", user["id"]).eq("story_id", story_id).execute()
    
    return {"message": "Progress reset successfully"}
