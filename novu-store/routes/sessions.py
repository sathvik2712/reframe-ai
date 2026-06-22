from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from pydantic import BaseModel
from typing import List, Optional
import models
import uuid
from datetime import datetime

router = APIRouter()

class EventData(BaseModel):
    type: str
    data: dict
    timestamp: Optional[str] = None

class EventBatch(BaseModel):
    session_id: str
    events: List[EventData]

class SessionCreate(BaseModel):
    session_id: Optional[str] = None

@router.post("/sessions")
def create_session(req: SessionCreate, db: Session = Depends(get_db)):
    session_id = req.session_id or str(uuid.uuid4())
    existing = db.query(models.Session).filter(
        models.Session.id == session_id
    ).first()
    if existing:
        return {"session_id": existing.id, "created": False}
    session = models.Session(id=session_id)
    db.add(session)
    db.commit()
    return {"session_id": session_id, "created": True}

@router.get("/sessions/recent")
def get_recent_sessions(db: Session = Depends(get_db)):
    sessions = db.query(models.Session).order_by(
        models.Session.created_at.desc()
    ).limit(20).all()
    result = []
    for s in sessions:
        events = db.query(models.Event).filter(
            models.Event.session_id == s.id
        ).all()
        duration = None
        if events:
            times = [e.timestamp for e in events if e.timestamp]
            if len(times) >= 2:
                duration = int((max(times) - min(times)).total_seconds())
        result.append({
            "session_id": s.id,
            "persona": s.persona,
            "ui_variant": s.ui_variant,
            "converted": s.converted,
            "event_count": len(events),
            "page_count": len(set(e.data.get("page", "") for e in events if e.data)),
            "duration_s": duration,
            "created_at": s.created_at.isoformat() if s.created_at else None
        })
    return result

@router.get("/sessions/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(
        models.Session.id == session_id
    ).first()
    if not session:
        return {"error": "Session not found"}
    return {
        "session_id": session.id,
        "created_at": session.created_at,
        "persona": session.persona,
        "ui_variant": session.ui_variant,
        "converted": session.converted,
        "event_count": len(session.events)
    }

@router.post("/sessions/events")
def track_events(batch: EventBatch, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(
        models.Session.id == batch.session_id
    ).first()
    if not session:
        session = models.Session(id=batch.session_id)
        db.add(session)
    for e in batch.events:
        event = models.Event(
            session_id=batch.session_id,
            type=e.type,
            data=e.data,
            timestamp=datetime.utcnow()
        )
        db.add(event)
    session.updated_at = datetime.utcnow()
    db.commit()
    return {"message": f"{len(batch.events)} events recorded"}

@router.get("/sessions/{session_id}/events")
def get_events(session_id: str, db: Session = Depends(get_db)):
    events = db.query(models.Event).filter(
        models.Event.session_id == session_id
    ).all()
    return [
        {
            "id": e.id,
            "type": e.type,
            "data": e.data,
            "timestamp": e.timestamp
        }
        for e in events
    ]

@router.patch("/sessions/{session_id}")
def update_session(session_id: str, update: dict, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(
        models.Session.id == session_id
    ).first()
    if not session:
        return {"error": "Session not found"}
    if "persona" in update:
        session.persona = update["persona"]
    if "ui_variant" in update:
        session.ui_variant = update["ui_variant"]
    if "converted" in update:
        session.converted = update["converted"]
    session.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "Session updated"}