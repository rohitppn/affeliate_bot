import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHANNEL_ID = os.environ["TELEGRAM_CHANNEL_ID"]

GOOGLE_SHEET_ID = os.environ["GOOGLE_SHEET_ID"]
GOOGLE_SHEET_TAB = os.environ.get("GOOGLE_SHEET_TAB", "Sheet1")
GOOGLE_CREDENTIALS_PATH = os.environ.get("GOOGLE_CREDENTIALS_PATH", "credentials.json")
GOOGLE_CREDENTIALS_JSON = os.environ.get("GOOGLE_CREDENTIALS_JSON")

POSTS_PER_DAY = int(os.environ.get("POSTS_PER_DAY", "30"))
ACTIVE_HOURS_START = int(os.environ.get("ACTIVE_HOURS_START", "9"))
ACTIVE_HOURS_END = int(os.environ.get("ACTIVE_HOURS_END", "23"))
TIMEZONE = os.environ.get("TIMEZONE", "Asia/Kolkata")

CHANNEL_NAME = os.environ.get("CHANNEL_NAME", "DripIndia")
