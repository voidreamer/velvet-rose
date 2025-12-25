"""
Stories API endpoints
Handles story CRUD operations and node retrieval
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from services.supabase import get_supabase_client
from services.auth import get_current_user

router = APIRouter()


# -------------------- Pydantic Models --------------------

class StoryBase(BaseModel):
    title: str
    description: Optional[str] = None
    genre: List[str] = []
    story_type: str = "branching"
    theme_config: Optional[dict] = None


class StoryCreate(StoryBase):
    pass


class StoryResponse(StoryBase):
    id: str
    creator_id: str
    cover_image_url: Optional[str] = None
    is_published: bool = False
    is_premium: bool = False


class StoryNodeResponse(BaseModel):
    id: str
    story_id: str
    node_type: str
    title: Optional[str] = None
    content: str
    background_image_url: Optional[str] = None
    ambient_audio_url: Optional[str] = None
    narration_audio_url: Optional[str] = None
    character_portraits: Optional[List[dict]] = None


class StoryChoiceResponse(BaseModel):
    id: str
    from_node_id: str
    to_node_id: str
    choice_text: str
    required_item_id: Optional[str] = None
    grants_item_id: Optional[str] = None


class StoryWithFirstNode(StoryResponse):
    first_node: Optional[StoryNodeResponse] = None
    first_choices: List[StoryChoiceResponse] = []


# -------------------- Endpoints --------------------

@router.get("/", response_model=List[StoryResponse])
async def list_stories(
    genre: Optional[str] = None,
    story_type: Optional[str] = None,
    published_only: bool = True,
):
    """List all published stories, optionally filtered by genre or type."""
    supabase = get_supabase_client()
    
    query = supabase.table("stories").select("*")
    
    if published_only:
        query = query.eq("is_published", True)
    
    if genre:
        query = query.contains("genre", [genre])
    
    if story_type:
        query = query.eq("story_type", story_type)
    
    result = query.execute()
    
    return result.data


@router.get("/{story_id}", response_model=StoryWithFirstNode)
async def get_story(story_id: str):
    """Get a story with its first node and choices."""
    supabase = get_supabase_client()
    
    # Get story
    story_result = supabase.table("stories").select("*").eq("id", story_id).single().execute()
    
    if not story_result.data:
        raise HTTPException(status_code=404, detail="Story not found")
    
    story = story_result.data
    
    # Get first node (order_index = 0)
    node_result = (
        supabase.table("story_nodes")
        .select("*")
        .eq("story_id", story_id)
        .eq("order_index", 0)
        .single()
        .execute()
    )
    
    first_node = node_result.data
    first_choices = []
    
    if first_node:
        # Get choices for first node
        choices_result = (
            supabase.table("story_choices")
            .select("*")
            .eq("from_node_id", first_node["id"])
            .execute()
        )
        first_choices = choices_result.data
    
    return {
        **story,
        "first_node": first_node,
        "first_choices": first_choices,
    }


@router.get("/{story_id}/nodes/{node_id}")
async def get_story_node(story_id: str, node_id: str):
    """Get a specific story node with its choices."""
    supabase = get_supabase_client()
    
    # Get node
    node_result = (
        supabase.table("story_nodes")
        .select("*")
        .eq("id", node_id)
        .eq("story_id", story_id)
        .single()
        .execute()
    )
    
    if not node_result.data:
        raise HTTPException(status_code=404, detail="Node not found")
    
    node = node_result.data
    
    # Get choices
    choices_result = (
        supabase.table("story_choices")
        .select("*")
        .eq("from_node_id", node_id)
        .execute()
    )
    
    # Get characters referenced in this node
    characters = []
    if node.get("character_portraits"):
        character_ids = [p["characterId"] for p in node["character_portraits"]]
        if character_ids:
            chars_result = (
                supabase.table("characters")
                .select("*")
                .in_("id", character_ids)
                .execute()
            )
            characters = chars_result.data
    
    return {
        "node": node,
        "choices": choices_result.data,
        "characters": characters,
    }


@router.post("/", response_model=StoryResponse)
async def create_story(
    story: StoryCreate,
    user: dict = Depends(get_current_user),
):
    """Create a new story (creator only)."""
    supabase = get_supabase_client()
    
    # Check if user is a creator
    profile_result = (
        supabase.table("profiles")
        .select("is_creator")
        .eq("id", user["id"])
        .single()
        .execute()
    )
    
    if not profile_result.data or not profile_result.data.get("is_creator"):
        raise HTTPException(status_code=403, detail="Only creators can create stories")
    
    # Create story
    result = (
        supabase.table("stories")
        .insert({
            **story.model_dump(),
            "creator_id": user["id"],
        })
        .execute()
    )
    
    return result.data[0]


@router.put("/{story_id}", response_model=StoryResponse)
async def update_story(
    story_id: str,
    story: StoryCreate,
    user: dict = Depends(get_current_user),
):
    """Update a story (owner only)."""
    supabase = get_supabase_client()
    
    # Check ownership
    existing = (
        supabase.table("stories")
        .select("creator_id")
        .eq("id", story_id)
        .single()
        .execute()
    )
    
    if not existing.data:
        raise HTTPException(status_code=404, detail="Story not found")
    
    if existing.data["creator_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to edit this story")
    
    # Update
    result = (
        supabase.table("stories")
        .update(story.model_dump())
        .eq("id", story_id)
        .execute()
    )
    
    return result.data[0]


@router.post("/{story_id}/publish")
async def publish_story(
    story_id: str,
    user: dict = Depends(get_current_user),
):
    """Publish a story (owner only)."""
    supabase = get_supabase_client()
    
    # Check ownership
    existing = (
        supabase.table("stories")
        .select("creator_id")
        .eq("id", story_id)
        .single()
        .execute()
    )
    
    if not existing.data:
        raise HTTPException(status_code=404, detail="Story not found")
    
    if existing.data["creator_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Publish
    result = (
        supabase.table("stories")
        .update({"is_published": True})
        .eq("id", story_id)
        .execute()
    )
    
    return {"message": "Story published successfully"}
