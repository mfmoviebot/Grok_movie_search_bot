# Grok Movie Search Bot (licensed content only)

Python 3.11+, Pyrofork (maintained Pyrogram fork, imported as `pyrogram`), MongoDB.

## Status
Logic and handler flows are covered by `python -m unittest discover -s tests -t .`
using an in-memory database and Pyrogram stand-ins. **It has not been run against real
Telegram or MongoDB.** Do the live checklist below before opening it to users.

## Setup
1. **Telegram:** create a bot with @BotFather (get BOT_TOKEN), get API_ID/API_HASH at
   my.telegram.org, and your numeric OWNER_ID. For group search run `/setprivacy` → Disable.
   For inline search run `/setinline`.
2. **MongoDB:** create an Atlas cluster, a database user and network access for your host.
   Put the connection string in MONGO_URI. Indexes are created at startup.
3. **DB channel:** make a private channel, add the bot as admin, put its id (-100…) in
   DB_CHANNELS or use `/addchannel`.
4. **Admins:** the owner is OWNER_ID. Add others with `/add_admin user_id`.

## Run locally
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env      # fill in
    python bot.py

## Render
Push to GitHub → New Blueprint → select the repo (`render.yaml`) → enter the secrets.
Run **one instance only**. Free web services sleep when idle, so use an always-on plan.
The disk is temporary: after a redeploy, post a message in each DB channel so the bot
can resolve it again.

## VPS
Copy to `/opt/movie-filter-bot`, create user `moviebot` owning the folder, install as above, then:

    sudo cp movie-bot.service /etc/systemd/system/
    sudo systemctl enable --now movie-bot

`/health` reports the process; `/ready` also checks MongoDB and the Telegram connection.

## Rights workflow
Upload → indexed as **pending** → hidden from search and delivery until approved:

    /pending
    /approve MOVIE_ID permission | Holder name | contract-or-URL reference | 2027-12-31

Types: owned, permission, public_domain, open_license. Use `none` for no expiry.
Expiry is the end of that day in India time. `/suspend` or `/reject` stops delivery
before the next file. Changes are recorded in the `rights_audit` collection.

- The bot records your verification; it cannot check that a claim is true.
- New files added to an approved movie inherit its approval. Only post files covered by it.
- If you sell PRO/ULTRA, do not approve NonCommercial-licensed titles without separate permission.
- Public-domain status differs by country, and restorations or subtitles may have their own rights.

## Indexing
New channel posts are indexed automatically. File names like `Title.2020.1080p.English.mkv`
work best. Existing posts: `/index CHANNEL_ID FIRST_MESSAGE_ID LAST_MESSAGE_ID`.
Fix mistakes with `/edittitle`, `/editfile`, `/movefile`, `/alias`, `/delfile`.

## Limits
Days reset at midnight Asia/Kolkata. A slot is reserved before sending and returned if it
fails. If the process is killed mid-send, that one slot stays counted.

## Live checklist
Start and /start · upload a test file · confirm it is hidden · approve · exact, partial and
typo search (typo search uses a MongoDB aggregation that the tests replace) · both selectors
and Back · one file and SEND ALL · hit the FREE limit · /myplan · premium request ·
group and private delivery · suspend · restart · /ready
