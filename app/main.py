from fastapi import FastAPI
from app.database import Base, engine
from app.routers.chat_router import router as chat_router
from app.routers.user_router import router as user_router
from app.routers.turn_router import router as turn_router



Base.metadata.create_all(bind=engine)

app = FastAPI(title="ChatGPT Backend with MySQL")

app.include_router(chat_router)
app.include_router(user_router)
app.include_router(turn_router)