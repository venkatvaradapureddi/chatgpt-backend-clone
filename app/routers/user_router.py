from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.models.chat import Chat
from app.models.turn import Turn

router = APIRouter(prefix="/user", tags=["User"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{user_id}/full-data")
def full_data(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")

    chats = db.query(Chat).filter(Chat.user_id == user_id).all()

    output = {
        "user": {"id": user.id, "username": user.username},
        "chats": []
    }

    for chat in chats:
        turns = db.query(Turn).filter(Turn.chat_id == chat.id).all()

        output["chats"].append({
            "chat_id": chat.id,
            "title": chat.title,
            "created_at": chat.created_at,
            "updated_at": chat.updated_at,
            "turns": [
                {
                    "turn_id": t.id,
                    "user_text": t.user_text,
                    "assistant_text": t.assistant_text,
                    "created_at": t.created_at
                }
                for t in turns
            ]
        })

    return output

@router.get("/all")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "username": u.username
        }
        for u in users
    ]