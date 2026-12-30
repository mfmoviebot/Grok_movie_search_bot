import os
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Kolkata")
PAGE_SIZE = 8
SESSION_MINUTES = 30
LOG_FILE = "bot.log"


def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            key, sep, value = line.partition("=")
            if sep and not line.lstrip().startswith("#"):
                os.environ.setdefault(key.strip(), value.split(" #")[0].strip())


class Config:
    def __init__(self):
        load_env()
        required = ["BOT_TOKEN", "API_ID", "API_HASH", "OWNER_ID", "MONGO_URI", "DATABASE_NAME"]
        missing = [k for k in required if not os.getenv(k)]
        if missing:
            raise SystemExit("Missing environment variables: " + ", ".join(missing))
        self.bot_token = os.environ["BOT_TOKEN"]
        self.api_id = int(os.environ["API_ID"])
        self.api_hash = os.environ["API_HASH"]
        self.owner_id = int(os.environ["OWNER_ID"])
        self.mongo_uri = os.environ["MONGO_URI"]
        self.database_name = os.environ["DATABASE_NAME"]
        self.admin_contact = os.getenv("ADMIN_CONTACT", "").lstrip("@")
        self.update_channel = os.getenv("UPDATE_CHANNEL", "").lstrip("@")
        self.support_link = os.getenv("SUPPORT_LINK", "")
        self.db_channels = [int(x) for x in os.getenv("DB_CHANNELS", "").split(",") if x.strip()]
        self.port = int(os.getenv("PORT") or 8080)
