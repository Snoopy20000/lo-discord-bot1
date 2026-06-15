import aiosqlite
from config import Config

class Database:
    def __init__(self):
        self.path = Config.DB_PATH

    async def execute(self, query: str, parameters: tuple = ()):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(query, parameters)
            await db.commit()

    async def fetchone(self, query: str, parameters: tuple = ()):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(query, parameters) as cursor:
                return await cursor.fetchone()

    async def fetchall(self, query: str, parameters: tuple = ()):
        async with aiosqlite.connect(self.path) as db:
            async with db.execute(query, parameters) as cursor:
                return await cursor.fetchall()

    async def init_tables(self):
        async with aiosqlite.connect(self.path) as db:
            # Economy
            await db.execute("""
                CREATE TABLE IF NOT EXISTS economy (
                    user_id INTEGER PRIMARY KEY,
                    balance INTEGER DEFAULT 0,
                    bank INTEGER DEFAULT 0,
                    daily_timestamp TEXT,
                    work_timestamp TEXT
                )
            """)

            # Levels
            await db.execute("""
                CREATE TABLE IF NOT EXISTS levels (
                    user_id INTEGER PRIMARY KEY,
                    xp INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    messages INTEGER DEFAULT 0
                )
            """)

            # Welcome settings
            await db.execute("""
                CREATE TABLE IF NOT EXISTS welcome_settings (
                    guild_id INTEGER PRIMARY KEY,
                    welcome_channel_id INTEGER,
                    welcome_message TEXT,
                    leave_message TEXT,
                    autorole_id INTEGER,
                    enabled INTEGER DEFAULT 1
                )
            """)

            # Command logs
            await db.execute("""
                CREATE TABLE IF NOT EXISTS command_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    guild_id INTEGER,
                    user_id INTEGER,
                    username TEXT,
                    command TEXT,
                    args TEXT,
                    success INTEGER DEFAULT 1
                )
            """)

            # Moderation logs
            await db.execute("""
                CREATE TABLE IF NOT EXISTS moderation_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    guild_id INTEGER,
                    moderator_id INTEGER,
                    moderator_name TEXT,
                    action TEXT,
                    target_id INTEGER,
                    target_name TEXT,
                    reason TEXT
                )
            """)

            # Message logs
            await db.execute("""
                CREATE TABLE IF NOT EXISTS message_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    guild_id INTEGER,
                    channel_id INTEGER,
                    user_id INTEGER,
                    username TEXT,
                    message_content TEXT,
                    action TEXT
                )
            """)

            await db.commit()
