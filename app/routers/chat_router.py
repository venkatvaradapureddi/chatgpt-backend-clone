import asyncio
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.chat_service import (
    validate_user, create_chat, generate_assistant_text,
    add_turn, get_chat_with_turns, list_chats_for_user, delete_chat
)
from app.core.config import settings

router = APIRouter(prefix="/chat", tags=["Chat"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def sse_generator(text: str, delay: float):
    
    for w in text.split():
        yield f"data: {w}\n\n"
        await asyncio.sleep(delay)
   
    yield "event: done\ndata: [DONE]\n\n"

@router.post("/start")
def start_chat(prompt: str, user_id: int, db: Session = Depends(get_db)):
    if not validate_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    chat_id = create_chat(db, user_id, prompt)
    return JSONResponse({"chat_id": chat_id})


@router.get("/{chat_id}/stream")
async def stream_response(chat_id: str, prompt: str, user_id: int, db: Session = Depends(get_db)):
    
    if not validate_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    chat_data = get_chat_with_turns(db, chat_id, user_id)
    if not chat_data:
        raise HTTPException(status_code=404, detail="Chat not found")

  
    assistant_text = generate_assistant_text(prompt)

    async def event_gen():
        async for chunk in sse_generator(assistant_text, settings.STREAM_DELAY):
            yield chunk
        
        add_turn(db, chat_id, prompt, assistant_text)

    return StreamingResponse(event_gen(), media_type="text/event-stream")


@router.get("/list")
def chats_list(user_id: int, db: Session = Depends(get_db)):
    if not validate_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return list_chats_for_user(db, user_id)

@router.get("/{chat_id}")
def fetch_chat(chat_id: str, user_id: int, db: Session = Depends(get_db)):
    if not validate_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    chat = get_chat_with_turns(db, chat_id, user_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return JSONResponse(chat)


# 5) Delete chat
@router.delete("/{chat_id}")
def remove_chat(chat_id: str, user_id: int, db: Session = Depends(get_db)):
    if not validate_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    ok = delete_chat(db, chat_id, user_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Chat not found or not yours")
    return JSONResponse({"success": True})
