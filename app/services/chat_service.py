# app/services/chat_service.py
import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.chat import Chat
from app.models.turn import Turn
from app.models.user import User
from app.core.gemini_client import generate_ai_reply

def generate_uuid() -> str:
    return str(uuid.uuid4())

def generate_title_from_prompt(prompt: str, max_words: int = 6) -> str:
    words = prompt.strip().split()
    if not words:
        return "New Chat"
    title = " ".join(words[:max_words])
    return title if len(title) <= 120 else title[:117]+"..."

# validate user exists
def validate_user(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()

# create a chat row (no turns stored here)
def create_chat(db: Session, user_id: int, prompt_for_title: str) -> str:
    chat_id = generate_uuid()
    title = generate_title_from_prompt(prompt_for_title)
    chat = Chat(id=chat_id, user_id=user_id, title=title, created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(chat)
    db.commit()
    return chat_id

# add a final turn (user + assistant) AFTER streaming
def add_turn(db: Session, chat_id: str, user_text: str, assistant_text: str) -> Turn:
    turn_id = generate_uuid()
    turn = Turn(id=turn_id, chat_id=chat_id, user_text=user_text, assistant_text=assistant_text, created_at=datetime.utcnow())
    db.add(turn)
    # update chat updated_at
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if chat:
        chat.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(turn)
    return turn


def get_chat_with_turns(db: Session, chat_id: str, user_id: int) -> Optional[Dict[str, Any]]:
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == user_id).first()
    if not chat:
        return None
    
    turns = db.query(Turn).filter(Turn.chat_id == chat_id).order_by(Turn.created_at.asc()).all()
    messages = [
        {"turn_id": t.id, "user": t.user_text, "assistant": t.assistant_text, "created_at": t.created_at}
        for t in turns
    ]
    return {"chat_id": chat.id, "title": chat.title, "created_at": chat.created_at, "updated_at": chat.updated_at, "messages": messages}


def list_chats_for_user(db: Session, user_id: int) -> List[Dict[str, Any]]:
    chats = db.query(Chat).filter(Chat.user_id == user_id).order_by(Chat.updated_at.desc()).all()
    return [{"id": c.id, "title": c.title, "created_at": c.created_at, "updated_at": c.updated_at} for c in chats]


def delete_chat(db: Session, chat_id: str, user_id: int) -> bool:
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == user_id).first()
    if not chat:
        return False
    db.delete(chat)
    db.commit()
    return True


def generate_assistant_text(prompt: str) -> str:
    return generate_ai_reply(prompt)
