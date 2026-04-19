"""
GET /session/{session_id} – restore conversation state.
"""
from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.response_models import SessionResponse
from app.services.session_service import SessionService
from app.db import get_db

router = APIRouter()


@router.get("/session/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    svc = SessionService(db)
    doc = await svc.get_session(session_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Session not found")

    return SessionResponse(
        session_id=doc["session_id"],
        messages=doc.get("messages", []),
        context=doc.get("context", {}),
        created_at=doc.get("created_at"),
    )
