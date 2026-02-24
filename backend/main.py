import os
from typing import List

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import get_db, init_db
from langgraph_agent import process_chat_message, tools
from models import HCP, HCPInteraction
from schemas import (
    ChatMessage,
    ChatResponse,
    HCPCreate,
    HCPResponse,
    InteractionCreate,
    InteractionResponse,
    InteractionUpdate,
)

load_dotenv()

app = FastAPI(title="AI-First CRM HCP Module", version="1.0.0")

origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    init_db()


@app.get("/")
async def root():
    return {"message": "HCP CRM API", "tools": [t.name for t in tools]}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/interactions", status_code=status.HTTP_201_CREATED)
async def create_interaction(data: InteractionCreate, db: Session = Depends(get_db)):
    try:
        obj = HCPInteraction(**data.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/interactions")
async def get_interactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(HCPInteraction).offset(skip).limit(limit).all()


@app.get("/api/interactions/{interaction_id}")
async def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    obj = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Not found")
    return obj


@app.put("/api/interactions/{interaction_id}")
async def update_interaction(interaction_id: int, data: InteractionUpdate, db: Session = Depends(get_db)):
    obj = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


@app.delete("/api/interactions/{interaction_id}")
async def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    obj = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(obj)
    db.commit()
    return {"message": "Deleted"}


@app.post("/api/hcps", status_code=status.HTTP_201_CREATED)
async def create_hcp(data: HCPCreate, db: Session = Depends(get_db)):
    try:
        obj = HCP(**data.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/hcps")
async def get_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).all()


@app.get("/api/hcps/search")
async def search_hcps(query: str, db: Session = Depends(get_db)):
    return db.query(HCP).filter(
        (HCP.name.ilike(f"%{query}%")) |
        (HCP.specialty.ilike(f"%{query}%")) |
        (HCP.hospital.ilike(f"%{query}%"))
    ).all()


@app.post("/api/chat")
async def chat(msg: ChatMessage, db: Session = Depends(get_db)):
    try:
        result = process_chat_message(message=msg.message, history=msg.conversation_history)

        interaction_data = None
        action = None

        for tc in result.get("tool_calls", []):
            if isinstance(tc, dict) and tc.get("action") == "log_interaction":
                action = "log_interaction"
                interaction_data = tc.get("data")
                # The interaction is already saved by the tool

        return ChatResponse(
            response=result.get("response", "How can I help you log an interaction?"),
            interaction_data=interaction_data,
            action=action,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tools")
async def list_tools():
    return {"tools": [{"name": t.name, "description": t.description} for t in tools]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)