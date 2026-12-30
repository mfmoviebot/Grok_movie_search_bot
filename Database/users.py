from datetime import timedelta

from utils.helpers import utcnow


async def touch(db, user):
    """Register/refresh a user. Returns (document, just_expired)."""
    now = utcnow()
    await db.users.update_one(
        {"_id": user.id},
        {"$set": {"username": user.username, "first_name": user.first_name, "last_seen": now},
         "$setOnInsert": {"plan": "free", "plan_expiry": None, "blocked": False, "joined_at": now}},
        upsert=True)
    return await get(db, user.id)


async def get(db, user_id):
    """Load a user, downgrading an expired plan."""
    doc = await db.users.find_one({"_id": user_id})
    expired = bool(doc and doc["plan"] != "free" and doc.get("plan_expiry")
                   and doc["plan_expiry"] <= utcnow())
    if expired:
        await db.users.update_one({"_id": user_id}, {"$set": {"plan": "free", "plan_expiry": None}})
        doc.update(plan="free", plan_expiry=None)
    return doc, expired


async def set_plan(db, user_id, plan, days):
    expiry = None if plan == "free" else utcnow() + timedelta(days=days)
    result = await db.users.update_one({"_id": user_id}, {"$set": {"plan": plan, "plan_expiry": expiry}})
    await db.premium_requests.update_many(
        {"user_id": user_id, "status": "pending"}, {"$set": {"status": "closed"}})
    return result.matched_count, expiry


async def extend(db, user_id, days):
    doc, _ = await get(db, user_id)
    if not doc or doc["plan"] == "free":
        return None
    expiry = (doc.get("plan_expiry") or utcnow()) + timedelta(days=days)
    await db.users.update_one({"_id": user_id}, {"$set": {"plan_expiry": expiry}})
    return expiry


async def expire_all(db):
    await db.users.update_many(
        {"plan": {"$ne": "free"}, "plan_expiry": {"$lte": utcnow()}},
        {"$set": {"plan": "free", "plan_expiry": None}})
