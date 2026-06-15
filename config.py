import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TOKEN = os.getenv("DISCORD_TOKEN")
    LAVALINK_HOST = os.getenv("LAVALINK_HOST", "localhost")
    LAVALINK_PORT = int(os.getenv("LAVALINK_PORT", 2333))
    LAVALINK_PASSWORD = os.getenv("LAVALINK_PASSWORD", "youshallnotpass")
    OWNER_ID = int(os.getenv("OWNER_ID", 0))
    PREFIX = "!"
    DEFAULT_VOLUME = 50
    MAX_VOLUME = 150

    # Economy settings
    DAILY_REWARD = 500
    WORK_MIN = 50
    WORK_MAX = 300

    # Leveling settings
    XP_COOLDOWN = 60
    XP_MIN = 15
    XP_MAX = 25

    # Database
    DB_PATH = "data/bot.db"

    # Web Dashboard
    WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
    WEB_PORT = int(os.getenv("WEB_PORT", 5000))
    WEB_SECRET = os.getenv("WEB_SECRET", "change-this-secret-key")
    DASHBOARD_TITLE = os.getenv("DASHBOARD_TITLE", "LO Bot Dashboard")
