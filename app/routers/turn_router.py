from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.turn import Turn
from app.models.chat import Chat
from app.services.chat_service import validate_user, generate_assistant_text

router = APIRouter(prefix="/turn", tags=["Turns"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 1️⃣ GET one turn by ID
@router.get("/{turn_id}")
def get_turn(turn_id: str, user_id: int, db: Session = Depends(get_db)):
    # Ensure user exists
    if not validate_user(db, user_id):
        raise HTTPException(404, "User not found")

    turn = db.query(Turn).filter(Turn.id == turn_id).first()
    if not turn:
        raise HTTPException(404, "Turn not found")

    # Ensure this turn belongs to a chat owned by the user
    chat = db.query(Chat).filter(Chat.id == turn.chat_id, Chat.user_id == user_id).first()
    if not chat:
        raise HTTPException(403, "Not allowed")

    return {
        "turn_id": turn.id,
        "chat_id": turn.chat_id,
        "user_text": turn.user_text,
        "assistant_text": turn.assistant_text,
        "created_at": turn.created_at
    }


# 2️⃣ GET all turn IDs for a chat
@router.get("/list/{chat_id}")
def list_turns(chat_id: str, user_id: int, db: Session = Depends(get_db)):
    # validate user
    if not validate_user(db, user_id):
        raise HTTPException(404, "User not found")

    # ensure chat belongs to this user
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == user_id).first()
    if not chat:
        raise HTTPException(403, "Not allowed")

    turns = db.query(Turn).filter(Turn.chat_id == chat_id).order_by(Turn.created_at.asc()).all()

    return [
        {
            "turn_id": t.id,
            "user_text": t.user_text,
            "assistant_text": t.assistant_text,
            "created_at": t.created_at
        }
        for t in turns
    ]


# 3️⃣ DELETE a turn
@router.delete("/{turn_id}")
def delete_turn(turn_id: str, user_id: int, db: Session = Depends(get_db)):
    # validate user
    if not validate_user(db, user_id):
        raise HTTPException(404, "User not found")

    turn = db.query(Turn).filter(Turn.id == turn_id).first()
    if not turn:
        raise HTTPException(404, "Turn not found")

    # ensure user owns the chat
    chat = db.query(Chat).filter(Chat.id == turn.chat_id, Chat.user_id == user_id).first()
    if not chat:
        raise HTTPException(403, "Not allowed")

    db.delete(turn)
    db.commit()

    return {"success": True, "deleted_turn_id": turn_id}


# 4️⃣ UPDATE a turn (re-edit prompt → regenerate assistant)
@router.patch("/{turn_id}")
def update_turn(
    turn_id: str,
    user_id: int,
    new_user_text: str,
    db: Session = Depends(get_db)
):
    # validate user
    if not validate_user(db, user_id):
        raise HTTPException(404, "User not found")

    turn = db.query(Turn).filter(Turn.id == turn_id).first()
    if not turn:
        raise HTTPException(404, "Turn not found")

    # ensure chat belongs to user
    chat = db.query(Chat).filter(Chat.id == turn.chat_id, Chat.user_id == user_id).first()
    if not chat:
        raise HTTPException(403, "Not allowed")

    # generate new AI response
    new_assistant = generate_assistant_text(new_user_text)

    turn.user_text = new_user_text
    turn.assistant_text = new_assistant
    db.commit()
    db.refresh(turn)

    return {
        "success": True,
        "turn_id": turn_id,
        "updated_user_text": new_user_text,
        "updated_assistant_text": new_assistant
    }