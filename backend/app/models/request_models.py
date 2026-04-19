from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    session_id:  str            = Field(..., description="UUID identifying the session")
    message:     str            = Field(..., min_length=1, description="The user's natural language message")
    disease:     Optional[str]  = Field(None, description="Explicit disease context (structured input)")
    location:    Optional[str]  = Field(None, description="Optional location for trial relevance")
    query:       Optional[str]  = Field(None, description="Focus query (structured input)")
    is_followup: bool           = Field(False, description="True if this is a follow-up turn")


class NormalizedRequest(BaseModel):
    """Internal normalised representation used by the pipeline."""
    session_id:    str
    user_message:  str
    disease:       str
    intent_query:  str
    location:      str
    prior_context: dict
    is_followup:   bool
    search_queries: list[str] = []
