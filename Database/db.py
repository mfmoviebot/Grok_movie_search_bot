"""MongoDB connection and schema. All timestamps are UTC."""
from datetime import timedelta

from utils.helpers import utcnow

DEFAULT_PLANS = {
    "free": {"limit": 10, "send_all": False, "prices": {}},
    "pro": {"limit": 100, "send_all": True, "prices": {"30": 99}},
    "ultra": {"limit": None, "send_all": True, "prices": {"30": 199}},
}
DEFAULT_SETTINGS = {
    "force_sub": False, "maintenance": False, "search": True, "delivery": True,
    "group_delivery": True, "welcome": "Search our licensed movie catalogue.",
    "support": "", "updates": "", "languages": {},
}


def connect(uri, name):
    from pymongo import AsyncMongoClient
    client = AsyncMongoClient(uri, tz_aware=True, maxPoolSize=20,
                              serverSelectionTimeoutMS=8000)
    return client, client[name]


async def setup(db, config):
    await db.movies.create_index("key", unique=True)
    await db.movies.create_index("names")
    await db.movies.create_index("grams")
    await db.movies.create_index("rights.status")
    await db.files.create_index("file_unique_id", unique=True)
    await db.files.create_index([("chat_id", 1), ("message_id", 1)], unique=True)
    await db.files.create_index([("movie_id", 1), ("language", 1), ("quality", 1)])
    await db.sessions.create_index("expires_at", expireAfterSeconds=0)
    await db.locks.create_index("expires_at", expireAfterSeconds=0)
    await db.premium_requests.create_index(
        "user_id", unique=True, partialFilterExpression={"status": "pending"})
    await db.delivery_logs.create_index("created_at")
    await db.search_logs.create_index("created_at", expireAfterSeconds=90 * 86400)
    await db.users.create_index("last_seen")
    for name, plan in DEFAULT_PLANS.items():
        await db.plans.update_one({"_id": name}, {"$setOnInsert": plan}, upsert=True)
    defaults = dict(DEFAULT_SETTINGS, support=config.support_link, updates=config.update_channel)
    for key, value in defaults.items():
        await db.settings.update_one({"_id": key}, {"$setOnInsert": {"value": value}}, upsert=True)
    for chat_id in config.db_channels:
        await db.channels.update_one({"_id": chat_id}, {"$setOnInsert": {"enabled": True}}, upsert=True)


async def setting(db, key):
    doc = await db.settings.find_one({"_id": key})
    return doc["value"] if doc else DEFAULT_SETTINGS.get(key)


async def new_session(db, data, minutes):
    from utils.helpers import new_id
    token = new_id()
    await db.sessions.insert_one(
        dict(data, _id=token, expires_at=utcnow() + timedelta(minutes=minutes)))
    return token
