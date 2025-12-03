import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL:str = os.getenv("DATABASE_URL")
    GEMINI_API_KEY:str = os.getenv("GEMINI_API_KEY")
    MODEL_NAME:str = os.getenv("MODEL_NAME")
    STREAM_DELAY = float(os.getenv("STREAM_DELAY"))

settings = Settings()