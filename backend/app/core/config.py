import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env", override=True)


class Settings:
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    BOLNA_API_KEY: str = os.getenv("BOLNA_API_KEY", "")
    BOLNA_BASE_URL: str = os.getenv("BOLNA_BASE_URL", "https://api.bolna.ai")
    BOLNA_REMINDER_AGENT_ID: str = os.getenv("BOLNA_REMINDER_AGENT_ID", "")
    BOLNA_FROM_PHONE_NUMBER: str = os.getenv("BOLNA_FROM_PHONE_NUMBER", "")
    PORT: int = int(os.getenv("PORT", "8000"))

    CLINIC_OPEN_HOUR: int = 9
    CLINIC_CLOSE_HOUR: int = 21
    DAILY_BOOKING_LIMIT: int = 200
    APP_TIMEZONE: str = os.getenv("APP_TIMEZONE", "Asia/Kolkata")

settings = Settings()
