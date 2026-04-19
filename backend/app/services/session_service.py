"""
MongoDB-backed session service.
Stores conversation history, context, and retrieval metadata.
"""
import logging
from datetime import datetime, timezone
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


class SessionService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.col = db["sessions"]

    async def get_session(self, session_id: str) -> Optional[dict]:
        doc = await self.col.find_one({"session_id": session_id})
        return doc

    async def create_or_get(self, session_id: str) -> dict:
        doc = await self.get_session(session_id)
        if not doc:
            doc = {
                "session_id": session_id,
                "messages":   [],
                "context": {
                    "disease":  "",
                    "location": "",
                    "topic":    "",
                },
                "cached_publications": [],
                "cached_trials":       [],
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            await self.col.insert_one(doc)
        return doc

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        meta: Optional[dict] = None,
    ) -> None:
        msg = {
            "role":      role,
            "content":   content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **(meta or {}),
        }
        await self.col.update_one(
            {"session_id": session_id},
            {
                "$push":  {"messages": msg},
                "$set":   {"updated_at": datetime.now(timezone.utc).isoformat()},
            },
            upsert=True,
        )

    async def update_context(self, session_id: str, context: dict) -> None:
        """Persist disease/location/topic context for the session."""
        set_fields = {f"context.{k}": v for k, v in context.items() if v}
        set_fields["updated_at"] = datetime.now(timezone.utc).isoformat()
        await self.col.update_one(
            {"session_id": session_id},
            {"$set": set_fields},
            upsert=True,
        )

    async def cache_results(
        self,
        session_id: str,
        publications: list,
        trials: list,
    ) -> None:
        await self.col.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "cached_publications": publications[:20],
                    "cached_trials":       trials[:20],
                    "updated_at":          datetime.now(timezone.utc).isoformat(),
                }
            },
            upsert=True,
        )

    async def get_prior_context(self, session_id: str) -> dict:
        doc = await self.get_session(session_id)
        if not doc:
            return {}
        return {
            "context":  doc.get("context", {}),
            "messages": doc.get("messages", [])[-6:],  # last 3 turns
        }
