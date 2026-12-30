import asyncio

from aiohttp import web


async def start(client_state, mongo, port):
    async def health(_):
        return web.json_response({"status": "ok"})

    async def ready(_):
        try:
            await asyncio.wait_for(mongo.admin.command("ping"), 3)
            ok = client_state.is_connected
        except Exception:
            ok = False
        return web.json_response({"ready": ok}, status=200 if ok else 503)

    app = web.Application()
    app.add_routes([web.get("/", health), web.get("/health", health), web.get("/ready", ready)])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    return runner
