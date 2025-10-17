import os 
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config: 
    DATABASE_URL: str = os.environ["DATABASE_URL"]
    GROQ_API_KEY: str = os.environ["GROQ_API_KEY"]
    TELEGRAM_BOT_TOKEN: str = os.environ["TELEGRAM_BOT_TOKEN"] 
    TELEGRAM_CHAT_ID: str = os.environ.get("TELEGRAM_CHAT_ID")  

config = Config() 