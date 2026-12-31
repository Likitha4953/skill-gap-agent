import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
    ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
    GOOGLE_VISION_API_KEY = os.getenv("GOOGLE_VISION_API_KEY")
    
    # Modes
    DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() in ("true", "1", "yes")

    # DB Path
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "app.db")

    # Embeddings Model
    EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

    # Match weights
    WEIGHT_SKILLS = 0.50
    WEIGHT_EXPERIENCE = 0.20
    WEIGHT_EDUCATION = 0.15
    WEIGHT_LOCATION = 0.10
    WEIGHT_INTEREST = 0.05

settings = Settings()
