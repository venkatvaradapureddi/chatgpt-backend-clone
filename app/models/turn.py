from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Turn(Base):
    __tablename__ = "turns"
    id = Column(String(36), primary_key=True, index=True)
    chat_id = Column(String(36), ForeignKey("chats.id"), nullable=False)
    user_text = Column(Text, nullable=False)
    assistant_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    chat = relationship("Chat", back_populates="turns")