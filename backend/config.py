import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hcp_crm.db")
LLM_MODEL = "llama-3.1-8b-instant"
LLM_MODEL_VERSATILE = "llama-3.3-70b-versatile"
