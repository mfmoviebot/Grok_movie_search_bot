import asyncio
import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from pyrogram import Client, enums, idle
from pyrogram.types import BotCommand, BotCommandScopeChat

import health
from config import LOG_FILE, Config
from database import db as database
from handlers import admin, channel, search, user
from handlers.common import Context

USER_COMMANDS = [("start", "Main menu"), ("search", "Search a movie"), ("help", "Help"),
                 ("about", "About"), ("id", "Your ID"), ("myplan", "My plan"), ("premium", "Buy premium")]
ADMIN_COMMANDS = [("admin", "Admin panel"), ("stats", "Statistics"), ("users", "Users"),
                  ("broadcast", "Broadcast"), ("index", "Re-index"), ("add_admin", "Add admin"),
                  ("remove_admin", "Remove admin"), ("maintenance", "Maintenance"),
                  ("restart", "Restart"), ("logs", "Logs")]


async def main():
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.StreamHandler(),
                  RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=2)])
    config = Config()
    mongo, db = database.connect(config.mongo_uri, config.database_name)
    await mongo.admin.command("ping")
    await database.setup(db, config)

    app = Client("movie_filter_bot", api_id=config.api_id, api_hash=config.api_hash,
                 bot_token=config.bot_token, workers=16,
                 parse_mode=enums.ParseMode.DISABLED)
    ctx = Context(config, db)
    for module in (admin, user, search, channel):
        module.register(app, ctx)

    web = await health.start(app, mongo, config.port)
    await app.start()
    try:
        await app.set_bot_commands([BotCommand(*c) for c in USER_COMMANDS])
        try:
            await app.set_bot_commands([BotCommand(*c) for c in USER_COMMANDS + ADMIN_COMMANDS],
                                       scope=BotCommandScopeChat(config.owner_id))
        except Exception:
            logging.warning("Owner must press Start once to see the admin command menu.")
        for item in await db.channels.find({}).to_list():
            try:
                await app.get_chat(item["_id"])
            except Exception:
                logging.warning("Channel %s not resolved yet; post any message in it.", item["_id"])
        logging.info("Bot started")
        await idle()
    finally:
        await app.stop()
        await web.cleanup()
        await mongo.close()
    if os.getenv("BOT_RESTART"):
        sys.exit(1)


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(main())
